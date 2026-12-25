"""Install the owner's three gun frames as the pistol's PISG frames.

Mapping (owner's numbers, which run in reverse):
    gun-03.png -> PISGA0   idle / running
    gun-02.png -> PISGB0   transition when firing starts
    gun-01.png -> PISGC0   firing

The sources are 155x135 except gun-03 (175x135). They are used at 1:1, with the
same left/top offset on all three so the hand and arm stay anchored through the
angle change: left 82, top 33, bottom on the status bar at y=168.

Usage:
    python tools/install_gun_frames.py
    python tools/install_gun_frames.py --offset -82,-33
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPHICS = os.path.join(ROOT, "graphics")
SPRITES = os.path.join(ROOT, "mod", "sprites")

OFFSET = (-82, -33)

JOBS = [
    ("gun-03.png", "PISGA0"),   # idle / running
    ("gun-02.png", "PISGB0"),   # transition
    ("gun-01.png", "PISGC0"),   # firing
]

sys.path.insert(0, HERE)
from set_sprite_offsets import with_grab  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offset", default="%d,%d" % OFFSET)
    args = ap.parse_args()
    off = tuple(int(v) for v in args.offset.split(","))

    for src_name, sprite in JOBS:
        src = os.path.join(GRAPHICS, src_name)
        if not os.path.exists(src):
            raise SystemExit("missing source: " + src)
        dst = os.path.join(SPRITES, sprite + ".png")
        shutil.copyfile(src, dst)
        with_grab(dst, off[0], off[1])
        print("%-8s <- %-12s" % (sprite, src_name))


if __name__ == "__main__":
    main()
