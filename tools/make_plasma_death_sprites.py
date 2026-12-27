"""Build the six-frame ordinary plasma impact set (PLSE) from the owner sheet.

`graphics/plasma-death.1.jpeg` is a 6x2 sheet.  The top row is the rejected
side-on projectile/plume perspective; the bottom row is the radial impact
burst we use.  Its six cells are read left-to-right as PLSE A-F.

Frames are 80x80 with the sprite centre at (40,40), scaled from the bottom-row
cells' 224x224 effect area.  The outer 7% of each cell is faded to black to
avoid a hard cell edge.  FastPlasmaBall's Death state switches to additive
blending so the black background drops out and the sheet glow survives.

Usage:
    python tools/make_plasma_death_sprites.py
"""
import os
import struct
import zlib

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
SHEET = os.path.join(ROOT, "graphics", "plasma-death.1.jpeg")
LETTERS = "ABCDEF"
COLUMNS = 6
ROWS = 2
SIZE = 80
OFFSET = (SIZE // 2, SIZE // 2)
ALPHA_THRESHOLD = 8
FADE_START = 0.93
# Bottom-row cells are 224x378; this square holds every burst with a common
# scale and keeps the expand/collapse size changes intact.
CROP_LEFT = 0
CROP_TOP = 4
CROP_SIZE = 224


def chunk(typ, data):
    return struct.pack(">i", len(data)) + typ + data + struct.pack(
        ">I", zlib.crc32(typ + data) & 0xFFFFFFFF
    )


def save(im, path, offset):
    im.save(path)
    data = open(path, "rb").read()
    out = bytearray(data[:8])
    pos = 8
    while pos < len(data):
        ln = struct.unpack(">i", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        out += data[pos:pos + 12 + ln]
        if typ == b"IHDR":
            out += chunk(b"grAb", struct.pack(">ii", offset[0], offset[1]))
        pos += 12 + ln
    open(path, "wb").write(out)


def verify(path):
    im = Image.open(path)
    im.load()
    data = open(path, "rb").read()
    pos, offset = 8, None
    while pos < len(data):
        ln = struct.unpack(">i", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        if typ == b"grAb":
            offset = struct.unpack(">ii", data[pos + 8:pos + 16])
        pos += 12 + ln
    return im.size, offset


def main():
    sheet = Image.open(SHEET).convert("RGB")
    cell_w = sheet.width // COLUMNS
    cell_h = sheet.height // ROWS
    if sheet.width % COLUMNS or sheet.height % ROWS:
        raise SystemExit("plasma-death.1.jpeg is not an even 6x2 grid")

    yy, xx = np.mgrid[0:CROP_SIZE, 0:CROP_SIZE].astype(np.float32)
    radius = np.sqrt(
        (xx - (CROP_SIZE - 1) / 2.0) ** 2
        + (yy - (CROP_SIZE - 1) / 2.0) ** 2
    )
    rho = radius / (CROP_SIZE / 2.0)
    fade = np.clip((1.0 - rho) / (1.0 - FADE_START), 0.0, 1.0)
    fade = fade * fade * (3.0 - 2.0 * fade)

    for index, letter in enumerate(LETTERS):
        cell = sheet.crop(
            (index * cell_w, cell_h, (index + 1) * cell_w, 2 * cell_h)
        )
        burst = cell.crop(
            (CROP_LEFT, CROP_TOP, CROP_LEFT + CROP_SIZE, CROP_TOP + CROP_SIZE)
        )
        arr = np.asarray(burst).astype(np.float32)
        arr *= fade[:, :, None]
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        small = Image.fromarray(arr).resize((SIZE, SIZE), Image.LANCZOS)
        rgb = np.asarray(small).copy()
        alpha = (rgb.max(axis=2) > ALPHA_THRESHOLD).astype(np.uint8) * 255
        rgb[alpha == 0] = 0
        frame = Image.fromarray(np.dstack((rgb, alpha)), "RGBA")
        path = os.path.join(SPRITES, "PLSE%s0.png" % letter)
        save(frame, path, OFFSET)
        size, offset = verify(path)
        print("PLSE%s  0  %dx%d  offset=%s" % (
            letter, size[0], size[1], offset))
    print("done")


if __name__ == "__main__":
    main()
