"""Stage AP item 2a: reproduce the OutGuess extraction (TODO.md, declared 2026-12-22 in 5fb92ed before any extraction).

Step 1 (needs Docker; writes only to DIR, outside the repo):
    python -m tools.run_stage_ap extract DIR
copies the 75 scans to DIR/in, runs `outguess -r <scan>.jpg <out>` (no key, so OutGuess's default key) in a
debian:stable container with Debian's outguess package, and leaves DIR/out/<scan>.bin and .log.
Step 2 (no Docker):
    python -m tools.run_stage_ap table DIR
writes reference/findings/stage_ap_outguess.tsv: per scan the JPEG's SHA-256, OutGuess's seed and length, the output
size and SHA-256, and its class. H-raw is confirmed iff scans 17, 21 and 43 give data/outguess/page_NN.bin exactly.
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from tools.lpcore.corpus import REPO_ROOT
from tools.run_stage_x import write_tsv

log = logging.getLogger("stage_ap")

TSV_PATH = REPO_ROOT / "reference" / "findings" / "stage_ap_outguess.tsv"
OUTGUESS = REPO_ROOT / "data" / "outguess"
TARGETS = ("17", "21", "43")
IMAGE = "debian:stable"
SCRIPT = """set -e
apt-get update -qq >/dev/null
apt-get install -y -qq outguess >/dev/null 2>&1
dpkg -s outguess | grep -E '^(Package|Version)'
cd /work/in
for f in *.jpg; do
  n=${f%.jpg}
  if outguess -r "$f" "/work/out/$n.bin" > "/work/out/$n.log" 2>&1; then echo "$n ok"; else echo "$n exit $?"; fi
done
"""
HEADER = ("scan", "jpg_sha256", "seed", "length", "out_bytes", "out_sha256", "class")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def scans() -> list[Path]:
    out = sorted(REPO_ROOT.glob("pages/page_*/images/*.jpg"))
    if len(out) != 75:
        raise ValueError(f"expected 75 scans, found {len(out)}")
    return out


def extract(work: Path) -> int:
    if REPO_ROOT in work.resolve().parents or work.resolve() == REPO_ROOT:
        raise ValueError("the extraction directory must be outside the repo")
    (work / "in").mkdir(parents=True, exist_ok=True)
    (work / "out").mkdir(exist_ok=True)
    for jpg in scans():
        shutil.copyfile(jpg, work / "in" / jpg.name)
    (work / "run.sh").write_text(SCRIPT, encoding="utf-8", newline="\n")
    env = {**os.environ, "MSYS_NO_PATHCONV": "1"}
    cmd = ["docker", "run", "--rm", "-v", f"{work.resolve()}:/work", IMAGE, "bash", "/work/run.sh"]
    log.info("running %s", " ".join(cmd))
    return subprocess.run(cmd, env=env, check=False).returncode


def classify(log_text: str, data: bytes) -> str:
    if not data:
        return "too long" if "too long" in log_text else "crash"
    if data.startswith(b"-----BEGIN PGP SIGNED MESSAGE-----"):
        return "signed message"
    if all(32 <= b < 127 or b in (9, 10, 13) for b in data):
        return "text"
    return "binary"


def table(work: Path) -> list[tuple]:
    rows = []
    for jpg in scans():
        n = jpg.stem
        log_path, out_path = work / "out" / f"{n}.log", work / "out" / f"{n}.bin"
        log_text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
        data = out_path.read_bytes() if out_path.exists() else b""
        m = re.search(r"seed: (\d+), len: (\d+)", log_text)
        seed, length = (m.group(1), m.group(2)) if m else ("", "")
        rows.append((n, sha256(jpg.read_bytes()), seed, length, len(data), sha256(data) if data else "",
                     classify(log_text, data)))
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("extract", "table"))
    parser.add_argument("dir", type=Path)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if args.step == "extract":
        return extract(args.dir)
    rows = table(args.dir)
    by_scan = {r[0]: r for r in rows}
    verdict = all(by_scan[n][5] == sha256((OUTGUESS / f"page_{n}.bin").read_bytes()) for n in TARGETS)
    log.info("H-raw %s: scans %s %s the repo payloads", "CONFIRMED" if verdict else "NOT reproduced",
             ", ".join(TARGETS), "reproduce" if verdict else "do not reproduce")
    counts: dict[str, int] = {}
    for r in rows:
        counts[r[6]] = counts.get(r[6], 0) + 1
    log.info("classes over 75 scans: %s", counts)
    write_tsv(TSV_PATH, HEADER, rows)
    log.info("wrote %s", TSV_PATH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
