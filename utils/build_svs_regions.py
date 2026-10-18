"""
Numbers the sub-regions of the rebuilt SvS map: every area enclosed by territory borders, walls and gates gets an id, so
a building can later be assigned to each one. Writes svs_regions.json (anchors in the 1000 x 1000 map's pixels, like
the MGM regions.json) and svs_map_numbered_1000.png (the rebuilt map with the ids printed in) into
assets/images/events/svs/. Run: python -m utils.build_svs_regions
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from utils.build_svs_map import GRID, MAP_DIR, NATIVE, PLAY, TERRITORY, build, grid_state, load_edits

REGIONS = MAP_DIR / "svs_regions.json"
SIZE = 1000  # px side of the numbered map
NUMBERED = MAP_DIR / f"svs_map_numbered_{SIZE}.png"
FONTS = ("C:/Windows/Fonts/arialbd.ttf", "DejaVuSans-Bold.ttf")
MARKER_COVER = 0.5  # share of a cell that must be red for it to hold a building marker in the territory image


def marker_cells(img: np.ndarray, pitch: float) -> np.ndarray:
    """GRID x GRID bool: cells that are mostly red in the territory image (building markers)."""
    r, g, b = (img[..., i].astype(int) for i in range(3))
    red = (r > 150) & (g < 90) & (b < 90)
    cells = np.zeros((GRID, GRID), dtype=bool)
    for row in range(GRID):
        for col in range(GRID):
            y0, y1 = round(row * pitch), round((row + 1) * pitch)
            x0, x1 = round(col * pitch), round((col + 1) * pitch)
            cells[row, col] = red[y0:y1, x0:x1].mean() > MARKER_COVER
    return cells


def label_regions(vert: np.ndarray, horiz: np.ndarray, solid: np.ndarray) -> np.ndarray:
    """GRID x GRID labels, -1 on wall and gate cells; neighbouring cells join unless a border edge lies between them."""
    labels = -np.ones((GRID, GRID), dtype=int)
    n = 0
    for sy in range(GRID):
        for sx in range(GRID):
            if solid[sy, sx] or labels[sy, sx] >= 0:
                continue
            labels[sy, sx] = n
            queue = deque([(sy, sx)])
            while queue:
                y, x = queue.popleft()
                steps = (
                    (y, x - 1, vert[y, x]), (y, x + 1, vert[y, x + 1]),
                    (y - 1, x, horiz[y, x]), (y + 1, x, horiz[y + 1, x]),
                )
                for ny, nx, cut in steps:
                    if 0 <= ny < GRID and 0 <= nx < GRID and not cut and not solid[ny, nx] and labels[ny, nx] < 0:
                        labels[ny, nx] = n
                        queue.append((ny, nx))
            n += 1
    return labels


def anchor_cell(labels: np.ndarray, label: int) -> tuple[int, int]:
    """The cell of a region farthest from its edge (ties: nearest the centre), where its number is printed."""
    cells = list(zip(*np.where(labels == label)))
    depth = {}
    queue = deque()
    for y, x in cells:
        if any(not (0 <= ny < GRID and 0 <= nx < GRID) or labels[ny, nx] != label
               for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1))):
            depth[(y, x)] = 0
            queue.append((y, x))
    while queue:
        y, x = queue.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < GRID and 0 <= nx < GRID and labels[ny, nx] == label and (ny, nx) not in depth:
                depth[(ny, nx)] = depth[(y, x)] + 1
                queue.append((ny, nx))
    cy, cx = np.mean([c[0] for c in cells]), np.mean([c[1] for c in cells])
    return min(cells, key=lambda c: (-depth[c], (c[0] - cy) ** 2 + (c[1] - cx) ** 2))


def region_path(mask: np.ndarray, left: float, top: float, px: float, py: float) -> str:
    """SVG path of a region's area: one rectangle per run of cells in a row, equal runs of neighbouring rows joined."""
    rects = {}  # (first col, last col) -> [first row, last row] of the open rectangle with that run
    done = []
    for row in range(GRID + 1):
        runs = set()
        if row < GRID:
            col = 0
            while col < GRID:
                if mask[row, col]:
                    end = col
                    while end + 1 < GRID and mask[row, end + 1]:
                        end += 1
                    runs.add((col, end))
                    col = end + 1
                else:
                    col += 1
        for run in list(rects):
            if run not in runs:
                done.append((run, rects.pop(run)))
        for run in runs:
            if run in rects:
                rects[run][1] = row
            else:
                rects[run] = [row, row]
    return "".join(
        f"M{left + c0 * px:.1f} {top + r0 * py:.1f}h{(c1 - c0 + 1) * px:.1f}v{(r1 - r0 + 1) * py:.1f}h{-(c1 - c0 + 1) * px:.1f}z"
        for (c0, c1), (r0, r1) in sorted(done, key=lambda d: (d[1][0], d[0][0]))
    )


