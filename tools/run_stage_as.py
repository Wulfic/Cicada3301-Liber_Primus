"""Stage AS: the grid as an RC4 key on the payloads' shared parts, and a digest census (TODO.md, declared 2026-12-22 in
4b2d01f before this script existed).

AS-1: RC4(grid reading, drop n) XOR the shared head [0, 1417) and tail [56199, 58152) of the OutGuess payloads;
4 readings × 8 drops × 2 parts = 64 trials, PASS iff D (distinct bytes) ≤ 120.
AS-2: 7 512-bit digests of every object against the AN END hash (or its reversal), exact.
AS-3: SHA-256, SHA-1, MD5 and the 512-bit digests of every object against every same-length window of the grid
in 4 readings, exact.

Deterministic. Usage: python -m tools.run_stage_as [--quick]   (--quick: controls only, nothing written)
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tools.lpcore import digests, keys, stats
from tools.lpcore.corpus import REPO_ROOT, load_corpus
from tools.lpcore.gematria import indices_to_latin, indices_to_runes
from tools.lpcore.verify import load_translation
from tools.run_stage_x import write_tsv
from tools.run_stage_y import READINGS, read
from tools.run_stage_z import EMERSON

log = logging.getLogger("stage_as")

RC4_PATH = REPO_ROOT / "reference" / "findings" / "stage_as_rc4.tsv"
CENSUS_PATH = REPO_ROOT / "reference" / "findings" / "stage_as_census.tsv"
OUTGUESS = REPO_ROOT / "data" / "outguess"
PAYLOADS = ("page_17.bin", "page_21.bin", "page_43.bin")
HEAD = (0, 1_417)
TAIL = (56_199, 58_152)
MIDDLES = {"page_17.bin": (1_417, 56_199), "page_21.bin": (1_417, 56_199), "page_43.bin": (1_417, 56_199)}
DROPS = (0, 256, 512, 768, 1024, 1536, 3072, 4096)
THRESHOLD = 120
PLANT_DROP = 768

RC4_VECTORS = ((b"Key", b"Plaintext", "bbf316e8d940af0ad3"),
               (b"Wiki", b"pedia", "1021bf0420"),
               (b"Secret", b"Attack at dawn", "45a01f645fc35b383552544b9bf5"))


def rc4(key: bytes, n: int, drop: int = 0) -> bytes:
    if not 1 <= len(key) <= 256:
        raise ValueError(f"RC4 key length {len(key)} not in 1..256")
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i % len(key)]) % 256
        s[i], s[j] = s[j], s[i]
    out = bytearray()
    i = j = 0
    for t in range(drop + n):
        i = (i + 1) % 256
        j = (j + s[i]) % 256
        s[i], s[j] = s[j], s[i]
        if t >= drop:
            out.append(s[(s[i] + s[j]) % 256])
    return bytes(out)


def payload_parts() -> dict[str, bytes]:
    data = {name: (OUTGUESS / name).read_bytes() for name in PAYLOADS}
    out = {}
    for part, (lo, hi) in (("head", HEAD), ("tail", TAIL)):
        pieces = {d[lo:hi] for d in data.values()}
        if len(pieces) != 1:
            raise ValueError(f"payloads disagree in the shared {part} [{lo}, {hi})")
        out[part] = pieces.pop()
    return out


def grid_readings(corpus) -> dict[str, bytes]:
    grid = np.asarray(keys.grid_bytes(corpus), dtype=np.uint8)
    return {r: bytes(read(grid, r)) for r in READINGS}


def distinct(data: bytes) -> int:
    return len(set(data))


def rc4_trials(readings: dict[str, bytes], parts: dict[str, bytes]) -> list[tuple]:
    rows = []
    for r, key in readings.items():
        for drop in DROPS:
            for part, data in parts.items():
                out = bytes(a ^ b for a, b in zip(data, rc4(key, len(data), drop)))
                d = distinct(out)
                rows.append((r, drop, part, len(data), d, "PASS" if d <= THRESHOLD else "fail"))
    return rows


def objects(corpus) -> dict[str, bytes]:
    """Every census object, by a stable name."""
    out: dict[str, bytes] = {}
    files = subprocess.run(["git", "ls-files", "data", "pages"], cwd=REPO_ROOT, capture_output=True, text=True,
                           check=True).stdout.split()
    if not files:
        raise ValueError("git ls-files returned no files under data/ and pages/")
    for f in files:
        out[f"file:{f}"] = (REPO_ROOT / f).read_bytes()
    for r, g in grid_readings(corpus).items():
        out[f"grid:{r}:raw"] = g
        out[f"grid:{r}:hex"] = g.hex().encode()
        out[f"grid:{r}:HEX"] = g.hex().upper().encode()
    data = {name: (OUTGUESS / name).read_bytes() for name in PAYLOADS}
    for part, data_ in payload_parts().items():
        out[f"payload:shared-{part}"] = data_
    for name, (lo, hi) in MIDDLES.items():
        out[f"payload:{name}:middle"] = data[name][lo:hi]
    sections = {}
    for key, paragraphs in load_translation().items():
        words = [w for para in paragraphs for line in para for w in line.split()]
        sections[key] = words
    whole = [w for ws in sections.values() for w in ws]
    for key, words in list(sections.items()) + [("all", whole)]:
        out[f"english:{key}:spaced"] = " ".join(words).encode()
        out[f"english:{key}:lower"] = " ".join(words).lower().encode()
        out[f"english:{key}:nospace"] = "".join(words).encode()
    all_runes, all_latin = [], []
    for s in stats.UNSOLVED_SEGMENTS:
        words = corpus.rune_words(s)
        runes = "".join(indices_to_runes(w.runes) for w in words)
        latin = "-".join(indices_to_latin(w.runes) for w in words)
        out[f"lp2:{s}:runes"] = runes.encode()
        out[f"lp2:{s}:latin"] = latin.encode()
        all_runes.append(runes)
        all_latin.append(latin)
    out["lp2:all:runes"] = "".join(all_runes).encode()
    out["lp2:all:latin"] = "-".join(all_latin).encode()
    return out


def all_digests(item: tuple[str, bytes]) -> tuple[str, int, dict[str, bytes]]:
    name, data = item
    fns = {**digests.DIGESTS_512, **digests.SHORT_DIGESTS}
    return name, len(data), {f: fn(data) for f, fn in fns.items()}


def windows(readings: dict[str, bytes], length: int) -> dict[bytes, tuple[str, int]]:
    return {g[i:i + length]: (r, i) for r, g in readings.items() for i in range(len(g) - length + 1)}


def census(digested: list[tuple[str, int, dict[str, bytes]]], target: bytes,
           readings: dict[str, bytes]) -> tuple[list[tuple], list[tuple]]:
    """(AS-2 matches, AS-3 matches)."""
    targets = {target: "an-end", target[::-1]: "an-end-reversed"}
    by_len = {n: windows(readings, n) for n in (16, 20, 32, 64)}
    hits2, hits3 = [], []
    for name, _, ds in digested:
        for fn, d in ds.items():
            if len(d) == 64 and d in targets:
                hits2.append((name, fn, targets[d]))
            if d in by_len[len(d)]:
                hits3.append((name, fn) + by_len[len(d)][d])
    return hits2, hits3


def controls(readings: dict[str, bytes], workers: int) -> list[str]:
    problems = []
    for key, plain, want in RC4_VECTORS:
        got = bytes(a ^ b for a, b in zip(plain, rc4(key, len(plain)))).hex()
        if got != want:
            problems.append(f"RC4 vector {key!r}: {got} != {want}")
    text = re.sub(rb"\s+", b" ", EMERSON.read_bytes())[:HEAD[1]]
    for r, key in readings.items():
        cipher = bytes(a ^ b for a, b in zip(text, rc4(key, len(text), PLANT_DROP)))
        out = bytes(a ^ b for a, b in zip(cipher, rc4(key, len(cipher), PLANT_DROP)))
        if distinct(out) > THRESHOLD:
            problems.append(f"RC4 plant {r}: D = {distinct(out)}")
    plant = b"stage AS planted object 3301"
    target = hashlib.sha512(plant).digest()
    grid = bytearray(readings["R"])
    grid[100:116] = hashlib.md5(plant).digest()
    planted = {**readings, "R": bytes(grid)}
    with ProcessPoolExecutor(workers) as pool:
        digested = list(pool.map(all_digests, [("plant", plant), ("noise", bytes(range(256)) * 4)]))
    hits2, hits3 = census(digested, target, planted)
    if ("plant", "sha512", "an-end") not in hits2:
        problems.append("census missed the planted SHA-512")
    if ("plant", "md5", "R", 100) not in hits3:
        problems.append("census missed the planted MD5 window")
    if any(h[0] == "noise" for h in hits2 + hits3):
        problems.append("census matched random noise")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="controls only, nothing written")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    corpus = load_corpus()
    readings = grid_readings(corpus)
    problems = controls(readings, args.workers)
    if problems:
        log.error("stage void: %s", "; ".join(problems))
        return 1
    log.info("controls valid: 3 RC4 vectors, %d RC4 plants, census plants found", len(readings))
    if args.quick:
        log.info("quick run: nothing scored, nothing written")
        return 0

    rc4_rows = rc4_trials(readings, payload_parts())
    write_tsv(RC4_PATH, ("reading", "drop", "part", "bytes", "distinct", "verdict"), rc4_rows)
    ds = [r[4] for r in rc4_rows]
    log.info("AS-1: %d trials, %d pass; D %d–%d", len(rc4_rows), sum(r[5] == "PASS" for r in rc4_rows), min(ds), max(ds))

    objs = objects(corpus)
    log.info("AS-2/3: %d objects, %.1f MB", len(objs), sum(map(len, objs.values())) / 1e6)
    items = sorted(objs.items(), key=lambda kv: -len(kv[1]))
    with ProcessPoolExecutor(args.workers) as pool:
        digested = list(pool.map(all_digests, items))
    hits2, hits3 = census(digested, keys.an_end_hash(corpus), readings)
    write_tsv(CENSUS_PATH, ("object", "bytes", "sha512_prefix"),
              sorted((name, n, d["sha512"].hex()[:16]) for name, n, d in digested))
    log.info("AS-2: %d digests compared with the AN END hash: %d matches %s",
             len(digested) * len(digests.DIGESTS_512), len(hits2), hits2)
    log.info("AS-3: %d digests compared with grid windows: %d matches %s",
             len(digested) * (len(digests.DIGESTS_512) + len(digests.SHORT_DIGESTS)), len(hits3), hits3)
    log.info("wrote %s and %s", RC4_PATH.name, CENSUS_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
