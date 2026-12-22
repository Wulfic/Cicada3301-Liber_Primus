"""Stage AL (TODO stage AL): linear recurrences mod 29.

Run from the repo root:  python -m unittest tests.test_stage_al -v
The detector itself is tested in tests/test_recurrence.py.
"""

from __future__ import annotations

import csv
import unittest
from collections import Counter

import numpy as np

from tools import run_stage_al as al
from tools.lpcore import recurrence
from tools.lpcore.corpus import load_corpus
from tools.lpcore.gematria import N


def read(path) -> list[tuple]:
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    return [tuple(r) for r in rows[1:]]


class TestMachinery(unittest.TestCase):
    def test_family_size(self) -> None:
        self.assertEqual(sum(len(recurrence.tap_vectors(m)) for m in al.ORDERS), 24_388)
        self.assertEqual(al.SECTIONS, (7, 8, 9, 11, 12, 13, 14, 15))
        self.assertEqual(24_388 * 2 * len(al.SECTIONS), 390_208)

    def test_periods(self) -> None:
        """Orders 1 and 2 stay within 840 (inside C23); 4,752 order-3 vectors exceed C23's 11,781."""
        self.assertEqual(max(al.matrix_orders(recurrence.tap_vectors(1))), 28)
        self.assertEqual(max(al.matrix_orders(recurrence.tap_vectors(2))), 840)
        self.assertEqual(al.matrix_order((1, 1)), 14)                       # Pisano period π(29)

    def test_order3_long_periods(self) -> None:
        orders = Counter(al.matrix_orders(recurrence.tap_vectors(3)))
        self.assertEqual(sum(v for k, v in orders.items() if k > 11_781), 4_752)
        self.assertEqual(sorted(k for k in orders if k > 11_781), [12_194, 24_388])
        self.assertEqual(max(k for k in orders if k <= 11_781), 6_097)

    def test_matrix_order_is_the_longest_state_cycle(self) -> None:
        for taps in ((3,), (2, 28), (1, 1), (1, 1, 1), (20, 3, 17)):
            m = len(taps)
            longest = 0
            for code in range(1, N ** m, max(1, N ** m // 40)):
                start = tuple((code // N ** j) % N for j in range(m))
                state, n = start, 0
                while True:
                    state = (recurrence.next_key(state, taps),) + state[:-1]
                    n += 1
                    if state == start:
                        break
                longest = max(longest, n)
                self.assertEqual(al.matrix_order(taps) % n, 0)
            self.assertLessEqual(longest, al.matrix_order(taps))

    def test_feedback_key_follows_the_recurrence_except_at_rekeys(self) -> None:
        """Add mode, feedback: k = c − p breaks the recurrence only where the recurrence value would double c."""
        rng = np.random.default_rng(1)
        plain = rng.integers(N, size=3_000).tolist()
        cipher = al.encipher(plain, (5, 7), "add", "feedback", np.random.default_rng(2))
        k = [(c - p) % N for c, p in zip(cipher, plain)]
        breaks = 0
        for i in range(2, len(k)):
            rec = (5 * k[i - 1] + 7 * k[i - 2]) % N
            if k[i] != rec:
                self.assertEqual((plain[i] + rec) % N, cipher[i - 1])     # only a would-be doublet is re-keyed
                breaks += 1
        self.assertGreater(breaks, 50)                                     # ≈ 0.81 × 3,000 / 29 ≈ 84

    def test_variants_differ_and_rekey_dodges(self) -> None:
        plain = [r for w in al.emerson_words()[:400] for r in w][:800]
        out = {v: al.encipher(plain, (3, 8, 2), "add", v, np.random.default_rng(2)) for v in al.VARIANTS}
        self.assertEqual(len({tuple(c) for c in out.values()}), 3)
        for c in out.values():
            doublets = sum(a == b for a, b in zip(c, c[1:]))
            self.assertLess(doublets, 0.02 * len(c))                       # ≈ 0.19 × 3.45 %

    def test_bad_variant_refused(self) -> None:
        with self.assertRaises(ValueError):
            al.encipher([1, 2], (3,), "add", "nope", np.random.default_rng(0))
        with self.assertRaises(ValueError):
            al.encipher([1, 2], (3,), "sub", "feedback", np.random.default_rng(0))

    def test_testable_cells_rule(self) -> None:
        rows = [("positive", 1, "3", "feedback", "add", 729, "fire")] * 29 + \
               [("positive", 1, "3", "feedback", "add", 729, "open")] + \
               [("positive", 2, "3,1", "feedback", "add", 729, "fire")] * 29 + \
               [("positive", 2, "3,1", "feedback", "add", 729, "excluded")] + \
               [("positive", 3, "3,1,1", "feedback", "add", 729, "fire")] * 28 + \
               [("positive", 3, "3,1,1", "feedback", "add", 729, "open")] * 2
        self.assertEqual(al.testable_cells(rows), {(1, 729): True, (2, 729): False, (3, 729): False})
        with self.assertRaises(ValueError):
            al.testable_cells([])


class TestRecorded(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with al.RESULTS_PATH.open(encoding="utf-8", newline="") as f:
            cls.rows = list(csv.DictReader(f, delimiter="\t"))
        with al.CONTROLS_PATH.open(encoding="utf-8", newline="") as f:
            cls.controls = list(csv.DictReader(f, delimiter="\t"))

    def test_controls_are_valid(self) -> None:
        self.assertEqual(len(self.controls), 1_200)
        neg = [r for r in self.controls if r["kind"] == "negative"]
        pos = [r for r in self.controls if r["kind"] == "positive"]
        self.assertEqual(Counter(r["verdict"] for r in neg), Counter({"excluded": 480}))
        self.assertEqual(Counter(r["verdict"] for r in pos), Counter({"fire": 719, "open": 1}))
        self.assertLess(max(float(r["high"]) for r in neg), 5.7)
        rows = [("positive", int(r["order"]), r["taps"], r["variant"], r["mode"], int(r["length"]), r["verdict"])
                for r in pos]
        self.assertTrue(all(al.testable_cells(rows).values()))

    def test_recorded_verdicts(self) -> None:
        self.assertEqual(len(self.rows), 48_776)
        self.assertEqual(Counter(int(r["order"]) for r in self.rows), Counter({1: 56, 2: 1_624, 3: 47_096}))
        self.assertEqual(sum(int(r["fired"]) for r in self.rows), 0)
        self.assertEqual(sum(r["verdicts"] == "EEEEEEEE" for r in self.rows), 48_775)
        open_rows = [(r["taps"], r["mode"], r["verdicts"]) for r in self.rows if r["verdicts"] != "EEEEEEEE"]
        self.assertEqual(open_rows, [("15,22,23", "add", "OEEEEEEE")])
        self.assertAlmostEqual(max(float(r["peak"]) for r in self.rows), 11.598, places=3)

    def test_rows_recompute_from_the_corpus(self) -> None:
        al._init_worker()
        for taps in ((1,), (14, 3), (15, 22, 23)):
            for got in al.score_vector(taps):
                want = next(r for r in self.rows if r["taps"] == al.taps_name(taps) and r["mode"] == got[2])
                self.assertEqual(got[3], want["verdicts"])
                self.assertAlmostEqual(got[6], float(want["peak"]), places=3)


if __name__ == "__main__":
    unittest.main()
