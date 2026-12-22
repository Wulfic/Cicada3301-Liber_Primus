"""Stage AR (TODO stage AR): the scan-32 square as a generator, drift tolerance only.

Run from the repo root:  python -m unittest tests.test_stage_ar -v
"""

from __future__ import annotations

import csv
import unittest

from tools import run_stage_ar as ar
from tools.lpcore.gematria import N


class TestMachinery(unittest.TestCase):
    def test_formula_reproduces_the_square(self) -> None:
        """Spiral order from the centre, findings §3: |3301 − p(F + 1)| for the distinct Fibonacci numbers ≤ 987."""
        self.assertEqual(ar.square_values(), [3299, 3298, 3296, 3294, 3288, 3278, 3258, 3222, 3152, 3038, 2838, 2472,
                                              1820, 708, 1206, 4516])

    def test_pisano_periods(self) -> None:
        self.assertEqual({m: ar.pisano(m) for m in ar.MODULI},
                         {29: 14, 60: 120, 256: 384, 761: 380, 1033: 2068, 1729: 1008, 3301: 1650})
        self.assertLessEqual(max(ar.pisano(m) for m in ar.MODULI), 11_781)    # every key is inside C23 in step

    def test_key_values(self) -> None:
        k = ar.key(29, "square")
        self.assertEqual(len(k), 14)
        self.assertEqual(k[0], 3299 % N)                   # F_0 = 0 → p(1) = 2 → 3299
        self.assertEqual(ar.key(3301, "signed")[:3], [3299 % N, 3298 % N, 3298 % N])   # F = 0, 1, 1
        with self.assertRaises(ValueError):
            ar.key(29, "other")


class TestRecorded(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not ar.CANDIDATES_PATH.exists():
            raise unittest.SkipTest("stage AR results not written yet")
        with ar.CANDIDATES_PATH.open(encoding="utf-8", newline="") as f:
            cls.rows = list(csv.DictReader(f, delimiter="\t"))

    def test_family_is_complete_and_fails(self) -> None:
        self.assertEqual(len(self.rows), 12_180)
        self.assertLess(max(float(r["log_lr"]) for r in self.rows), 30.0)
        self.assertAlmostEqual(max(float(r["log_lr"]) for r in self.rows if r["segment"] != "10"), -53.71, places=2)
        cells: dict[tuple, float] = {}
        for r in self.rows:
            cell = (r["key"], r["segment"], r["mode"])
            cells[cell] = max(cells.get(cell, -1e9), float(r["log_lr"]))
        excluded = {c for c, v in cells.items() if v <= ar.EXCLUDE}
        self.assertEqual(len(excluded), 378)
        self.assertEqual({c[1] for c in cells if c not in excluded}, {"10"})


if __name__ == "__main__":
    unittest.main()
