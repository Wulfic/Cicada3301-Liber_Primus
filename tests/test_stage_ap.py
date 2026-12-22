"""Stage AP item 2a: the OutGuess extraction, pinned against the files on disk (the extraction itself needs Docker).

Run from the repo root:  python -m unittest tests.test_stage_ap -v
"""

from __future__ import annotations

import csv
import unittest
from collections import Counter

from tools import run_stage_ap as ap


class TestOutGuessTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with ap.TSV_PATH.open(encoding="utf-8", newline="") as f:
            cls.rows = {r["scan"]: r for r in csv.DictReader(f, delimiter="\t")}

    def test_every_scan_is_listed_with_its_current_hash(self) -> None:
        self.assertEqual(len(self.rows), 75)
        for jpg in ap.scans():
            self.assertEqual(self.rows[jpg.stem]["jpg_sha256"], ap.sha256(jpg.read_bytes()), jpg.name)

    def test_h_raw_the_payloads_are_default_key_extractions(self) -> None:
        for n in ap.TARGETS:
            self.assertEqual(self.rows[n]["out_sha256"], ap.sha256((ap.OUTGUESS / f"page_{n}.bin").read_bytes()))
            self.assertEqual((self.rows[n]["seed"], self.rows[n]["length"]), ("41408", "58152"))

    def test_artefact_header_and_classes(self) -> None:
        self.assertEqual(sum(r["seed"] == "41408" and r["length"] == "58152" for r in self.rows.values()), 65)
        self.assertEqual(Counter(r["class"] for r in self.rows.values()),
                         Counter({"crash": 41, "binary": 20, "signed message": 8, "too long": 5, "text": 1}))

    def test_recovered_messages_on_disk_match_the_extraction(self) -> None:
        for n in ("01", "02", "03", "10", "11", "12", "13"):
            data = (ap.OUTGUESS / f"page_{n}.txt").read_bytes()
            self.assertEqual(ap.sha256(data), self.rows[n]["out_sha256"], n)
            self.assertTrue(data.startswith(b"-----BEGIN PGP SIGNED MESSAGE-----"))
        for n in ("00", "08"):
            data = (ap.OUTGUESS / f"page_{n}.txt").read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(ap.sha256(data), self.rows[n]["out_sha256"], n)
        self.assertEqual(ap.sha256((ap.OUTGUESS / "page_04.bin").read_bytes()), self.rows["04"]["out_sha256"])

    def test_embedded_jpeg_decodes_from_page_03(self) -> None:
        text = (ap.OUTGUESS / "page_03.txt").read_text(encoding="ascii")
        body = text.split("3301\n", 1)[1].split("-----BEGIN PGP SIGNATURE-----")[0]
        data = bytes.fromhex("".join(body.split()))
        self.assertEqual(data, (ap.OUTGUESS / "page_03_embedded.jpg").read_bytes())
        self.assertEqual((data[:3], data[-2:]), (b"\xff\xd8\xff", b"\xff\xd9"))

    def test_extract_refuses_a_directory_inside_the_repo(self) -> None:
        with self.assertRaises(ValueError):
            ap.extract(ap.REPO_ROOT / "data" / "tmp_outguess")
        self.assertFalse((ap.REPO_ROOT / "data" / "tmp_outguess").exists())


if __name__ == "__main__":
    unittest.main()
