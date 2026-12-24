"""Install the three gun animation sets from Aseprite sources into the PK3.

Sources (in graphics/):
    gun-0001.ase   ordinary shot, blue          -> PISG A-H
    gun-0002.ase   charged idle loop, orange    -> PISC A-H
    gun-0003.ase   explosive shot               -> PISE A-H

Every source is 195x175 and contains eight frames. Each frame is downscaled to
152x136, which matches the visible footprint of the old 155x135 gun drawing
(152x110 of actual pixels) so the weapon is not larger on screen than before.

The frames are exported with the Aseprite CLI, downscaled in premultiplied-alpha
space (avoiding dark halos from the transparent black around the art), then
written to mod/sprites with a grAb chunk. The offset places the frame at left
32, top 32, bottom on the status bar at y=168 (the old position was left 82).

The offset is the same for every frame of all three sets: the gun's motion is
inside the frame, so the canvas registration must not change between frames.

Usage:
    python tools/install_gun_animations.py
    python tools/install_gun_animations.py --size 152x136 --offset -82,-32
"""
import argparse
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPHICS = os.path.join(ROOT, "graphics")
SPRITES = os.path.join(ROOT, "mod", "sprites")
WORK = os.path.join(ROOT, "dist", "_gun_anims")
ASE = r"C:\Program Files (x86)\Steam\steamapps\common\Aseprite\Aseprite.exe"

# Downscale 195x175 -> 152x136: the old 155x135 drawing's visible 152x110 art
# comes back at the same size. The frame sits left 32, top 32, bottom on the
# status bar top (y=168): shifted 50 px left of the old position at the owner's
# request (~10 cm on a typical display). screen = image pixel - grAb.
TARGET = (152, 136)
OFFSET = (-32, -32)
LETTERS = "ABCDEFGH"

JOBS = [
    ("gun-0001.ase", "PISG"),
    ("gun-0002.ase", "PISC"),
    ("gun-0003.ase", "PISE"),
]

sys.path.insert(0, HERE)
from set_sprite_offsets import with_grab  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aseprite", default=ASE)
    ap.add_argument("--size", default="%dx%d" % TARGET,
                    help="downscaled frame size (default 152x136, the old footprint)")
    ap.add_argument("--offset", default="%d,%d" % OFFSET)
    args = ap.parse_args()
    off = tuple(int(v) for v in args.offset.split(","))
    size = tuple(int(v) for v in args.size.lower().split("x"))
    if len(size) != 2:
        raise SystemExit("--size must be WIDTHxHEIGHT")

    if not os.path.exists(args.aseprite):
        raise SystemExit("Aseprite not found: " + args.aseprite)

    os.makedirs(WORK, exist_ok=True)
    for filename, sprite in JOBS:
        src = os.path.join(GRAPHICS, filename)
        if not os.path.exists(src):
            raise SystemExit("missing source: " + src)
        prefix = os.path.join(WORK, os.path.splitext(filename)[0])
        subprocess.run(
            [args.aseprite, "-b", src, "--save-as", prefix + "-{frame}.png"],
            check=True,
        )
        frames = [prefix + "-%d.png" % i for i in range(8)]
        missing = [f for f in frames if not os.path.exists(f)]
        if missing:
            raise SystemExit("frame export incomplete for %s: %s" % (filename, missing))
        for i, frame in enumerate(frames):
            dst = os.path.join(SPRITES, "%s%s0.png" % (sprite, LETTERS[i]))
            rgba = Image.open(frame).convert("RGBA")
            # Resize premultiplied: transparent pixels are black in these frames,
            # so resizing straight RGBA would bleed a dark fringe around the art.
            small = rgba.convert("RGBa").resize(size, Image.Resampling.LANCZOS).convert("RGBA")
            small.save(dst)
            with_grab(dst, off[0], off[1])
            print("%-6s <- %-18s -> %s (%dx%d)" % (sprite + LETTERS[i] + "0", os.path.basename(frame), os.path.basename(dst), size[0], size[1]))
    print("installed %d frames" % (len(JOBS) * 8))


if __name__ == "__main__":
    main()
