"""The pure-Python digests in tools/lpcore/digests.py (stage AS) against independent references."""

from __future__ import annotations

import hashlib
import unittest

from tools.lpcore import digests

WHIRLPOOL_EMPTY = ("19FA61D75522A4669B44E39C1D2E1726C530232130D407F89AFEE0964997F7A7"
                   "3E83BE698B288FEBCF88E3E03C4F0757EA8964E59B63D93708B138CC42A66EB3")
WHIRLPOOL_ABC = ("4E2448A4C6F486BB16B6562C73B4020BF3043E3A731BCE721AE1B303D97E6D4C"
                 "7181EEBDB6C57E277D0E34957114CBD6C797FC9D95D8B582D225292076D4EEF5")
KECCAK512_EMPTY = ("0eab42de4c3ceb9235fc91acffe746b29c29a8c366b7c60e4e67c466f36a4304"
                   "c00fa9caf9d87976ba469bcbe06713b435f091ef2769fb160cdab33d3670680e")


class TestDigests(unittest.TestCase):
    def test_sponge_with_sha3_padding_matches_hashlib(self) -> None:
        for data in (b"", b"abc", bytes(range(256)) * 3, b"x" * 71, b"x" * 72, b"x" * 143):
            self.assertEqual(digests.sponge_512(data, 0x06), hashlib.sha3_512(data).digest())

    def test_keccak512_vector(self) -> None:
        self.assertEqual(digests.keccak_512(b"").hex(), KECCAK512_EMPTY)

    def test_whirlpool_sbox_starts_as_published(self) -> None:
        self.assertEqual(digests._S[:8], [0x18, 0x23, 0xC6, 0xE8, 0x87, 0xB8, 0x01, 0x4F])

    def test_whirlpool_vectors(self) -> None:
        self.assertEqual(digests.whirlpool(b"").hex().upper(), WHIRLPOOL_EMPTY)
        self.assertEqual(digests.whirlpool(b"abc").hex().upper(), WHIRLPOOL_ABC)

    def test_table_form_equals_reference(self) -> None:
        for n in (0, 1, 31, 32, 33, 63, 64, 65, 200):
            data = bytes((7 * i + n) % 256 for i in range(n))
            self.assertEqual(digests.whirlpool(data), digests.whirlpool_reference(data))

    def test_whirlpool_multi_block(self) -> None:
        """Lengths around the 32-byte padding boundary give 64-byte outputs and differ."""
        outs = {digests.whirlpool(b"a" * n) for n in (31, 32, 33, 63, 64, 65, 200)}
        self.assertEqual(len(outs), 7)
        self.assertTrue(all(len(o) == 64 for o in outs))

    def test_every_census_function_is_512_bits(self) -> None:
        for name, fn in digests.DIGESTS_512.items():
            self.assertEqual(len(fn(b"3301")), 64, name)


if __name__ == "__main__":
    unittest.main()
