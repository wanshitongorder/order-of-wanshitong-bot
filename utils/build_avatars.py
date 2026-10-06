"""
Renders frame x portrait combinations into assets/images/avatars/<frame>__<portrait>.png. The bot builds only the ones
it needs, when it needs them (build_one / ensure_composite); a frame's opening is found once and kept in memory, which
is most of the cost of a composite. Bulk build: python utils/build_avatars.py [--force]
"""
from __future__ import annotations

import logging
import sys
import threading
import time
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

IMAGES = Path(__file__).resolve().parent.parent / "assets" / "images"
FRAME_DIR = IMAGES / "frames"
PORTRAIT_DIR = IMAGES / "portraits"
OUT_DIR = IMAGES / "avatars"

logger = logging.getLogger("wan-shi-tong-bot.build_avatars")

CANVAS = 256  # output size; frames of another size are rendered at their own size, then scaled to this
WALL_ALPHA = 128  # frame pixels at least this opaque count as the ring
TUCK = 4  # px the portrait extends under the ring, so no gap shows at the inner edge


def frame_opening(frame: Image.Image) -> tuple[Image.Image, tuple[int, int, int, int]]:
    """Mask (L) of the area the ring encloses, grown by TUCK px, and its bounding box."""
    walls = frame.getchannel("A").point(lambda v: 0 if v >= WALL_ALPHA else 255)  # 255 = open
    ImageDraw.floodfill(walls, (frame.width // 2, frame.height // 2), 128)
    hole = walls.point(lambda v: 255 if v == 128 else 0)
    bbox = hole.getbbox()
    if bbox is None or bbox[0] == 0 or bbox[1] == 0 or bbox[2] == frame.width or bbox[3] == frame.height:
        raise ValueError("frame has no closed opening")
    return hole.filter(ImageFilter.MaxFilter(2 * TUCK + 1)), bbox


def portrait_layer(path: Path, frame: Image.Image, opening=None) -> Image.Image:
    """The portrait scaled to cover the frame's opening and clipped to it (plus TUCK). `opening` caches
    frame_opening(frame).
    """
    hole, (x0, y0, x1, y1) = opening or frame_opening(frame)
    size = max(x1 - x0, y1 - y0) + 2 * TUCK
    portrait = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
    layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    layer.paste(portrait, ((x0 + x1 - size) // 2, (y0 + y1 - size) // 2))
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), hole))
    return layer


def compose(frame: Image.Image, portrait: Image.Image) -> Image.Image:
    out = Image.alpha_composite(portrait, frame)
    return out if out.size == (CANVAS, CANVAS) else out.resize((CANVAS, CANVAS), Image.LANCZOS)


_frame_cache: dict[str, tuple[Image.Image, tuple]] = {}  # frame stem -> (image, frame_opening result)


def _frame(stem: str) -> tuple[Image.Image, tuple]:
    if stem not in _frame_cache:
        image = Image.open(FRAME_DIR / f"{stem}.png").convert("RGBA")
        _frame_cache[stem] = (image, frame_opening(image))
    return _frame_cache[stem]


def composite_file(frame_stem: str, portrait_stem: str) -> Path:
    return OUT_DIR / f"{frame_stem}__{portrait_stem}.png"


def build_one(frame_stem: str, portrait_stem: str, force: bool = False) -> Path:
    """The composite file for this pair, rendered first if it isn't on disk. Blocking (a few ms to ~100 ms): call it
    from a thread.
    """
    out = composite_file(frame_stem, portrait_stem)
    if out.exists() and not force:
        return out
    started = time.perf_counter()
    frame, opening = _frame(frame_stem)
    image = compose(frame, portrait_layer(PORTRAIT_DIR / f"{portrait_stem}.png", frame, opening))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(f".{threading.get_ident()}.tmp")
    image.save(tmp, "PNG")
    tmp.replace(out)  # never leaves a half-written file behind
    logger.info("Built composite %s in %.0f ms", out.stem, (time.perf_counter() - started) * 1000)
    return out


def ensure_composite(path: Path) -> Path | None:
    """`path` (a file in OUT_DIR) if it exists or can be built from its name, else None. Blocking, like build_one."""
    if path.exists():
        return path
    frame_stem, sep, portrait_stem = path.stem.partition("__")
    if not sep or not (FRAME_DIR / f"{frame_stem}.png").exists() or not (PORTRAIT_DIR / f"{portrait_stem}.png").exists():
        return None
    return build_one(frame_stem, portrait_stem)


def build_all(force: bool = False) -> tuple[int, int]:
    """Render every missing frame x portrait composite. Returns (saved, skipped)."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frames = {p.stem: Image.open(p).convert("RGBA") for p in sorted(FRAME_DIR.glob("*.png"))}
    openings = {stem: frame_opening(frame) for stem, frame in frames.items()}
    saved = skipped = 0
    for portrait_path in sorted(PORTRAIT_DIR.glob("*.png")):
        for frame_stem, frame in frames.items():
            out = OUT_DIR / f"{frame_stem}__{portrait_path.stem}.png"
            if out.exists() and not force:
                skipped += 1
                continue
            compose(frame, portrait_layer(portrait_path, frame, openings[frame_stem])).save(out)
            saved += 1
    return saved, skipped


def main() -> None:
    saved, skipped = build_all(force="--force" in sys.argv)
    print(f"saved {saved}, skipped {skipped} -> {OUT_DIR}")


if __name__ == "__main__":
    main()