def region_outline(mask: np.ndarray, left: float, top: float, px: float, py: float) -> str:
    """SVG path of a region's border: the cell sides that face outside it, collinear neighbours joined."""
    padded = np.pad(mask, 1)
    horiz, vert = [], []  # (line index, first cell, last cell)
    for row in range(GRID + 1):  # the side between row-1 and row
        flags = padded[row, 1:-1] != padded[row + 1, 1:-1]
        col = 0
        while col < GRID:
            if flags[col]:
                end = col
                while end + 1 < GRID and flags[end + 1]:
                    end += 1
                horiz.append((row, col, end))
                col = end + 1
            else:
                col += 1
    for col in range(GRID + 1):
        flags = padded[1:-1, col] != padded[1:-1, col + 1]
        row = 0
        while row < GRID:
            if flags[row]:
                end = row
                while end + 1 < GRID and flags[end + 1]:
                    end += 1
                vert.append((col, row, end))
                row = end + 1
            else:
                row += 1
    return "".join(
        [f"M{left + c0 * px:.1f} {top + r * py:.1f}h{(c1 - c0 + 1) * px:.1f}" for r, c0, c1 in horiz]
        + [f"M{left + c * px:.1f} {top + r0 * py:.1f}v{(r1 - r0 + 1) * py:.1f}" for c, r0, r1 in vert]
    )


def font(size: int) -> ImageFont.ImageFont:
    for name in FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main() -> None:
    img = np.asarray(Image.open(TERRITORY).convert("RGB"))
    markers = marker_cells(img, img.shape[0] / GRID)
    state = grid_state()
    wall, gate, vert, horiz = state

    labels = label_regions(vert, horiz, wall | gate)
    count = labels.max() + 1
    k = SIZE / NATIVE
    left, top, right, bottom = (v * k for v in PLAY)
    px, py = (right - left) / GRID, (bottom - top) / GRID
    slivers = set(load_edits()["slivers"])  # numbered areas that are no territory; the other ids stay as they are
    regions = []
    for label in range(count):
        if label + 1 in slivers:
            continue
        ys, xs = np.where(labels == label)
        ay, ax = anchor_cell(labels, label)
        regions.append({
            "id": label + 1,
            "cells": int(len(ys)),
            "anchor": [round(left + (ax + 0.5) * px, 1), round(top + (ay + 0.5) * py, 1)],
            "cell_anchor": [int(ay), int(ax)],
            "marker": bool(markers[ys, xs].any()),
            "path": region_path(labels == label, left, top, px, py),
            "outline": region_outline(labels == label, left, top, px, py),
        })
    REGIONS.write_text(json.dumps({"size": SIZE, "grid": GRID, "play": [round(v, 1) for v in (left, top, right, bottom)],
                                   "regions": regions}, indent=1))

    out = build(SIZE, state)
    draw = ImageDraw.Draw(out)
    big, small = font(11), font(8)
    for region in regions:
        x, y = region["anchor"]
        text = str(region["id"])
        face = big if region["marker"] else small
        if region["marker"]:  # a building marker is in this region: number on a light plate
            box = draw.textbbox((x, y), text, font=face, anchor="mm")
            draw.rounded_rectangle((box[0] - 2, box[1] - 1, box[2] + 2, box[3] + 1), 2, fill=(255, 244, 214, 235),
                                   outline=(150, 40, 30, 255), width=1)
            draw.text((x, y), text, font=face, anchor="mm", fill=(120, 20, 15, 255))
        else:
            draw.text((x, y), text, font=face, anchor="mm", fill=(60, 36, 18, 255), stroke_width=1,
                      stroke_fill=(238, 220, 180, 255))
    out.convert("RGB").save(NUMBERED)

    sizes = np.array([r["cells"] for r in regions])
    print(f"{len(regions)} regions, {len(slivers)} slivers left out; "
          f"cells per region: min {sizes.min()}, median {int(np.median(sizes))}, max {sizes.max()}")
    print(f"wrote {REGIONS} and {NUMBERED}")


if __name__ == "__main__":
    main()
