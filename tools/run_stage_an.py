"""Stage AN: word shapes (TODO.md, declared 2026-12-22 in beb7c17 before this script existed).

Four statistics: S1 mean runes per word, S2 share of single-rune words, S3 lag-1 autocorrelation of word lengths,
S4 lag-2 cipher repeat rate. Reference: the 31 Emerson blocks of 12,956 runes, plain (flat key + anti-doublet rule) and
with M4's nulls (ρ = 9.6 % of output runes are nulls, inside the word they fall in; the real runes get a flat key with
every doublet re-drawn). A statistic separates iff the plain and null ranges are disjoint. LP2 is then classified
inside-plain-only (nulls excluded by Sk), inside-null-only (nulls favoured by Sk) or inconclusive. A statistic that does not
separate is "no power", and LP2 is recorded against the plain range (ordinary or outside).

Deterministic. Usage: python -m tools.run_stage_an [--quick]   (--quick: 5 blocks, nothing written)
"""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Sequence

import numpy as np

from tools.lpcore import stats
from tools.lpcore.corpus import REPO_ROOT, load_corpus
from tools.lpcore.gematria import N
from tools.run_stage_x import write_tsv
from tools.run_stage_z import anti_doublet, emerson_words

log = logging.getLogger("stage_an")

RESULTS_PATH = REPO_ROOT / "reference" / "findings" / "stage_an_shapes.tsv"
SEED = 3301
BLOCK = 12_956
RHO = 0.096
STATS = ("S1_mean", "S2_single", "S3_autocorr", "S4_lag2")

Words = Sequence[Sequence[int]]


def blocks(words: Words, size: int = BLOCK) -> list[list[tuple[int, ...]]]:
    """Consecutive whole-word blocks of at least `size` runes; a short tail is dropped."""
    out, cur, n = [], [], 0
    for w in words:
        cur.append(tuple(w))
        n += len(w)
        if n >= size:
            out.append(cur)
            cur, n = [], 0
    return out


def with_nulls(words: Words, rho: float, rng: np.random.Generator) -> list[list[int]]:
    """Lengths model: before each real rune, a geometric number of nulls (each output rune a null w.p. rho), kept in its
    word. Returns words of output positions, real runes as their value and nulls as -1."""
    out = []
    for w in words:
        new: list[int] = []
        for r in w:
            new.extend([-1] * int(rng.geometric(1.0 - rho) - 1))
            new.append(int(r))
        out.append(new)
    return out


def shape_stats(lengths: np.ndarray, cipher_parts: Sequence[np.ndarray]) -> dict[str, float]:
    lengths = np.asarray(lengths, dtype=float)
    a, b = lengths[:-1] - lengths.mean(), lengths[1:] - lengths.mean()
    pairs = sum(max(len(c) - 2, 0) for c in cipher_parts)
    repeats = sum(int((c[2:] == c[:-2]).sum()) for c in cipher_parts)
    return {"S1_mean": float(lengths.mean()), "S2_single": float(np.mean(lengths == 1)),
            "S3_autocorr": float((a * b).sum() / ((lengths - lengths.mean()) ** 2).sum()),
            "S4_lag2": repeats / pairs}


def plain_block(words: Words, rng: np.random.Generator) -> dict[str, float]:
    runes = np.asarray([r for w in words for r in w], dtype=np.int64)
    cipher = anti_doublet((runes + rng.integers(N, size=len(runes))) % N, rng)
    return shape_stats(np.array([len(w) for w in words]), [cipher])


def null_block(words: Words, rng: np.random.Generator) -> dict[str, float]:
    out = with_nulls(words, RHO, rng)
    flat = np.asarray([r for w in out for r in w], dtype=np.int64)
    real = flat >= 0
    cipher = np.empty(len(flat), dtype=np.int64)
    cipher[real] = anti_doublet((flat[real] + rng.integers(N, size=int(real.sum()))) % N, rng, keep=0.0)
    cipher[~real] = rng.integers(N, size=int((~real).sum()))
    return shape_stats(np.array([len(w) for w in out]), [cipher])


def classify(lp2: float, plain: Sequence[float], null: Sequence[float]) -> str:
    p_lo, p_hi, n_lo, n_hi = min(plain), max(plain), min(null), max(null)
    in_plain, in_null = p_lo <= lp2 <= p_hi, n_lo <= lp2 <= n_hi
    if p_hi < n_lo or n_hi < p_lo:
        if in_plain and not in_null:
            return "nulls excluded"
        if in_null and not in_plain:
            return "nulls favoured"
        return "inconclusive"
    return "no power; " + ("ordinary" if in_plain else "outside")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="5 blocks, nothing written")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    ref = blocks(emerson_words())
    if args.quick:
        ref = ref[:5]
    log.info("%d Emerson blocks", len(ref))
    rows, plain, null = [], [], []
    for b, words in enumerate(ref):
        p = plain_block(words, np.random.default_rng((SEED, b, 0)))
        q = null_block(words, np.random.default_rng((SEED, b, 1)))
        plain.append(p)
        null.append(q)
        rows.append(("emerson", b, "plain") + tuple(round(p[s], 6) for s in STATS))
        rows.append(("emerson", b, "nulls") + tuple(round(q[s], 6) for s in STATS))
    for s in STATS:
        log.info("%-12s plain %.4f–%.4f  nulls %.4f–%.4f", s, min(d[s] for d in plain), max(d[s] for d in plain),
                 min(d[s] for d in null), max(d[s] for d in null))
    if args.quick:
        log.info("quick run: LP2 not scored, nothing written")
        return 0

    corpus = load_corpus()
    words = [w.runes for s in stats.UNSOLVED_SEGMENTS for w in corpus.rune_words(s)]
    lp2 = shape_stats(np.array([len(w) for w in words]),
                      [np.asarray(corpus.segment_runes(s), dtype=np.int64) for s in stats.UNSOLVED_SEGMENTS])
    rows.append(("LP2", 0, "observed") + tuple(round(lp2[s], 6) for s in STATS))
    for s in STATS:
        verdict = classify(lp2[s], [d[s] for d in plain], [d[s] for d in null])
        rows.append(("verdict", 0, s, verdict, "", "", ""))
        log.info("LP2 %-12s %.4f: %s", s, lp2[s], verdict)
    write_tsv(RESULTS_PATH, ("source", "block", "kind") + STATS, rows)
    log.info("wrote %s", RESULTS_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
