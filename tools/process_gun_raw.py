"""Prepare the owner's raw gun exports as the installer sources.

Mapping (owner's files, in current numbering):
    4.png (aim / firing base) -> gun-01.png
    5.png (transition)        -> gun-02.png
    ready.2.png / ready.3.png -> gun-ready-02/03.png (ready-flick frames)
    6.png (idle)              -> gun-03.png
    2.png (firing flash)      -> gun-04.png
    1.png (recoil peak)       -> gun-05.png
    3.png (recovery)          -> gun-06.png
    idle.1.png .. idle.8.png  -> gun-idle-01..08.png  (idle animation)

Raw files are read from graphics/ and the processed 135-px sources are written
to graphics/generated/. The frames are all resampled to 135 px tall; width
follows each raw image's aspect. That keeps the 135-px-tall source convention
and the installer mapping
(gun-01/02/03 -> PISG C/B/A; gun-04/05/06 -> PISG D/E/F; gun-idle-01..08 ->
PISG G/H/I/J/K/L/M/N).

The Gemini exports carry faint alpha dust well outside the art. Left alone it
survives resampling and makes install_gun_frames.py anchor on invisible pixels
instead of the visible art. Alpha below FLOOR is therefore cleared before the
premultiplied LANCZOS resample.
"""
import argparse
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPHICS = os.path.join(ROOT, "graphics")
GENERATED = os.path.join(GRAPHICS, "generated")

JOBS = [
    ("4.png", "gun-01.png"),
    ("5.png", "gun-02.png"),
    ("6.png", "gun-03.png"),
    ("2.png", "gun-04.png"),
    ("1.png", "gun-05.png"),
    ("3.png", "gun-06.png"),
    ("ready.2.png", "gun-ready-02.png"),
    ("ready.3.png", "gun-ready-03.png"),
    ("idle.1.png", "gun-idle-01.png"),
    ("idle.2.png", "gun-idle-02.png"),
    ("idle.3.png", "gun-idle-03.png"),
    ("idle.4.png", "gun-idle-04.png"),
    ("idle.5.png", "gun-idle-05.png"),
    ("idle.6.png", "gun-idle-06.png"),
    ("idle.7.png", "gun-idle-07.png"),
    ("idle.8.png", "gun-idle-08.png"),
]
TARGET_HEIGHT = 135
ALPHA_FLOOR = 8


def resize_premultiplied(im, size):
    """Scale in premultiplied alpha so transparent black cannot darken edges."""
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--height", type=int, default=TARGET_HEIGHT)
    ap.add_argument("--alpha-floor", type=int, default=ALPHA_FLOOR)
    args = ap.parse_args()

    os.makedirs(GENERATED, exist_ok=True)
    for raw_name, source_name in JOBS:
        raw_path = os.path.join(GRAPHICS, raw_name)
        if not os.path.exists(raw_path):
            raise SystemExit("missing raw export: " + raw_path)

        raw = Image.open(raw_path).convert("RGBA")
        pixels = raw.load()
        for y in range(raw.height):
            for x in range(raw.width):
                r, g, b, a = pixels[x, y]
                if a < args.alpha_floor:
                    pixels[x, y] = (0, 0, 0, 0)

        width = max(1, round(raw.width * args.height / raw.height))
        source = resize_premultiplied(raw, (width, args.height))
        dst = os.path.join(GENERATED, source_name)
        source.save(dst)
        bbox = source.getchannel("A").getbbox()
        print("%-12s <- %-8s %dx%d  alpha bbox %s" % (
            source_name, raw_name, source.width, source.height, bbox))


if __name__ == "__main__":
    main()
