"""Install the owner's gun drawing as the weapon sprite set.

The owner draws the sprites now (process.md rule 5); this tool is the bridge from
one drawing to the frames the engine asks for.

Source: `graphics/generated/gun-03.png`, a single RGBA image of the weapon in
first person.

It writes `mod/sprites/PISGA0.png`, `PISGB0.png` and `PISGC0.png` from that one
image, so the weapon is one static drawing. The three frames differ only in
`grAb` offset: B is lifted a few pixels and C a couple, which is a recoil kick
without a second drawing. Set `--kick 0` for a completely static weapon.

Placement: the bottom of the image sits on the top of the status bar
(y=168 of the 320x200 virtual screen) and the image is centred horizontally. The
`grAb` chunk is what places it: screen = image pixel - grAb, so
`grAb = (-left, -top)`.

Flash: `PISFA0` is re-anchored so its centre sits on the muzzle, found in the
source by the bright cyan cluster. Its centre is (20, 19) in the 41x38 frame.
`--no-flash-anchor` leaves it where it is.

Usage:
    python tools/install_gun_sprite.py                     # install with a 3px kick
    python tools/install_gun_sprite.py --kick 0            # static weapon
    python tools/install_gun_sprite.py --muzzle 121,58     # muzzle point in the image
"""
import argparse
import os
import struct
import zlib

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")

SCREEN_W, SCREEN_H = 320, 200
STATUS_TOP = 168          # the classic status bar starts here; weapon sits above it
FLASH = ("PISFA0", 41, 38)


def chunk(typ, data):
    return struct.pack(">i", len(data)) + typ + data + struct.pack(
        ">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def write_with_offset(src_image, path, offset):
    src_image.save(path)
    data = open(path, "rb").read()
    out = bytearray(data[:8])
    pos = 8
    while pos < len(data):
        ln = struct.unpack(">i", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        if typ == b"grAb":                      # drop any previous offset
            pos += 12 + ln
            continue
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
        if data[pos + 4:pos + 8] == b"grAb":
            offset = struct.unpack(">ii", data[pos + 8:pos + 16])
        pos += 12 + ln
    return im.size, offset


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=os.path.join(ROOT, "graphics", "generated", "gun-03.png"))
    ap.add_argument("--muzzle", default="121,58",
                    help="muzzle point inside the drawing, x,y (default from the cyan glow)")
    ap.add_argument("--kick", type=int, default=3, help="pixels the fire frame lifts (0 = static)")
    ap.add_argument("--no-flash-anchor", action="store_true")
    args = ap.parse_args()

    src = Image.open(args.source).convert("RGBA")
    w, h = src.size
    left = (SCREEN_W - w) // 2
    top = STATUS_TOP - h
    if top < 0:
        raise SystemExit("drawing is %dx%d: taller than the %dpx space above the status bar"
                         % (w, h, STATUS_TOP))

    frames = {
        # name: grAb y lift
        "PISGA0": 0,
        "PISGB0": args.kick,
        "PISGC0": max(0, args.kick - 2),
    }
    for name, lift in frames.items():
        offset = (-left, -(top + lift))
        path = os.path.join(SPRITES, name + ".png")
        write_with_offset(src, path, offset)
        size, got = verify(path)
        print("%-7s %dx%d offset=%s" % (name, size[0], size[1], got))

    if not args.no_flash_anchor:
        mx, my = [int(v) for v in args.muzzle.split(",")]
        fx, fy = FLASH[1], FLASH[2]
        flash_path = os.path.join(SPRITES, FLASH[0] + ".png")
        if os.path.exists(flash_path):
            centre = (fx // 2, fy // 2)
            offset = (centre[0] - (left + mx), centre[1] - (top + my))
            flash = Image.open(flash_path).convert("RGBA")
            write_with_offset(flash, flash_path, offset)
            print("%-7s re-anchored to muzzle screen (%d,%d) offset=%s"
                  % (FLASH[0], left + mx, top + my, offset))
        else:
            print("%s missing: nothing to anchor" % FLASH[0])

    print("weapon drawing %dx%d placed at screen (%d,%d); status bar top %d"
          % (w, h, left, top, STATUS_TOP))


if __name__ == "__main__":
    main()
