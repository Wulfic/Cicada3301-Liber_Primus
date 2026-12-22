"""Stage AQ (TODO stage AQ): named streams on the lag-1 difference and sum (family 1), and consumed backwards (family 2).

Run from the repo root:  python -m unittest tests.test_stage_aq -v
"""

from __future__ import annotations

import csv
import random
import unittest

from tools import run_stage_aq as aq
from tools import run_stage_aq2 as aq2
from tools.lpcore.corpus import load_corpus
from tools.lpcore.gematria import N


def read(path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class TestMachinery(unittest.TestCase):
    def test_streams(self) -> None:
        c = [3, 5, 5, 28, 0]
        self.assertEqual(aq.stream(c, "d"), [2, 0, 23, 1])
        self.assertEqual(aq.stream(c, "-d"), [27, 0, 6, 28])
        self.assertEqual(aq.stream(c, "s"), [8, 10, 4, 28])
        self.assertEqual(aq.stream(c, "-s"), [21, 19, 25, 1])
        self.assertEqual(aq2.stream(c, "c"), [0, 28, 5, 5, 3])
        self.assertEqual(aq2.stream(c, "-c"), [0, 1, 24, 24, 26])
        self.assertEqual(aq2.stream(c, "d"), aq.stream([0, 28, 5, 5, 3], "d"))
        with self.assertRaises(ValueError):
            aq.stream(c, "x")

    def test_chain_encrypt_makes_d_an_additive_cipher(self) -> None:
        rng = random.Random(1)
        plain = [rng.randrange(N) for _ in range(3_000)]
        key = [rng.randrange(N) for _ in range(4_000)]
        c = aq.chain_encrypt(plain, key, rng=random.Random(2), rekey="fresh")
        d = aq.stream(c, "d")
        agree = sum((x - p) % N == k for x, p, k in zip(d, plain, key))
        self.assertGreater(agree, 0.97 * len(plain))                      # only dodged positions differ
        zeros = sum(x == 0 for x in d)
        self.assertLess(zeros, 0.012 * len(d))                            # ≈ 0.19 × 1/29 = 0.66 %

    def test_family_and_alignments(self) -> None:
        corpus = load_corpus()
        al = aq.alignments(corpus)
        self.assertEqual(len(al), 10)
        self.assertEqual(len(al[aq.CONTINUOUS]), 12_956)


class TestRecorded(unittest.TestCase):
    def test_family_1(self) -> None:
        if not aq.CANDIDATES_PATH.exists():
            self.skipTest("family 1 not written yet")
        rows = read(aq.CANDIDATES_PATH)
        ctl = read(aq.CONTROLS_PATH)
        self.assertEqual(len(rows), 58_000)
        self.assertLess(max(float(r["log_lr"]) for r in rows), 30.0)
        failing = {r["source"] for r in ctl if float(r["positive"]) < 30 or float(r["negative"]) >= 30}
        self.assertEqual(failing, {"I:K-C word sums"})
        cells: dict[tuple, float] = {}
        for r in rows:
            k = (r["source"], r["alignment"], r["stream"], r["mode"])
            cells[k] = max(cells.get(k, -1e9), float(r["log_lr"]))
        open_cells = [k for k, v in cells.items() if k[0] in failing or v > aq.EXCLUDE]
        self.assertEqual(len(open_cells), 272)
        self.assertTrue(all(k[0] in failing or k[1] == "10" for k in open_cells))
        self.assertAlmostEqual(max(v for k, v in cells.items() if k[0] not in failing and k[1] != "10"), -52.45,
                               places=2)

    def test_family_2(self) -> None:
        if not aq2.CANDIDATES_PATH.exists():
            self.skipTest("family 2 not written yet")
        rows = read(aq2.CANDIDATES_PATH)
        ctl = read(aq2.CONTROLS_PATH)
        self.assertEqual(len(rows), 87_000)
        self.assertLess(max(float(r["log_lr"]) for r in rows), 30.0)
        failing = {r["source"] for r in ctl if float(r["positive"]) < 30 or float(r["negative"]) >= 30}
        self.assertEqual(failing, {"I:K-C word sums"})
        cells: dict[tuple, float] = {}
        for r in rows:
            k = (r["source"], r["alignment"], r["stream"], r["mode"])
            cells[k] = max(cells.get(k, -1e9), float(r["log_lr"]))
        open_cells = [k for k, v in cells.items() if k[0] in failing or v > aq.EXCLUDE]
        self.assertEqual(len(open_cells), 408)
        self.assertTrue(all(k[0] in failing or k[1] == "10" for k in open_cells))
        self.assertAlmostEqual(max(v for k, v in cells.items() if k[0] not in failing and k[1] != "10"), -46.2,
                               places=1)


if __name__ == "__main__":
    unittest.main()
