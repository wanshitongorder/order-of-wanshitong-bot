"""
Puts the SvS buildings into svs_regions.json: each building of the dengsden.com layout (layout.json, passed as the
argument and not kept in the repo) is placed in the numbered region it falls in, with the image to draw for it (a region holding two buildings keeps one, the other goes under "merged"). Run
after build_svs_regions (which rewrites the file without buildings): python -m utils.assign_svs_buildings LAYOUT_JSON
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

from utils.build_svs_map import GRID, MAP_DIR, grid_state
from utils.build_svs_regions import REGIONS, label_regions

LAYOUT_SIZE = 600  # the layout's coordinate space; its y axis points up, the map's down
IMAGES = {  # building kind -> image in the svs folder (None: no image yet)
    "Lv.1 Post": "building_post_lv1.png",
    "Lv.2 Post": "building_post_lv2.png",
    "Lv.3 Post": "building_post_lv3.png",
    "Lv.4 Post": "building_post_lv4.png",
    "Bastion": "building_basion.png",
    "Plagued Great Tree": "building_tree.png",
    "Corrupted Great Tree": "building_tree_lv2.png",
    "Temple of Protection": "building_temple_protection.png",
    "Temple of Conquest": "building_temple_protection.png",  # looks like the Temple of Protection
    "Oracle of Discovery": "building_temple_oracle.png",
    "Oracle of Recovery": "building_temple_oracle.png",  # looks like the Oracle of Discovery
    "Pantheon of Mystery": "building_temple_pantheon.png",
    "Pantheon of Might": "building_temple_pantheon.png",
    "Restorative Site": "building_restorative.png",
    "Ziggurat of Corruption": "building_ziggurat.png",
}
TYPES = {  # building kind -> region type, in the MGM regions.json's sense (a Post also gets a "level")
    "Bastion": "bastion", "Plagued Great Tree": "tree", "Corrupted Great Tree": "tree",
    "Temple of Protection": "temple", "Temple of Conquest": "temple",
    "Oracle of Discovery": "oracle", "Oracle of Recovery": "oracle",
    "Pantheon of Might": "pantheon", "Pantheon of Mystery": "pantheon", "Grand Bazaar": "bazaar",
    "Restorative Site": "restorative", "Ziggurat of Corruption": "ziggurat",
}
BAZAAR = {1: "building_bazaar_A.png", 2: "building_bazaar_B.png"}  # Grand Bazaar type 1 / 2: colour variants, a guess


def cell_of(point: dict) -> tuple[int, int]:
    return min(GRID - 1, int((LAYOUT_SIZE - point["y"]) / 5)), min(GRID - 1, int(point["x"] / 5))


def main() -> None:
    layout = json.loads(Path(sys.argv[1]).read_text())
    data = json.loads(REGIONS.read_text())
    wall, gate, vert, horiz = grid_state()
    labels = label_regions(vert, horiz, wall | gate)
    left, top, right, bottom = data["play"]

    def position(point: dict) -> list[float]:
        return [round(left + point["x"] / LAYOUT_SIZE * (right - left), 1),
                round(top + (LAYOUT_SIZE - point["y"]) / LAYOUT_SIZE * (bottom - top), 1)]

    found, passes = defaultdict(list), []
    for point in layout["points"]:
        kind = layout["kinds"][point["k"]]
        entry = {"kind": kind["name"], "type": point["k"], "point": point["id"], "territory": point["t"],
                 "pos": position(point), "pts": kind["points"]}
        if kind["cat"] == 2:  # a pass sits on the gate cells, outside every region
            passes.append(entry)
            continue
        entry["image"] = BAZAAR[kind["type"]] if kind["name"] == "Grand Bazaar" else IMAGES.get(kind["name"])
        found[int(labels[cell_of(point)])].append(entry)

    for region in data["regions"]:
        region.pop("marker", None)  # the red-marker hint was unreliable; the layout replaces it
        buildings = found.get(region["id"] - 1, [])
        if len(buildings) > 1:  # two buildings in one region are one: keep the first that can be captured
            buildings.sort(key=lambda b: b["kind"] == "UnaVaatu's Sanctuary")  # the Sanctuary can't be captured
            region["merged"] = buildings[1:]
            buildings = buildings[:1]
        region["buildings"] = buildings
        kind = buildings[0]["kind"] if buildings else None
        region["name"] = kind
        region["type"] = "post" if kind and kind.endswith("Post") else TYPES.get(kind)
        if region["type"] == "post":
            region["level"] = int(kind[3])  # "Lv.3 Post"
    data["passes"] = passes
    REGIONS.write_text(json.dumps(data, indent=1))

    regions = data["regions"]
    print(f"{sum(len(r['buildings']) for r in regions)} buildings in {sum(bool(r['buildings']) for r in regions)} "
          f"regions, {len(passes)} passes")
    print("regions with no building:", [r["id"] for r in regions if not r["buildings"]])
    print("merged:", [(r["id"], r["buildings"][0]["kind"], [b["kind"] for b in r["merged"]]) for r in regions
                      if r.get("merged")])
    print("no image:", sorted({b["kind"] for r in regions for b in r["buildings"] if not b["image"]}))
    missing = {b["image"] for r in regions for b in r["buildings"] if b["image"] and not (MAP_DIR / b["image"]).exists()}
    print("image files missing:", sorted(missing))


if __name__ == "__main__":
    main()
