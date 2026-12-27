"""Build the PISH high-ready shield-rush frame set.

The source is the approved Gemini high-ready render, graphics/high-ready.jpeg.
It is keyed off its chroma-green backdrop, its green sight window is replaced
with a dark lens, the four-pixel bright border strip baked into the left edge of
the extended image is trimmed, and the art is scaled to the locked 150-pixel
height.

The raise and lower use the high-ready render itself, rotated and scaled: at
+18 degrees / 0.78 scale it sits almost exactly in the current charged idle's
screen footprint, then it rotates upright and grows to the 150-pixel high-ready
pose.  This keeps the transition internally consistent; the older idle art is
not mixed into the intermediate frames because cross-fading the two renders
produced a conspicuous double gun.

PISH A-H are the eight raise/lower steps, I-K are subtle high-ready bob
variants, and L-N are the lunge variants.

The separate charge orb reuses the approved gold heavy-bolt frames as its own
PLOR A-C overlay set, copied with zero sprite offsets so the weapon overlay
places it at an explicit screen position above the muzzle.

Run after tools/make_bolt_travel_sprites.py so PLSH A-C exists.
"""
import math
import os
import sys
from collections import deque

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from set_sprite_offsets import with_grab  # noqa: E402

SPRITES = os.path.join(ROOT, "mod", "sprites")
SOURCE = os.path.join(ROOT, "graphics", "high-ready.jpeg")

TARGET_HEIGHT = 150
SCREEN_LEFT = 18
SCREEN_BOTTOM = 168
SCREEN_SIZE = (320, 220)  # a little below the 168 weapon bottom for lunge tilt

RAISE_FRAMES = 8
LOOP_FRAMES = 3
LUNGE_FRAMES = 3


