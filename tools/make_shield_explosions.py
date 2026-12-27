"""Build the cel-shaded shield blast and ground-rush explosion sprites.

Both effects use the same red-hot plasma palette, the same 10-frame timing and
the same expanding-then-collapsing radius curve.  The blast set (PLSB) is a
full sphere; the rush set (PLSG) is the same frames clipped to the upper half,
so it reads as a ground-detonated hemisphere with a flat base.

The look is deliberately graphic rather than photoreal: hard color bands, a
dark outline, an irregular energy silhouette, jagged plasma filaments and a few
angular shards.  The game plays them with normal blending so the outlines and
flat color bands survive.  Frames are 160x160 with the sprite centre at (80,80).

    PLSB A-J   shield blast, full sphere
    PLSG A-J   shield rush, upper hemisphere

Usage:
    python tools/make_shield_explosions.py
"""
import math
import os
import random
import struct
import zlib

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
LETTERS = "ABCDEFGHIJ"
SIZE = 160
SS = 4
WORK = SIZE * SS
CENTER = (WORK - 1) / 2.0
RADIUS_MAX = 60.0 * SS
OFFSET = (SIZE // 2, SIZE // 2)
FRAMES = 10

# Expansion, apex, then implosion/fade.
RADII = (0.24, 0.46, 0.66, 0.84, 0.96, 1.00, 0.86, 0.68, 0.47, 0.28)
ALPHAS = (1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 0.94, 0.80, 0.56, 0.30)
SPIKE_SCALE = (0.45, 0.72, 0.92, 1.00, 1.00, 0.90, 0.75, 0.58, 0.38, 0.18)
# Uneven spikes keep the blast from reading as a symmetrical icon.
SPIKES = (
    (0.24, 0.12, 0.15),
    (1.02, 0.09, 0.08),
    (1.78, 0.16, 0.11),
    (2.65, 0.10, 0.17),
    (3.42, 0.13, 0.07),
    (4.28, 0.11, 0.12),
    (5.12, 0.17, 0.10),
)
COLORS = {
    "outline": (27, 2, 9, 255),
    "shadow": (68, 5, 17, 255),
    "deep": (109, 8, 26, 255),
    "red": (166, 11, 33, 255),
    "hot": (224, 25, 40, 255),
    "flare": (255, 79, 52, 255),
    "pale": (255, 177, 112, 255),
    "core": (255, 230, 185, 255),
    "white": (255, 252, 238, 255),
}

YY, XX = np.mgrid[0:WORK, 0:WORK].astype(np.float32)
DX = XX - CENTER
DY = YY - CENTER
DIST = np.sqrt(DX * DX + DY * DY)
TH = np.arctan2(DY, DX)


def chunk(typ, data):
    return struct.pack(">i", len(data)) + typ + data + struct.pack(
        ">I", zlib.crc32(typ + data) & 0xFFFFFFFF
    )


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


def angdiff(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def boundary_radius(index):
    t = index / (FRAMES - 1)
    radius = RADIUS_MAX * RADII[index]
    lobe = (
        1.0
        + 0.045 * np.cos(2 * TH + 0.2 + 0.35 * t)
        + 0.070 * np.cos(3 * TH - 0.7 + 0.50 * t)
        + 0.038 * np.cos(5 * TH + 1.2 - 0.45 * t)
        + 0.022 * np.cos(9 * TH - 2.0 + 0.25 * t)
    )
    spikes = np.zeros_like(TH)
    for angle, width, amplitude in SPIKES:
        delta = angdiff(TH, angle + 0.16 * t)
        spikes += SPIKE_SCALE[index] * amplitude * np.exp(-(delta / width) ** 2)
    return radius * lobe * (1.0 + spikes)


def make_base(index):
    radius = RADIUS_MAX * RADII[index]
    boundary = boundary_radius(index)
    outline_w = 2.6 * SS
    silhouette = DIST <= boundary
    inner = DIST <= boundary - outline_w

    rgba = np.zeros((WORK, WORK, 4), dtype=np.uint8)
    rgba[:, :, :3] = COLORS["outline"][:3]
    rgba[:, :, 3] = np.where(silhouette, 255, 0)

    offset = 0.16 * radius
    q = np.sqrt((DX + offset * 0.75) ** 2 + (DY + offset * 0.95) ** 2) / radius
    q += 0.045 * np.sin(4 * TH + 0.7 + 0.4 * index)
    q += 0.028 * np.sin(7 * TH - 1.1 - 0.3 * index)

    def paint(mask, key):
        rgba[mask, :3] = COLORS[key][:3]

    paint(inner & (q > 0.97), "shadow")
    paint(inner & (q <= 0.97) & (q > 0.82), "deep")
    paint(inner & (q <= 0.82) & (q > 0.64), "red")
    paint(inner & (q <= 0.64) & (q > 0.42), "hot")

    edge = DIST - (boundary - outline_w)
    rim_w = 4.6 * SS
    paint(inner & (edge > -rim_w) & (edge < 0)
          & (np.cos(TH + 2.25) > 0.15), "hot")
    paint(inner & (edge > -rim_w) & (edge < 0)
          & (np.cos(TH - 0.75) > 0.25), "shadow")

    cx = -0.08 * radius
    cy = -0.10 * radius
    core_dist = np.sqrt((DX - cx) ** 2 + (DY - cy) ** 2)
    core_r = 0.34 * radius * (
        1.0 + 0.17 * np.sin(3 * TH + 0.8 + 0.25 * index)
        + 0.09 * np.sin(7 * TH - 0.4)
    )
    paint(inner & (core_dist <= core_r), "pale")
    white_r = 0.19 * radius * (
        1.0 + 0.22 * np.sin(4 * TH + 1.4 - 0.3 * index)
        + 0.10 * np.sin(9 * TH + 0.7)
    )
    paint(inner & (core_dist <= white_r), "white")
    return Image.fromarray(rgba, "RGBA"), radius


def draw_energy(im, index, radius):
    """Hard-outlined plasma filaments and angular shards."""
    draw = ImageDraw.Draw(im)
    rng = random.Random(4501 + index * 17)

    if index >= 1:
        for k, (angle_base, reach, _width) in enumerate(
            ((0.75 + 0.10 * index, 1.02, 1.9),
             (3.55 - 0.07 * index, 0.96, 1.6))
        ):
            start = 0.17 * radius
            points = []
            for j, frac in enumerate((0.20, 0.44, 0.66, 0.86, 1.00)):
                rr = start + reach * (radius * 0.95 - start) * frac
                angle = (
                    angle_base
                    + 0.11 * math.sin(1.7 * j + 0.8 * index + k * 1.3)
                    + rng.uniform(-0.03, 0.03)
                )
                points.append((
                    int(round(CENTER + math.cos(angle) * rr)),
                    int(round(CENTER + math.sin(angle) * rr)),
                ))
            draw.line(points, fill=COLORS["outline"], width=int(5.0 * SS),
                      joint="curve")
            draw.line(points, fill=COLORS["pale"], width=int(3.0 * SS),
                      joint="curve")
            draw.line(points, fill=COLORS["white"], width=int(1.35 * SS),
                      joint="curve")

    shard_dirs = (0.22, 0.98, 1.62, 2.32, 3.10, 3.88, 4.52, 5.18, 5.85)
    t = index / (FRAMES - 1)
    for j, angle in enumerate(shard_dirs):
        if (j + index) % 4 == 3:
            continue
        radial = radius * (
            1.02 + 0.14 * math.sin(math.pi * max(0.0, min(1.0, t)))
            + 0.03 * math.sin(j * 2.1 + index)
        )
        if index >= 7:
            radial = radius * (0.80 if index == 7 else (0.58 if index == 8 else 0.38))
        angle += 0.18 * t + 0.12 * math.sin(j * 1.7)
        cx = CENTER + math.cos(angle) * radial
        cy = CENTER + math.sin(angle) * radial
        size = (2.4 + 0.8 * math.sin(j * 2.7 + index * 1.1)) * SS
        if size < 1.2 * SS:
            size = 1.2 * SS
        if j % 3 == 0:
            points = [(cx, cy - size * 1.5), (cx + size, cy),
                      (cx, cy + size * 1.5), (cx - size, cy)]
        else:
            points = [(cx, cy - size), (cx + size * 0.8, cy + size),
                      (cx - size * 0.9, cy + size * 0.7)]
        points = [(int(round(x)), int(round(y))) for x, y in points]
        draw.polygon(points, fill=COLORS["outline"])
        inner = [
            (int(round(cx + (x - cx) * 0.62)),
             int(round(cy + (y - cy) * 0.62)))
            for x, y in points
        ]
        draw.polygon(inner, fill=COLORS["white"] if j % 2 == 0 else COLORS["pale"])


def make_frame(index, hemisphere=False):
    im, radius = make_base(index)
    draw_energy(im, index, radius)
    arr = np.asarray(im).copy()
    if ALPHAS[index] < 1.0:
        arr[:, :, 3] = (arr[:, :, 3] * ALPHAS[index]).astype(np.uint8)
    if hemisphere:
        arr[YY > CENTER, 3] = 0
        base_y = int(round(CENTER))
        for y in (max(0, base_y - 1), min(WORK - 1, base_y)):
            present = arr[max(0, y - 1), :, 3] > 0
            arr[y, present, :3] = COLORS["outline"][:3]
            arr[y, present, 3] = 255
    im = Image.fromarray(arr, "RGBA")
    return im.convert("RGBa").resize((SIZE, SIZE), Image.LANCZOS).convert("RGBA")


def main():
    for prefix, hemisphere in (("PLSB", False), ("PLSG", True)):
        for index, letter in enumerate(LETTERS):
            im = make_frame(index, hemisphere)
            path = os.path.join(SPRITES, "%s%s0.png" % (prefix, letter))
            save(im, path, OFFSET)
            size, offset = verify(path)
            print("%-5s %2s  %dx%d  offset=%s" % (
                prefix + letter, "0", size[0], size[1], offset))
    print("done")


if __name__ == "__main__":
    main()
