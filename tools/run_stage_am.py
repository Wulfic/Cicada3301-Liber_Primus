"""Stage AM: is any cipher rune tied to one plaintext letter? (TODO.md, declared 2026-12-22 in beb7c17 before this
script existed).

Model c_i = a_i·(p_i − x) + y for any multiplier stream a_i ∈ 1..28: rune y appears exactly where plaintext x does.
AM-1 scores the indicator "c_i = y" against iid 1/29 with x's profile over 19 word-position classes (from Emerson):
Λ(x, y) = Σ [c = y]·log 29·P_x(cl) + [c ≠ y]·log(29·(1 − P_x(cl)) / 28), for 841 (x, y) × 9 scopes (continuous LP2 and
sections 7, 8, 9, 11–15). Pass ≥ +30; excluded ≤ −10 in a testable cell (no positive control ≤ −10).
AM-2 is the omnibus G-test of rune × class independence on the continuous stream, against 1,000 simulated null streams
on LP2's layout; it fires at z ≥ 5 above every null value.

Deterministic. Usage: python -m tools.run_stage_am [--quick]   (--quick: 4 control draws per cell, 100 null streams,
controls only, nothing written)
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
from collections import deque
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from tools.lpcore import keys, stats
from tools.lpcore.corpus import REPO_ROOT, Corpus, load_corpus
from tools.lpcore.gematria import N, spellings_of
from tools.lpcore.verify import load_translation
from tools.run_stage_x import write_tsv
from tools.run_stage_z import KEEP, anti_doublet, emerson_words

log = logging.getLogger("stage_am")

RESULTS_PATH = REPO_ROOT / "reference" / "findings" / "stage_am_results.tsv"
CONTROLS_PATH = REPO_ROOT / "reference" / "findings" / "stage_am_controls.tsv"
LIBER_AL = REPO_ROOT / "data" / "corpora" / "liber_al_vel_legis.txt"
SEED = 3301
ALPHA = 20.0
N_CLASSES = 19
MAX_LEN = 7
PASS = 30.0
EXCLUDE = -10.0
N_DRAWS = 20                  # per (x, scope): positives (half per held-out text) and negatives
N_DRAWS_QUICK = 4
N_NULL = 1_000
N_NULL_QUICK = 100
N_OMNI_POS = 20
OMNI_Z = 5.0
OMNI_POS_REQUIRED = 18
OMNI_EXCLUDE_SD = 5.0
CONTINUOUS = "7-15"

Words = Sequence[Sequence[int]]


def text_words(path: Path) -> list[tuple[int, ...]]:
    """A corpus file as rune words, each in its first spelling (words with none dropped)."""
    out = []
    for word in re.findall(r"[A-Z]+", path.read_text(encoding="utf-8").upper()):
        spellings = spellings_of(word)
        if spellings:
            out.append(tuple(spellings[0]))
    if not out:
        raise ValueError(f"{path.name}: no rune words")
    return out


def word_classes(words: Words) -> np.ndarray:
    """0 = single-rune word; else 1 + 3·(min(L, 7) − 2) + {0 first, 1 interior, 2 last}."""
    out = []
    for w in words:
        n = len(w)
        if n == 0:
            raise ValueError("empty word")
        if n == 1:
            out.append(0)
            continue
        base = 1 + 3 * (min(n, MAX_LEN) - 2)
        out.extend(base + (0 if j == 0 else 2 if j == n - 1 else 1) for j in range(n))
    return np.asarray(out, dtype=np.int64)


def flatten(words: Words) -> np.ndarray:
    return np.asarray([r for w in words for r in w], dtype=np.int64)


def letter_model(words: Words) -> np.ndarray:
    """P[class, x], smoothed toward x's overall frequency with ALPHA pseudo-counts."""
    cls, runes = word_classes(words), flatten(words)
    f = np.bincount(runes, minlength=N) / len(runes)
    tab = np.zeros((N_CLASSES, N))
    np.add.at(tab, (cls, runes), 1.0)
    return (tab + ALPHA * f[None, :]) / (tab.sum(axis=1, keepdims=True) + ALPHA)


def class_counts(cipher: np.ndarray, cls: np.ndarray) -> np.ndarray:
    tab = np.zeros((N_CLASSES, N))
    np.add.at(tab, (cls, cipher), 1.0)
    return tab


def lambdas(counts: np.ndarray, model: np.ndarray) -> np.ndarray:
    """Λ[x, y] for every pair, from the class × rune counts of one cipher."""
    l1 = np.log(N * model)
    l0 = np.log(N * (1.0 - model) / (N - 1))
    per_class = counts.sum(axis=1)
    return (l1 - l0).T @ counts + (per_class @ l0)[:, None]


