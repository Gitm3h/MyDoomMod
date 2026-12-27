"""Build the three-frame in-flight plasma bolt sets from plasma-bolts.png.

`graphics/plasma-bolts.png` is a 3x3 RGBA sheet with transparency baked in.
Rows are colour variants and columns are the animation frames:

    row 0  PLSS  blue
    row 1  PLSH  heavy orange
    row 2  PLSR  parry red

    columns A, B, C are read left to right.

Each cell is resized from the sheet to 32x32 and centred at grAb (16,16).  The
frames keep the sheet's own alpha (no halo keying is applied).  The in-flight
bolts are normal-blended at alpha 1.0 in ZScript.

Usage:
    python tools/make_bolt_travel_sprites.py
"""
import os
import struct
import zlib

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
SHEET = os.path.join(ROOT, "graphics", "plasma-bolts.png")
LETTERS = "ABC"
ROWS = 3
COLUMNS = 3
SIZE = 32
OFFSET = (SIZE // 2, SIZE // 2)
VARIANTS = (
    ("PLSS", 0),
    ("PLSH", 1),
    ("PLSR", 2),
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


def main():
    sheet = Image.open(SHEET).convert("RGBA")
    x_bounds = cell_bounds(sheet.width, COLUMNS)
    y_bounds = cell_bounds(sheet.height, ROWS)

    for prefix, row in VARIANTS:
        for index, letter in enumerate(LETTERS):
            cell = sheet.crop(
                (x_bounds[index], y_bounds[row],
                 x_bounds[index + 1], y_bounds[row + 1])
            )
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
