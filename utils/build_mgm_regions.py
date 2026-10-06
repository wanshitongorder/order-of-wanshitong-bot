"""
Builds the territory data for the website's MGM planner demo: web/static/mgm/regions.json. Each territory gets a type
(start / vault / post / tower / empty), an anchor point for its building icon and an SVG path, all in the 1000x1000
space of web/static/img/mgm/mgm_map_rebuilt.png.

Territories come from fortwar_territory.png (via utils.build_map) when it is in assets/images/map/; otherwise they are
recovered from the border lines drawn on the rebuilt map itself. Run: python -m utils.build_mgm_regions [--debug]
(--debug writes mgm_regions_debug.png next to the JSON)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from utils import build_map
from utils.build_map import BORDER_COLOR, GRID, PLAY_LEFT, PLAY_SIZE, PLAY_TOP

ROOT = Path(__file__).resolve().parent.parent
MAP_IMAGE = ROOT / "web" / "static" / "img" / "mgm" / "mgm_map_rebuilt.png"
OUT_DIR = ROOT / "web" / "static" / "mgm"
SIZE = 1000  # coordinate space of the output, the side of mgm_map_rebuilt.png
PITCH = PLAY_SIZE * SIZE / GRID  # one grid cell, in output units
BORDER_TOLERANCE = 28  # RGB distance from the border colour that still counts as a border pixel
# (row, col) of the outermost cell of each home corner -> id and name
CORNERS = {
    (0, 0): ("nw", "Top-left"),
    (0, GRID - 1): ("ne", "Top-right"),
    (GRID - 1, 0): ("sw", "Bottom-left"),
    (GRID - 1, GRID - 1): ("se", "Bottom-right"),
}
POST_COUNT = 4
DEBUG_COLORS = {"start": (200, 80, 80), "vault": (230, 200, 60), "post": (60, 160, 220), "tower": (120, 190, 100), "empty": (150, 150, 150)}
KEEP_CLEARANCE = 0.6  # the first-choice spot is kept if its distance from the borders is at least this fraction of the roomiest spot's
CENTER_CLEARANCE = 0.8  # the roomy part of a territory: points at least this fraction of the roomiest spot's distance from the borders
SUBCELL = 4  # resolution of the distance map used to centre buildings, per grid cell


def _cell_origin(row: int, col: int) -> tuple[float, float]:
    return PLAY_LEFT * SIZE + col * PITCH, PLAY_TOP * SIZE + row * PITCH


def joins_from_source() -> tuple[np.ndarray, np.ndarray]:
    """(right, down) boolean grids: does a cell belong to the same territory as its right / lower neighbour."""
    labels = build_map.absorb_specks(build_map.territory_labels()[0])
    return labels[:, :-1] == labels[:, 1:], labels[:-1, :] == labels[1:, :]


def joins_from_rebuilt_map() -> tuple[np.ndarray, np.ndarray]:
    """Same grids, read off the rebuilt map: two neighbouring cells are separate territories when a border line crosses
    the edge between them (sampled at the middle of the edge, away from the junctions).
    """
    px = np.asarray(Image.open(MAP_IMAGE).convert("RGB").resize((SIZE, SIZE))).astype(int)
    border = np.linalg.norm(px - np.array(BORDER_COLOR[:3]), axis=2) < BORDER_TOLERANCE
    right = np.ones((GRID, GRID - 1), dtype=bool)
    down = np.ones((GRID - 1, GRID), dtype=bool)
    for row in range(GRID):
        for col in range(GRID):
            x0, y0 = _cell_origin(row, col)
            cx, cy = int(x0 + PITCH / 2), int(y0 + PITCH / 2)
            if col < GRID - 1:
                x = int(x0 + PITCH)
                right[row, col] = not border[cy, x - 3:x + 4].any()
            if row < GRID - 1:
                y = int(y0 + PITCH)
                down[row, col] = not border[y - 3:y + 4, cx].any()
    return right, down


def territory_ids(right: np.ndarray, down: np.ndarray) -> np.ndarray:
    """Connected components of the cell grid; returns a GRID x GRID array of territory numbers."""
    ids = -np.ones((GRID, GRID), dtype=int)
    count = 0
    for sr in range(GRID):
        for sc in range(GRID):
            if ids[sr, sc] >= 0:
                continue
            ids[sr, sc] = count
            stack = [(sr, sc)]
            while stack:
                r, c = stack.pop()
                for nr, nc, joined in (
                    (r, c + 1, c < GRID - 1 and right[r, c]),
                    (r, c - 1, c > 0 and right[r, c - 1]),
                    (r + 1, c, r < GRID - 1 and down[r, c]),
                    (r - 1, c, r > 0 and down[r - 1, c]),
                ):
                    if joined and ids[nr, nc] < 0:
                        ids[nr, nc] = count
                        stack.append((nr, nc))
            count += 1
    return ids


def region_path(cells: list[tuple[int, int]]) -> str:
    """SVG path made of rectangles: horizontal runs of cells, merged with the identical run on the row below."""
    rows: dict[int, list[int]] = {}
    for r, c in cells:
        rows.setdefault(r, []).append(c)
    open_runs: dict[tuple[int, int], int] = {}  # (first, last) col -> row it started on
    boxes: list[tuple[int, int, int, int]] = []  # first col, last col, first row, last row
    for r in range(GRID + 1):
        runs = set(_runs(rows.get(r, [])))
        for run in [k for k in open_runs if k not in runs]:
            boxes.append((run[0], run[1], open_runs.pop(run), r - 1))
        for run in runs:
            open_runs.setdefault(run, r)
    parts = []
    for c0, c1, r0, r1 in boxes:
        x, y = _cell_origin(r0, c0)
        parts.append(f"M{x:.1f} {y:.1f}h{(c1 - c0 + 1) * PITCH:.1f}v{(r1 - r0 + 1) * PITCH:.1f}h-{(c1 - c0 + 1) * PITCH:.1f}z")
    return "".join(parts)


def region_outline(cells: list[tuple[int, int]]) -> str:
    """SVG path of the segments where a territory meets another territory or the edge of the map, merged into runs."""
    inside = set(cells)
    horizontal: dict[int, list[int]] = {}  # grid line (0..GRID) -> columns whose top/bottom edge is a boundary
    vertical: dict[int, list[int]] = {}  # grid line -> rows whose left/right edge is a boundary
    for r, c in cells:
        if (r - 1, c) not in inside:
            horizontal.setdefault(r, []).append(c)
        if (r + 1, c) not in inside:
            horizontal.setdefault(r + 1, []).append(c)
        if (r, c - 1) not in inside:
            vertical.setdefault(c, []).append(r)
        if (r, c + 1) not in inside:
            vertical.setdefault(c + 1, []).append(r)
    parts = []
    for line, idxs in horizontal.items():
        for first, last in _runs(idxs):
            x, y = _cell_origin(line, first)
            parts.append(f"M{x:.1f} {y:.1f}h{(last - first + 1) * PITCH:.1f}")
    for line, idxs in vertical.items():
        for first, last in _runs(idxs):
            x, y = _cell_origin(first, line)
            parts.append(f"M{x:.1f} {y:.1f}v{(last - first + 1) * PITCH:.1f}")
    return "".join(parts)


def _runs(indices: list[int]) -> list[tuple[int, int]]:
    """Consecutive stretches of a list of integers, as (first, last) pairs."""
    runs = []
    for i in sorted(indices):
        if runs and i == runs[-1][1] + 1:
            runs[-1] = (runs[-1][0], i)
        else:
            runs.append((i, i))
    return runs


def _clearance(cells: list[tuple[int, int]]) -> tuple[np.ndarray, int, int]:
    """Distance (in sub-cells) from each point of a territory to the nearest border, plus the grid row/col that the
    array's origin sits on (one cell of padding around the territory).
    """
    rows = [r for r, _ in cells]
    cols = [c for _, c in cells]
    r0, c0 = min(rows) - 1, min(cols) - 1
    h, w = (max(rows) - r0 + 2) * SUBCELL, (max(cols) - c0 + 2) * SUBCELL
    inside = np.zeros((h, w), dtype=bool)
    for r, c in cells:
        inside[(r - r0) * SUBCELL:(r - r0 + 1) * SUBCELL, (c - c0) * SUBCELL:(c - c0 + 1) * SUBCELL] = True
    # chamfer distance to the nearest sub-cell outside the territory (two passes)
    dist = np.where(inside, 10 ** 6, 0).astype(float)
    for y in range(h):
        for x in range(w):
            if dist[y, x]:
                best = dist[y, x]
                if y: best = min(best, dist[y - 1, x] + 1)
                if x: best = min(best, dist[y, x - 1] + 1)
                if y and x: best = min(best, dist[y - 1, x - 1] + 1.414)
                if y and x < w - 1: best = min(best, dist[y - 1, x + 1] + 1.414)
                dist[y, x] = best
    for y in range(h - 1, -1, -1):
        for x in range(w - 1, -1, -1):
            if dist[y, x]:
                best = dist[y, x]
                if y < h - 1: best = min(best, dist[y + 1, x] + 1)
                if x < w - 1: best = min(best, dist[y, x + 1] + 1)
                if y < h - 1 and x < w - 1: best = min(best, dist[y + 1, x + 1] + 1.414)
                if y < h - 1 and x: best = min(best, dist[y + 1, x - 1] + 1.414)
                dist[y, x] = best
    return dist, r0, c0


def building_anchor(cells: list[tuple[int, int]], start: list[float]) -> list[float]:
    """Where a territory's building goes, as output coordinates. `start` (the cell centre nearest the territory's
    centroid) is kept when it sits well inside the territory; when it hugs a border, the building moves to the middle
    of the territory's roomy part instead (so an L-shaped territory gets it in the thick part).
    """
    dist, r0, c0 = _clearance(cells)
    sx, sy = _cell_origin(r0, c0)
    sub_x, sub_y = (start[0] - sx) / PITCH * SUBCELL, (start[1] - sy) / PITCH * SUBCELL
    if dist[int(sub_y), int(sub_x)] >= KEEP_CLEARANCE * dist.max():
        return start
    ys, xs = np.where(dist >= CENTER_CLEARANCE * dist.max())
    pick = np.argmin((ys - ys.mean()) ** 2 + (xs - xs.mean()) ** 2)  # snapped to a roomy point, in case the mean isn't one
    return [round(sx + (xs[pick] + 0.5) / SUBCELL * PITCH, 1), round(sy + (ys[pick] + 0.5) / SUBCELL * PITCH, 1)]


def build() -> list[dict]:
    from_source = build_map.TERRITORY.exists()
    right, down = joins_from_source() if from_source else joins_from_rebuilt_map()
    print(f"territories read from {'fortwar_territory.png' if from_source else 'the rebuilt map borders'}")
    ids = territory_ids(right, down)

    regions: dict[int, dict] = {}
    for n in range(ids.max() + 1):
        cells = [(int(r), int(c)) for r, c in zip(*np.where(ids == n))]
        centroid = np.mean(cells, axis=0)
        # the first-choice building spot is the cell closest to the centroid; it also fixes the tower numbering
        ar, ac = min(cells, key=lambda rc: (rc[0] - centroid[0]) ** 2 + (rc[1] - centroid[1]) ** 2)
        ax, ay = _cell_origin(ar, ac)
        regions[n] = {
            "cells": len(cells),
            "centroid": centroid,
            "order_anchor": [round(ax + PITCH / 2, 1), round(ay + PITCH / 2, 1)],  # only fixes the tower numbering
            "anchor": building_anchor(cells, [round(ax + PITCH / 2, 1), round(ay + PITCH / 2, 1)]),
            "path": region_path(cells),
            "outline": region_outline(cells),
        }

    for (r, c), (key, name) in CORNERS.items():
        regions[int(ids[r, c])].update(type="start", id=key, name=name)
    vault = int(ids[GRID // 2, GRID // 2 - 1])  # the centre square spans the four middle cells
    regions[vault].update(type="vault", id="vault", name="Vault of Murong")

    # posts: the territories sitting diagonally off the vault, nearest first
    vc = regions[vault]["centroid"]
    diagonal = sorted(
        (n for n, g in regions.items()
         if "type" not in g and abs(g["centroid"][0] - vc[0]) > 2 and abs(g["centroid"][1] - vc[1]) > 2),
        key=lambda n: float(np.linalg.norm(regions[n]["centroid"] - vc)),
    )
    for i, n in enumerate(diagonal[:POST_COUNT], 1):
        regions[n].update(type="post", id=f"post{i}", name=f"Post {i}")
    towers = sorted((n for n, g in regions.items() if "type" not in g), key=lambda n: tuple(regions[n]["order_anchor"][::-1]))
    for i, n in enumerate(towers, 1):
        g = regions[n]
        # the two territories left and right of the vault are not in the game: no building (the numbering skips them)
        flanks_vault = abs(g["centroid"][0] - vc[0]) <= 1.5 and 3 <= abs(g["centroid"][1] - vc[1]) <= 7
        if flanks_vault:
            g.update(type="empty", id=f"empty{i}", name="Empty territory")
        else:
            g.update(type="tower", id=f"tower{i}", name=f"Tower {i}")

    order = {"start": 0, "vault": 1, "post": 2, "tower": 3, "empty": 4}
    out = [
        {"id": g["id"], "name": g["name"], "type": g["type"], "anchor": g["anchor"], "cells": g["cells"], "path": g["path"],
         "order_anchor": g["order_anchor"],  # debug only, dropped before writing
         **({"outline": g["outline"]} if g["type"] == "start" else {})}
        for g in sorted(regions.values(), key=lambda g: (order[g["type"]], g["id"]))
    ]
    counts = {t: sum(1 for g in out if g["type"] == t) for t in order}
    print(f"{len(out)} territories: {counts}")
    return out


def main() -> None:
    regions = build()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = {"size": SIZE, "regions": [{k: v for k, v in g.items() if k != "order_anchor"} for g in regions]}
    (OUT_DIR / "regions.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {OUT_DIR / 'regions.json'}")
    if "--debug" in sys.argv:
        img = Image.open(MAP_IMAGE).convert("RGB").resize((SIZE, SIZE))
        draw = ImageDraw.Draw(img)
        for g in regions:
            ox, oy = g["order_anchor"]
            draw.ellipse((ox - 4, oy - 4, ox + 4, oy + 4), outline=(255, 0, 0))  # the old nearest-cell anchor
            x, y = g["anchor"]
            draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill=DEBUG_COLORS[g["type"]], outline=(0, 0, 0))
            if g["type"] == "tower":
                draw.text((x + 11, y - 6), g["id"][5:], fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
        img.save(OUT_DIR / "mgm_regions_debug.png")
        print(f"wrote {OUT_DIR / 'mgm_regions_debug.png'}")


if __name__ == "__main__":
    main()
