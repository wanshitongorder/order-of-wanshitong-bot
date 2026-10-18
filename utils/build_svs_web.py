"""
Builds the territory data for the website's SvS planner: web/static/svs/regions.json, and copies the 1000 px SvS map and
the building icons it uses (without their tan base) into web/static/img/svs/. The regions come from assets/images/events/svs/svs_regions.json
(see utils.assign_svs_buildings), so run that pipeline first. Each corner's whole starting area (everything the walls and
gates enclose around the home territory) is written under `areas` as one outline, with the ids of its regions.
Run: python -m utils.build_svs_web
"""
from __future__ import annotations

import json
import shutil
from collections import deque
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from PIL import Image

from utils import build_svs_map as svs_map
from utils import build_svs_regions as svs_regions
from utils.preview_svs_buildings import strip_base

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "assets" / "images" / "events" / "svs"
OUT_DIR = ROOT / "web" / "static" / "svs"
IMG_DIR = ROOT / "web" / "static" / "img" / "svs"
MAP_NAME = "svs_map_rebuilt_1000.png"
# the four home territories (ordinary Lv.1 Posts in the regions file), by region id
STARTS = {1: ("nw", "Top-left"), 20: ("ne", "Top-right"), 440: ("sw", "Bottom-left"), 457: ("se", "Bottom-right")}


# per corner: the home cell the flood fill starts from, and the box (first row, last row, first column, last column) it may
# not leave; the boxes split the neck where neighbouring starts touch (the walls do not close it)
AREA_SEEDS = {
    "nw": (2, 2, (0, 63, 0, 63)),
    "ne": (2, svs_map.GRID - 3, (0, 63, 64, svs_map.GRID - 1)),
    "sw": (svs_map.GRID - 3, 2, (64, svs_map.GRID - 1, 0, 59)),
    "se": (svs_map.GRID - 3, svs_map.GRID - 3, (64, svs_map.GRID - 1, 60, svs_map.GRID - 1)),
}


# The cliff staircase that closes a start area towards the middle of the map is art, not a wall cell, so the flood fill would
# leak past it. Its line is blocked for the fill. The top-right start's line is read off the map as (column, row) in grid
# cells and the bottom-right one is its vertical mirror; the two left starts are not mirror images of it, so their lines are
# read off the 1000 px map as (x, y), ends reaching into the walls.
CLIFF = ((72.4, 11.5), (78.4, 16.5), (83.6, 20.3), (87.7, 26.3), (90.7, 35.3), (95.1, 39.0), (101.1, 42.7), (105.1, 46.7))
CLIFF_PX = {
    "nw": ((378, 190), (330, 260), (290, 300), (268, 318), (238, 343), (215, 352), (178, 362), (107, 368)),
    "sw": ((107, 637), (180, 636), (205, 650), (230, 668), (270, 695), (320, 733), (355, 760), (368, 800)),
}
CLIFF_WIDTH = 1.8  # cells either side of the line that stay out of the fill


# hand corrections to the filled areas: a point (x, y on the 1000 px map) inside a region that is added to, or taken out of, one
# corner's start area
AREA_ADD = {"nw": ((340, 232), (266, 305)), "se": ((668, 753),)}
AREA_REMOVE: dict = {}


def cliff_cells(name: str, data: dict) -> np.ndarray:
    """Mask of the grid cells on the cliff line of one corner's start area."""
    grid = svs_map.GRID
    left, top, right, bottom = data["play"]
    ys, xs = np.mgrid[0:grid, 0:grid]
    cx, cy = xs + 0.5, ys + 0.5
    if name in CLIFF_PX:
        line = [((x - left) / (right - left) * grid, (y - top) / (bottom - top) * grid) for x, y in CLIFF_PX[name]]
    else:
        line = CLIFF
        if name == "se":
            cy = grid - cy
    mask = np.zeros((grid, grid), dtype=bool)
    for (x1, y1), (x2, y2) in zip(line, line[1:]):
        dx, dy = x2 - x1, y2 - y1
        t = np.clip(((cx - x1) * dx + (cy - y1) * dy) / (dx * dx + dy * dy), 0, 1)
        mask |= np.hypot(cx - (x1 + t * dx), cy - (y1 + t * dy)) <= CLIFF_WIDTH
    return mask


