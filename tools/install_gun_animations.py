"""Install the three gun animation sets from Aseprite sources into the PK3.

Sources (in graphics/):
    gun-0001.ase   ordinary shot, blue          -> PISG A-H
    gun-0002.ase   charged idle loop, orange    -> PISC A-H
    gun-0003.ase   explosive shot               -> PISE A-H

Every source is 195x175 and contains eight frames. The frames are exported with
the Aseprite CLI, then written to mod/sprites with a grAb chunk so the whole
canvas sits bottom-centred on the 320x200 view, above the status bar.

The offset is the same for every frame of all three sets: the gun's motion is
inside the frame, so the canvas registration must not change between frames.

Usage:
    python tools/install_gun_animations.py
"""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPHICS = os.path.join(ROOT, "graphics")
SPRITES = os.path.join(ROOT, "mod", "sprites")
WORK = os.path.join(ROOT, "dist", "_gun_anims")
ASE = r"C:\Program Files (x86)\Steam\steamapps\common\Aseprite\Aseprite.exe"

# 195x175 frames: centred left = (320-195)//2 = 62, bottom on status bar top
# = 168 -> top = 168-175 = -7.  screen = image pixel - grAb.
OFFSET = (-62, 7)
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
    ap.add_argument("--offset", default="%d,%d" % OFFSET)
    args = ap.parse_args()
    off = tuple(int(v) for v in args.offset.split(","))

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
            shutil.copyfile(frame, dst)
            with_grab(dst, off[0], off[1])
            print("%-6s <- %-18s -> %s" % (sprite + LETTERS[i] + "0", os.path.basename(frame), os.path.basename(dst)))
    print("installed %d frames" % (len(JOBS) * 8))


if __name__ == "__main__":
    main()
