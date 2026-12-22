"""Stage AO-1b: the automated red census of the 75 scans (TODO.md, declared 2026-12-22 in 33efa7e before any pixel was
measured).

Red pixel: R ≥ 150 and R − max(G, B) ≥ 80; pooled to 4 × 4 blocks, 8-connected components of ≥ 10 blocks kept.
Text lines (AO-1b): dark pixels (grey < 100, not red) in the band x ∈ [0.25 W, 0.75 W], rows with ≥ 2 % of the band dark, gaps < 10 px merged, runs ≥ 20 px
kept. A page is mapped iff its detected line count equals the master's rune-bearing line count.

    python -m tools.run_stage_ao run DIR       Docker: measure every scan into DIR/ao.json, then write the TSVs
    python -m tools.run_stage_ao table DIR     host only: write the TSVs from an existing DIR/ao.json
(`measure` is the container-side step; it needs numpy, scipy and Pillow and imports nothing from the repo.)
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
from pathlib import Path

log = logging.getLogger("stage_ao")

RED_MIN, RED_MARGIN = 150, 80
POOL, MIN_BLOCKS = 4, 10
DARK, ROW_SHARE, GAP, MIN_HEIGHT = 100, 0.02, 10, 20
BAND = (0.25, 0.75)              # AO-1b: rows measured in the central text band only
IMAGE = "debian:stable"
PACKAGES = "python3-numpy python3-scipy python3-pil"
REPO_ROOT = Path(__file__).resolve().parents[1]
RED_PATH = REPO_ROOT / "reference" / "findings" / "stage_ao_red.tsv"
PAGES_PATH = REPO_ROOT / "reference" / "findings" / "stage_ao_pages.tsv"


# ---- container side ------------------------------------------------------------------------------------------------

def text_lines(dark_rows, width: int) -> list[tuple[int, int]]:
    """(top, bottom) of each text line from the per-row dark-pixel counts."""
    on = [i for i, n in enumerate(dark_rows) if n >= ROW_SHARE * width]
    runs: list[list[int]] = []
    for y in on:
        if runs and y - runs[-1][1] <= GAP:
            runs[-1][1] = y
        else:
            runs.append([y, y])
    return [(a, b) for a, b in runs if b - a + 1 >= MIN_HEIGHT]


def measure_image(path: Path) -> dict:
    import numpy as np
    from PIL import Image
    from scipy import ndimage

    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.int16)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    red = (r >= RED_MIN) & (r - np.maximum(g, b) >= RED_MARGIN)
    grey = (r + g + b) / 3
    dark = (grey < DARK) & ~red
    h, w = red.shape
    hp, wp = h // POOL, w // POOL
    pooled = red[:hp * POOL, :wp * POOL].reshape(hp, POOL, wp, POOL).any(axis=(1, 3))
    labels, n = ndimage.label(pooled, structure=np.ones((3, 3), dtype=bool))
    comps = []
    for i, sl in enumerate(ndimage.find_objects(labels), start=1):
        blocks = int((labels[sl] == i).sum())
        if blocks < MIN_BLOCKS:
            continue
        y0, y1, x0, x1 = sl[0].start * POOL, sl[0].stop * POOL, sl[1].start * POOL, sl[1].stop * POOL
        mask = red[y0:y1, x0:x1]
        colour = rgb[y0:y1, x0:x1][mask].mean(axis=0).round().astype(int).tolist() if mask.any() else [0, 0, 0]
        comps.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "blocks": blocks, "pixels": int(mask.sum()),
                      "rgb": colour})
    x0, x1 = int(BAND[0] * w), int(BAND[1] * w)
    return {"width": w, "height": h, "red_pixels": int(red.sum()), "components": comps,
            "lines": text_lines(dark[:, x0:x1].sum(axis=1).tolist(), x1 - x0)}


def measure(pages: Path, out: Path) -> int:
    result = {}
    for jpg in sorted(pages.glob("page_*/images/*.jpg")):
        result[jpg.stem] = measure_image(jpg)
        print(jpg.stem, len(result[jpg.stem]["components"]), len(result[jpg.stem]["lines"]), flush=True)
    out.write_text(json.dumps(result), encoding="utf-8")
    return 0


# ---- host side -----------------------------------------------------------------------------------------------------

def master_lines() -> dict[str, list[dict]]:
    """Per scan, the master's rune-bearing lines in order, with what starts on each."""
    from tools.lpcore.corpus import load_corpus

    units = load_corpus().rune_units()
    out: dict[str, list[dict]] = {}
    seen_seg, seen_par, seen_line = set(), set(), set()
    for i, line in enumerate(units["line"]):
        seg, par, page = units["segment"][i], units["paragraph"][i], units["page"][i]
        if line not in seen_line:
            seen_line.add(line)
            out.setdefault(f"{page:02d}", []).append({"line": line, "rune": i, "segment": seg,
                                                      "segment_start": False, "paragraph_start": False})
        entry = out[f"{page:02d}"][-1]
        if seg not in seen_seg:
            seen_seg.add(seg)
            entry["segment_start"] = True
        if (seg, par) not in seen_par:
            seen_par.add((seg, par))
            entry["paragraph_start"] = True
    return out


