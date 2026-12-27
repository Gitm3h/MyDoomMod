"""Build the shield blast and shield rush explosion sprites.

Both effects use the same warm-orange energy palette, the same 10-frame timing
and the same expanding-then-collapsing radius curve.  The blast set (PLSB) is a
full sphere.  The rush set (PLSG) is the exact upper half of the same sphere,
so it reads as a ground-detonated hemisphere with a flat base at the actor
origin.

Frames are full 160x160 canvases with the sprite centre at (80,80); the 20-tic
animation runs at two tics per frame.

    PLSB A-J   shield blast, full sphere
    PLSG A-J   shield rush, upper hemisphere

Usage:
    python tools/make_shield_explosions.py
"""
import os
import struct
import zlib

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")
LETTERS = "ABCDEFGHIJ"
SIZE = 160
CENTER = (SIZE - 1) / 2.0
RADIUS_MAX = 62.0
OFFSET = (SIZE // 2, SIZE // 2)
# Expansion ramp, apex, then collapse and fade back into the detonation point.
RADII = (0.22, 0.44, 0.64, 0.82, 0.96, 1.00, 0.86, 0.68, 0.47, 0.26)
LEVELS = (0.50, 0.70, 0.86, 0.96, 1.00, 0.94, 0.82, 0.66, 0.45, 0.22)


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


def octave_noise(res, seed):
    rng = np.random.default_rng(seed)
    grid = (rng.random((res + 1, res + 1)) * 255).astype(np.uint8)
    up = Image.fromarray(grid).resize((SIZE, SIZE), Image.BICUBIC)
    return np.asarray(up, dtype=np.float32) / 255.0


# Fixed plasma texture shared by both effects, so the hemisphere is literally
# the upper half of the sphere's animation.
NOISE_A = (
    octave_noise(5, 11) * 0.50
    + octave_noise(12, 12) * 0.30
    + octave_noise(25, 13) * 0.20
)
NOISE_B = octave_noise(7, 21) * 0.60 + octave_noise(18, 22) * 0.40
YY, XX = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
DX = XX - CENTER
DY = YY - CENTER


def smoothstep(lo, hi, value):
    return np.clip((value - lo) / (hi - lo), 0.0, 1.0) ** 2 * (3.0 - 2.0 * np.clip(
        (value - lo) / (hi - lo), 0.0, 1.0))


def make_frame(index, hemisphere):
    radius = RADIUS_MAX * RADII[index]
    dist = np.sqrt(DX * DX + DY * DY)
    rho = dist / radius
    theta = np.arctan2(DY, DX)
    level = LEVELS[index]
    collapse = index >= 6

    fill = 0.48 + 0.34 * NOISE_A + 0.18 * (1.0 - NOISE_B)
    if collapse:
        fill = 0.55 + 0.30 * NOISE_A + 0.25 * (1.0 - NOISE_B)

    # A glowing sphere: pale interior, bright rim, soft halo outside.
    z = np.sqrt(np.clip(1.0 - rho * rho, 0.0, 1.0))
    light = 0.72 + 0.28 * np.clip(
        ((-DX * 0.55 - DY * 0.35) / max(radius, 1.0)) + z * 0.35, 0.0, 1.0
    )
    rim = np.exp(-((rho - 0.94) / 0.07) ** 2)
    core = np.exp(-(rho / 0.38) ** 2)
    halo = np.where(
        rho > 1.0,
        np.exp(-np.clip(rho - 1.0, 0.0, 8.0) / 0.20),
        np.exp(-np.clip(1.0 - rho, 0.0, 8.0) / 0.025),
    )
    body = smoothstep(1.04, 0.97, rho)
    filaments = (
        (0.5 + 0.5 * np.sin(theta * 7.0 + rho * 9.0 + index * 0.35))
        * np.exp(-((rho - 0.78) / 0.26) ** 2)
        * 0.22
    )
    field = np.clip(
        fill * light
        + rim * 0.85
        + core * 0.55 * (0.6 + 0.4 * level)
        + filaments,
        0.0,
        1.8,
    )
    alpha = (body * (0.55 + 0.45 * light) + rim * 0.35 + halo * 0.22) * level
    alpha = np.clip(alpha, 0.0, 1.0)
    if hemisphere:
        alpha = np.where(YY <= CENTER, alpha, 0.0)

    stops = (0.0, 0.45, 0.85, 1.25, 1.8)
    colors = (
        (118, 28, 6),
        (255, 92, 18),
        (255, 176, 72),
        (255, 233, 172),
        (255, 252, 238),
    )
    rgb = np.empty((SIZE, SIZE, 3), dtype=np.float32)
    for channel in range(3):
        rgb[:, :, channel] = np.interp(
            field, stops, [color[channel] for color in colors]
        )
    rgba = np.dstack(
        (np.clip(rgb, 0, 255).astype(np.uint8), (alpha * 255.0).astype(np.uint8))
    )
    return Image.fromarray(rgba, "RGBA")


def main():
    for prefix, hemisphere in (("PLSB", False), ("PLSG", True)):
        for i, letter in enumerate(LETTERS):
            im = make_frame(i, hemisphere)
            path = os.path.join(SPRITES, "%s%s0.png" % (prefix, letter))
            save(im, path, OFFSET)
            size, offset = verify(path)
            print("%-5s %2s  %dx%d  offset=%s" % (
                prefix + letter, "0", size[0], size[1], offset))
    print("done")


if __name__ == "__main__":
    main()
