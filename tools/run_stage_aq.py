"""Stage AQ family 1: named streams on the lag-1 difference and sum (TODO.md, declared 2026-12-22 before this script
existed).

Model c_i = ±c_{i−1} ± p_i ± k_i: d = c_i − c_{i−1} (or s = c_i + c_{i−1}) is an additive cipher of p under k. 25
sources (stage I's 3, AG's 10, AH's 12) × streams d, −d, s, −s × modes sub, add × 29 shifts × 10 alignments = 58,000
drift-tolerant decodes, uniform prior over starts < min(1000, len(key)). PASS ≥ +30. A (source, alignment, stream,
mode) is excluded iff all 29 shifts ≤ −10 and the source's controls pass.

Deterministic. Usage: python -m tools.run_stage_aq [--quick]   (--quick: controls only, nothing written)
"""

from __future__ import annotations

import argparse
import logging
import os
import random
import sys
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor

from tools import run_stage_ag, run_stage_ah, run_stage_i
from tools.lpcore import detect, fastdetect, keys, stats
from tools.lpcore.corpus import REPO_ROOT, load_corpus
from tools.lpcore.gematria import N
from tools.lpcore.verify import load_translation
from tools.run_stage_x import write_tsv

log = logging.getLogger("stage_aq")

CANDIDATES_PATH = REPO_ROOT / "reference" / "findings" / "stage_aq_candidates.tsv"
CONTROLS_PATH = REPO_ROOT / "reference" / "findings" / "stage_aq_controls.tsv"
STARTS = 1000
EXCLUDE = -10.0
CONTROL_SIZES = (729, 3316)
KEEP = 0.19
SEED = 3301
STREAMS = ("d", "-d", "s", "-s")
MODES = ("sub", "add")
CONTINUOUS = "7-15"


def family(corpus, words: Sequence[tuple[int, ...]], length: int) -> dict[str, list[int]]:
    out = {f"I:{k}": list(v) for k, v in run_stage_i.candidate_keys(list(words), length).items()}
    out.update({f"AG:{k}": list(v) for k, v in run_stage_ag.sources(length).items()})
    out.update({f"AH:{k}": list(v) for k, v in run_stage_ah.sources(length).items()})
    if len(out) != 25:
        raise ValueError(f"declared 25 sources, built {len(out)}")
    return out


def starts_for(key: Sequence[int]) -> range:
    return range(min(STARTS, len(key)))


def stream(c: Sequence[int], kind: str) -> list[int]:
    """d_i = c_i − c_{i−1} or s_i = c_i + c_{i−1} for i ≥ 1, optionally negated."""
    if kind not in STREAMS:
        raise ValueError(f"unknown stream {kind!r}")
    sign = -1 if kind.startswith("-") else 1
    op = (lambda a, b: a - b) if kind.endswith("d") else (lambda a, b: a + b)
    return [(sign * op(c[i], c[i - 1])) % N for i in range(1, len(c))]


def alignments(corpus) -> dict[str, list[int]]:
    out = {str(s): list(corpus.segment_runes(s)) for s in stats.UNSOLVED_SEGMENTS}
    out[CONTINUOUS] = [r for s in stats.UNSOLVED_SEGMENTS for r in out[str(s)]]
    return out


def chain_encrypt(plain: Sequence[int], key: Sequence[int], *, rng: random.Random, rekey: str) -> list[int]:
    """c_i = c_{i−1} + p_i + k_j; a would-be d = 0 (a doublet) is re-keyed with probability 1 − KEEP."""
    if rekey not in ("fresh", "next"):
        raise ValueError(f"unknown rekey {rekey!r}")
    c = [rng.randrange(N)]
    j = 0
    for p in plain:
        d = (p + key[j]) % N
        j += 1
        if d == 0 and rng.random() >= KEEP:
            if rekey == "next":
                d = (p + key[j]) % N
                j += 1
            else:
                d = (p + rng.randrange(N)) % N
        c.append((c[-1] + d) % N)
    return c


_STATE: dict[str, object] = {}


def _init_worker(length: int) -> None:
    corpus = load_corpus()
    words = keys.solved_plaintext_words(corpus, load_translation())
    _STATE["sources"] = family(corpus, words, length)
    _STATE["q"] = detect.unigram([r for w in words for r in w])
    _STATE["streams"] = {(a, k): stream(c, k) for a, c in alignments(corpus).items() for k in STREAMS}


