"""Stage AU: the signed hex blocks of scans 01 and 02 (TODO.md, declared 2026-12-22 before this script existed).

AU-1 structure (length, D, stage N signatures, stage X decompressors); AU-2 depth (XOR and difference of each pair
among the blocks of scans 00, 01, 02, aligned at 0); AU-3 stage Y's grid running-key search; AU-4 stage R's LP2 key
family (mod / reject × 3 modes × 29 shifts × 10 alignments, every cyclic phase). Pass: AU-1 a signature, a completed
decompression or D ≤ 120; AU-2 and AU-3 D ≤ 120; AU-4 log LR ≥ +30.

Deterministic. Usage: python -m tools.run_stage_au [--quick]   (--quick: AU-1–3 and the AU-4 controls, nothing written)
"""

from __future__ import annotations

import argparse
import logging
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np

from tools.lpcore import detect, keys, stats
from tools.lpcore.corpus import REPO_ROOT, load_corpus
from tools.lpcore.gematria import N
from tools.lpcore.verify import load_translation
from tools.run_stage_n import signature
from tools.run_stage_r import controls, map_values, page_00_bytes, score_cyclic
from tools.run_stage_x import DECODERS, decode, write_tsv
from tools.run_stage_y import THRESHOLD, key_windows, passes, search

log = logging.getLogger("stage_au")

RESULTS_PATH = REPO_ROOT / "reference" / "findings" / "stage_au_results.tsv"
LP2_PATH = REPO_ROOT / "reference" / "findings" / "stage_au_lp2.tsv"
OUTGUESS = REPO_ROOT / "data" / "outguess"
NEW = ("01", "02")
EXCLUDE = -10.0


def hex_block(scan: str) -> bytes:
    """The hex body of a signed block: after the "Hash:" header's blank line, before the signature."""
    if scan == "00":
        return page_00_bytes()
    text = (OUTGUESS / f"page_{scan}.txt").read_text(encoding="ascii")
    body = text.split("\n\n", 1)[1].split("-----BEGIN PGP SIGNATURE-----")[0]
    digits = re.sub(r"\s", "", body)
    if not re.fullmatch(r"[0-9a-f]+", digits) or len(digits) % 2:
        raise ValueError(f"page_{scan}: body is not an even run of hex digits")
    return bytes.fromhex(digits)


def distinct(data: bytes) -> int:
    return len(set(data))


def structure_rows(blocks: dict[str, bytes]) -> list[tuple]:
    rows = []
    for scan in NEW:
        data = blocks[scan]
        sig = signature(data)
        rows.append(("AU-1", scan, "length / D / signature", len(data), distinct(data), sig or "-",
                     "PASS" if sig or distinct(data) <= THRESHOLD else "fail"))
        for name in DECODERS:
            eof, produced, error = decode(name, data)
            rows.append(("AU-1", scan, name, len(data), produced, error[:40] or "-", "PASS" if eof else "fail"))
    return rows


def depth_rows(blocks: dict[str, bytes]) -> list[tuple]:
    rows = []
    for a, b in combinations(sorted(blocks), 2):
        n = min(len(blocks[a]), len(blocks[b]))
        x = np.frombuffer(blocks[a][:n], dtype=np.uint8)
        y = np.frombuffer(blocks[b][:n], dtype=np.uint8)
        for op, m in (("xor", x ^ y), ("a-b", x - y), ("b-a", y - x)):
            d = int(len(np.unique(m)))
            rows.append(("AU-2", f"{a}~{b}", op, n, d, "-", "PASS" if d <= THRESHOLD else "fail"))
    return rows


def grid_rows(corpus, blocks: dict[str, bytes]) -> list[tuple]:
    grid = np.asarray(keys.grid_bytes(corpus), dtype=np.uint8)
    rows = []
    for scan in NEW:
        found = search(grid, key_windows(blocks[scan]))
        hits = passes(found)
        for (reading, op), d in found.items():
            rows.append(("AU-3", scan, f"{reading} {op}", len(blocks[scan]), int(d.min()), "-",
                         "PASS" if any(h[:2] == (reading, op) for h in hits) else "fail"))
    return rows


