"""Build the three-frame in-flight plasma bolt loop from the death sheets.

The loop is exactly the frames the owner specified, in this order:

    A  plasma-death.1.jpeg  frame 7
    B  plasma-death.2.jpeg  frame 6
    C  plasma-death.2.jpeg  frame 7

Frames are 32x32 so the starburst rays and ring structure survive; the burst
core is centred on the `grAb` origin (16,16).  Each source cell is cropped to a
224x224 square around its bright mass, given a soft radial edge fade, then
downscaled.  Low-intensity halo is trimmed (threshold 48) so the frames read
crisp under normal blending.  The blue set is direct; the heavy (orange) and
parry (red) sets are hue-rotated from the same three frames.

Usage:
    python tools/make_bolt_travel_sprites.py
"""
import colorsys
import os
import struct
import zlib

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
SHEETS = {
    1: os.path.join(ROOT, "graphics", "plasma-death.1.jpeg"),
    2: os.path.join(ROOT, "graphics", "plasma-death.2.jpeg"),
}
# sheet, 1-based frame number, square crop top-left
FRAMES = (
    (1, 7, 0, 4),    # A
    (2, 6, 0, 92),   # B
    (2, 7, 0, 84),   # C
)
LETTERS = "ABC"
COLUMNS = 6
ROWS = 2
CROP_SIZE = 224
SIZE = 32
OFFSET = (SIZE // 2, SIZE // 2)
FADE_START = 0.88
# Trim the low-intensity halo; the in-flight bolt is normal-blended and needs
# crisp edges rather than an additive-looking glow.
ALPHA_THRESHOLD = 48
# Heavy keeps the orange target; the parry cue is rotated to a true red rather
# than the older magenta-leaning hue.
HEAVY_SHIFT = 178
RED_SHIFT = 153
VARIANTS = (
    ("PLSS", 0),
    ("PLSH", HEAVY_SHIFT),
    ("PLSR", RED_SHIFT),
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


def shift_hue(im, degrees):
    """Rotate hue by `degrees`, preserving alpha."""
    if degrees == 0:
        return im
    out = Image.new("RGBA", im.size)
    px, dst = im.load(), out.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b, a = px[x, y]
            if a == 0:
                dst[x, y] = (0, 0, 0, 0)
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            r2, g2, b2 = colorsys.hsv_to_rgb(
                (h + degrees / 360.0) % 1.0, s, v)
            dst[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
    return out


def source_frame(sheet, frame_number, crop_left, crop_top):
    cell_w = sheet.width // COLUMNS
    cell_h = sheet.height // ROWS
    index = frame_number - 1
    row, col = divmod(index, COLUMNS)
    cell = sheet.crop(
        (col * cell_w, row * cell_h,
         (col + 1) * cell_w, (row + 1) * cell_h)
    )
    crop = cell.crop(
        (crop_left, crop_top,
         crop_left + CROP_SIZE, crop_top + CROP_SIZE)
    )
    yy, xx = np.mgrid[0:CROP_SIZE, 0:CROP_SIZE].astype(np.float32)
    radius = np.sqrt(
        (xx - (CROP_SIZE - 1) / 2.0) ** 2
        + (yy - (CROP_SIZE - 1) / 2.0) ** 2
    )
    rho = radius / (CROP_SIZE / 2.0)
    fade = np.clip((1.0 - rho) / (1.0 - FADE_START), 0.0, 1.0)
    fade = fade * fade * (3.0 - 2.0 * fade)
    arr = np.asarray(crop).astype(np.float32) * fade[:, :, None]
    small = Image.fromarray(
        np.clip(arr, 0, 255).astype(np.uint8)
    ).resize((SIZE, SIZE), Image.LANCZOS)
    rgb = np.asarray(small).copy()
    alpha = (rgb.max(axis=2) > ALPHA_THRESHOLD).astype(np.uint8) * 255
    rgb[alpha == 0] = 0
    return Image.fromarray(np.dstack((rgb, alpha)), "RGBA")


def main():
    sheets = {
        key: Image.open(path).convert("RGB")
        for key, path in SHEETS.items()
    }
    frames = [
        source_frame(sheets[sheet], frame_number, left, top)
        for sheet, frame_number, left, top in FRAMES
    ]
    for prefix, degrees in VARIANTS:
        for letter, frame in zip(LETTERS, frames):
            out = shift_hue(frame, degrees)
            path = os.path.join(SPRITES, "%s%s0.png" % (prefix, letter))
            save(out, path, OFFSET)
            size, offset = verify(path)
            print("%s%s  0  %dx%d  offset=%s" % (
                prefix, letter, size[0], size[1], offset))
    print("done")


if __name__ == "__main__":
    main()
