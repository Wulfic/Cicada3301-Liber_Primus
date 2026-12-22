"""Stage AQ family 2: the named streams consumed backwards (TODO.md, declared 2026-12-22 in e26be0b before this script
existed).

Each alignment's runes are reversed, then streams c, −c, d, −d, s, −s are decoded in modes sub and add with family 1's
25 sources: 25 × 6 × 2 × 29 × 10 = 87,000 drift-tolerant decodes, uniform prior over starts < min(1000, len(key)).
Controls per source: a plain (c = p + k, dodging) and a chain (d = p + k) positive, each built forwards on the reversed
plaintext and reversed back, then scored through the same reversal; negatives with a random key.

Deterministic. Usage: python -m tools.run_stage_aq2 [--quick]   (--quick: controls only, nothing written)
"""

from __future__ import annotations

import argparse
import logging
import os
import random
import sys
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor

from tools import run_stage_aq as aq
from tools.lpcore import detect, keys
from tools.lpcore.corpus import REPO_ROOT, load_corpus
from tools.lpcore.gematria import N
from tools.lpcore.verify import load_translation
from tools.run_stage_x import write_tsv

log = logging.getLogger("stage_aq2")

CANDIDATES_PATH = REPO_ROOT / "reference" / "findings" / "stage_aq2_candidates.tsv"
CONTROLS_PATH = REPO_ROOT / "reference" / "findings" / "stage_aq2_controls.tsv"
STREAMS = ("c", "-c", "d", "-d", "s", "-s")
MODES = ("sub", "add")


def stream(c: Sequence[int], kind: str) -> list[int]:
    """The stream of the REVERSED runes."""
    r = list(reversed(c))
    if kind in ("c", "-c"):
        return [(-x) % N for x in r] if kind == "-c" else r
    return aq.stream(r, kind)


_STATE: dict[str, object] = {}


def _init_worker(length: int) -> None:
    corpus = load_corpus()
    words = keys.solved_plaintext_words(corpus, load_translation())
    _STATE["sources"] = aq.family(corpus, words, length)
    _STATE["q"] = detect.unigram([r for w in words for r in w])
    _STATE["plain"] = [r for w in words for r in w]
    _STATE["streams"] = {(a, k): stream(c, k) for a, c in aq.alignments(corpus).items() for k in STREAMS}


def _score(job: tuple[str, str, str, str]) -> list[tuple]:
    name, align, kind, mode = job
    cipher, key, q = _STATE["streams"][(align, kind)], _STATE["sources"][name], _STATE["q"]
    return [(name, align, kind, mode, shift, len(cipher), f"{aq.score(cipher, key, q, mode, shift):.2f}")
            for shift in range(N)]


def _control(job: tuple[str, str, int, str, int, int]) -> tuple:
    name, kind, size, rekey, start, seed = job
    key, q = _STATE["sources"][name], _STATE["q"]
    rng = random.Random(seed)
    plain = _STATE["plain"]
    text = list(reversed((plain * (size // len(plain) + 1))[:size]))
    if kind == "plain":
        forward = keys.encrypt_dodging(text, key[start:], keep=aq.KEEP, seed=rng.randrange(10 ** 9), rekey=rekey)
        scored = "c"
    else:
        forward = aq.chain_encrypt(text, key[start:], rng=rng, rekey=rekey)
        scored = "d"
    cipher = list(reversed(forward))                     # what would be on the page
    s = stream(cipher, scored)                           # the runner's own reversal
    wrong = keys.random_key(len(key), rng.randrange(10 ** 9))
    return (name, kind, size, rekey, start, f"{aq.score(s, key, q, 'sub', 0):.2f}",
            f"{aq.score(s, wrong, q, 'sub', 0):.2f}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="controls only, nothing written")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    corpus = load_corpus()
    length = aq.run_stage_ag.digit_count(len(aq.alignments(corpus)[aq.CONTINUOUS]))
    fam = aq.family(corpus, keys.solved_plaintext_words(corpus, load_translation()), length)
    rng = random.Random(aq.SEED + 2)
    cjobs = []
    for name, key in fam.items():
        for kind in ("plain", "chain"):
            for size in aq.CONTROL_SIZES:
                for rekey in ("fresh", "next"):
                    start = rng.randrange(len(aq.starts_for(key)))
                    n = min(size, int((len(key) - start) / 1.1))
                    cjobs.append((name, kind, n, rekey, start, rng.randrange(10 ** 9)))
    with ProcessPoolExecutor(args.workers, initializer=_init_worker, initargs=(length,)) as pool:
        control_rows = list(pool.map(_control, cjobs))
        failing = sorted({r[0] for r in control_rows
                          if float(r[5]) < detect.THRESHOLD or float(r[6]) >= detect.THRESHOLD})
        log.info("controls: positive min %.1f, negative max %.1f; sources failing: %s",
                 min(float(r[5]) for r in control_rows), max(float(r[6]) for r in control_rows), failing or "none")
        if args.quick:
            log.info("quick run: LP2 not scored, nothing written")
            return 0
        write_tsv(CONTROLS_PATH, ("source", "kind", "size", "rekey", "start", "positive", "negative"), control_rows)
        jobs = [(name, a, k, m) for name in fam for a in aq.alignments(corpus) for k in STREAMS for m in MODES]
        log.info("scoring %d decodes", len(jobs) * N)
        rows: list[tuple] = []
        for part in pool.map(_score, jobs, chunksize=2):
            rows.extend(part)
            if len(rows) % (N * 300) == 0:
                log.info("scored %d / %d", len(rows), len(jobs) * N)
    write_tsv(CANDIDATES_PATH, ("source", "alignment", "stream", "mode", "shift", "runes", "log_lr"), rows)
    cells: dict[tuple, float] = {}
    for r in rows:
        cells[r[:4]] = max(cells.get(r[:4], -1e9), float(r[-1]))
    excluded = [c for c, v in cells.items() if c[0] not in failing and v <= aq.EXCLUDE]
    best = max(rows, key=lambda r: float(r[-1]))
    real = max((r for r in rows if r[1] != "10"), key=lambda r: float(r[-1]))
    log.info("PASS: %d; best %s; best not on section 10 %s; excluded cells %d of %d",
             sum(float(r[-1]) >= detect.THRESHOLD for r in rows), best, real, len(excluded), len(cells))
    log.info("wrote %s and %s", CANDIDATES_PATH.name, CONTROLS_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