def score(cipher: Sequence[int], key: Sequence[int], q, mode: str, shift: int) -> float:
    return fastdetect.log_lr(cipher, key, q, mode=mode, shift=shift, starts=starts_for(key))


def _score(job: tuple[str, str, str, str]) -> list[tuple]:
    name, align, kind, mode = job
    cipher = _STATE["streams"][(align, kind)]
    key = _STATE["sources"][name]
    return [(name, align, kind, mode, shift, len(cipher), f"{score(cipher, key, _STATE['q'], mode, shift):.2f}")
            for shift in range(N)]


def _control(job: tuple[str, int, str, int, int]) -> tuple:
    name, size, rekey, start, seed = job
    key, q = _STATE["sources"][name], _STATE["q"]
    rng = random.Random(seed)
    plain = _STATE["plain"]
    text = (plain * (size // len(plain) + 1))[:size]
    c = chain_encrypt(text, key[start:], rng=rng, rekey=rekey)
    wrong = keys.random_key(len(key), rng.randrange(10 ** 9))
    d = stream(c, "d")
    return name, size, rekey, start, f"{score(d, key, q, 'sub', 0):.2f}", f"{score(d, wrong, q, 'sub', 0):.2f}"


def _init_control(length: int) -> None:
    _init_worker(length)
    corpus = load_corpus()
    _STATE["plain"] = [r for w in keys.solved_plaintext_words(corpus, load_translation()) for r in w]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="controls only, nothing written")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    corpus = load_corpus()
    longest = len(alignments(corpus)[CONTINUOUS])
    length = run_stage_ag.digit_count(longest)
    words = keys.solved_plaintext_words(corpus, load_translation())
    fam = family(corpus, words, length)
    log.info("%d sources; lengths %s", len(fam), {k: len(v) for k, v in fam.items()})

    rng = random.Random(SEED)
    cjobs = []
    for name, key in fam.items():
        for size in CONTROL_SIZES:
            for rekey in ("fresh", "next"):
                start = rng.randrange(len(starts_for(key)))
                n = min(size, int((len(key) - start) / 1.1))      # a short source covers fewer runes
                cjobs.append((name, n, rekey, start, rng.randrange(10 ** 9)))
    with ProcessPoolExecutor(args.workers, initializer=_init_control, initargs=(length,)) as pool:
        control_rows = list(pool.map(_control, cjobs))
    failing = sorted({r[0] for r in control_rows if float(r[4]) < detect.THRESHOLD or float(r[5]) >= detect.THRESHOLD})
    log.info("controls: positive min %.1f, negative max %.1f; sources failing: %s",
             min(float(r[4]) for r in control_rows), max(float(r[5]) for r in control_rows), failing or "none")
    for r in control_rows:
        if r[0] in failing:
            log.info("  failing control row %s", r)
    if args.quick:
        log.info("quick run: LP2 not scored, nothing written")
        return 0
    write_tsv(CONTROLS_PATH, ("source", "size", "rekey", "start", "positive", "negative"), control_rows)

    aligns = list(alignments(corpus))
    jobs = [(name, a, k, m) for name in fam for a in aligns for k in STREAMS for m in MODES]
    log.info("scoring %d decodes", len(jobs) * N)
    rows: list[tuple] = []
    with ProcessPoolExecutor(args.workers, initializer=_init_worker, initargs=(length,)) as pool:
        for part in pool.map(_score, jobs, chunksize=2):
            rows.extend(part)
            if len(rows) % (N * 200) == 0:
                log.info("scored %d / %d", len(rows), len(jobs) * N)
    write_tsv(CANDIDATES_PATH, ("source", "alignment", "stream", "mode", "shift", "runes", "log_lr"), rows)
    best = max(rows, key=lambda r: float(r[-1]))
    real = [r for r in rows if r[1] != "10"]
    log.info("best decode: %s; best not on section 10: %s", best, max(real, key=lambda r: float(r[-1])))
    passed = [r for r in rows if float(r[-1]) >= detect.THRESHOLD]
    cells: dict[tuple, float] = {}
    for r in rows:
        cell = r[:4]
        cells[cell] = max(cells.get(cell, -1e9), float(r[-1]))
    excluded = [c for c, v in cells.items() if c[0] not in failing and v <= EXCLUDE]
    log.info("PASS: %d; excluded cells: %d of %d; not excluded by alignment: %s", len(passed), len(excluded),
             len(cells), sorted({c[1] for c in cells if c not in set(excluded)}))
    log.info("wrote %s and %s", CANDIDATES_PATH.name, CONTROLS_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
