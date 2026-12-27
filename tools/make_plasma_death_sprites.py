"""Build the plasma impact sets (ordinary and explosive variants).

`graphics/plasma-death.1.jpeg` is a 6x2 sheet.  The top row is the rejected
side-on projectile/plume perspective; the bottom row is the radial impact
burst used for PLSE A-F.  Frames are 48x48 with the sprite centre at (24,24),
scaled from the bottom-row cells' 224x224 effect area; the outer 7% of the
radius is faded.

`graphics/plasma-death.2.jpeg` is also 6x2.  Frames 6-12 (its top-right cell
followed by the full bottom row) are the alternate PLSD A-G set.  They are the
full 224x378 cells scaled uniformly to 48x81 (centre 24,40), preserving the
source's taller burst.  A stronger elliptical edge fade hides the cell-edge
glow that would otherwise read as a box under additive blending.

The explosive-impact sets PLSP/PLSQ use the same two source bursts at full size
(80x80 and 80x135), rotated 178 degrees to match the heavy bolt's orange target
hue.  They are the warm counterparts of PLSE/PLSD for HeavyPlasmaBall.

FastPlasmaBall's Death state picks PLSE/PLSD on each ordinary bolt death and
HeavyPlasmaBall's Death state picks PLSP/PLSQ on each explosive bolt death;
both switch to additive blending so the black background drops out and the
sheet glow survives.

Usage:
    python tools/make_plasma_death_sprites.py
"""
import colorsys
import os
import struct
import zlib

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
SHEET = os.path.join(ROOT, "graphics", "plasma-death.1.jpeg")
ALTERNATE_SHEET = os.path.join(ROOT, "graphics", "plasma-death.2.jpeg")
LETTERS = "ABCDEF"
ALT_LETTERS = "ABCDEFG"
ALT_FIRST_FRAME = 6  # 1-based sheet frame number (frames 6 through 12)
COLUMNS = 6
ROWS = 2
SIZE = 48
OFFSET = (SIZE // 2, SIZE // 2)
ALT_SIZE = (48, 81)
ALT_OFFSET = (24, 40)
HEAVY_SIZE = (80, 80)
HEAVY_OFFSET = (40, 40)
HEAVY_ALT_SIZE = (80, 135)
HEAVY_ALT_OFFSET = (40, 67)
# The blue impact art needs 178 degrees to land on the same orange target hue as
# the heavy bolt (the bolt art starts from a bluer base and rotates by 160).
ORANGE = 178
ALPHA_THRESHOLD = 8
FADE_START = 0.93
ALT_FADE_START = 0.80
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


def elliptical_fade(width, height, start):
    """Fade an elliptical vignette from `start` out to the cell corners."""
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = np.abs(xx - (width - 1) / 2.0) / (width / 2.0)
    ny = np.abs(yy - (height - 1) / 2.0) / (height / 2.0)
    edge = np.sqrt(nx * nx + ny * ny)
    fade = np.clip((1.0 - edge) / (1.0 - start), 0.0, 1.0)
    return fade * fade * (3.0 - 2.0 * fade)


def shift_hue(im, degrees):
    """Rotate hue by `degrees`, preserving alpha (same rule as the heavy bolt)."""
    src = im.convert("RGBA")
    out = Image.new("RGBA", src.size)
    px, dst = src.load(), out.load()
    for y in range(src.size[1]):
        for x in range(src.size[0]):
            r, g, b, a = px[x, y]
            if a == 0:
                dst[x, y] = (0, 0, 0, 0)
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            r2, g2, b2 = colorsys.hsv_to_rgb(
                (h + degrees / 360.0) % 1.0, s, v)
            dst[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
    return out


def export_frame(arr, size, offset, prefix, letter, hue_shift=0):
    small = Image.fromarray(arr).resize(size, Image.LANCZOS)
    rgb = np.asarray(small).copy()
    alpha = (rgb.max(axis=2) > ALPHA_THRESHOLD).astype(np.uint8) * 255
    rgb[alpha == 0] = 0
    frame = Image.fromarray(np.dstack((rgb, alpha)), "RGBA")
    if hue_shift:
        frame = shift_hue(frame, hue_shift)
    path = os.path.join(SPRITES, "%s%s0.png" % (prefix, letter))
    save(frame, path, offset)
    got_size, got_offset = verify(path)
    print("%s%s  0  %dx%d  offset=%s" % (
        prefix, letter, got_size[0], got_size[1], got_offset))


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
        export_frame(arr, (SIZE, SIZE), OFFSET, "PLSE", letter)
        export_frame(arr, HEAVY_SIZE, HEAVY_OFFSET, "PLSP", letter, ORANGE)

    alt_sheet = Image.open(ALTERNATE_SHEET).convert("RGB")
    alt_cell_w = alt_sheet.width // COLUMNS
    alt_cell_h = alt_sheet.height // ROWS
    if alt_sheet.width % COLUMNS or alt_sheet.height % ROWS:
        raise SystemExit("plasma-death.2.jpeg is not an even 6x2 grid")
    alt_fade = elliptical_fade(alt_cell_w, alt_cell_h, ALT_FADE_START)

    for i, letter in enumerate(ALT_LETTERS):
        frame_number = ALT_FIRST_FRAME + i
        index = frame_number - 1
        row, col = divmod(index, COLUMNS)
        cell = alt_sheet.crop(
            (col * alt_cell_w, row * alt_cell_h,
             (col + 1) * alt_cell_w, (row + 1) * alt_cell_h)
        )
        arr = np.asarray(cell).astype(np.float32)
        arr *= alt_fade[:, :, None]
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        export_frame(arr, ALT_SIZE, ALT_OFFSET, "PLSD", letter)
        export_frame(arr, HEAVY_ALT_SIZE, HEAVY_ALT_OFFSET, "PLSQ", letter,
                     ORANGE)
    print("done")


if __name__ == "__main__":
    main()
