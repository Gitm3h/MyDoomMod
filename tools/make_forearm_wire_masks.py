"""Build the forearm-wire masks used by install_gun_frames.py.

The gun has a bright cyan wire running diagonally near the wrist end of the
forearm gauntlet, with an orange line beside it.  The warm-gold charge remap
changes every saturated blue, so without an exemption that wire turns orange
in the charged frames.  A separate dark blue metal trim sits higher on the
gauntlet; that is not the wire and is deliberately left to the charged palette.

This tool finds the bright wire's saturated blue component in each owner raw
frame and writes a mask at the matching generated-source resolution:

    graphics/source/forearm-wire/<gun source>.png

The orange line next to the wire is deliberately not in the mask.  The heavy
orange flash source is included because the forearm wire is visible there too.

Run this after process_gun_raw.py and before install_gun_frames.py:
    python tools/make_forearm_wire_masks.py
"""
import os
from collections import deque

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPHICS = os.path.join(ROOT, "graphics")
GENERATED = os.path.join(GRAPHICS, "generated")
OUT_DIR = os.path.join(GRAPHICS, "source", "forearm-wire")

# Same saturated-blue gate as install_gun_frames.recolor_blue_parts.
BLUE_HUE_LOW = 0.50
BLUE_HUE_HIGH = 0.75
BLUE_MIN_SAT = 0.35
BLUE_MIN_VALUE = 0.15

# Raw exports to generated sources.  These are the sources installed as charged
# or orange-remapped frames, so these are the ones that need the forearm wire
# exemption.  The other gun sources stay blue on their own.
SOURCES = [
    ("gun-02.png", "5.png"),
    ("gun-03.png", "6.png"),
    ("gun-04.png", "2.png"),
    ("gun-ready-02.png", "ready.2.png"),
    ("gun-ready-03.png", "ready.3.png"),
    ("gun-idle-01.png", "idle.1.png"),
    ("gun-idle-02.png", "idle.2.png"),
    ("gun-idle-03.png", "idle.3.png"),
    ("gun-idle-04.png", "idle.4.png"),
    ("gun-idle-05.png", "idle.5.png"),
    ("gun-idle-06.png", "idle.6.png"),
    ("gun-idle-07.png", "idle.7.png"),
    ("gun-idle-08.png", "idle.8.png"),
]


def blue_components(path):
    """Return the saturated-blue connected components of one raw export."""
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    hsv = np.array(im.convert("HSV"))
    h = hsv[:, :, 0] / 255.0
    s = hsv[:, :, 1] / 255.0
    v = hsv[:, :, 2] / 255.0
    mask = (
        (arr[:, :, 3] > 0)
        & (s >= BLUE_MIN_SAT)
        & (v >= BLUE_MIN_VALUE)
        & (h >= BLUE_HUE_LOW)
        & (h <= BLUE_HUE_HIGH)
    )
    height, width = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    components = []
    for y in range(height):
        for x in range(width):
            if not mask[y, x] or seen[y, x]:
                continue
            queue = deque([(y, x)])
            seen[y, x] = True
            points = []
            while queue:
                cy, cx = queue.popleft()
                points.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if (0 <= ny < height and 0 <= nx < width and
                            mask[ny, nx] and not seen[ny, nx]):
                        seen[ny, nx] = True
                        queue.append((ny, nx))
            ys = [p[0] for p in points]
            xs = [p[1] for p in points]
            components.append((len(points), min(xs), min(ys),
                               max(xs) + 1, max(ys) + 1, points))
    components.sort(key=lambda c: c[0], reverse=True)
    return im.size, components


def forearm_wire(area, x0, y0, x1, y1):
    """The bright cyan wire near the wrist end of the forearm gauntlet."""
    return (
        area >= 450
        and 400 <= x0 <= 445
        and 478 <= x1 <= 495
        and 820 <= y0 <= 840
        and y1 >= 860
    )


def build_mask(raw_name, source_name):
    raw_w, raw_h = Image.open(os.path.join(GRAPHICS, raw_name)).size
    generated_path = os.path.join(GENERATED, source_name)
    if not os.path.exists(generated_path):
        raise SystemExit("missing generated source (run process_gun_raw.py): " +
                         generated_path)
    target = Image.open(generated_path).size

    raw_size, components = blue_components(os.path.join(GRAPHICS, raw_name))
    if raw_size != (raw_w, raw_h):
        raise SystemExit("source size mismatch: " + raw_name)
    matches = [c for c in components if forearm_wire(*c[:5])]
    if not matches:
        raise SystemExit("no forearm wire component found in " + raw_name)
    if len(matches) > 1:
        raise SystemExit("multiple forearm wire candidates in " + raw_name)
    *_, points = matches[0]

    union = Image.new("L", (raw_w, raw_h), 0)
    up = union.load()
    for y, x in points:
        up[x, y] = 255

    mask = union.resize(target, Image.Resampling.LANCZOS)
    return mask.point(lambda p: 255 if p > 64 else 0)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for source_name, raw_name in SOURCES:
        mask = build_mask(raw_name, source_name)
        path = os.path.join(OUT_DIR, source_name)
        mask.save(path)
        count = mask.histogram()[255]
        print("%-16s <- %-12s  %dx%d, %d mask pixels" % (
            source_name, raw_name, mask.width, mask.height, count))


if __name__ == "__main__":
    main()
