"""Build the bolt and explosion sprite sets from the authored art.

Reads the Aseprite exports (PNG frames) and writes the sprite sets the game uses,
with colour variants derived by rotating hue and offsets written as valid PNG
`grAb` chunks.

    PLSS A-F   bolt, blue          (authored)
    PLSE A-F   explosion, blue     (authored)
    PLSR A-F   bolt, red           (cue for parryable bolts)
    PLSH A-F   bolt, orange        (explosive bolt in flight)
    PLSO A-F   explosion, orange   (explosive bolt impact)

After the hue rotation (if any), every visible pixel is snapped to the matching
range in mod/PLAYPAL: blue sets use the blue-bolt ramp plus the dark rim, red
uses the red-cue ramp, and fire sets use the fire ramp plus the dark ramp. White
(index 4) and black (index 0) are allowed in every set for cores and outlines.
The sets stay RGBA PNGs (not indexed), so the engine still uses each set's own
art rather than palette translations.

Usage:
    python tools/make_bolt_sprites.py [--source <folder>]

--source defaults to dist/_bolt_export. To re-export from the .aseprite files:

    & "<Aseprite>" -b graphics/plasma-bolt.aseprite   --save-as dist/_bolt_export/bolt-{frame}.png
    & "<Aseprite>" -b graphics/Plasma-bolt-d.aseprite --save-as dist/_bolt_export/boltd-{frame}.png
"""
import argparse
import colorsys
import os
import struct
import sys
import zlib

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
PALETTE = os.path.join(ROOT, "mod", "PLAYPAL")
LETTERS = "ABCDEF"

BOLT_OFFSET = (8, 11)      # hand-tuned against the pistol
EXPL_OFFSET = (19, 20)     # centred; confirmed correct in game
ORANGE = 160               # blue -> orange hue rotation
RED = 130                  # blue -> red

sys.path.insert(0, os.path.join(ROOT, "tools", "palette"))
from match_palette import load_palette, snap_rgba  # noqa: E402

# Palette ranges each energy family may land in. 0/4 are black and white, for
# outlines and hot cores. The dark rim/ember ramps follow the existing
# translation pairs (blue bolts -> dark rim, fire -> dark ember).
BLACK_WHITE = [0, 4]
BLUE_TARGETS = BLACK_WHITE + list(range(192, 208)) + list(range(240, 248))
RED_TARGETS = BLACK_WHITE + list(range(176, 192))
FIRE_TARGETS = BLACK_WHITE + list(range(208, 224)) + list(range(232, 240))


def chunk(typ, data):
    return struct.pack(">i", len(data)) + typ + data + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def shift_hue(im, degrees):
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
            r2, g2, b2 = colorsys.hsv_to_rgb((h + degrees / 360.0) % 1.0, s, v)
            dst[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
    return out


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
    """Read the file back both ways: Pillow must decode it, and grAb must parse."""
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=os.path.join(ROOT, "dist", "_bolt_export"))
    args = ap.parse_args()

    bolt = [os.path.join(args.source, "bolt-%d.png" % i) for i in range(6)]
    expl = [os.path.join(args.source, "boltd-%d.png" % i) for i in range(6)]
    for p in bolt + expl:
        if not os.path.exists(p):
            raise SystemExit("missing source frame: " + p)

    palette = load_palette(PALETTE)
    jobs = [
        ("PLSS", bolt, 0, BOLT_OFFSET, BLUE_TARGETS),
        ("PLSE", expl, 0, EXPL_OFFSET, BLUE_TARGETS),
        ("PLSR", bolt, RED, BOLT_OFFSET, RED_TARGETS),
        ("PLSH", bolt, ORANGE, BOLT_OFFSET, FIRE_TARGETS),
        ("PLSO", expl, ORANGE, EXPL_OFFSET, FIRE_TARGETS),
    ]
    for prefix, frames, shift, offset, targets in jobs:
        for i, src in enumerate(frames):
            im = Image.open(src)
            if shift:
                im = shift_hue(im, shift)
            im = snap_rgba(im, palette, indices=targets)
            path = os.path.join(SPRITES, "%s%s0.png" % (prefix, LETTERS[i]))
            save(im, path, offset)
            size, got = verify(path)
            print("%-11s %2s  %dx%d  offset=%s" % (prefix + LETTERS[i], "0", size[0], size[1], got))
    print("done")


if __name__ == "__main__":
    main()
