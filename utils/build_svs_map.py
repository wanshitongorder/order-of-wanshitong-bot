"""
Rebuilds the SvS battlefield map: draws the territory borders and the gates from svs_0908_resize.png onto the game's own
parchment map (svs_full_map.png), whose walls are already part of the art. Writes into assets/images/events/svs/.
Run: python -m utils.build_svs_map [--size N ...] [--debug]   (default sizes 1000 and 2048, written as
svs_map_rebuilt_<N>.png; 3072 is the native size; --debug also writes svs_map_cells.png, the cells as read)

Hand corrections live in svs_edits.json (borders to add or remove, gates to add, all in grid coordinates). They come
from a marked-up copy of the output: python -m utils.build_svs_map --markup FILE reads the coloured marks in FILE (red =
add a border, green = remove one, blue box = gates) against the current svs_map_rebuilt.png, snaps them to the nearest
grid lines and merges them into svs_edits.json. Mark up the latest output, then rebuild.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

MAP_DIR = Path(__file__).resolve().parent.parent / "assets" / "images" / "events" / "svs"
TERRITORY = MAP_DIR / "svs_0908_resize.png"
BASE = MAP_DIR / "svs_full_map.png"
OUT = MAP_DIR / "svs_map_rebuilt.png"  # the native-size map, the one marked-up copies are drawn on
NATIVE = 3072  # px side of svs_full_map.png; PLAY and the line widths below are for this size
SIZES = (1000, 2048)  # sizes written by default, as svs_map_rebuilt_<N>.png
EDITS = MAP_DIR / "svs_edits.json"

GRID = 120  # the territory map is a GRID x GRID cell grid filling the whole image
# Where that grid sits on svs_full_map.png (left, top, right, bottom in px), fitted against the drawn walls
PLAY = (329, 344, 2752, 2747)
SCALE = 2  # lines are drawn at SCALE x, then downscaled for smooth edges

EDGE_INSET = 3  # px skipped at both ends of a cell edge (the corners belong to the crossing line)
EDGE_BAND = 2  # px either side of a cell edge searched for the gray border line
EDGE_COVER = 0.6  # share of an edge's length that must be gray to count as a border
GATE_COVER = 0.45  # share of a cell's pixels that must be coloured to count as a gate or a wall
MIN_BORDER = 4  # border pieces shorter than this many edges are noise
MARK_RUN = 0.55  # share of a cell edge a hand-drawn mark must run along to count (marks drift off the grid by a few px)
MARK_BAND = 0.4  # how far from a grid line, in cells, a mark can sit and still snap to it
GATE_REACH = 2  # a gate has a wall cell within this many cells, or it is a stray building fragment

BORDER_WIDTH = 4.0  # border line width in output px
BORDER_COLOR = (74, 46, 22, 235)
GATE_FILL = (214, 74, 52, 235)
GATE_LINE = (60, 22, 12, 255)
GATE_GROW = 2.0  # px a gate cell is drawn beyond its cell, so neighbouring gate cells join up


def classify(img: np.ndarray, pitch: float) -> tuple[np.ndarray, np.ndarray]:
    """(wall, gate) boolean GRID x GRID arrays: blue wall cells, and coloured pass cells (not red buildings)."""
    r, g, b = (img[..., i].astype(int) for i in range(3))
    chroma = img.max(2).astype(int) - img.min(2).astype(int)
    blue = (b > 180) & (r < 70) & (g < 130)
    red = (r > 150) & (g < 90) & (b < 90)
    coloured = (chroma > 14) & ~blue & ~red & ~((b > r + 30) & (b > g + 30) & (g > r))  # last: the pale label boxes
    wall = np.zeros((GRID, GRID), dtype=bool)
    gate = np.zeros((GRID, GRID), dtype=bool)
    near_red = np.zeros((GRID, GRID), dtype=bool)
    for row in range(GRID):
        for col in range(GRID):
            y0, y1 = round(row * pitch) + 2, round((row + 1) * pitch) - 2
            x0, x1 = round(col * pitch) + 2, round((col + 1) * pitch) - 2
            wall[row, col] = blue[y0:y1, x0:x1].mean() > GATE_COVER
            gate[row, col] = coloured[y0:y1, x0:x1].mean() > GATE_COVER
            near_red[row, col] = red[y0:y1, x0:x1].mean() > 0.1
    # a building's label box is coloured too, but sits inside red cells; a gate never does
    around = np.zeros_like(near_red)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            around |= np.roll(np.roll(near_red, dy, 0), dx, 1)
    gate &= ~around & ~wall
    reach = np.zeros_like(wall)
    for dy in range(-GATE_REACH, GATE_REACH + 1):
        for dx in range(-GATE_REACH, GATE_REACH + 1):
            reach |= np.roll(np.roll(wall, dy, 0), dx, 1)
    return wall, gate & reach


def border_edges(img: np.ndarray, pitch: float) -> tuple[np.ndarray, np.ndarray]:
    """(vert, horiz) territory border edges on the cell grid.

    vert[r, c] is the edge between cells (r, c - 1) and (r, c), horiz[r, c] the one between (r - 1, c) and (r, c).
    An edge is a border when enough of its length holds a gray (R = G = B) pixel.
    """
    r, g, b = (img[..., i].astype(int) for i in range(3))
    gray = (np.abs(r - g) < 10) & (np.abs(g - b) < 10) & (r > 100)
    vert = np.zeros((GRID, GRID + 1), dtype=bool)
    horiz = np.zeros((GRID + 1, GRID), dtype=bool)
    size = img.shape[0]
    for k in range(1, GRID):
        pos = round(k * pitch)
        lo, hi = max(0, pos - EDGE_BAND), min(size, pos + EDGE_BAND + 1)
        for j in range(GRID):
            a, z = round(j * pitch) + EDGE_INSET, round((j + 1) * pitch) - EDGE_INSET
            vert[j, k] = gray[a:z, lo:hi].any(1).mean() >= EDGE_COVER
            horiz[k, j] = gray[lo:hi, a:z].any(0).mean() >= EDGE_COVER
    return drop_dashes(vert, horiz)


def block_edges(vert: np.ndarray, horiz: np.ndarray, blocked: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Drops the edges touching a wall or gate cell."""
    vert, horiz = vert.copy(), horiz.copy()
    vert[:, 1:GRID] &= ~(blocked[:, :-1] | blocked[:, 1:])
    horiz[1:GRID, :] &= ~(blocked[:-1, :] | blocked[1:, :])
    return vert, horiz


