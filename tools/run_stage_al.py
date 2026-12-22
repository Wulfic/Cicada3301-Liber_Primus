"""Stage AL: linear recurrences mod 29 (TODO.md, declared 2026-12-22 before this script existed).

Key model k_i = a_1·k_{i−1} + … + a_m·k_{i−m} (mod 29), a_m ≠ 0, m ≤ 3, with probability ε = 0.03 of a free value
that enters the register (`tools/lpcore/recurrence.py`). 24,388 tap vectors × 2 modes (add, beaufort) × 8 sections
(7–15 without 10) = 390,208 runs. Each run checks its log LR every 8 runes: fire ≥ +30, excluded ≤ −10, else open.

Controls first (Emerson plaintext, LP2's section lengths, 10 taps per order). Positives: 3 variants × 8 lengths × 10
taps per order. Negatives: flat key + stage Z's anti-doublet rule, 8 lengths × 10 taps × 2 modes per order. Void if
any negative fires. An (order, section) cell is testable iff ≥ 29 / 30 positives fire and none is excluded.

Deterministic. Usage: python -m tools.run_stage_al [--quick]   (--quick: 3 taps per order, controls only, nothing
written)
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tools.lpcore import detect, keys, recurrence, stats
from tools.lpcore.corpus import REPO_ROOT, load_corpus
from tools.lpcore.gematria import N
from tools.lpcore.verify import load_translation
from tools.run_stage_ab import plaintext
from tools.run_stage_x import write_tsv
from tools.run_stage_z import KEEP, anti_doublet, emerson_words

log = logging.getLogger("stage_al")

RESULTS_PATH = REPO_ROOT / "reference" / "findings" / "stage_al_results.tsv"
CONTROLS_PATH = REPO_ROOT / "reference" / "findings" / "stage_al_controls.tsv"
SEED = 3301
SECTIONS = tuple(s for s in stats.UNSOLVED_SEGMENTS if s != 10)
ORDERS = (1, 2, 3)
N_TAPS = 10
N_TAPS_QUICK = 3
SLIP = 0.01                  # half skips, half stalls
VARIANTS = ("feedback", "glitch+slip", "feedback+slip")
POS_REQUIRED = 29            # of 30 per (order, section)
CHUNK = 64

RESULT_HEADER = ("order", "taps", "mode", "verdicts", "excluded", "fired", "peak", "peak_section", "used")
CONTROL_HEADER = ("kind", "order", "taps", "variant", "mode", "length", "verdict", "log_lr", "used", "low", "high")


def taps_name(taps: Sequence[int]) -> str:
    return ",".join(str(a) for a in taps)


def matrix_orders(vectors: Sequence[Sequence[int]]) -> list[int]:
    """Order of each companion matrix mod 29 (the longest period of the recurrence over all start registers).

    All vectors must have one length m. Batched square-and-multiply over the vectors.
    """
    if not vectors:
        return []
    m = len(vectors[0])
    if any(len(t) != m for t in vectors) or not 1 <= m <= recurrence.MAX_ORDER:
        raise ValueError("matrix_orders: vectors must share one length 1..3")
    b = len(vectors)
    comp = np.zeros((b, m, m), dtype=np.int64)
    comp[:, 0, :] = np.asarray(vectors, dtype=np.int64) % N
    for j in range(1, m):
        comp[:, j, j - 1] = 1
    eye = np.eye(m, dtype=np.int64)

    def is_identity(exps: np.ndarray) -> np.ndarray:
        out = np.broadcast_to(eye, comp.shape).copy()
        base = comp.copy()
        e = exps.copy()
        while (e > 0).any():
            odd = (e & 1).astype(bool)
            out[odd] = np.matmul(out[odd], base[odd]) % N
            base = np.matmul(base, base) % N
            e >>= 1
        return (out == eye).all(axis=(1, 2))

    exponent = {1: 28, 2: 840 * 29, 3: 24_388 * 840 * 28 * 29}[m]    # a multiple of every element order in GL(m, 29)
    exps = np.full(b, exponent, dtype=np.int64)
    if not is_identity(exps).all():
        raise ArithmeticError(f"exponent {exponent} is not a multiple of every order")
    for p in (2, 3, 5, 7, 13, 29, 67):
        while True:
            can = exps % p == 0
            trial = np.where(can, exps // p, exps)
            drop = can & is_identity(trial)
            if not drop.any():
                break
            exps = np.where(drop, trial, exps)
    return exps.tolist()


def matrix_order(taps: Sequence[int]) -> int:
    """Order of one companion matrix mod 29: the longest period of the recurrence over all start registers."""
    return matrix_orders([tuple(taps)])[0]


def encipher(plain: Sequence[int], taps: Sequence[int], mode: str, variant: str, rng: np.random.Generator) -> list[int]:
    """A positive control: the recurrence key with the declared re-key and slip rules."""
    if variant not in VARIANTS or mode not in recurrence.MODES:
        raise ValueError(f"bad variant {variant!r} or mode {mode!r}")
    feedback = variant.startswith("feedback")
    slips = variant.endswith("slip")
    state = [int(x) for x in rng.integers(N, size=len(taps))]
    out: list[int] = []
    used = None
    for p in plain:
        stall = False
        if slips:
            u = rng.random()
            if u < SLIP / 2:
                state = [recurrence.next_key(state, taps)] + state[:-1]
            elif u < SLIP and used is not None:
                stall = True
        k = used if stall else recurrence.next_key(state, taps)
        actual = k
        c = (p + k) % N if mode == "add" else (k - p) % N
        if out and c == out[-1] and rng.random() >= KEEP:
            actual = int(rng.integers(N))
            c = (p + actual) % N if mode == "add" else (actual - p) % N
        if not stall:
            state = [actual if feedback else k] + state[:-1]
        used = actual
        out.append(c)
    return out


def control_taps(n_taps: int) -> dict[int, list[tuple[int, ...]]]:
    rng = np.random.default_rng(SEED)
    out = {}
    for m in ORDERS:
        vectors = recurrence.tap_vectors(m)
        out[m] = [vectors[i] for i in rng.choice(len(vectors), n_taps, replace=False)]
    return out


def control_jobs(lengths: Sequence[int], n_taps: int) -> list[tuple]:
    words = emerson_words()
    jobs = []
    for m, vectors in control_taps(n_taps).items():
        for t, taps in enumerate(vectors):
            for length in lengths:
                for v, variant in enumerate(VARIANTS):
                    rng = np.random.default_rng((SEED, m, t, length, v))
                    mode = recurrence.MODES[(t + v) % 2]
                    cipher = encipher(plaintext(words, length, rng, True).tolist(), taps, mode, variant, rng)
                    jobs.append(("positive", m, taps, variant, mode, length, cipher))
                rng = np.random.default_rng((SEED, m, t, length, 99))
                plain = plaintext(words, length, rng, True)
                cipher = anti_doublet((plain + rng.integers(N, size=length)) % N, rng).tolist()
                for mode in recurrence.MODES:
                    jobs.append(("negative", m, taps, "flat", mode, length, cipher))
    return jobs


_STATE: dict[str, object] = {}


def _init_worker() -> None:
    corpus = load_corpus()
    _STATE["q"] = detect.unigram([r for w in keys.solved_plaintext_words(corpus, load_translation()) for r in w])
    _STATE["lp2"] = {s: corpus.segment_runes(s) for s in SECTIONS}


def _control(job: tuple) -> tuple:
    kind, m, taps, variant, mode, length, cipher = job
    r = recurrence.run(cipher, taps, _STATE["q"], mode=mode)
    return (kind, m, taps_name(taps), variant, mode, length, r.verdict, round(r.log_lr, 3), r.used,
            round(r.low, 3), round(r.high, 3))


def score_vector(taps: tuple[int, ...]) -> list[tuple]:
    """Both modes of one tap vector over the 8 sections: one result row per mode."""
    rows = []
    for mode in recurrence.MODES:
        letters, peak, peak_sec, used = [], -np.inf, 0, 0
        for s in SECTIONS:
            r = recurrence.run(_STATE["lp2"][s], taps, _STATE["q"], mode=mode)
            letters.append(r.verdict[0].upper())
            top = max(r.high, r.log_lr)
            if top > peak:
                peak, peak_sec = top, s
            used += r.used
        word = "".join(letters)
        rows.append((len(taps), taps_name(taps), mode, word, word.count("E"), word.count("F"), round(float(peak), 3),
                     peak_sec, used))
    return rows


def testable_cells(control_rows: Sequence[tuple]) -> dict[tuple[int, int], bool]:
    """(order, length) → testable, from the positive control rows."""
    fires: Counter = Counter()
    excluded: Counter = Counter()
    total: Counter = Counter()
    for kind, m, _, _, _, length, verdict, *_ in control_rows:
        if kind != "positive":
            continue
        cell = (int(m), int(length))
        total[cell] += 1
        fires[cell] += verdict == "fire"
        excluded[cell] += verdict == "excluded"
    if not total:
        raise ValueError("testable_cells: no positive control rows")
    misses = len(VARIANTS) * N_TAPS - POS_REQUIRED           # 1 of 30
    return {cell: total[cell] - fires[cell] <= misses and excluded[cell] == 0 for cell in total}


def summarise_controls(control_rows: Sequence[tuple]) -> dict:
    out: dict = {"void": False}
    for m in ORDERS:
        pos = [r for r in control_rows if r[0] == "positive" and int(r[1]) == m]
        neg = [r for r in control_rows if r[0] == "negative" and int(r[1]) == m]
        out[m] = {
            "pos_fire": sum(r[6] == "fire" for r in pos), "pos_n": len(pos),
            "pos_excluded": sum(r[6] == "excluded" for r in pos),
            "pos_low": min(float(r[9]) for r in pos), "pos_used_max": max(int(r[8]) for r in pos),
            "neg_fire": sum(r[6] == "fire" for r in neg), "neg_excluded": sum(r[6] == "excluded" for r in neg),
            "neg_n": len(neg), "neg_high": max(float(r[10]) for r in neg),
        }
        out["void"] |= out[m]["neg_fire"] > 0
    return out


def summarise_lp2(rows: Sequence[tuple], testable: dict[tuple[int, int], bool], lengths: dict[int, int]) -> dict:
    """Apply testability: an E in an untestable cell counts as untestable, not excluded."""
    out: dict = {}
    for m in ORDERS:
        mine = [r for r in rows if int(r[0]) == m]
        ok = [testable[(m, lengths[s])] for s in SECTIONS]
        letters = Counter()
        all_excluded = 0
        for r in mine:
            word = r[3]
            eff = [ch if good else "U" for ch, good in zip(word, ok)]
            letters.update(eff)
            all_excluded += all(ch == "E" for ch in eff)
        out[m] = {"rows": len(mine), "letters": dict(letters), "all_excluded": all_excluded,
                  "fired": sum(int(r[5]) for r in mine),
                  "peak": max(float(r[6]) for r in mine) if mine else None}
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="3 taps per order, controls only, nothing written")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    corpus = load_corpus()
    lengths = {s: len(corpus.segment_runes(s)) for s in SECTIONS}
    log.info("sections %s, lengths %s", SECTIONS, [lengths[s] for s in SECTIONS])
    n_taps = N_TAPS_QUICK if args.quick else N_TAPS
    jobs = control_jobs([lengths[s] for s in SECTIONS], n_taps)
    log.info("%d control runs on %d workers", len(jobs), args.workers)
    with ProcessPoolExecutor(args.workers, initializer=_init_worker) as pool:
        control_rows = list(pool.map(_control, jobs, chunksize=4))
        summary = summarise_controls(control_rows)
        for m in ORDERS:
            log.info("order %d: %s", m, summary[m])
        if args.quick:
            log.info("quick run: LP2 not scored, nothing written")
            return 1 if summary["void"] else 0
        write_tsv(CONTROLS_PATH, CONTROL_HEADER, control_rows)
        if summary["void"]:
            log.error("stage void: a negative control fired; LP2 not scored")
            return 1
        testable = testable_cells(control_rows)
        log.info("untestable cells: %s", sorted(c for c, ok in testable.items() if not ok) or "none")

        vectors = [t for m in ORDERS for t in recurrence.tap_vectors(m)]
        rows: list[tuple] = []
        for i, part in enumerate(pool.map(score_vector, vectors, chunksize=CHUNK)):
            rows.extend(part)
            if (i + 1) % 2_000 == 0:
                log.info("LP2: %d / %d tap vectors", i + 1, len(vectors))
    write_tsv(RESULTS_PATH, RESULT_HEADER, rows)
    result = summarise_lp2(rows, testable, lengths)
    for m in ORDERS:
        log.info("LP2 order %d: %s", m, result[m])
    for r in rows:
        if int(r[5]):
            log.info("  FIRES %s", r)
    log.info("wrote %s and %s", RESULTS_PATH.name, CONTROLS_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
