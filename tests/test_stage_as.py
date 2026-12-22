"""Stage AS (TODO stage AS): the grid as an RC4 key, and the digest census.

Run from the repo root:  python -m unittest tests.test_stage_as -v
"""

from __future__ import annotations

import csv
import hashlib
import unittest

from tools import run_stage_as as st
from tools.lpcore import digests, keys
from tools.lpcore.corpus import load_corpus


def read(path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class TestMachinery(unittest.TestCase):
    def test_rc4_vectors(self) -> None:
        for key, plain, want in st.RC4_VECTORS:
            self.assertEqual(bytes(a ^ b for a, b in zip(plain, st.rc4(key, len(plain)))).hex(), want)

    def test_rc4_drop_skips_the_keystream(self) -> None:
        self.assertEqual(st.rc4(b"Key", 10, drop=5), st.rc4(b"Key", 15)[5:])
        with self.assertRaises(ValueError):
            st.rc4(b"", 4)
        with self.assertRaises(ValueError):
            st.rc4(bytes(257), 4)

    def test_payloads_share_head_and_tail(self) -> None:
        parts = st.payload_parts()
        self.assertEqual((len(parts["head"]), len(parts["tail"])), (1_417, 1_953))

    def test_census_finds_plants_and_nothing_else(self) -> None:
        readings = st.grid_readings(load_corpus())
        plant = b"plant"
        grid = bytearray(readings["C-rev"])
        grid[7:27] = hashlib.sha1(plant).digest()
        hits2, hits3 = st.census([st.all_digests(("p", plant)), st.all_digests(("q", b"other"))],
                                 digests.whirlpool(plant)[::-1], {**readings, "C-rev": bytes(grid)})
        self.assertEqual(hits2, [("p", "whirlpool", "an-end-reversed")])
        self.assertEqual(hits3, [("p", "sha1", "C-rev", 7)])

    def test_controls_pass(self) -> None:
        self.assertEqual(st.controls(st.grid_readings(load_corpus()), workers=2), [])


class TestRecorded(unittest.TestCase):
    def test_rc4_trials_all_fail(self) -> None:
        rows = read(st.RC4_PATH)
        self.assertEqual(len(rows), 64)
        self.assertTrue(all(r["verdict"] == "fail" for r in rows))
        self.assertGreaterEqual(min(int(r["distinct"]) for r in rows), 253)

    def test_rc4_row_recomputes(self) -> None:
        readings = st.grid_readings(load_corpus())
        head = st.payload_parts()["head"]
        out = bytes(a ^ b for a, b in zip(head, st.rc4(readings["C"], len(head), 768)))
        row = next(r for r in read(st.RC4_PATH) if (r["reading"], r["drop"], r["part"]) == ("C", "768", "head"))
        self.assertEqual(st.distinct(out), int(row["distinct"]))

    def test_census_lists_every_object(self) -> None:
        rows = read(st.CENSUS_PATH)
        self.assertEqual(len(rows), 471)
        names = {r["object"] for r in rows}
        self.assertIn("file:data/canonical/liber_primus_master.txt", names)
        self.assertIn("lp2:all:runes", names)
        target = keys.an_end_hash(load_corpus()).hex()[:16]
        self.assertNotIn(target, {r["sha512_prefix"] for r in rows})


if __name__ == "__main__":
    unittest.main()
