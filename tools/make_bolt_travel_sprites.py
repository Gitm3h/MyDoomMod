"""Build the three-frame in-flight plasma bolt sets from plasma-bolts.png.

`graphics/plasma-bolts.png` is a 3x3 RGBA sheet with transparency baked in.
Rows are colour variants and columns are the animation frames:

    row 0  PLSS  blue
    row 1  PLSH  heavy orange
    row 2  PLSR  parry red

    columns A, B, C are read left to right.

Each color row is analysed with an Otsu luminance split: dark pixels (below
that row's threshold) get their alpha multiplied by 0.40, while bright pixels
keep the sheet's alpha.  This keeps the bright core and rays opaque and lets
the dark mass show through.  After that, the red row is remapped through a warm
red ramp sampled from the owner's red-lightning reference: deep crimson in the
darks, saturated red through the midtones, orange in the hot rims and warm
white in the cores.  Cells are then resized to 27x27 (about 15% smaller than the
previous 32x32 set) and centred at grAb (13,13).  The in-flight bolts are
normal-blended at alpha 1.0 in ZScript.

Usage:
    python tools/make_bolt_travel_sprites.py
"""
import os
import struct
import zlib

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
SHEET = os.path.join(ROOT, "graphics", "plasma-bolts.png")
LETTERS = "ABC"
ROWS = 3
COLUMNS = 3
SIZE = 27
OFFSET = (SIZE // 2, SIZE // 2)
DARK_ALPHA = 0.40
VARIANTS = (
    ("PLSS", 0),
    ("PLSH", 1),
    ("PLSR", 2),
)
# Luma -> RGB ramp sampled from the red-lightning reference, excluding its
# black backdrop.  The top end is the warm white lightning core.
RED_RAMP = (
    (0.00, (78, 2, 9)),
    (0.10, (138, 7, 17)),
    (0.20, (185, 27, 34)),
    (0.30, (201, 59, 53)),
    (0.40, (218, 87, 69)),
    (0.50, (231, 116, 92)),
    (0.60, (242, 146, 119)),
    (0.70, (250, 176, 141)),
    (0.80, (253, 210, 166)),
    (0.90, (255, 230, 188)),
    (1.00, (255, 240, 205)),
)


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


def cell_bounds(length, count):
    return [round(i * length / count) for i in range(count + 1)]


def luminance(cell):
    rgb = cell[:, :, :3].astype(np.float32)
    return 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]


def otsu_threshold(values):
    hist, _ = np.histogram(values, bins=256, range=(0, 256))
    total = values.size
    sum_all = np.dot(np.arange(256), hist)
    weight_b = 0.0
    sum_b = 0.0
    best = 0.0
    threshold = 0
    for level in range(256):
        weight_b += hist[level]
        if weight_b == 0:
            continue
        weight_f = total - weight_b
        if weight_f == 0:
            break
        sum_b += level * hist[level]
        mean_b = sum_b / weight_b
        mean_f = (sum_all - sum_b) / weight_f
        variance = weight_b * weight_f * (mean_b - mean_f) ** 2
        if variance > best:
            best = variance
            threshold = level
    return threshold


def darken(cell, threshold):
    arr = np.asarray(cell).astype(np.uint8).copy()
    light = luminance(arr)
    dark = (light < threshold) & (arr[:, :, 3] > 0)
    arr[dark, 3] = np.round(arr[dark, 3].astype(np.float32) * DARK_ALPHA).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def redden(cell):
    """Remap the red row through the reference lightning's red ramp."""
    arr = np.asarray(cell).astype(np.float32).copy()
    luma = luminance(arr) / 255.0
    stops = np.array([stop for stop, _ in RED_RAMP], dtype=np.float32)
    colors = np.array([rgb for _, rgb in RED_RAMP], dtype=np.float32)
    for channel in range(3):
        arr[:, :, channel] = np.interp(luma, stops, colors[:, channel])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def main():
    sheet = Image.open(SHEET).convert("RGBA")
    x_bounds = cell_bounds(sheet.width, COLUMNS)
    y_bounds = cell_bounds(sheet.height, ROWS)
    cells = {}
    for prefix, row in VARIANTS:
        cells[prefix] = [
            sheet.crop(
                (x_bounds[index], y_bounds[row],
                 x_bounds[index + 1], y_bounds[row + 1])
            )
            for index in range(COLUMNS)
        ]
        values = np.concatenate([
            luminance(np.asarray(cell))[np.asarray(cell)[:, :, 3] > 8]
            for cell in cells[prefix]
        ])
        threshold = otsu_threshold(values)
        print("%s dark/bright threshold: %d" % (prefix, threshold))
        for index, letter in enumerate(LETTERS):
            cell = darken(cells[prefix][index], threshold)
            if prefix == "PLSR":
                cell = redden(cell)
            # Resize premultiplied so transparent edges do not bleed RGB.
            frame = cell.convert("RGBa").resize(
                (SIZE, SIZE), Image.LANCZOS
            ).convert("RGBA")
            path = os.path.join(SPRITES, "%s%s0.png" % (prefix, letter))
            save(frame, path, OFFSET)
            size, offset = verify(path)
            print("%s%s  0  %dx%d  offset=%s" % (
                prefix, letter, size[0], size[1], offset))
    print("done")


if __name__ == "__main__":
    main()
