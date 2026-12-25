"""Prepare the owner's raw gun exports as the three installer sources.

Mapping (owner's pose numbers):
    1.png (firing)     -> gun-01.png
    2.png (transition) -> gun-02.png
    3.png (idle)       -> gun-03.png  (also copied to gun.png)

The three frames are all resampled to 135 px tall; width follows each raw
image's aspect. That keeps the old 135-px-tall source convention and the
framing of the existing installer (gun-03/02/01.png -> PISG A/B/C).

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

JOBS = [
    ("1.png", "gun-01.png"),
    ("2.png", "gun-02.png"),
    ("3.png", "gun-03.png"),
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
        dst = os.path.join(GRAPHICS, source_name)
        source.save(dst)
        bbox = source.getchannel("A").getbbox()
        print("%-12s <- %-8s %dx%d  alpha bbox %s" % (
            source_name, raw_name, source.width, source.height, bbox))

        if source_name == "gun-03.png":
            source.save(os.path.join(GRAPHICS, "gun.png"))


if __name__ == "__main__":
    main()