_STATE: dict[str, object] = {}


def lp2_family() -> dict[str, list[int]]:
    return {f"page_{scan}-hex {mapping}": map_values(list(hex_block(scan)), 256, mapping)
            for scan in NEW for mapping in ("mod", "reject")}


def _init_worker() -> None:
    corpus = load_corpus()
    _STATE["fam"] = lp2_family()
    ciphers = {str(s): corpus.segment_runes(s) for s in stats.UNSOLVED_SEGMENTS}
    ciphers["7-15"] = [r for s in stats.UNSOLVED_SEGMENTS for r in ciphers[str(s)]]
    _STATE["ciphers"] = ciphers
    _STATE["q"] = detect.unigram([r for w in keys.solved_plaintext_words(corpus, load_translation()) for r in w])


def _score(job: tuple[str, str, str]) -> list[tuple]:
    name, seg, mode = job
    key, cipher, q = _STATE["fam"][name], _STATE["ciphers"][seg], _STATE["q"]
    return [(name, seg, mode, shift, len(cipher), f"{score_cyclic(cipher, key, q, mode, shift):.2f}")
            for shift in range(N)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quick", action="store_true", help="AU-1–3 and AU-4 controls only; nothing written")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 4))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    corpus = load_corpus()
    blocks = {scan: hex_block(scan) for scan in ("00",) + NEW}
    log.info("block lengths: %s", {k: len(v) for k, v in blocks.items()})
    rows = structure_rows(blocks) + depth_rows(blocks) + grid_rows(corpus, blocks)
    for r in rows:
        log.info("%s", r)
    log.info("AU-1–3: %d rows, %d PASS", len(rows), sum(r[-1] == "PASS" for r in rows))

    fam = lp2_family()
    words = keys.solved_plaintext_words(corpus, load_translation())
    plain = [r for w in words for r in w]
    control_rows = controls(fam, detect.unigram(plain), plain)
    failing = sorted({r[0] for r in control_rows if r[4] < detect.THRESHOLD or r[5] >= detect.THRESHOLD})
    log.info("AU-4 controls: positive min %.1f, negative max %.1f; failing %s",
             min(r[4] for r in control_rows), max(r[5] for r in control_rows), failing or "none")
    if args.quick:
        log.info("quick run: LP2 not scored, nothing written")
        return 0

    segments = [str(s) for s in stats.UNSOLVED_SEGMENTS] + ["7-15"]
    jobs = [(name, seg, mode) for name in fam for seg in segments for mode in detect.MODES]
    lp2_rows: list[tuple] = []
    with ProcessPoolExecutor(args.workers, initializer=_init_worker) as pool:
        for part in pool.map(_score, jobs):
            lp2_rows.extend(part)
    cells: dict[tuple, float] = {}
    for r in lp2_rows:
        cells[r[:3]] = max(cells.get(r[:3], -1e9), float(r[-1]))
    excluded = sum(c[0] not in failing and v <= EXCLUDE for c, v in cells.items())
    best = max(lp2_rows, key=lambda r: float(r[-1]))
    log.info("AU-4: %d decodes, %d PASS; best %s; excluded cells %d of %d", len(lp2_rows),
             sum(float(r[-1]) >= detect.THRESHOLD for r in lp2_rows), best, excluded, len(cells))
    write_tsv(RESULTS_PATH, ("part", "subject", "test", "bytes", "value", "note", "verdict"), rows)
    write_tsv(LP2_PATH, ("source", "segment", "mode", "shift", "runes", "log_lr"), lp2_rows)
    log.info("wrote %s and %s", RESULTS_PATH.name, LP2_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
