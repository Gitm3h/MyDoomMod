#!/usr/bin/env python3
"""Snap visible RGBA colours to exact entries in the project's PLAYPAL.

The gun frames are truecolour RGBA PNGs, so the engine's PLAYPAL does not
recolour them. This helper is the build-time compromise: each pixel with
alpha > 0 is replaced by the nearest PLAYPAL RGB triple, while the alpha
channel is kept untouched. The soft glow edges therefore survive, and the
result still loads as a truecolour PNG (it is not an indexed sprite, so engine
`Translation` support is still not available for it). Callers that care about
a hue family can pass a subset of palette indices and keep the snap inside that
range; the bolt generator does this for the energy ramps.

The mapping is nearest-colour in ordinary RGB (squared distance), with no
dithering. It is deterministic: the same image and palette always produce the
same pixels.

Usage:
    python tools/palette/match_palette.py source.png result.png
    python tools/palette/match_palette.py source.png result.png --palette mod/PLAYPAL
"""
import argparse
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PLAYPAL = os.path.join(ROOT, "mod", "PLAYPAL")


def load_palette(path=PLAYPAL):
    """Return the 256 RGB triples from a 768-byte PLAYPAL lump."""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) != 768:
        raise ValueError(
            "%s: expected 768 bytes for 256 RGB triples, got %d" % (path, len(data)))
    return [tuple(data[i:i + 3]) for i in range(0, 768, 3)]


def nearest_color(rgb, palette):
    """Nearest palette entry by squared RGB distance."""
    r, g, b = rgb
    return min(palette, key=lambda c: (c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2)


def snap_rgba(image, palette, indices=None):
    """Return a copy of an RGBA image with visible colours snapped to palette.

    Alpha is preserved exactly. Fully transparent pixels are left transparent.
    If `indices` is given, only those palette entries are candidates; this lets
    energy art stay inside its reserved ramp instead of matching a stray hue.
    """
    src = image.convert("RGBA")
    dst = Image.new("RGBA", src.size, (0, 0, 0, 0))
    source = src.load()
    target = dst.load()
    choices = palette if indices is None else [palette[i] for i in indices]
    cache = {}
    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = source[x, y]
            if a == 0:
                continue
            key = (r, g, b)
            color = cache.get(key)
            if color is None:
                color = nearest_color(key, choices)
                cache[key] = color
            target[x, y] = (color[0], color[1], color[2], a)
    return dst


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", help="input PNG")
    ap.add_argument("output", help="output PNG")
    ap.add_argument("--palette", default=PLAYPAL, help="PLAYPAL path (default: mod/PLAYPAL)")
    args = ap.parse_args()

    image = Image.open(args.source).convert("RGBA")
    result = snap_rgba(image, load_palette(args.palette))
    result.save(args.output)
    print("wrote %s (%dx%d, palette-matched)" % (args.output, result.width, result.height))


if __name__ == "__main__":
    main()