def resize_premultiplied(im, size):
    """Scale in premultiplied alpha so transparent pixels cannot darken edges."""
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def clean_source():
    """Key the green, fill the sight window, trim the border strip, and scale."""
    im = Image.open(SOURCE).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    rgb = a[:, :, :3]
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    green = (g > 1.35 * r) & (g > 1.35 * b) & (g > 80)

    # The sight window is the enclosed green component seeded here.
    seed = (650, 50)
    if not green[seed[1], seed[0]]:
        raise SystemExit("high-ready source: sight-window green seed not found")
    seen = np.zeros(green.shape, bool)
    q = deque([seed])
    seen[seed[1], seed[0]] = True
    pts = []
    while q:
        x, y = q.popleft()
        pts.append((x, y))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < green.shape[1] and 0 <= ny < green.shape[0]:
                if green[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((nx, ny))
    xs = np.array([p[0] for p in pts])
    ys = np.array([p[1] for p in pts])
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    tx = (xs - x0) / max(1, x1 - x0)
    ty = (ys - y0) / max(1, y1 - y0)
    base = np.stack([14 - 8 * ty, 30 - 16 * ty, 40 - 20 * ty], axis=1)
    band = np.exp(-((tx * 0.85 + ty * 0.35 - 0.33) / 0.16) ** 2)
    strength = 18 * band * (0.35 + 0.65 * (1 - ty))
    col = np.clip(base + strength[:, None] * np.array([0.45, 0.7, 1.0]), 0, 255)
    for (x, y), c in zip(zip(xs, ys), col):
        rgb[y, x] = c

    spill = g - np.maximum(r, b)
    alpha = np.clip(1.0 - (spill - 12.0) / (70.0 - 12.0), 0, 1)
    alpha[alpha < 0.02] = 0
    edge = spill > 8
    g2 = g.copy()
    g2[edge] = np.minimum(g[edge], np.maximum(r[edge], b[edge]) + 3)
    rgba = np.dstack([rgb[:, :, 0], g2, rgb[:, :, 2], alpha * 255]).clip(0, 255)
    clean = Image.fromarray(rgba.astype(np.uint8), "RGBA")

    # The accepted extended image has a bright four-pixel strip down the left
    # border from the outpaint.  It is not part of the gun.
    clean = clean.crop((4, 0, clean.width, clean.height))
    bbox = clean.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    art = clean.crop(bbox)
    w = round(art.width * TARGET_HEIGHT / art.height)
    return resize_premultiplied(art, (w, TARGET_HEIGHT))


def warp(src, scale, angle_deg, pivot_local, pivot_screen, out_size=SCREEN_SIZE):
    """Warp src into screen space, rotating about pivot_local -> pivot_screen."""
    th = math.radians(angle_deg)
    c = math.cos(th)
    s = math.sin(th)
    px, py = pivot_local
    Px, Py = pivot_screen
    a = c / scale
    b = s / scale
    d = -s / scale
    e = c / scale
    cc = px - (a * Px + b * Py)
    ff = py - (d * Px + e * Py)
    premul = src.convert("RGBa")
    return premul.transform(out_size, Image.AFFINE, (a, b, cc, d, e, ff),
                            resample=Image.BICUBIC).convert("RGBA")


def high_ready_pose(hr, t):
    """t=0 is the low/rotated pose; t=1 is the locked final high-ready pose."""
    scale = 0.78 + 0.22 * t
    angle = 18.0 - 18.0 * t
    return warp(hr, scale, angle, (0, hr.height), (SCREEN_LEFT, SCREEN_BOTTOM))


def high_ready_variant(hr, scale, angle):
    return warp(hr, scale, angle, (0, hr.height), (SCREEN_LEFT, SCREEN_BOTTOM))


def build_orb_frames():
    """Copy the gold heavy-bolt sprites into offset-zero PLOR overlay frames."""
    for letter in "ABC":
        src = Image.open(os.path.join(SPRITES, "PLSH%s0.png" % letter)).convert("RGBA")
        dst = os.path.join(SPRITES, "PLOR%s0.png" % letter)
        src.save(dst)
        with_grab(dst, 0, 0)
        print("PLOR%s   %dx%d  grAb (0,0)" % (letter, src.width, src.height))


def save_frame(screen, frame_index):
    bbox = screen.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    if bbox is None:
        raise SystemExit("high-ready frame %d is blank" % frame_index)
    art = screen.crop(bbox)
    letter = "ABCDEFGHIJKLMN"[frame_index]
    dst = os.path.join(SPRITES, "PISH%s0.png" % letter)
    art.save(dst)
    # bbox is in screen-space coordinates.  The engine draws the cropped
    # frame's top-left at (-grAb.x, -grAb.y), so this restores the placement.
    with_grab(dst, -bbox[0], -bbox[1])
    print("%-8s %dx%d  grAb (%d,%d)" % (
        "PISH" + letter, art.width, art.height, -bbox[0], -bbox[1]))


def main():
    print("reading", SOURCE)
    hr = clean_source()
    print("scaled high-ready %dx%d" % (hr.width, hr.height))

    frames = []
    for i in range(RAISE_FRAMES):
        frames.append(high_ready_pose(hr, i / (RAISE_FRAMES - 1)))

    # PISH I-K: subtle high-ready bob/tilt variants.
    frames.append(high_ready_variant(hr, 1.0, 0.0))
    frames.append(high_ready_variant(hr, 1.006, -0.6))
    frames.append(high_ready_variant(hr, 0.994, 0.5))

    # PISH L-N: lunge variants; keep the muzzle up, add a forward lean/zoom.
    frames.append(high_ready_variant(hr, 1.015, -1.0))
    frames.append(high_ready_variant(hr, 1.025, -1.6))
    frames.append(high_ready_variant(hr, 1.015, -0.5))

    if len(frames) != RAISE_FRAMES + LOOP_FRAMES + LUNGE_FRAMES:
        raise SystemExit("unexpected frame count")
    for i, screen in enumerate(frames):
        save_frame(screen, i)
    build_orb_frames()


if __name__ == "__main__":
    main()