def drop_dashes(vert: np.ndarray, horiz: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Removes border pieces of fewer than MIN_BORDER edges: the dotted artifacts of the source image, not borders."""
    # an edge joins two grid corners (y, x); vert[r, c] runs (r, c)-(r+1, c), horiz[r, c] runs (r, c)-(r, c+1)
    edges = [((r, c), (r + 1, c), "v", r, c) for r, c in zip(*np.where(vert))]
    edges += [((r, c), (r, c + 1), "h", r, c) for r, c in zip(*np.where(horiz))]
    parent: dict[tuple[int, int], tuple[int, int]] = {}

    def find(p):
        parent.setdefault(p, p)
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    for a, b, *_ in edges:
        parent[find(a)] = find(b)
    size: dict[tuple[int, int], int] = {}
    for a, _, *_ in edges:
        size[find(a)] = size.get(find(a), 0) + 1
    vert, horiz = vert.copy(), horiz.copy()
    for a, _, kind, r, c in edges:
        if size[find(a)] < MIN_BORDER:
            (vert if kind == "v" else horiz)[r, c] = False
    return vert, horiz


def render(vert: np.ndarray, horiz: np.ndarray, gate: np.ndarray, k: float) -> tuple[Image.Image, tuple[int, int]]:
    """(transparent layer holding the borders and the gates, its top-left corner) for a map k times the native size."""
    left, top, right, bottom = (round(v * k) for v in PLAY)
    w, h = right - left, bottom - top
    sx, sy = w * SCALE / GRID, h * SCALE / GRID
    layer = Image.new("RGBA", (w * SCALE, h * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    width = round(max(1.5, BORDER_WIDTH * k) * SCALE)  # thin maps keep a readable line
    for row, col in zip(*np.where(vert)):
        draw.line((col * sx, row * sy, col * sx, (row + 1) * sy), fill=BORDER_COLOR, width=width)
    for row, col in zip(*np.where(horiz)):
        draw.line((col * sx, row * sy, (col + 1) * sx, row * sy), fill=BORDER_COLOR, width=width)
    pad = max(0.7, GATE_GROW * k) * SCALE
    for row, col in zip(*np.where(gate)):
        box = (col * sx - pad, row * sy - pad, (col + 1) * sx + pad, (row + 1) * sy + pad)
        draw.rectangle(box, fill=GATE_FILL, outline=GATE_LINE, width=max(1, round(SCALE * k * 1.5)))
    return layer.resize((w, h), Image.LANCZOS), (left, top)


def grid_state() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(wall, gate, vert, horiz): the cells and border edges of the finished map, hand corrections included."""
    img = np.asarray(Image.open(TERRITORY).convert("RGB"))
    pitch = img.shape[0] / GRID
    wall, gate = classify(img, pitch)
    vert, horiz = border_edges(img, pitch)
    apply_edits(vert, horiz, gate, load_edits())
    vert, horiz = block_edges(vert, horiz, wall | gate)
    return wall, gate, vert, horiz


def build(size: int, state: tuple | None = None) -> Image.Image:
    """The finished map at size x size px (RGBA): the parchment with the borders and gates drawn on."""
    _, gate, vert, horiz = state or grid_state()
    out = Image.open(BASE).convert("RGBA")
    if size != out.width:
        out = out.resize((size, size), Image.LANCZOS)
    # the red gate cells are drawn only on the native map (the base of hand-marked copies); the smaller maps the website
    # and the previews use leave them out, since the planner draws the gates and bridges itself
    layer, pos = render(vert, horiz, gate if size == NATIVE else np.zeros_like(gate), size / NATIVE)
    out.alpha_composite(layer, pos)
    return out


def out_path(size: int) -> Path:
    return OUT if size == NATIVE else MAP_DIR / f"svs_map_rebuilt_{size}.png"


def load_edits() -> dict:
    """The hand corrections: {"add": [[kind, row, col]], "remove": [[kind, row, col]], "gates": [[row, col]], "slivers": [region id]},
    kind "v" or "h" as in border_edges; slivers are the numbered regions that are no territory and are left out.
    """
    data = json.loads(EDITS.read_text()) if EDITS.exists() else {}
    return {key: data.get(key, []) for key in ("add", "remove", "gates", "slivers")}


def apply_edits(vert: np.ndarray, horiz: np.ndarray, gate: np.ndarray, edits: dict) -> None:
    """Applies the hand corrections in place."""
    for key, value in (("add", True), ("remove", False)):
        for kind, row, col in edits[key]:
            (vert if kind == "v" else horiz)[row, col] = value
    for row, col in edits["gates"]:
        gate[row, col] = True


def longest_run(flags: np.ndarray) -> int:
    """Length of the longest run of True values."""
    best = cur = 0
    for flag in flags:
        cur = cur + 1 if flag else 0
        best = max(best, cur)
    return best


def snap_lines(mask: np.ndarray) -> tuple[set, set]:
    """Grid edges ({(row, col)} vertical, horizontal) that the hand-drawn strokes in mask run along."""
    left, top, right, bottom = PLAY
    px, py = (right - left) / GRID, (bottom - top) / GRID
    vert, horiz = set(), set()
    for k in range(GRID + 1):
        x = left + k * px
        xa, xb = max(0, round(x - MARK_BAND * px)), round(x + MARK_BAND * px) + 1
        y = top + k * py
        ya, yb = max(0, round(y - MARK_BAND * py)), round(y + MARK_BAND * py) + 1
        for j in range(GRID):
            y0, y1 = round(top + j * py), round(top + (j + 1) * py)
            x0, x1 = round(left + j * px), round(left + (j + 1) * px)
            if longest_run(mask[y0 - 1:y1 + 1, xa:xb].any(1)) >= MARK_RUN * py:
                vert.add((j, k))
            if longest_run(mask[ya:yb, x0 - 1:x1 + 1].any(0)) >= MARK_RUN * px:
                horiz.add((k, j))
    return vert, horiz


def import_markup(path: Path) -> None:
    """Reads the marks in a marked-up copy of svs_map_rebuilt.png and merges them into svs_edits.json."""
    marked = np.asarray(Image.open(path).convert("RGB")).astype(int)
    base = np.asarray(Image.open(OUT).convert("RGB")).astype(int)
    changed = np.abs(marked - base).sum(2) > 60
    r, g, b = marked[..., 0], marked[..., 1], marked[..., 2]
    red = changed & (r > 200) & (g < 70) & (b < 70)
    green = changed & (g > 150) & (r < 90) & (b < 120)
    blue = changed & (b > 150) & (r < 120) & (g < 120)

    edits = load_edits()
    seen = {key: {tuple(e) for e in edits[key]} for key in ("add", "remove")}
    for key, mask in (("add", red), ("remove", green)):
        vert, horiz = snap_lines(mask)
        for kind, edges in (("v", vert), ("h", horiz)):
            for row, col in sorted(edges):
                seen[key].add((kind, row, col))
    edits["add"] = sorted(seen["add"])
    edits["remove"] = sorted(seen["remove"])

    left, top, right, bottom = PLAY
    px, py = (right - left) / GRID, (bottom - top) / GRID
    gates = {tuple(e) for e in edits["gates"]}
    for x0, y0, x1, y1 in mark_boxes(blue):  # a gate cell is one whose centre lies inside a blue outline
        for row in range(GRID):
            for col in range(GRID):
                cy, cx = top + (row + 0.5) * py, left + (col + 0.5) * px
                if x0 + 4 <= cx <= x1 - 4 and y0 + 4 <= cy <= y1 - 4:  # the boxes are padded by the pool
                    gates.add((row, col))
    edits["gates"] = sorted(gates)
    EDITS.write_text(json.dumps(edits))
    print(f"edits: {len(edits['add'])} borders to add, {len(edits['remove'])} to remove, {len(edits['gates'])} gates")


def mark_boxes(mask: np.ndarray, pool: int = 4) -> list[tuple[int, int, int, int]]:
    """Bounding boxes (x0, y0, x1, y1 in px) of the separate marks in mask; strokes within a pool of each other join."""
    h, w = (mask.shape[0] // pool) * pool, (mask.shape[1] // pool) * pool
    small = mask[:h, :w].reshape(h // pool, pool, w // pool, pool).any((1, 3))
    grown = small.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        grown |= np.roll(small, (dy, dx), (0, 1))
    seen = np.zeros_like(grown)
    boxes = []
    for sy, sx in zip(*np.where(small)):
        if seen[sy, sx]:
            continue
        queue, ys, xs = [(sy, sx)], [], []
        seen[sy, sx] = True
        while queue:
            y, x = queue.pop()
            ys.append(y)
            xs.append(x)
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= ny < grown.shape[0] and 0 <= nx < grown.shape[1] and grown[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    queue.append((ny, nx))
        if len(xs) > 3:
            boxes.append((min(xs) * pool, min(ys) * pool, (max(xs) + 1) * pool, (max(ys) + 1) * pool))
    return boxes


def main() -> None:
    if "--markup" in sys.argv:
        import_markup(Path(sys.argv[sys.argv.index("--markup") + 1]))
        return
    sizes = [int(sys.argv[i + 1]) for i, arg in enumerate(sys.argv) if arg == "--size"] or list(SIZES)
    state = grid_state()
    wall, gate, vert, horiz = state
    print(f"{wall.sum()} wall cells, {gate.sum()} gate cells, {vert.sum() + horiz.sum()} border edges")

    if "--debug" in sys.argv:
        cells = np.zeros((GRID, GRID, 3), dtype=np.uint8)
        cells[wall] = (0, 64, 255)
        cells[gate] = (255, 200, 0)
        Image.fromarray(cells).resize((GRID * 8, GRID * 8), Image.NEAREST).save(MAP_DIR / "svs_map_cells.png")

    for size in sizes:
        build(size, state).convert("RGB").save(out_path(size))
        print(f"wrote {out_path(size)}")


if __name__ == "__main__":
    main()
