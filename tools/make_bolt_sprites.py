"""Build the bolt and explosion sprite sets from the authored art.

Reads the Aseprite exports (PNG frames) and writes the sprite sets the game uses,
with colour variants derived by rotating hue and offsets written as valid PNG
`grAb` chunks.

    PLSS A-F   bolt, blue          (authored)
    PLSR A-F   bolt, red           (cue for parryable bolts)
    PLSH A-F   bolt, orange        (explosive bolt in flight)
    PLSO A-F   explosion, orange   (explosive bolt impact)

The ordinary blue impact sets (PLSE and the PLSD alternate) come from the
owner's `graphics/plasma-death.1.jpeg` and `graphics/plasma-death.2.jpeg`; build
them with make_plasma_death_sprites.py instead of this script.

Usage:
    python tools/make_bolt_sprites.py [--source <folder>]

--source defaults to dist/_bolt_export. To re-export from the .aseprite files:

    & "<Aseprite>" -b graphics/source/plasma-bolt.aseprite   --save-as dist/_bolt_export/bolt-{frame}.png
    & "<Aseprite>" -b graphics/source/Plasma-bolt-d.aseprite --save-as dist/_bolt_export/boltd-{frame}.png
"""
import argparse
import colorsys
import os
import struct
import zlib

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
LETTERS = "ABCDEF"

BOLT_OFFSET = (8, 11)      # hand-tuned against the pistol
EXPL_OFFSET = (19, 20)     # centred; confirmed correct in game
ORANGE = 160               # blue -> orange hue rotation
RED = 130                  # blue -> red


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

    jobs = [
        ("PLSS", bolt, 0, BOLT_OFFSET),
        # PLSE and PLSD are built from the plasma-death sheets by
        # tools/make_plasma_death_sprites.py; never overwrite them here.
        ("PLSR", bolt, RED, BOLT_OFFSET),
        ("PLSH", bolt, ORANGE, BOLT_OFFSET),
        ("PLSO", expl, ORANGE, EXPL_OFFSET),
    ]
    for prefix, frames, shift, offset in jobs:
        for i, src in enumerate(frames):
            im = Image.open(src)
            if shift:
                im = shift_hue(im, shift)
            path = os.path.join(SPRITES, "%s%s0.png" % (prefix, LETTERS[i]))
            save(im.convert("RGBA"), path, offset)
            size, got = verify(path)
            print("%-11s %2s  %dx%d  offset=%s" % (prefix + LETTERS[i], "0", size[0], size[1], got))
    print("done")


if __name__ == "__main__":
    main()
