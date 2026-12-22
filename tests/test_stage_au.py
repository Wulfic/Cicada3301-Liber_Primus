"""Stage AU (TODO stage AU): the signed hex blocks of scans 01 and 02.

Run from the repo root:  python -m unittest tests.test_stage_au -v
"""

from __future__ import annotations

import csv
import unittest
from collections import Counter

from tools import run_stage_au as au


def read(path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class TestStageAU(unittest.TestCase):
    def test_blocks_parse(self) -> None:
        blocks = {s: au.hex_block(s) for s in ("00", "01", "02")}
        self.assertEqual({k: len(v) for k, v in blocks.items()}, {"00": 991, "01": 991, "02": 991})
        self.assertEqual(len({v for v in blocks.values()}), 3)

    def test_structure_depth_and_grid_rows_recompute(self) -> None:
        blocks = {s: au.hex_block(s) for s in ("00", "01", "02")}
        rows = au.structure_rows(blocks) + au.depth_rows(blocks)
        recorded = [r for r in read(au.RESULTS_PATH) if r["part"] in ("AU-1", "AU-2")]
        self.assertEqual([str(r[4]) for r in rows], [r["value"] for r in recorded])

    def test_nothing_passes(self) -> None:
        rows = read(au.RESULTS_PATH)
        self.assertEqual(Counter(r["part"] for r in rows), Counter({"AU-1": 12, "AU-2": 9, "AU-3": 32}))
        self.assertFalse([r for r in rows if r["verdict"] == "PASS"])
        self.assertGreaterEqual(min(int(r["value"]) for r in rows if r["part"] == "AU-2"), 248)
        self.assertGreater(min(int(r["value"]) for r in rows if r["part"] == "AU-3"), au.THRESHOLD)

    def test_lp2_decodes_fail(self) -> None:
        rows = read(au.LP2_PATH)
        self.assertEqual(len(rows), 4 * 10 * 3 * 29)
        self.assertLess(max(float(r["log_lr"]) for r in rows), 1.0)
        real = [float(r["log_lr"]) for r in rows if r["segment"] != "10"]
        self.assertLess(max(real), -10)


if __name__ == "__main__":
    unittest.main()
