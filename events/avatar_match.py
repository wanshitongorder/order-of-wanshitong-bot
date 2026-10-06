"""
Works out which frame + portrait each downloaded API avatar (assets/images/downloads/<id>.png) is made of and stores it
in avatar_matches. Two stages: the frame by its ring pixels, then the portrait by the area inside the ring; a result
only counts as 'matched' when the best candidate clearly beats the runner-up. Unmatched avatars are retried when
frames/portraits are added; alliance emblems are recorded with status 'alliance'. CLI (dry run, nothing stored): python
-m events.avatar_match [--save]
"""
from __future__ import annotations

import asyncio
import logging
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import database
from events.avatars import DOWNLOAD_DIR
from utils import build_avatars as ba

logger = logging.getLogger("wan-shi-tong-bot.avatar_match")

SIZE = 64  # every image is cropped to its alpha bbox and resized to SIZE x SIZE before comparing
GRAY = (128, 128, 128, 255)
SHIFT = 2  # px at SIZE; the API scales/crops slightly differently from our composites, so the best of all small shifts counts
BLUR = 1.0
EPS = 50.0  # keeps margin ratios sane when the best score is ~0
FRAME_MAX = 1500.0  # best ring error above this: the frame isn't one we have
FRAME_MARGIN = 1.3  # runner-up frame error / best frame error (similar frames, e.g. recolours, sit close together)
FRAME_MARGIN_CLEAR = 2.0  # below this the portrait must be clearly identified too
PORTRAIT_MARGIN = 1.25  # same for portraits (API images are small and blurry, so portrait scores are noisy)
PORTRAIT_MARGIN_CLEAR = 1.5


def asset_count() -> int:
    return len(list(ba.FRAME_DIR.glob("*.png"))) + len(list(ba.PORTRAIT_DIR.glob("*.png")))


def _crop(im: Image.Image, bbox=None) -> Image.Image:
    im = im.convert("RGBA")
    bbox = bbox or im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    return im.crop(bbox).resize((SIZE, SIZE), Image.LANCZOS)


def _flatten(im: Image.Image) -> np.ndarray:
    bg = Image.new("RGBA", im.size, GRAY)
    bg.alpha_composite(im)
    return np.asarray(bg.convert("RGB").filter(ImageFilter.GaussianBlur(BLUR)), dtype=np.float32)


def _shifted(arr: np.ndarray) -> list[np.ndarray]:
    return [np.roll(arr, (dy, dx), axis=(0, 1)) for dy in range(-SHIFT, SHIFT + 1) for dx in range(-SHIFT, SHIFT + 1)]


def _mask(im: Image.Image) -> np.ndarray:
    return np.asarray(im, dtype=np.float32) / 255


class Library:
    """Frames and portraits prepared for comparison; the per-frame portrait stacks are built on first use."""

    def __init__(self) -> None:
        self.portraits = {p.stem: p for p in sorted(ba.PORTRAIT_DIR.glob("*.png"))}
        self.frames: dict[str, dict] = {}
        for path in sorted(ba.FRAME_DIR.glob("*.png")):
            frame = Image.open(path).convert("RGBA")
            bbox = frame.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
            opening = ba.frame_opening(frame)
            small = _crop(frame, bbox)
            self.frames[path.stem] = {
                "image": frame, "bbox": bbox, "opening": opening, "stack": None,
                "rgb": _flatten(small),
                "ring": (_mask(small.getchannel("A")) > 0.9) & (_mask(opening[0].crop(bbox).resize((SIZE, SIZE), Image.LANCZOS)) < 0.5),
                "hole": _mask(opening[0].crop(bbox).resize((SIZE, SIZE), Image.LANCZOS)) > 0.9,
            }

    def portrait_stack(self, frame_stem: str) -> tuple[list[str], np.ndarray]:
        f = self.frames[frame_stem]
        if f["stack"] is None:
            stack = []
            for path in self.portraits.values():
                layer = ba.portrait_layer(path, f["image"], f["opening"])
                bg = Image.new("RGBA", f["image"].size, GRAY)
                bg.alpha_composite(layer)
                stack.append(np.asarray(bg.convert("RGB").crop(f["bbox"]).resize((SIZE, SIZE), Image.LANCZOS).filter(ImageFilter.GaussianBlur(BLUR)), dtype=np.float32))
            f["stack"] = np.stack(stack)
        return list(self.portraits), f["stack"]


def _ranked(errors: dict[str, float]) -> list[tuple[str, float]]:
    return sorted(errors.items(), key=lambda kv: kv[1])


