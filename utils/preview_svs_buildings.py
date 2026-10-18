"""
Draws the SvS buildings onto the rebuilt map to check the regions: one icon per region at the building's position, with
the beige diamond base stripped from the icons, without the Posts, region numbers or UnaVaatu's Sanctuary. Writes
assets/images/events/svs/svs_map_buildings_preview_2048.png. Run: python -m utils.preview_svs_buildings
"""
from __future__ import annotations

import json
from collections import deque

import numpy as np
from PIL import Image

from utils.build_svs_map import MAP_DIR

SIZE = 2048  # the rebuilt map this is drawn on
OUT = MAP_DIR / f"svs_map_buildings_preview_{SIZE}.png"
ICON_WIDTH = 23  # px at SIZE
BASE_COLOR = np.array([210, 185, 150])  # the semi-transparent tan diamond under every building icon
BASE_TOLERANCE = 88  # summed RGB distance from BASE_COLOR
BASE_ALPHA = 240  # base pixels are see-through; building pixels are (nearly) opaque
BASE_PIECE = 150  # px; smaller tan patches are part of the building, not of the base


def strip_base(icon: Image.Image) -> Image.Image:
    """The icon without its base: the large connected patches of semi-transparent, base-coloured pixels go clear."""
    a = np.array(icon.convert("RGBA")).astype(int)
    dist = np.abs(a[..., :3] - BASE_COLOR).sum(2)
    cand = (a[..., 3] > 0) & (a[..., 3] <= BASE_ALPHA) & (dist < BASE_TOLERANCE)
    h, w = cand.shape
    seen = np.zeros_like(cand)
    for sy in range(h):
        for sx in range(w):
            if not cand[sy, sx] or seen[sy, sx]:
                continue
            piece, queue = [(sy, sx)], deque([(sy, sx)])
            seen[sy, sx] = True
            while queue:
                y, x = queue.popleft()
                for ny in range(y - 1, y + 2):
                    for nx in range(x - 1, x + 2):
                        if 0 <= ny < h and 0 <= nx < w and cand[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            queue.append((ny, nx))
                            piece.append((ny, nx))
            if len(piece) >= BASE_PIECE:
                for y, x in piece:
                    a[y, x, 3] = 0
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def main() -> None:
    data = json.loads((MAP_DIR / "svs_regions.json").read_text())
    k = SIZE / data["size"]
    out = Image.open(MAP_DIR / f"svs_map_rebuilt_{SIZE}.png").convert("RGBA")
    icons: dict[str, Image.Image] = {}
    buildings = [b for r in data["regions"] for b in r["buildings"] if b["image"] and not b["kind"].endswith("Post")]
    for b in sorted(buildings, key=lambda b: b["pos"][1]):  # top to bottom, so lower buildings overlap higher ones
        name = b["image"]
        if name not in icons:
            icon = Image.open(MAP_DIR / name).convert("RGBA")
            box = icon.getbbox()  # the crop keeps the icon's own centre, which is the building's position
            icon = strip_base(icon).crop(box)
            icons[name] = icon.resize((ICON_WIDTH, round(icon.height * ICON_WIDTH / icon.width)), Image.LANCZOS)
        icon = icons[name]
        out.alpha_composite(icon, (round(b["pos"][0] * k - icon.width / 2), round(b["pos"][1] * k - icon.height / 2)))
    out.convert("RGB").save(OUT)
    print(f"{len(buildings)} buildings, wrote {OUT}")


if __name__ == "__main__":
    main()
