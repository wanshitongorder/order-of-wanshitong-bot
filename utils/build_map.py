"""
Rebuilds the MGM battlefield map from the game's own assets: the four world_fortwar_simple tiles (background) and
fortwar_territory.png (one flat colour per territory). Writes assets/images/events/mgm/mgm_map_rebuilt.png. Run: python
-m utils.build_map [--size N] [--debug]   (--debug also writes mgm_map_labels.png, the quantised territories)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from collections import Counter, deque

from PIL import Image, ImageDraw, ImageFilter

MAP_DIR = Path(__file__).resolve().parent.parent / "assets" / "images" / "events" / "mgm"  # territory map in, rebuilt maps out
TILE_DIR = MAP_DIR  # the world_fortwar_simple_*.png background tiles
TILE_SIZE = 2048
# (row from the top, column) -> tile; _00_00 is the bottom-left tile, _01_01 the top-right one
TILES = {(0, 0): "01_00", (0, 1): "01_01", (1, 0): "00_00", (1, 1): "00_01"}
TERRITORY = MAP_DIR / "fortwar_territory.png"

OUT_SIZE = 1000  # default output size; frame line widths below are for this size and scale with --size
SCALE = 2  # render at SCALE x the output size, then downscale for smooth lines
# Play area as a fraction of the output, inside the parchment edge (tuned against mgm_map.png; colours sampled from mgm_map_lanscape.png)
PLAY_LEFT, PLAY_TOP, PLAY_SIZE = 0.100, 0.098, 0.803

GRID = 48  # playable cells per side
DIGIT_PX = 24  # each cell's digits are compared as a DIGIT_PX x DIGIT_PX patch
JOIN_COLOR = 25  # RGB distance up to which neighbouring cells can be one territory...
JOIN_DIGITS = 18  # ...and mean per-channel difference of their digit patches (same id: ~7, up to 13; different id: 14+)
PIECE_CELLS = 6  # areas under this many cells are markers or blurred edges, not territories (this gives the 53 ids, 200-252)
# Territory 239 has almost the same green as 220 next to it, and its printed id is too small to tell apart, so its cells
# (row, col) are listed here, taken from a hand-marked crop of fortwar_territory.png.
MANUAL_TERRITORIES = [
    [(14, 15), (14, 16), (15, 15)] + [(r, c) for r in (16, 17, 18) for c in (12, 13, 14, 15)],
]
SPECK_CELLS = 3  # connected areas this small are territory markers or noise, not territories
BORDER_WIDTH = 0.0025  # territory line width as a fraction of the image side (5 px on a 1000 px map rendered at 2x)
BORDER_COLOR = (80, 62, 40, 255)
# Territories 200-203 are the four home corners
CORNERS = {  # (row, col) of the territory's centre quadrant -> fill
    (0, 0): (207, 92, 97),  # red, top-left
    (0, 1): (60, 84, 50),  # dark green, top-right
    (1, 0): (196, 160, 58),  # yellow, bottom-left
    (1, 1): (88, 104, 177),  # blue, bottom-right
}
NEUTRAL_FILL = (137, 112, 78, 215)


def build_background(side: int) -> Image.Image:
    canvas = Image.new("RGB", (TILE_SIZE * 2, TILE_SIZE * 2))
    for (row, col), name in TILES.items():
        tile = Image.open(TILE_DIR / f"world_fortwar_simple_{name}.png").convert("RGB")
        canvas.paste(tile, (col * TILE_SIZE, row * TILE_SIZE))
    return canvas.resize((side, side), Image.LANCZOS)


def territory_labels() -> tuple[np.ndarray, np.ndarray]:
    """(GRID x GRID int label per cell of the territory map, mean RGB colour per label).

    The map is a 50x50 grid whose outer ring is the frame. Every cell has its territory id printed in it, so two
    neighbouring cells belong together when both their colour and their digits match; colour alone can't tell apart
    two territories with nearly the same green, nor cope with the noise inside one.
    """
    img = Image.open(TERRITORY).convert("RGB")
    pitch = img.width / (GRID + 2)
    patches = np.empty((GRID, GRID, DIGIT_PX, DIGIT_PX, 3))
    for row in range(GRID):
        for col in range(GRID):
            box = (pitch * (col + 1), pitch * (row + 1), pitch * (col + 2), pitch * (row + 2))
            patches[row, col] = np.asarray(img.resize((DIGIT_PX, DIGIT_PX), Image.BILINEAR, box=box)).astype(float)
    cells = np.median(patches.reshape(GRID, GRID, -1, 3), axis=2)
    digits = patches - cells[:, :, None, None, :]  # what is left of a cell once its background colour is removed

    labels = join_cells(cells, digits)
    labels = merge_pieces(labels)
    for territory in MANUAL_TERRITORIES:
        new = labels.max() + 1
        for row, col in territory:
            labels[row, col] = new
    ids = np.unique(labels)
    labels = np.searchsorted(ids, labels)
    pal = np.array([cells[labels == i].mean(0) for i in range(len(ids))])
    print(f"{len(pal)} territories in a {GRID}x{GRID} grid")
    return labels, pal


def join_cells(cells: np.ndarray, digits: np.ndarray) -> np.ndarray:
    """Connected areas of neighbouring cells whose colours are within JOIN_COLOR and whose digits are within
    JOIN_DIGITS.
    """
    h, w, _ = cells.shape
    labels = -np.ones((h, w), dtype=int)
    n = 0
    for sy in range(h):
        for sx in range(w):
            if labels[sy, sx] >= 0:
                continue
            labels[sy, sx] = n
            queue = deque([(sy, sx)])
            while queue:
                y, x = queue.popleft()
                for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if (0 <= ny < h and 0 <= nx < w and labels[ny, nx] < 0
                            and np.linalg.norm(cells[ny, nx] - cells[y, x]) <= JOIN_COLOR
                            and np.abs(digits[ny, nx] - digits[y, x]).mean() <= JOIN_DIGITS):
                        labels[ny, nx] = n
                        queue.append((ny, nx))
            n += 1
    return labels


def merge_pieces(labels: np.ndarray) -> np.ndarray:
    """Merges every area of fewer than PIECE_CELLS cells into the neighbour it shares the most border with: markers
    printed inside a territory, and blurred edge cells.
    """
    labels = labels.copy()
    h, w = labels.shape
    while True:
        ids, counts = np.unique(labels, return_counts=True)
        small = [(c, i) for i, c in zip(ids, counts) if c < PIECE_CELLS]
        if not small:
            return labels
        for _, i in sorted(small):
            if (labels == i).sum() >= PIECE_CELLS:
                continue
            border = Counter()
            for y, x in zip(*np.where(labels == i)):
                for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if 0 <= ny < h and 0 <= nx < w and labels[ny, nx] != i:
                        border[labels[ny, nx]] += 1
            if border:
                labels[labels == i] = border.most_common(1)[0][0]
                break
        else:
            return labels


def absorb_specks(labels: np.ndarray) -> np.ndarray:
    """Merges every connected area of SPECK_CELLS cells or fewer into the label it borders most."""
    labels = labels.copy()
    h, w = labels.shape
    seen = np.zeros((h, w), dtype=bool)
    for sy in range(h):
        for sx in range(w):
            if seen[sy, sx]:
                continue
            area, queue, around = [], deque([(sy, sx)]), Counter()
            seen[sy, sx] = True
            while queue:
                y, x = queue.popleft()
                area.append((y, x))
                for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if not (0 <= ny < h and 0 <= nx < w):
                        continue
                    if labels[ny, nx] == labels[sy, sx]:
                        if not seen[ny, nx]:
                            seen[ny, nx] = True
                            queue.append((ny, nx))
                    else:
                        around[labels[ny, nx]] += 1
            if len(area) <= SPECK_CELLS and around:
                for y, x in area:
                    labels[y, x] = around.most_common(1)[0][0]
    return labels


def region_layer(labels: np.ndarray, size: int, line_radius: int) -> Image.Image:
    lab = np.asarray(Image.fromarray(labels.astype(np.uint16)).resize((size, size), Image.NEAREST))
    layer = np.zeros((size, size, 4), dtype=np.uint8)
    layer[:] = NEUTRAL_FILL

    # a corner's territory is whichever label owns that corner's outermost pixel
    probes = {(0, 0): (0, 0), (0, 1): (0, size - 1), (1, 0): (size - 1, 0), (1, 1): (size - 1, size - 1)}  # (y, x)
    for quad, (y, x) in probes.items():
        layer[lab == lab[y, x]] = (*CORNERS[quad], 255)

    edge = np.zeros((size, size), dtype=bool)
    edge[:, :-1] |= lab[:, :-1] != lab[:, 1:]
    edge[:-1, :] |= lab[:-1, :] != lab[1:, :]
    mask = Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * line_radius + 1))
    layer[np.asarray(mask) > 0] = BORDER_COLOR
    return Image.fromarray(layer, "RGBA")


def main() -> None:
    out_size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else OUT_SIZE
    side = out_size * SCALE  # render size
    k = out_size / OUT_SIZE  # line-width factor
    out_path = MAP_DIR / ("mgm_map_rebuilt.png" if out_size == OUT_SIZE else f"mgm_map_rebuilt_{out_size}.png")

    labels, pal = territory_labels()
    labels = absorb_specks(labels)
    print(f"{len(np.unique(labels))} territories after merging markers")
    if "--debug" in sys.argv:
        Image.fromarray(pal[labels].astype(np.uint8)).resize((480, 480), Image.NEAREST).save(MAP_DIR / "mgm_map_labels.png")

    out = build_background(side).convert("RGBA")
    play = round(PLAY_SIZE * side)
    pos = (round(PLAY_LEFT * side), round(PLAY_TOP * side))
    out.alpha_composite(region_layer(labels, play, max(1, round((BORDER_WIDTH * side - 1) / 2))), pos)
    draw = ImageDraw.Draw(out)  # double frame around the play area, like the original map
    for gap, width in ((0, 3 * SCALE * k), (7 * SCALE * k, 2 * SCALE * k)):
        gap, width = round(gap), round(width)
        draw.rectangle((pos[0] - gap, pos[1] - gap, pos[0] + play + gap - 1, pos[1] + play + gap - 1), outline=BORDER_COLOR, width=width)
    out.resize((out_size, out_size), Image.LANCZOS).convert("RGB").save(out_path)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