def g_statistic(counts: np.ndarray) -> float:
    rows, cols = counts.sum(axis=1, keepdims=True), counts.sum(axis=0, keepdims=True)
    expected = rows * cols / counts.sum()
    ok = counts > 0
    return float(2.0 * (counts[ok] * np.log(counts[ok] / expected[ok])).sum())


def am_encipher(plain: np.ndarray, x: int, y: int, rng: np.random.Generator) -> np.ndarray:
    """c = a·(p − x) + y, a iid in 1..28; a would-be doublet redraws a with probability 1 − KEEP (no effect at p = x)."""
    c = (rng.integers(1, N, size=len(plain)) * (plain - x) + y) % N
    todo = deque((np.flatnonzero(c[1:] == c[:-1]) + 1).tolist())
    while todo:
        i = todo.popleft()
        if c[i] != c[i - 1] or plain[i] == x:
            continue
        if rng.random() >= KEEP:
            c[i] = (int(rng.integers(1, N)) * (int(plain[i]) - x) + y) % N
        if i + 1 < len(c) and c[i + 1] == c[i] and (not todo or todo[0] != i + 1):
            todo.appendleft(i + 1)
    return c


def stretch(words: Words, length: int, rng: np.random.Generator) -> list[tuple[int, ...]]:
    """Whole words from a random start, cyclic, until `length` runes; the last word is cut to fit."""
    out, total, i = [], 0, int(rng.integers(len(words)))
    while total < length:
        w = tuple(words[i % len(words)])[:length - total]
        out.append(w)
        total += len(w)
        i += 1
    return out


def lp2_scopes(corpus: Corpus) -> dict[str, list[tuple[int, ...]]]:
    sections = {str(s): [tuple(w.runes) for w in corpus.rune_words(s)] for s in stats.UNSOLVED_SEGMENTS}
    for s, words in sections.items():
        if list(flatten(words)) != list(corpus.segment_runes(int(s))):
            raise ValueError(f"segment {s}: word runes differ from segment_runes")
    scopes = {CONTINUOUS: [w for s in stats.UNSOLVED_SEGMENTS for w in sections[str(s)]]}
    scopes.update({k: v for k, v in sections.items() if k != "10"})
    return scopes


def lp2_null(sections: Sequence[Words], rng: np.random.Generator) -> np.ndarray:
    """AM-2 null: iid flat runes with the anti-doublet rule, per section, on LP2's layout."""
    return np.concatenate([anti_doublet(rng.integers(N, size=sum(len(w) for w in sec)), rng) for sec in sections])


def controls(scopes: dict[str, Words], model: np.ndarray, held_out: Sequence[Words], emerson: Words,
             n_draws: int) -> tuple[dict, list[tuple]]:
    """Per (x, scope): positive and negative Λ draws."""
    out: dict = {}
    rows = []
    for si, (scope, words) in enumerate(scopes.items()):
        length = len(flatten(words))
        for x in range(N):
            pos, neg = [], []
            for d in range(n_draws):
                rng = np.random.default_rng((SEED, si, x, d))
                src = held_out[d % len(held_out)]
                plain_words = stretch(src, length, rng)
                y = int(rng.integers(N))
                c = am_encipher(flatten(plain_words), x, y, rng)
                pos.append(float(lambdas(class_counts(c, word_classes(plain_words)), model)[x, y]))
                neg_words = stretch(emerson, length, rng)
                c = anti_doublet((flatten(neg_words) + rng.integers(N, size=length)) % N, rng)
                neg.append(float(lambdas(class_counts(c, word_classes(neg_words)), model)[x, int(rng.integers(N))]))
            testable = min(pos) > EXCLUDE
            out[(x, scope)] = {"pos": pos, "neg": neg, "testable": testable}
            rows.append((x, scope, length, round(min(pos), 2), round(float(np.median(pos)), 2),
                         sum(p >= PASS for p in pos), round(max(neg), 2), round(float(np.median(neg)), 2),
                         "testable" if testable else "untestable"))
    return out, rows


