"""Stage AN (TODO stage AN): word shapes, and whether word lengths can see M4's nulls.

Run from the repo root:  python -m unittest tests.test_stage_an -v
"""

from __future__ import annotations

import csv
import unittest

import numpy as np

from tools import run_stage_an as an
from tools.lpcore import stats
from tools.lpcore.corpus import load_corpus


class TestMachinery(unittest.TestCase):
    def test_null_rate(self) -> None:
        words = [tuple(range(4))] * 20_000
        out = an.with_nulls(words, an.RHO, np.random.default_rng(1))
        flat = np.array([r for w in out for r in w])
        self.assertAlmostEqual(float(np.mean(flat < 0)), an.RHO, delta=0.003)
        self.assertEqual(len(out), len(words))                      # nulls never make or break a word

    def test_shape_stats_on_a_toy(self) -> None:
        s = an.shape_stats(np.array([1, 3, 1, 3]), [np.array([1, 2, 1, 2, 5])])
        self.assertEqual(s["S1_mean"], 2.0)
        self.assertEqual(s["S2_single"], 0.5)
        self.assertAlmostEqual(s["S3_autocorr"], -0.75)
        self.assertAlmostEqual(s["S4_lag2"], 2 / 3)

    def test_classify_rule(self) -> None:
        self.assertEqual(an.classify(1.0, [0.5, 1.5], [2.0, 3.0]), "nulls excluded")
        self.assertEqual(an.classify(2.5, [0.5, 1.5], [2.0, 3.0]), "nulls favoured")
        self.assertEqual(an.classify(1.8, [0.5, 1.5], [2.0, 3.0]), "inconclusive")
        self.assertEqual(an.classify(1.0, [0.5, 2.5], [2.0, 3.0]), "no power; ordinary")
        self.assertEqual(an.classify(4.0, [0.5, 2.5], [2.0, 3.0]), "no power; outside")


class TestRecorded(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with an.RESULTS_PATH.open(encoding="utf-8", newline="") as f:
            cls.rows = list(csv.DictReader(f, delimiter="\t"))

    def test_reference_blocks(self) -> None:
        plain = [r for r in self.rows if r["kind"] == "plain"]
        null = [r for r in self.rows if r["kind"] == "nulls"]
        self.assertEqual((len(plain), len(null)), (31, 31))
        s1 = [float(r["S1_mean"]) for r in plain]
        self.assertAlmostEqual(min(s1), 3.9963, places=4)
        self.assertAlmostEqual(max(s1), 4.6635, places=4)

    def test_no_statistic_separates(self) -> None:
        verdicts = {r["kind"]: r["S1_mean"] for r in self.rows if r["source"] == "verdict"}
        self.assertEqual(verdicts, {"S1_mean": "no power; ordinary", "S2_single": "no power; ordinary",
                                    "S3_autocorr": "no power; outside", "S4_lag2": "no power; ordinary"})

    def test_lp2_values_recompute_from_the_corpus(self) -> None:
        corpus = load_corpus()
        words = [w.runes for s in stats.UNSOLVED_SEGMENTS for w in corpus.rune_words(s)]
        lp2 = an.shape_stats(np.array([len(w) for w in words]),
                             [np.asarray(corpus.segment_runes(s)) for s in stats.UNSOLVED_SEGMENTS])
        row = next(r for r in self.rows if r["source"] == "LP2")
        for s in an.STATS:
            self.assertAlmostEqual(lp2[s], float(row[s]), places=5)
        self.assertEqual(len(words), 2_896)
        self.assertAlmostEqual(lp2["S3_autocorr"], -0.0150, places=4)


if __name__ == "__main__":
    unittest.main()
