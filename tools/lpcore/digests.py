"""512-bit digests that hashlib lacks: Keccak-512 (the pre-standard padding) and Whirlpool (TODO stage AS).

Pure Python, slow (tens of kB/s) but exact. Both are checked in tests/test_digests.py. The same sponge with SHA-3's
padding must equal hashlib.sha3_512, and Whirlpool must match the ISO/IEC 10118-3 test vectors.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable

# ---- Keccak-f[1600] ------------------------------------------------------------------------------------------------

_MASK = (1 << 64) - 1
_RC = []
_r = 1
for _ in range(24):
    rc = 0
    for j in range(7):
        _r = ((_r << 1) ^ ((_r >> 7) * 0x71)) % 256
        if _r & 2:
            rc |= 1 << ((1 << j) - 1)
    _RC.append(rc)
_ROT = [[0] * 5 for _ in range(5)]
_x, _y = 1, 0
for _t in range(24):
    _ROT[_x][_y] = ((_t + 1) * (_t + 2) // 2) % 64
    _x, _y = _y, (2 * _x + 3 * _y) % 5


def _rol(v: int, n: int) -> int:
    return ((v << n) | (v >> (64 - n))) & _MASK if n else v


def _keccak_f(a: list[list[int]]) -> None:
    for rc in _RC:
        c = [a[x][0] ^ a[x][1] ^ a[x][2] ^ a[x][3] ^ a[x][4] for x in range(5)]
        d = [c[(x - 1) % 5] ^ _rol(c[(x + 1) % 5], 1) for x in range(5)]
        for x in range(5):
            for y in range(5):
                a[x][y] ^= d[x]
        b = [[0] * 5 for _ in range(5)]
        for x in range(5):
            for y in range(5):
                b[y][(2 * x + 3 * y) % 5] = _rol(a[x][y], _ROT[x][y])
        for x in range(5):
            for y in range(5):
                a[x][y] = b[x][y] ^ (~b[(x + 1) % 5][y] & b[(x + 2) % 5][y])
        a[0][0] ^= rc


def sponge_512(data: bytes, domain: int) -> bytes:
    """Keccak[c = 1024] with a 512-bit output; domain 0x01 is Keccak-512, 0x06 is SHA3-512."""
    rate = 72
    msg = bytearray(data)
    msg.append(domain)
    while len(msg) % rate:
        msg.append(0)
    msg[-1] |= 0x80
    a = [[0] * 5 for _ in range(5)]
    for off in range(0, len(msg), rate):
        block = msg[off:off + rate]
        for i in range(rate // 8):
            a[i % 5][i // 5] ^= int.from_bytes(block[8 * i:8 * i + 8], "little")
        _keccak_f(a)
    out = b"".join(a[i % 5][i // 5].to_bytes(8, "little") for i in range(rate // 8))
    return out[:64]


def keccak_512(data: bytes) -> bytes:
    return sponge_512(data, 0x01)


# ---- Whirlpool ------------------------------------------------------------------------------------------------------

_E = [0x1, 0xB, 0x9, 0xC, 0xD, 0x6, 0xF, 0x3, 0xE, 0x8, 0x7, 0x4, 0xA, 0x2, 0x5, 0x0]
_R = [0x7, 0xC, 0xB, 0xD, 0xE, 0x4, 0x9, 0xF, 0x6, 0x3, 0x8, 0xA, 0x2, 0x5, 0x1, 0x0]
_EI = [_E.index(v) for v in range(16)]


def _sbox(u: int) -> int:
    a, b = _E[u >> 4], _EI[u & 0xF]
    r = _R[a ^ b]
    return (_E[a ^ r] << 4) | _EI[b ^ r]


_S = [_sbox(u) for u in range(256)]


def _gmul(a: int, b: int) -> int:
    out = 0
    while b:
        if b & 1:
            out ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11D
        b >>= 1
    return out


_CIR = (1, 1, 4, 1, 8, 5, 2, 9)
_MUL = {c: [_gmul(v, c) for v in range(256)] for c in set(_CIR)}
_RCON = [[_S[8 * (r - 1) + j] for j in range(8)] for r in range(1, 11)]


def _rho(state: list[int], key: list[int]) -> list[int]:
    """σ[key] ∘ θ ∘ π ∘ γ on an 8 × 8 state stored row-major."""
    g = [_S[v] for v in state]
    p = [g[8 * ((i - j) % 8) + j] for i in range(8) for j in range(8)]
    out = []
    for i in range(8):
        row = p[8 * i:8 * i + 8]
        for j in range(8):
            v = 0
            for k in range(8):
                v ^= _MUL[_CIR[(j - k) % 8]][row[k]]
            out.append(v ^ key[8 * i + j])
    return out


def _w(key: list[int], block: list[int]) -> list[int]:
    state = [b ^ k for b, k in zip(block, key)]
    for r in range(10):
        key = _rho(key, _RCON[r] + [0] * 56)
        state = _rho(state, key)
    return state


def _pad_whirlpool(data: bytes) -> bytes:
    bits = 8 * len(data)
    msg = bytearray(data) + b"\x80"
    while len(msg) % 64 != 32:
        msg.append(0)
    return bytes(msg + bits.to_bytes(32, "big"))


def whirlpool_reference(data: bytes) -> bytes:
    """Byte-level Whirlpool, written from the specification (slow; the tables below must agree with it)."""
    msg = _pad_whirlpool(data)
    h = [0] * 64
    for off in range(0, len(msg), 64):
        m = list(msg[off:off + 64])
        w = _w(h, m)
        h = [a ^ b ^ c for a, b, c in zip(w, h, m)]
    return bytes(h)


# Table form: row i of ρ's output is ⊕_j T_j[byte j of row (i − j) mod 8], T_j[x] = S[x]·(row of C shifted by j).
_T = [[int.from_bytes(bytes(_MUL[_CIR[(col - j) % 8]][_S[x]] for col in range(8)), "big") for x in range(256)]
      for j in range(8)]
_RCON_WORDS = [int.from_bytes(bytes(r), "big") for r in _RCON]


def _rho_words(a: list[int], k: list[int]) -> list[int]:
    t0, t1, t2, t3, t4, t5, t6, t7 = _T
    return [t0[a[i] >> 56] ^ t1[(a[(i - 1) % 8] >> 48) & 0xFF] ^ t2[(a[(i - 2) % 8] >> 40) & 0xFF]
            ^ t3[(a[(i - 3) % 8] >> 32) & 0xFF] ^ t4[(a[(i - 4) % 8] >> 24) & 0xFF]
            ^ t5[(a[(i - 5) % 8] >> 16) & 0xFF] ^ t6[(a[(i - 6) % 8] >> 8) & 0xFF]
            ^ t7[a[(i - 7) % 8] & 0xFF] ^ k[i] for i in range(8)]


def whirlpool(data: bytes) -> bytes:
    msg = _pad_whirlpool(data)
    h = [0] * 8
    zero = [0] * 7
    for off in range(0, len(msg), 64):
        m = [int.from_bytes(msg[off + 8 * i:off + 8 * i + 8], "big") for i in range(8)]
        key = h
        state = [a ^ b for a, b in zip(m, key)]
        for r in range(10):
            key = _rho_words(key, [_RCON_WORDS[r]] + zero)
            state = _rho_words(state, key)
        h = [a ^ b ^ c for a, b, c in zip(state, h, m)]
    return b"".join(w.to_bytes(8, "big") for w in h)


# ---- the census's 512-bit functions --------------------------------------------------------------------------------

def _hl(name: str) -> Callable[[bytes], bytes]:
    return lambda data: hashlib.new(name, data).digest()


DIGESTS_512: dict[str, Callable[[bytes], bytes]] = {
    "sha512": _hl("sha512"),
    "sha3_512": _hl("sha3_512"),
    "blake2b": _hl("blake2b"),
    "shake256_512": lambda data: hashlib.shake_256(data).digest(64),
    "sha512_sha512": lambda data: hashlib.sha512(hashlib.sha512(data).digest()).digest(),
    "keccak512": keccak_512,
    "whirlpool": whirlpool,
}
SHORT_DIGESTS: dict[str, Callable[[bytes], bytes]] = {"sha256": _hl("sha256"), "sha1": _hl("sha1"), "md5": _hl("md5")}
