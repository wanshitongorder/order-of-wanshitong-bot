"""
Cuts the SvS gate and bridge sprites out of the game's extracted texture atlas into assets/images/events/svs/
(building_gate_h.png, building_gate_v.png, building_bridge_h.png, building_bridge_v.png; the vertical bridge is its deck
sprite put between its two arch sprites). The game has no usable 3D model
for them (the extracted svs_world_*.glb files are scene stubs without meshes), but it draws each in a horizontal and a
vertical variant, which is what the planner needs.

Input: the extracted base_assets/Assets folder (Sprite/*.json and Texture2D/*.png). Run:
python -m utils.extract_svs_icons [ASSETS_DIR]
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps

DEFAULT_ASSETS = Path(r"C:\DATA\Realms Collide\Extract\base_assets\Assets")
OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "images" / "events" / "svs"
PAGE0 = "sactx-0-4096x4096-ASTC 12x12-SVS_building-01a835ec.png"
PAGE1 = "sactx-1-2048x4096-ASTC 12x12-SVS_building-01a835ec.png"
PAGES = {  # the atlas page each sprite is packed on (its texture path id in the sprite file picks the page)
    "svs_world_bridge_h": PAGE0,
    "svs_world_gate_h": PAGE0,
    "svs_world_gate_v": PAGE0,
}
DECK_OFFSET = (42, 155)  # px, where the vertical bridge's deck sits inside the arches sprite
CANVAS = (280, 300)  # px, the size of every other building icon


def undo_packing(img: Image.Image, settings: int) -> Image.Image:
    """Undoes the packing rotation Unity applied to the sprite in the atlas (bits 2-5 of the settings)."""
    mode = (settings >> 2) & 15
    if mode == 1:
        return ImageOps.mirror(img)
    if mode == 2:
        return ImageOps.flip(img)
    if mode == 3:
        return img.rotate(180)
    if mode == 4:
        return img.rotate(-90, expand=True)
    return img


def mesh_mask(sprite: dict, size: tuple[int, int]) -> Image.Image:
    """The sprite's tight mesh drawn into a mask of the sprite's own (unpacked) size; the pixels outside it belong to the
    sprites packed next to it. Vertex positions are in sprite units (stream 0, 3 floats each) and the mesh's bounding
    box is the sprite's rect."""
    vd = sprite["m_VertexData"]
    count = vd["m_VertexCount"]
    data = vd["m_Data"]
    raw = bytes.fromhex(data) if all(c in "0123456789abcdefABCDEF" for c in data[:16]) else base64.b64decode(data)
    pos = np.frombuffer(raw, dtype="<f4", count=count * 3).reshape(count, 3)
    idx_raw = sprite["m_IndexBuffer"]
    idx_bytes = bytes.fromhex(idx_raw) if all(c in "0123456789abcdefABCDEF" for c in idx_raw[:16]) else base64.b64decode(idx_raw)
    idx = np.frombuffer(idx_bytes, dtype="<u2")
    w, h = size
    ppu = sprite["m_UvTransform"]["m_X"]  # pixels per unit
    px = pos[:, 0] * ppu - (pos[:, 0] * ppu).min()
    py = pos[:, 1] * ppu - (pos[:, 1] * ppu).min()
    pts = [(float(x), h - float(y)) for x, y in zip(px, py)]  # the image origin is top-left, the sprite's bottom-left
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for i in range(0, len(idx) - 2, 3):
        draw.polygon([pts[idx[i]], pts[idx[i + 1]], pts[idx[i + 2]]], fill=255)
    return mask


def cut(assets: Path, name: str, page: str) -> Image.Image:
    """One sprite out of its atlas page, unrotated and masked to its own mesh."""
    sprite = json.loads((assets / "Sprite" / f"{name}.json").read_text(encoding="utf-8"))["m_RD"]
    atlas = Image.open(assets / "Texture2D" / page).convert("RGBA")
    r = sprite["m_TextureRect"]  # origin bottom-left
    box = (round(r["m_X"]), round(atlas.height - r["m_Y"] - r["m_Height"]), round(r["m_X"] + r["m_Width"]), round(atlas.height - r["m_Y"]))
    art = undo_packing(atlas.crop(box), sprite["m_SettingsRaw"])
    art.putalpha(ImageChops.multiply(art.getchannel("A"), mesh_mask(sprite, art.size)))
    return art


def vertical_bridge(assets: Path) -> Image.Image:
    """The deck (svs_world_bridge_v) between the two arches (svs_world_bridge_v_g). The game builds the bridge from these two
    sprites; the offsets are where they overlap best with the game's one-piece low-detail sprite (wi_svs_world_bridge_v)."""
    arches = cut(assets, "svs_world_bridge_v_g", PAGE0)
    deck = cut(assets, "svs_world_bridge_v", PAGE1)
    half = arches.height // 2
    back, front = arches.copy(), arches.copy()
    back.paste((0, 0, 0, 0), (0, half, arches.width, arches.height))  # the far arch goes behind the deck
    front.paste((0, 0, 0, 0), (0, 0, arches.width, half))  # the near arch in front of it
    out = Image.new("RGBA", arches.size, (0, 0, 0, 0))
    out.alpha_composite(back)
    out.alpha_composite(deck, DECK_OFFSET)
    out.alpha_composite(front)
    return out


def main() -> None:
    assets = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_ASSETS
    crops = {name: cut(assets, name, page) for name, page in PAGES.items()}
    crops["svs_world_bridge_v"] = vertical_bridge(assets)
    # one scale for all four, so a bridge and a gate keep their size relative to each other
    scale = min(CANVAS[0] / max(c.width for c in crops.values()), CANVAS[1] / max(c.height for c in crops.values()))
    for name, art in crops.items():
        art = art.resize((max(1, round(art.width * scale)), max(1, round(art.height * scale))), Image.LANCZOS)
        icon = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
        icon.alpha_composite(art, ((CANVAS[0] - art.width) // 2, (CANVAS[1] - art.height) // 2))
        out = OUT_DIR / f"building_{name.removeprefix('svs_world_')}.png"
        icon.save(out)
        print("wrote", out)


if __name__ == "__main__":
    main()