def start_areas(data: dict) -> dict:
    """Per corner: the SVG path and outline of its starting area and the ids of the regions inside it."""
    wall, gate, vert, horiz = svs_map.grid_state()
    solid = wall | gate
    labels = svs_regions.label_regions(vert, horiz, solid)
    left, top, right, bottom = data["play"]
    px, py = (right - left) / svs_map.GRID, (bottom - top) / svs_map.GRID
    kept = {r["id"]: r for r in data["regions"]}
    out = {}
    for name, (sy, sx, (r0, r1, c0, c1)) in AREA_SEEDS.items():
        blocked = solid | cliff_cells(name, data)
        seen = np.zeros(solid.shape, dtype=bool)
        seen[sy, sx] = True
        queue = deque([(sy, sx)])
        while queue:
            y, x = queue.popleft()
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if r0 <= ny <= r1 and c0 <= nx <= c1 and not blocked[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    queue.append((ny, nx))
        ids = {i for i, r in kept.items() if seen[r["cell_anchor"][0], r["cell_anchor"][1]]}
        at = lambda pt: int(labels[int((pt[1] - top) / py), int((pt[0] - left) / px)]) + 1  # noqa: E731
        ids |= {at(pt) for pt in AREA_ADD.get(name, ())} & kept.keys()
        ids -= {at(pt) for pt in AREA_REMOVE.get(name, ())}
        ids = sorted(ids)
        mask = np.isin(labels + 1, ids)
        out[name] = {
            "regions": [str(i) for i in ids],
            "path": svs_regions.region_path(mask, left, top, px, py),
            "outline": svs_regions.region_outline(mask, left, top, px, py),
        }
    return out


def pass_runs() -> list[bool]:
    """Per pass, whether its red gate cells form a vertical run (a gap in a north-south wall, crossed west-east)."""
    wall, gate, _, _ = svs_map.grid_state()
    comp, _ = ndi.label(gate, structure=np.ones((3, 3)))
    data = json.loads((SRC_DIR / "svs_regions.json").read_text(encoding="utf-8"))
    left, top, right, bottom = data["play"]
    px, py = (right - left) / svs_map.GRID, (bottom - top) / svs_map.GRID
    ys, xs = np.where(gate)
    out = []
    for p in data["passes"]:
        cx, cy = int((p["pos"][0] - left) / px), int((p["pos"][1] - top) / py)
        i = np.argmin((ys - cy) ** 2 + (xs - cx) ** 2)  # the pass sits on its gate cells; take the nearest one to be safe
        rows, cols = np.where(comp == comp[ys[i], xs[i]])
        out.append(rows.max() - rows.min() > cols.max() - cols.min())
    return out


def build_passes(data: dict) -> list[dict]:
    """The 48 passes as capturable buildings without a territory: the Lv.2 ones cross the mountain staircases (gates),
    every other one crosses a river or ravine (bridges). The game draws each in a horizontal and a vertical variant
    (utils.extract_svs_icons): a pass whose gate cells run north-south is crossed west-east and takes the horizontal one."""
    out = []
    for n, (p, vertical_run) in enumerate(zip(data["passes"], pass_runs()), 1):
        level = int(p["kind"].split(".")[1].split()[0])
        kind = "gate" if level == 2 else "bridge"
        image = f"building_{kind}_{'h' if vertical_run else 'v'}.png"
        out.append({
            "id": f"p{n}", "name": f"Lv.{level} {kind.capitalize()}", "type": kind, "level": level,
            "anchor": p["pos"], "image": image,
        })
    return out


def build_regions(data: dict) -> list[dict]:
    """Slim down every region to what the planner needs; the four corner territories get a start id and name."""
    out = []
    for r in data["regions"]:
        building = r["buildings"][0] if r.get("buildings") else {}
        item = {
            "id": str(r["id"]),
            "name": r["name"],
            "type": r["type"],
            "anchor": r["anchor"],
            "image": building.get("image", ""),
            "path": r["path"],
            "outline": r["outline"],
        }
        if "level" in r:
            item["level"] = r["level"]
        if r["id"] in STARTS:
            item["start"], item["startName"] = STARTS[r["id"]]
        out.append(item)
    return out


def main() -> None:
    data = json.loads((SRC_DIR / "svs_regions.json").read_text(encoding="utf-8"))
    regions = build_regions(data)
    found = {r["start"] for r in regions if "start" in r}
    if found != {"nw", "ne", "sw", "se"}:
        raise SystemExit(f"corner territories missing, found {sorted(found)}; the region ids shifted, update STARTS")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    areas = start_areas(data)
    passes = build_passes(data)
    text = json.dumps({"size": data["size"], "regions": regions, "passes": passes, "areas": areas}, separators=(",", ":"))
    (OUT_DIR / "regions.json").write_text(text, encoding="utf-8")
    shutil.copyfile(SRC_DIR / MAP_NAME, IMG_DIR / "svs_map_rebuilt.png")
    images = sorted({r["image"] for r in regions + passes if r["image"]})
    for name in images:
        if name.startswith(("building_gate_", "building_bridge_")):
            shutil.copyfile(SRC_DIR / name, IMG_DIR / name)  # cut from the game's sprites, which have no base
        else:
            strip_base(Image.open(SRC_DIR / name)).save(IMG_DIR / name)  # the tan diamond base is left out
    print(f"{len(regions)} regions, {len(passes)} passes, {len(images)} icons, regions.json {len(text) // 1024} KB")
    print("start areas (regions):", {k: len(v["regions"]) for k, v in areas.items()})


if __name__ == "__main__":
    main()
