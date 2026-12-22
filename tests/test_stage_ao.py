"""Stage AO-1b (TODO stage AO): the automated red census. The measurement itself runs in Docker; this pins its output.

Run from the repo root:  python -m unittest tests.test_stage_ao -v
"""

from __future__ import annotations

import csv
import unittest
from collections import Counter

from tools import run_stage_ao as ao


def read(path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class TestMachinery(unittest.TestCase):
    def test_text_lines(self) -> None:
        rows = [0] * 30 + [50] * 25 + [0] * 5 + [50] * 25 + [0] * 40 + [50] * 10
        self.assertEqual(ao.text_lines(rows, 1000), [(30, 84)])          # a 5-row gap merges; 10 rows is too short
        self.assertEqual(ao.text_lines([0] * 10 + [50] * 30, 1000), [(10, 39)])

    def test_overlap_line(self) -> None:
        lines = [[0, 99], [200, 299]]
        self.assertEqual(ao.overlap_line({"y0": 180, "y1": 320}, lines), 1)
        self.assertEqual(ao.overlap_line({"y0": 120, "y1": 180}, lines), -1)

    def test_master_lines_flag_section_starts(self) -> None:
        master = ao.master_lines()
        starts = [(scan, e["segment"]) for scan, lines in master.items() for e in lines if e["segment_start"]]
        lp2 = sorted(seg for _, seg in starts if 7 <= seg <= 15)
        self.assertEqual(lp2, list(range(7, 16)))                         # one start line per LP2 segment
        self.assertTrue(all(lines[0]["rune"] < lines[-1]["rune"] for lines in master.values() if len(lines) > 1))


class TestRecorded(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pages = read(ao.PAGES_PATH)
        cls.red = read(ao.RED_PATH)

    def test_pages(self) -> None:
        self.assertEqual(len(self.pages), 75)
        self.assertEqual(Counter(r["mapped"] for r in self.pages), Counter({"yes": 37, "no": 38}))

    def test_red_components(self) -> None:
        self.assertEqual(Counter(r["kind"] for r in self.red),
                         Counter({"unmapped": 252, "unmarked": 47, "segment start": 44, "paragraph start": 18,
                                  "off-text": 10}))
        unmarked_lp2 = {(r["scan"], r["line"]) for r in self.red
                        if r["kind"] == "unmarked" and 7 <= int(r["segment"]) <= 15}
        self.assertEqual(unmarked_lp2, {("20", "2"), ("20", "8"), ("70", "5"), ("70", "6"), ("70", "7"), ("71", "2")})


if __name__ == "__main__":
    unittest.main()
