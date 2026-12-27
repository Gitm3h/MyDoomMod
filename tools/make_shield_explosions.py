"""Build the shield blast and ground-rush explosion sprites from owner sheets.

`graphics/shield-blast.jpeg` is the 5x2 sheet for the full sphere blast;
`graphics/shield-rush.jpeg` is the 5x2 sheet for the ground rush.  Cells are
read row-major as ten 160x160 frames (A-J).  The blast set (PLSB) is the full
blast sheet; the rush set (PLSG) is the rush sheet with the lower half masked
away so its flat base sits at the ground detonation.  Each cell's outer 7%
radius is faded to black to remove straight cell-edge glow before downscaling.

The actors render with additive blending, so the black background contributes
nothing and the sheet's orange glow comes through.

Usage:
    python tools/make_shield_explosions.py
"""
import os
import struct
import zlib

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
BLAST_SHEET = os.path.join(ROOT, "graphics", "shield-blast.jpeg")
RUSH_SHEET = os.path.join(ROOT, "graphics", "shield-rush.jpeg")
LETTERS = "ABCDEFGHIJ"
ROWS = 2
COLUMNS = 5
SIZE = 160
CONTENT = 144
INSET = (SIZE - CONTENT) // 2
ALPHA_THRESHOLD = 8
FADE_START = 0.93
OFFSET = (SIZE // 2, SIZE // 2)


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


def frames_from_sheet(sheet_path):
    sheet = Image.open(sheet_path).convert("RGB")
    cell_w = sheet.width // COLUMNS
    cell_h = sheet.height // ROWS
    if sheet.width % COLUMNS or sheet.height % ROWS:
        raise SystemExit("%s is not an even 5x2 grid" % os.path.basename(sheet_path))
    yy, xx = np.mgrid[0:cell_h, 0:cell_w].astype(np.float32)
    radius = np.sqrt(
        (xx - (cell_w - 1) / 2.0) ** 2 + (yy - (cell_h - 1) / 2.0) ** 2
    )
    rho = radius / (min(cell_w, cell_h) / 2.0)
    fade = np.clip((1.0 - rho) / (1.0 - FADE_START), 0.0, 1.0)
    fade = fade * fade * (3.0 - 2.0 * fade)

    frames = []
    for i, _letter in enumerate(LETTERS):
        row, col = divmod(i, COLUMNS)
        cell = np.asarray(
            sheet.crop((col * cell_w, row * cell_h,
                        (col + 1) * cell_w, (row + 1) * cell_h))
        ).astype(np.float32)
        cell *= fade[:, :, None]
        small = Image.fromarray(
            np.clip(cell, 0, 255).astype(np.uint8)
        ).resize((CONTENT, CONTENT), Image.LANCZOS)
        arr = np.asarray(small).astype(np.uint8)
        rgb = arr[:, :, :3].copy()
        alpha = (rgb.max(axis=2) > ALPHA_THRESHOLD).astype(np.uint8) * 255
        rgb[alpha == 0] = 0
        frame = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        frame.alpha_composite(
            Image.fromarray(np.dstack((rgb, alpha)), "RGBA"),
            (INSET, INSET),
        )
        frames.append(frame)
    return frames


def main():
    jobs = (
        (False, "PLSB", BLAST_SHEET),
        (True, "PLSG", RUSH_SHEET),
    )
    for hemisphere, prefix, sheet_path in jobs:
        frames = frames_from_sheet(sheet_path)
        for index, letter in enumerate(LETTERS):
            frame = frames[index]
            if hemisphere:
                frame = frame.copy()
                arr = np.asarray(frame).copy()
                arr[SIZE // 2:, :, 3] = 0
                frame = Image.fromarray(arr, "RGBA")
            path = os.path.join(SPRITES, "%s%s0.png" % (prefix, letter))
            save(frame, path, OFFSET)
            size, offset = verify(path)
            print("%-5s %2s  %dx%d  offset=%s" % (
                prefix + letter, "0", size[0], size[1], offset))
    print("done")


if __name__ == "__main__":
    main()