def match_avatar(lib: Library, path: Path) -> dict:
    """Returns avatar_id, frame, portrait, score (full-composite error), status plus the margins used for the decision.
    """
    av = _crop(Image.open(path))
    av_rgb = _flatten(av)
    variants = _shifted(av_rgb)

    frame_scores = _ranked({k: min(float(((v - f["rgb"]) ** 2)[f["ring"]].mean()) for v in variants) for k, f in lib.frames.items()})
    frame, frame_err = frame_scores[0]
    frame_margin = (frame_scores[1][1] + EPS) / (frame_err + EPS)

    names, stack = lib.portrait_stack(frame)
    hole = lib.frames[frame]["hole"]
    errs = np.min([((stack - v) ** 2)[:, hole].mean(axis=(1, 2)) for v in variants], axis=0)
    portrait_scores = _ranked(dict(zip(names, errs.tolist())))
    portrait, portrait_err = portrait_scores[0]
    portrait_margin = (portrait_scores[1][1] + EPS) / (portrait_err + EPS)

    composite = ba.build_one(frame, portrait)  # only the one being verified, not every combination
    score = float(((_flatten(_crop(Image.open(composite))) - av_rgb) ** 2).mean())
    ok = (
        frame_err <= FRAME_MAX and frame_margin >= FRAME_MARGIN and portrait_margin >= PORTRAIT_MARGIN
        and (frame_margin >= FRAME_MARGIN_CLEAR or portrait_margin >= PORTRAIT_MARGIN_CLEAR)
    )
    return {
        "avatar_id": path.stem, "frame": frame, "portrait": portrait, "score": score, "status": "matched" if ok else "unmatched",
        "frame_err": frame_err, "frame_margin": frame_margin, "portrait_margin": portrait_margin,
    }


def _match_paths(paths: list[Path]) -> list[dict]:
    """Blocking: matches each avatar. Run in a thread."""
    lib = Library()
    count = asset_count()
    results = []
    for path in paths:
        try:
            results.append({**match_avatar(lib, path), "asset_count": count})
        except Exception:
            logger.exception("Matching avatar %s failed", path.stem)
    return results


async def match_new() -> int:
    """Match every downloaded avatar that has no stored result yet (or an 'unmatched' one older than the current
    frame/portrait set). Returns how many were stored.
    """
    states = await database.get_avatar_match_states()
    count = asset_count()
    # Alliance emblems (used by an alliance, never by a player) have no frame + portrait: record them as such, don't match them.
    emblems = await database.get_alliance_only_avatar_ids()
    new_emblems = [a for a in emblems if states.get(a, ("",))[0] != "alliance" and (DOWNLOAD_DIR / f"{a}.png").exists()]
    if new_emblems:
        await database.save_avatar_matches([
            {"avatar_id": a, "frame": None, "portrait": None, "score": None, "status": "alliance", "asset_count": count} for a in new_emblems
        ])
        logger.info("Marked %s alliance emblem(s)", len(new_emblems))
    todo = [
        p for p in sorted(DOWNLOAD_DIR.glob("*.png"))
        if p.stem not in emblems and (p.stem not in states or (states[p.stem][0] == "unmatched" and states[p.stem][1] < count))
    ]
    if not todo:
        return len(new_emblems)
    logger.info("Matching %s avatar(s)", len(todo))
    results = await asyncio.to_thread(_match_paths, todo)
    await database.save_avatar_matches(results)
    matched = sum(r["status"] == "matched" for r in results)
    logger.info("Matched %s of %s avatar(s)", matched, len(results))
    return len(results) + len(new_emblems)


def _cli() -> None:
    emblems = asyncio.run(database.get_alliance_only_avatar_ids())
    paths = [p for p in sorted(DOWNLOAD_DIR.glob("*.png")) if p.stem not in emblems]
    results = _match_paths(paths)
    matched = [r for r in results if r["status"] == "matched"]
    print(f"{len(matched)} matched, {len(results) - len(matched)} unmatched of {len(results)}")
    print("avatar_id         frame             portrait    score  fErr  fMargin pMargin status")
    for r in sorted(results, key=lambda r: (r["status"] == "matched", r["portrait_margin"])):
        print(f"{r['avatar_id']}  {r['frame']:<16}  {r['portrait']}  {r['score']:6.0f} {r['frame_err']:5.0f} {r['frame_margin']:7.1f} {r['portrait_margin']:7.2f} {r['status']}")
    if "--save" in sys.argv:
        asyncio.run(_save(results))


async def _save(results: list[dict]) -> None:
    await database.init_db()
    await database.save_avatar_matches(results)
    print(f"saved {len(results)} row(s) to {database.DB_PATH}")


if __name__ == "__main__":
    _cli()
