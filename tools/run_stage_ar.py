"""Stage AR: the scan-32 square as a generator, drift tolerance only (TODO.md, declared 2026-12-22 before this script
existed).

k_n = v(F_n mod M) mod 29, v(x) = |3301 − p(x + 1)| ("square") or 3301 − p(x + 1) ("signed"); cyclic with the Pisano
period π(M); M ∈ {29, 60, 256, 761, 1033, 1729, 3301}. Stage R's phase-free decode (uniform prior over all π(M) phases,
drift-tolerant) in 3 modes × 29 shifts × 10 alignments: 12,180 decodes. PASS ≥ +30; a (key, alignment, mode) is
excluded iff all 29 shifts ≤ −10 and the key's controls pass.

Deterministic. Usage: python -m tools.run_stage_ar [--quick]   (--quick: controls only, nothing written)
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from tools.lpcore import detect, keys, stats
from tools.lpcore.corpus import REPO_ROOT, load_corpus
from tools.lpcore.gematria import N
from tools.lpcore.verify import load_translation
from tools.run_stage_r import controls, score_cyclic
from tools.run_stage_x import write_tsv

log = logging.getLogger("stage_ar")

CANDIDATES_PATH = REPO_ROOT / "reference" / "findings" / "stage_ar_candidates.tsv"
CONTROLS_PATH = REPO_ROOT / "reference" / "findings" / "stage_ar_controls.tsv"
MODULI = (29, 60, 256, 761, 1033, 1729, 3301)
VARIANTS = ("square", "signed")
EXCLUDE = -10.0


def pisano(m: int) -> int:
    a, b, n = 0, 1, 0
    while True:
        a, b = b, (a + b) % m
        n += 1
        if (a, b) == (0, 1):
            return n


def square_values() -> list[int]:
    """The scan-32 square's 16 cells in spiral order, from the same formula (checked in the test)."""
    plist = keys.prime_stream(1000)
    fib, a, b = [], 0, 1
    while a <= 987:
        if a not in fib:
            fib.append(a)
        a, b = b, a + b
    return [abs(3301 - plist[f]) for f in fib]


def key(m: int, variant: str) -> list[int]:
    if variant not in VARIANTS:
        raise ValueError(f"unknown variant {variant!r}")
    period = pisano(m)
    plist = keys.prime_stream(m + 1)
    out, a, b = [], 0, 1
    for _ in range(period):
        v = 3301 - plist[a % m]          # p(x + 1) is plist[x]
        out.append((abs(v) if variant == "square" else v) % N)
        a, b = b, a + b
    return out


def family() -> dict[str, list[int]]:
    return {f"M={m} {v}": key(m, v) for m in MODULI for v in VARIANTS}


_STATE: dict[str, object] = {}


def _init_worker() -> None:
    corpus = load_corpus()
    _STATE["fam"] = family()
    ciphers = {str(s): corpus.segment_runes(s) for s in stats.UNSOLVED_SEGMENTS}
    ciphers["7-15"] = [r for s in stats.UNSOLVED_SEGMENTS for r in ciphers[str(s)]]
    _STATE["ciphers"] = ciphers
    _STATE["q"] = detect.unigram([r for w in keys.solved_plaintext_words(corpus, load_translation()) for r in w])


def _score(job: tuple[str, str, str]) -> list[tuple]:
    name, seg, mode = job
    k, c, q = _STATE["fam"][name], _STATE["ciphers"][seg], _STATE["q"]
    return [(name, len(k), seg, mode, shift, len(c), f"{score_cyclic(c, k, q, mode, shift):.2f}") for shift in range(N)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="controls only, nothing written")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 4))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    corpus = load_corpus()
    fam = family()
    log.info("keys: %s", {k: len(v) for k, v in fam.items()})
    plain = [r for w in keys.solved_plaintext_words(corpus, load_translation()) for r in w]
    control_rows = controls(fam, detect.unigram(plain), plain)
    failing = sorted({r[0] for r in control_rows if r[4] < detect.THRESHOLD or r[5] >= detect.THRESHOLD})
    log.info("controls: positive min %.1f, negative max %.1f; failing %s",
             min(r[4] for r in control_rows), max(r[5] for r in control_rows), failing or "none")
    if args.quick:
        log.info("quick run: LP2 not scored, nothing written")
        return 0
    write_tsv(CONTROLS_PATH, ("key", "runes", "rekey", "phase", "positive", "negative"),
              [(r[0], r[1], r[2], r[3], f"{r[4]:.2f}", f"{r[5]:.2f}") for r in control_rows])
    segments = [str(s) for s in stats.UNSOLVED_SEGMENTS] + ["7-15"]
    jobs = [(name, seg, mode) for name in sorted(fam, key=lambda n: -len(fam[n])) for seg in segments
            for mode in detect.MODES]
    rows: list[tuple] = []
    with ProcessPoolExecutor(args.workers, initializer=_init_worker) as pool:
        for part in pool.map(_score, jobs):
            rows.extend(part)
    write_tsv(CANDIDATES_PATH, ("key", "period", "segment", "mode", "shift", "runes", "log_lr"), rows)
    cells: dict[tuple, float] = {}
    for r in rows:
        cell = (r[0], r[2], r[3])
        cells[cell] = max(cells.get(cell, -1e9), float(r[-1]))
    excluded = sum(c[0] not in failing and v <= EXCLUDE for c, v in cells.items())
    best = max(rows, key=lambda r: float(r[-1]))
    real = max((r for r in rows if r[2] != "10"), key=lambda r: float(r[-1]))
    log.info("%d decodes, %d PASS; best %s; best not on section 10 %s; excluded cells %d of %d", len(rows),
             sum(float(r[-1]) >= detect.THRESHOLD for r in rows), best, real, excluded, len(cells))
    log.info("wrote %s and %s", CANDIDATES_PATH.name, CONTROLS_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