def overlap_line(comp: dict, lines: list[list[int]]) -> int:
    best, best_k = 0, -1
    for k, (a, b) in enumerate(lines):
        ov = min(b, comp["y1"]) - max(a, comp["y0"])
        if ov > best:
            best, best_k = ov, k
    return best_k


def table(work: Path) -> int:
    from tools.lpcore.stats import UNSOLVED_SEGMENTS
    from tools.run_stage_x import write_tsv

    data = json.loads((work / "ao.json").read_text(encoding="utf-8"))
    master = master_lines()
    red_rows, page_rows = [], []
    lp2_starts = lp2_hits = unmarked = 0
    for scan, m in sorted(data.items()):
        lines = master.get(scan, [])
        mapped = len(m["lines"]) == len(lines) and bool(lines)
        page_rows.append((scan, len(m["lines"]), len(lines), "yes" if mapped else "no", len(m["components"]),
                          m["red_pixels"]))
        red_on: set[int] = set()
        for c in m["components"]:
            k = overlap_line(c, m["lines"])
            info = lines[k] if mapped and k >= 0 else None
            if info is None:
                kind = "unmapped" if k >= 0 else "off-text"
            elif info["segment_start"]:
                kind = "segment start"
            elif info["paragraph_start"]:
                kind = "paragraph start"
            else:
                kind = "unmarked"
            if info is not None:
                red_on.add(k)
            red_rows.append((scan, c["x0"], c["y0"], c["x1"], c["y1"], c["blocks"], c["pixels"],
                             "/".join(map(str, c["rgb"])), k, info["segment"] if info else "",
                             info["rune"] if info else "", kind))
        if mapped:
            for k, info in enumerate(lines):
                if info["segment"] in UNSOLVED_SEGMENTS and info["segment_start"]:
                    lp2_starts += 1
                    lp2_hits += k in red_on
            unmarked += sum(1 for k in red_on if lines[k]["segment"] in UNSOLVED_SEGMENTS
                            and not lines[k]["segment_start"] and not lines[k]["paragraph_start"])
    write_tsv(RED_PATH, ("scan", "x0", "y0", "x1", "y1", "blocks", "pixels", "rgb", "line", "segment", "rune",
                         "kind"), red_rows)
    write_tsv(PAGES_PATH, ("scan", "lines_detected", "lines_master", "mapped", "red_components", "red_pixels"),
              page_rows)
    log.info("pages mapped: %d of %d", sum(r[3] == "yes" for r in page_rows), len(page_rows))
    log.info("check: mapped LP2 section starts with red: %d of %d", lp2_hits, lp2_starts)
    log.info("red lines on mapped LP2 pages that start no master segment or paragraph: %d", unmarked)
    return 0


def run(work: Path) -> int:
    work.mkdir(parents=True, exist_ok=True)
    if REPO_ROOT in work.resolve().parents or work.resolve() == REPO_ROOT:
        raise ValueError("the work directory must be outside the repo")
    env = {**os.environ, "MSYS_NO_PATHCONV": "1"}
    script = (f"apt-get update -qq >/dev/null && apt-get install -y -qq {PACKAGES} >/dev/null 2>&1 && "
              "python3 /repo/tools/run_stage_ao.py measure /repo/pages /work/ao.json")
    cmd = ["docker", "run", "--rm", "-v", f"{REPO_ROOT}:/repo:ro", "-v", f"{work.resolve()}:/work", IMAGE,
           "bash", "-c", script]
    code = subprocess.run(cmd, env=env, check=False).returncode
    if code:
        log.error("container exited %d", code)
        return code
    return table(work)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("run", "table", "measure"))
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if args.step == "measure":
        return measure(args.paths[0], args.paths[1])
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    return run(args.paths[0]) if args.step == "run" else table(args.paths[0])


if __name__ == "__main__":
    sys.exit(main())
