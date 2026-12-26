"""Render a comparison sheet of translated plasma sprites (additive blend simulated).

Usage:
    python tools/preview.py [path/to/Doom2.wad]

Writes graphics/source/preview.png. Sprite indices and the palette come from the
IWAD, so the sheet always matches the game you actually play.
"""
import os
import sys

import wad
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WAD = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\M3h\Desktop\Wads\Doom2.wad"

if not os.path.exists(WAD):
    sys.exit(f"IWAD not found: {WAD}\nPass it as the first argument: python tools/preview.py <Doom2.wad>")

w = wad.Wad(WAD)
pal = w.palette(0)

CANDS = [
    ("A: blue -> fire (208-223)", [(192, 207, 208)]),
    ("B: A + warm rim", [(192, 207, 208), (240, 247, 232)]),
    ("C: blue -> red", [(192, 199, 176), (200, 207, 232), (240, 247, 232)]),
]

FRAMES = ["PLSSA0", "PLSSB0", "PLSEA0", "PLSEB0"]
SCALE = 8
BG = (38, 38, 46)
ALPHA = 0.75
CELL = 360
PAD = 12


def translate(idx, mapping):
    for lo, hi, dst in mapping:
        if idx is not None and lo <= idx <= hi:
            return dst + (idx - lo)
    return idx


def render(name, mapping):
    ww, hh, left, top, px = w.patch(name)
    out = Image.new("RGB", (ww * SCALE, hh * SCALE), BG)
    o = out.load()
    for y in range(hh):
        for x in range(ww):
            i = px[y][x]
            if i is None:
                continue
            r, g, b = pal[translate(i, mapping)]
            rgb = tuple(min(255, int(c * ALPHA + base)) for c, base in ((r, BG[0]), (g, BG[1]), (b, BG[2])))
            for dy in range(SCALE):
                for dx in range(SCALE):
                    o[x * SCALE + dx, y * SCALE + dy] = rgb
    return out.resize((CELL, CELL), Image.NEAREST)


def load_font(size):
    for p in [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


font = load_font(15)
small = load_font(13)

cols = ["original"] + [c[0] for c in CANDS]
rows = ["spawn A", "spawn B", "death A", "death B"]
sheet = Image.new("RGB", (PAD + 90 + len(cols) * (CELL + PAD), PAD + 26 + len(rows) * (CELL + PAD)), (12, 12, 15))
d = ImageDraw.Draw(sheet)

for c, h in enumerate(cols):
    d.text((PAD + 90 + c * (CELL + PAD) + 4, 4), h, fill=(240, 240, 240), font=font)

for r, frame in enumerate(FRAMES):
    y = PAD + 26 + r * (CELL + PAD)
    d.text((PAD, y + CELL // 2), rows[r], fill=(200, 200, 200), font=font)
    d.text((PAD, y + CELL // 2 + 18), frame, fill=(120, 120, 130), font=small)
    for c, (_, mapping) in enumerate([("original", [])] + CANDS):
        x = PAD + 90 + c * (CELL + PAD)
        sheet.paste(render(frame, mapping), (x, y))
        d.rectangle([x - 1, y - 1, x + CELL, y + CELL], outline=(60, 60, 70))

out_path = os.path.join(ROOT, "graphics", "source", "preview.png")
sheet.save(out_path)
print("wrote", out_path, sheet.size)
