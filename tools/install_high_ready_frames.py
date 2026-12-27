"""Build the PISH high-ready shield-rush frame set.

The raise is now: a wind-up frame made from the current gold charged idle
(`PISG O`) shifted 15 px left and 30 px down, followed by the four frames from
the owner's Aseprite animation (`graphics/high-ready-raise.ase`, exported as
`high-ready-raise-0..3.png`).  Each Aseprite frame is cleaned the same way as
the original high-ready art: green keyed out, green sight window filled with a
dark lens, and the white border on the final frame removed.  All four frames
are scaled by one common factor so their relative zoom is preserved; the final
frame is the new high-ready base and the frame height is the locked 150 px.
If the `.ase` changes, re-export its four frames over the
`graphics/high-ready-raise-0..3.png` inputs first.

PISH layout:
    A       wind-up (gold charged idle shifted -15 x / +30 y)
    B-E     Aseprite frames 0-3
    F-H     high-ready bob/tilt variants
    I-K     lunge variants

The Aseprite frames' 100 ms timing is not baked into the art; the weapon
ZScript gives the raise frames three tics each.  The charge-orb overlay still
reuses the approved gold heavy-bolt frames as PLOR A-C, copied with zero
sprite offsets so its screen position is explicit.

Run after tools/make_bolt_travel_sprites.py so PLSH A-C exists.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

sys.path.insert(0, HERE)
from set_sprite_offsets import with_grab  # noqa: E402

SPRITES = os.path.join(ROOT, "mod", "sprites")
IDLE = os.path.join(SPRITES, "PISGO0.png")
RAISE_SOURCES = [
    os.path.join(ROOT, "graphics", "high-ready-raise-%d.png" % i)
    for i in range(4)
]

TARGET_HEIGHT = 150
SCREEN_LEFT = 18
SCREEN_BOTTOM = 168
WINDUP_LEFT = 15
WINDUP_DOWN = 30
SCREEN_SIZE = (320, 220)  # room below the normal 168 weapon bottom for the wind-up


def resize_premultiplied(im, size):
    """Scale in premultiplied alpha so transparent pixels cannot darken edges."""
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def content_bbox(im):
    return im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()


def clean_ase_frame(im):
    """Key the green, fill enclosed green sight glass, and drop white borders."""
    im = im.convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    green = (g > 1.35 * r) & (g > 1.35 * b) & (g > 80)

    # Flood the background green component from a green border pixel.  What
    # remains green is the enclosed sight window (or another enclosed green
    # detail), so it can be replaced with a dark lens before keying.
    seed = None
    for y in (0, im.height - 1):
        for x in range(im.width):
            if green[y, x]:
                seed = (x, y)
                break
        if seed is not None:
            break
    if seed is None:
        for x in range(im.width):
            for y in range(im.height):
                if green[y, x]:
                    seed = (x, y)
                    break
            if seed is not None:
                break
    mask = np.zeros((im.height, im.width, 3), np.uint8)
    mask[green] = (255, 0, 0)
    mask_im = Image.fromarray(mask, "RGB")
    if seed is not None:
        ImageDraw.floodfill(mask_im, seed, (0, 128, 0), thresh=0)
    labelled = np.asarray(mask_im)
    lens = (labelled[:, :, 0] == 255) & (labelled[:, :, 1] == 0) & \
           (labelled[:, :, 2] == 0) & green

    rgb = a[:, :, :3].copy()
    ys, xs = np.where(lens)
    if len(xs):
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

    # The final Aseprite frame has an opaque white edge at the right and
    # bottom.  It is not part of the art; clear those whole rows/columns.
    white = (r > 240) & (g > 240) & (b > 240) & (al > 250)
    bad_cols = white.mean(axis=0) > 0.5
    bad_rows = white.mean(axis=1) > 0.5
    if bad_cols.any():
        alpha[:, bad_cols] = 0
    if bad_rows.any():
        alpha[bad_rows, :] = 0

    edge = spill > 8
    g2 = g.copy()
    g2[edge] = np.minimum(g[edge], np.maximum(r[edge], b[edge]) + 3)
    out = np.dstack([rgb[:, :, 0], g2, rgb[:, :, 2], alpha * 255]).clip(0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def clean_idle():
    im = Image.open(IDLE).convert("RGBA")
    return im.crop(content_bbox(im))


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
    return src.convert("RGBa").transform(
        out_size, Image.AFFINE, (a, b, cc, d, e, ff),
        resample=Image.BICUBIC).convert("RGBA")


def high_ready_variant(base, scale, angle):
    return warp(base, scale, angle, (0, base.height),
                (SCREEN_LEFT, SCREEN_BOTTOM))


def save_frame(screen, frame_index):
    bbox = content_bbox(screen)
    if bbox is None:
        raise SystemExit("high-ready frame %d is blank" % frame_index)
    art = screen.crop(bbox)
    letter = "ABCDEFGHIJK"[frame_index]
    dst = os.path.join(SPRITES, "PISH%s0.png" % letter)
    art.save(dst)
    # bbox is in screen-space coordinates.  The engine draws the cropped
    # frame's top-left at (-grAb.x, -grAb.y), so this restores the placement.
    with_grab(dst, -bbox[0], -bbox[1])
    print("%-8s %dx%d  grAb (%d,%d)" % (
        "PISH" + letter, art.width, art.height, -bbox[0], -bbox[1]))


def build_orb_frames():
    """Copy the gold heavy-bolt sprites into offset-zero PLOR overlay frames."""
    for letter in "ABC":
        src = Image.open(os.path.join(SPRITES, "PLSH%s0.png" % letter)).convert("RGBA")
        dst = os.path.join(SPRITES, "PLOR%s0.png" % letter)
        src.save(dst)
        with_grab(dst, 0, 0)
        print("PLOR%s   %dx%d  grAb (0,0)" % (letter, src.width, src.height))


def main():
    cleaned = []
    bboxes = []
    for i, path in enumerate(RAISE_SOURCES):
        if not os.path.exists(path):
            raise SystemExit("missing Aseprite frame export: " + path)
        frame = clean_ase_frame(Image.open(path))
        bbox = content_bbox(frame)
        if bbox is None:
            raise SystemExit("Aseprite frame %d is blank" % i)
        cleaned.append(frame)
        bboxes.append(bbox)
        print("ase %d: bbox %s size %dx%d" % (
            i, bbox, bbox[2] - bbox[0], bbox[3] - bbox[1]))

    # One common scale for all four Aseprite frames, so their relative zoom is
    # preserved.  The final frame's content height is the 150px base height.
    final_h = bboxes[3][3] - bboxes[3][1]
    scale = TARGET_HEIGHT / final_h
    print("common Aseprite scale: %.6f" % scale)

    ase_scaled = []
    for i in range(4):
        b = bboxes[i]
        size = (max(1, round((b[2] - b[0]) * scale)),
                max(1, round((b[3] - b[1]) * scale)))
        art = resize_premultiplied(cleaned[i].crop(b), size)
        ase_scaled.append(art)
        print("ase %d scaled: %dx%d" % (i, art.width, art.height))

    # Raise: wind-up idle first, then the four Aseprite frames.
    idle = clean_idle()
    wind = Image.new("RGBA", SCREEN_SIZE, (0, 0, 0, 0))
    wind.alpha_composite(idle, (SCREEN_LEFT - WINDUP_LEFT,
                                SCREEN_BOTTOM + WINDUP_DOWN - idle.height))

    frames = [wind]
    for art in ase_scaled:
        screen = Image.new("RGBA", SCREEN_SIZE, (0, 0, 0, 0))
        screen.alpha_composite(art, (SCREEN_LEFT, SCREEN_BOTTOM - art.height))
        frames.append(screen)

    # The final Aseprite frame is the high-ready base for the bob and lunge.
    base = ase_scaled[3]
    frames.append(high_ready_variant(base, 1.0, 0.0))
    frames.append(high_ready_variant(base, 1.006, -0.6))
    frames.append(high_ready_variant(base, 0.994, 0.5))
    frames.append(high_ready_variant(base, 1.015, -1.0))
    frames.append(high_ready_variant(base, 1.025, -1.6))
    frames.append(high_ready_variant(base, 1.015, -0.5))

    if len(frames) != 11:
        raise SystemExit("unexpected frame count: %d" % len(frames))
    for i, screen in enumerate(frames):
        save_frame(screen, i)
    # The older 14-frame layout used L-N for lunge variants.
    for letter in "LMN":
        old = os.path.join(SPRITES, "PISH%s0.png" % letter)
        if os.path.exists(old):
            os.remove(old)
    build_orb_frames()


if __name__ == "__main__":
    main()
