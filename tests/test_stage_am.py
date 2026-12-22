"""Stage AM (TODO stage AM): is any cipher rune tied to one plaintext letter?

Run from the repo root:  python -m unittest tests.test_stage_am -v
"""

from __future__ import annotations

import csv
import math
import unittest
from collections import Counter

import numpy as np

from tools import run_stage_am as am
from tools.lpcore.corpus import load_corpus
from tools.lpcore.gematria import N


def read(path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class TestMachinery(unittest.TestCase):
    def test_word_classes(self) -> None:
        words = [(1,), (2, 3), (4, 5, 6), tuple(range(9))]
        self.assertEqual(am.word_classes(words).tolist(),
                         [0, 1, 3, 4, 5, 6] + [16] + [17] * 7 + [18])
        with self.assertRaises(ValueError):
            am.word_classes([()])

    def test_lambdas_equal_the_per_position_sum(self) -> None:
        rng = np.random.default_rng(1)
        words = [tuple(rng.integers(N, size=int(rng.integers(1, 9)))) for _ in range(60)]
        model = am.letter_model(words * 3)
        cipher, cls = am.flatten(words), am.word_classes(words)
        lam = am.lambdas(am.class_counts(cipher, cls), model)
        for x, y in ((0, 0), (5, 17), (28, 3)):
            want = sum(math.log(N * model[c, x]) if r == y else math.log(N * (1 - model[c, x]) / (N - 1))
                       for r, c in zip(cipher, cls))
            self.assertAlmostEqual(lam[x, y], want, places=9)

    def test_term_has_mean_one_under_a_flat_key(self) -> None:
        """E[exp(term)] = (1/29)·29P + (28/29)·29(1 − P)/28 = 1: the Markov bound behind PASS."""
        for p in (0.001, 1 / 29, 0.2):
            self.assertAlmostEqual((1 / N) * N * p + ((N - 1) / N) * N * (1 - p) / (N - 1), 1.0, places=12)

    def test_am_cipher_puts_y_exactly_where_x_is(self) -> None:
        rng = np.random.default_rng(2)
        plain = rng.integers(N, size=5_000)
        c = am.am_encipher(plain, 7, 19, rng)
        self.assertTrue(((c == 19) == (plain == 7)).all())
        doublets = int((c[1:] == c[:-1]).sum())
        xx = int(((plain[1:] == 7) & (plain[:-1] == 7)).sum())
        self.assertGreaterEqual(doublets, xx)                       # a plaintext xx cannot be dodged
        self.assertLess(doublets, xx + 0.012 * len(c))

    def test_stretch_is_cyclic_and_exact(self) -> None:
        words = [(1, 2), (3,), (4, 5, 6)]
        got = am.stretch(words, 10, np.random.default_rng(0))
        self.assertEqual(sum(len(w) for w in got), 10)

    def test_held_out_text_loads(self) -> None:
        self.assertGreater(len(am.flatten(am.text_words(am.LIBER_AL))), 8_000)


class TestRecorded(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = read(am.RESULTS_PATH)
        cls.controls = read(am.CONTROLS_PATH)

    def test_family_is_complete(self) -> None:
        self.assertEqual(len(self.rows), 841 * 9)
        self.assertEqual(len(self.controls), 29 * 9)

    def test_recorded_verdicts(self) -> None:
        verdicts = Counter(r["verdict"] for r in self.rows)
        self.assertEqual(verdicts, Counter({"excluded": 7_093, "untestable": 319, "inconclusive": 157}))
        self.assertLess(max(float(r["lambda"]) for r in self.rows), 3.7)            # pass line +30
        cont = [r for r in self.rows if r["scope"] == am.CONTINUOUS]
        self.assertEqual(Counter(r["verdict"] for r in cont), Counter({"excluded": 812, "untestable": 29}))
        self.assertEqual({r["x"] for r in cont if r["verdict"] == "untestable"}, {"19"})
        self.assertLess(max(float(r["lambda"]) for r in cont), -110)

    def test_controls_are_valid(self) -> None:
        self.assertLess(max(float(r["neg_max"]) for r in self.controls), 3.7)       # void at +30
        untestable = sorted((int(r["x"]), r["scope"]) for r in self.controls if r["status"] == "untestable")
        self.assertEqual(len(untestable), 11)
        self.assertEqual({x for x, _ in untestable}, {19, 26})
        self.assertGreater(min(float(r["pos_min"]) for r in self.controls if r["status"] == "testable"), -10)

    def test_continuous_lambdas_recompute_from_the_corpus(self) -> None:
        words = am.lp2_scopes(load_corpus())[am.CONTINUOUS]
        self.assertEqual(len(am.flatten(words)), 12_956)
        lam = am.lambdas(am.class_counts(am.flatten(words), am.word_classes(words)),
                         am.letter_model(am.emerson_words()))
        recorded = {(int(r["x"]), int(r["y"])): float(r["lambda"]) for r in self.rows if r["scope"] == am.CONTINUOUS}
        for (x, y), v in list(recorded.items())[::37]:
            self.assertAlmostEqual(lam[x, y], v, places=2)


if __name__ == "__main__":
    unittest.main()