def omnibus(lp2_sections: Sequence[Words], held_out: Sequence[Words], n_null: int) -> dict:
    rng = np.random.default_rng((SEED, 2))
    cls = word_classes([w for sec in lp2_sections for w in sec])
    null = np.array([g_statistic(class_counts(lp2_null(lp2_sections, rng), cls)) for _ in range(n_null)])
    mu, sd = float(null.mean()), float(null.std(ddof=1))
    length = len(cls)
    pos = []
    for d in range(N_OMNI_POS):
        r = np.random.default_rng((SEED, 3, d))
        words = stretch(held_out[d % len(held_out)], length, r)
        c = am_encipher(flatten(words), int(r.integers(N)), int(r.integers(N)), r)
        pos.append(g_statistic(class_counts(c, word_classes(words))))
    neg_rng = np.random.default_rng((SEED, 4))
    neg = [g_statistic(class_counts(lp2_null(lp2_sections, neg_rng), cls)) for _ in range(N_OMNI_POS)]
    pos_z = [(g - mu) / sd for g in pos]
    return {"mu": mu, "sd": sd, "max": float(null.max()), "pos": pos, "pos_z": pos_z,
            "pos_fires": sum(z >= OMNI_Z and g > null.max() for z, g in zip(pos_z, pos)),
            "neg_z_max": max((g - mu) / sd for g in neg), "cls": cls}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="4 draws per cell, 100 null streams, nothing written")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    corpus = load_corpus()
    emerson = emerson_words()
    model = letter_model(emerson)
    held_out = [keys.solved_plaintext_words(corpus, load_translation()), text_words(LIBER_AL)]
    log.info("held-out texts: %s runes", [len(flatten(h)) for h in held_out])
    scopes = lp2_scopes(corpus)
    n_draws = N_DRAWS_QUICK if args.quick else N_DRAWS

    cells, control_rows = controls(scopes, model, held_out, emerson, n_draws)
    neg_max = max(max(v["neg"]) for v in cells.values())
    untestable = sorted(k for k, v in cells.items() if not v["testable"])
    pos_min = min(min(v["pos"]) for v in cells.values())
    log.info("AM-1 controls: negative max %.2f over %d draws; positive min %.2f; untestable %d / %d: %s",
             neg_max, n_draws * len(cells), pos_min, len(untestable), len(cells), untestable)

    lp2_sections = [[tuple(w.runes) for w in corpus.rune_words(s)] for s in stats.UNSOLVED_SEGMENTS]
    omni = omnibus(lp2_sections, held_out, N_NULL_QUICK if args.quick else N_NULL)
    log.info("AM-2 controls: null G %.1f ± %.1f (max %.1f); positive z %.1f to %.1f, fires %d / %d; negative max z %.2f",
             omni["mu"], omni["sd"], omni["max"], min(omni["pos_z"]), max(omni["pos_z"]), omni["pos_fires"],
             N_OMNI_POS, omni["neg_z_max"])

    void = []
    if neg_max >= PASS:
        void.append(f"an AM-1 negative reached {neg_max:.2f}")
    if omni["neg_z_max"] > OMNI_Z:
        void.append(f"AM-2 negative z {omni['neg_z_max']:.2f}")
    if void:
        log.error("stage void: %s; LP2 not scored", "; ".join(void))
        return 1
    if args.quick:
        log.info("quick run: LP2 not scored, nothing written")
        return 0

    rows = []
    for scope, words in scopes.items():
        lam = lambdas(class_counts(flatten(words), word_classes(words)), model)
        for x in range(N):
            ok = cells[(x, scope)]["testable"]
            for y in range(N):
                v = float(lam[x, y])
                verdict = "PASS" if v >= PASS and ok else "excluded" if v <= EXCLUDE and ok else \
                    "untestable" if not ok else "inconclusive"
                rows.append((x, y, scope, round(v, 3), "yes" if ok else "no", verdict))
    write_tsv(RESULTS_PATH, ("x", "y", "scope", "lambda", "testable", "verdict"), rows)
    write_tsv(CONTROLS_PATH, ("x", "scope", "length", "pos_min", "pos_median", "pos_fires", "neg_max", "neg_median",
                              "status"), control_rows)
    counts: dict[str, int] = {}
    for r in rows:
        counts[r[5]] = counts.get(r[5], 0) + 1
    best = max(rows, key=lambda r: r[3])
    log.info("AM-1 LP2: %s; best Λ %.2f at x=%d y=%d scope %s", counts, best[3], best[0], best[1], best[2])

    g = g_statistic(class_counts(flatten(scopes[CONTINUOUS]), omni["cls"]))
    z = (g - omni["mu"]) / omni["sd"]
    pos_mean, pos_sd = float(np.mean(omni["pos"])), float(np.std(omni["pos"], ddof=1))
    omni_testable = omni["pos_fires"] >= OMNI_POS_REQUIRED
    fires = z >= OMNI_Z and g > omni["max"]
    status = "FIRES" if fires else "untestable" if not omni_testable else \
        "excluded" if g <= pos_mean - OMNI_EXCLUDE_SD * pos_sd else "inconclusive"
    log.info("AM-2 LP2: G %.2f, z %.2f (null max %.1f; positive mean %.1f sd %.1f): %s",
             g, z, omni["max"], pos_mean, pos_sd, status)
    log.info("wrote %s and %s", RESULTS_PATH.name, CONTROLS_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
