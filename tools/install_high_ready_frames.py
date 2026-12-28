"""Build the PISH high-ready shield-rush rise frames.

The shield-rush opening is the engine-style weapon lower/recover handled in
ZScript (the charged idle art slides off-screen).  This tool builds only the
slow high-ready rise that follows.

The owner supplied a 16-frame whole-arm extension in high-ready-raise.ase.
This installer selects the first 12 frames and stops at frame 12 as the
high-ready pose; frames 13-16 (the full-arm tail) are deliberately not used.

The rise is anchored at the owner's pull-down point (-15 left / +30 down): the
selected frames are placed at that lower-left point.  The arm therefore runs
out of the bottom of the view, and the runtime weapon offset can carry the rise
in from below it.  The selected frame 12 is scaled to the locked 120px
high-ready height (this is 80% of the original 150px target: the previous 10%
reduction plus another 10% of the original size); the earlier frames share its
scale.

The 16-frame Aseprite has no white plasma markers.  The orb path is therefore
derived from the established final marker position: the old high-ready orb
top-left sat two pixels left of and three pixels below the gun art's upper-right
corner.  That same relation is applied to each selected drawing.  The weapon
ZScript uses the printed weapon-relative offsets for the layer-9 PLOR charge
orb; PSPF_ADDWEAPON adds the WEAPONTOP baseline and the rush drop.
The green backdrop and enclosed green sight window are keyed/filled as before.

There are no bob or lunge variants: PISH L is the static high-ready pose used
for the hold and the lunge.

Run after tools/make_bolt_travel_sprites.py so PLSH A-C exists.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

sys.path.insert(0, HERE)
from set_sprite_offsets import with_grab  # noqa: E402

SPRITES = os.path.join(ROOT, "mod", "sprites")
RAISE_SOURCES = [
    os.path.join(ROOT, "graphics", "high-ready-raise-%d.png" % i)
    for i in range(16)
]

# Stop on source frame 12 (index 11); frames 1-12 are the selected rise.
RISE_FRAME_COUNT = 12
PISH_LETTERS = "ABCDEFGHIJKL"

TARGET_HEIGHT = 120
ORB_SOURCE = os.path.join(SPRITES, "PLSH%s0.png")
# Final high-ready footprint.  The rise stays anchored at the pull-down point;
# ZScript supplies the downward weapon offset for the entrance from off-screen.
SCREEN_LEFT = 3
SCREEN_BOTTOM = 198
SCREEN_SIZE = (320, 220)
# Owner-tuned relation from the old marked high-ready: orb top-left relative to
# the gun art's upper-right corner (old final: corner 149,48 -> orb 147,51).
ORB_TOP_RIGHT_DX = -2
ORB_TOP_RIGHT_DY = 3


def content_bbox(im):
    return im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()


def resize_premultiplied(im, size):
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def dilate(mask, radius=3):
    """Small 4-neighbour dilation, used to take the marker's soft edge with it."""
    out = mask.copy()
    for _ in range(radius):
        nxt = out.copy()
        nxt[1:, :] |= out[:-1, :]
        nxt[:-1, :] |= out[1:, :]
        nxt[:, 1:] |= out[:, :-1]
        nxt[:, :-1] |= out[:, 1:]
        out = nxt
    return out


def white_components(mask):
    """List 4-connected components of a boolean mask."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    comps = []
    for y, x in zip(*np.where(mask)):
        if seen[y, x]:
            continue
        stack = [(int(y), int(x))]
        seen[y, x] = True
        pts = []
        while stack:
            cy, cx = stack.pop()
            pts.append((cy, cx))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        comps.append(pts)
    return comps


def clean_ase_frame(im):
    """Return (cleaned frame, plasma marker centres in canvas coordinates)."""
    im = im.convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    green = (g > 1.35 * r) & (g > 1.35 * b) & (g > 80)

    # White border strips (the final frame still has them).  Exclude those
    # before looking for the white plasma marker discs.
    white = (r > 240) & (g > 240) & (b > 240) & (al > 250)
    bad_cols = white.mean(axis=0) > 0.5
    bad_rows = white.mean(axis=1) > 0.5
    border = np.zeros_like(green, dtype=bool)
    if bad_cols.any():
        border[:, bad_cols] = True
    if bad_rows.any():
        border[bad_rows, :] = True

    # The plasma markers are isolated white discs.  The gun's own white
    # glints are much smaller; the marker components are thousands of pixels.
    markers = []
    marker_mask = np.zeros_like(green, dtype=bool)
    for pts in white_components(white & ~border):
        ys = [p[0] for p in pts]
        xs = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        w = x1 - x0 + 1
        h = y1 - y0 + 1
        if len(pts) < 1000 or h < 50:
            continue
        # The final marker is clipped by the right edge of the canvas.
        if w >= h - 2:
            cx = (x0 + x1) / 2.0
        else:
            radius = h / 2.0
            if x1 >= im.width - 12:
                cx = x0 + radius
            else:
                cx = x1 - radius
        cy = (y0 + y1) / 2.0
        markers.append((cx, cy))
        for y, x in pts:
            marker_mask[y, x] = True

    # Fill the enclosed green sight window with a dark lens, as before.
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
    if seed is not None:
        mask_im = Image.fromarray(mask, "RGB")
        from PIL import ImageDraw
        ImageDraw.floodfill(mask_im, seed, (0, 128, 0), thresh=0)
        labelled = np.asarray(mask_im)
        lens = ((labelled[:, :, 0] == 255) & (labelled[:, :, 1] == 0) &
                (labelled[:, :, 2] == 0) & green)
    else:
        lens = np.zeros_like(green, dtype=bool)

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
    clear = border | dilate(marker_mask, 3)
    alpha[clear] = 0

    edge = spill > 8
    g2 = g.copy()
    g2[edge] = np.minimum(g[edge], np.maximum(r[edge], b[edge]) + 3)
    out = np.dstack([rgb[:, :, 0], g2, rgb[:, :, 2], alpha * 255]).clip(0, 255)
    return Image.fromarray(out.astype(np.uint8), "RGBA"), markers


def save_frame(screen, frame_index):
    bbox = content_bbox(screen)
    if bbox is None:
        raise SystemExit("high-ready frame %d is blank" % frame_index)
    art = screen.crop(bbox)
    letter = PISH_LETTERS[frame_index]
    dst = os.path.join(SPRITES, "PISH%s0.png" % letter)
    art.save(dst)
    with_grab(dst, -bbox[0], -bbox[1])
    print("%-8s %dx%d  grAb (%d,%d)" % (
        "PISH" + letter, art.width, art.height, -bbox[0], -bbox[1]))


def build_orb_frames():
    """Copy the gold heavy-bolt sprites into offset-zero PLOR overlay frames."""
    for letter in "ABC":
        src = Image.open(ORB_SOURCE % letter).convert("RGBA")
        dst = os.path.join(SPRITES, "PLOR%s0.png" % letter)
        src.save(dst)
        with_grab(dst, 0, 0)
        print("PLOR%s   %dx%d  grAb (0,0)" % (letter, src.width, src.height))


def main():
    selected = RAISE_SOURCES[:RISE_FRAME_COUNT]
    cleaned = []
    bboxes = []
    for i, path in enumerate(selected):
        if not os.path.exists(path):
            raise SystemExit("missing Aseprite frame export: " + path)
        frame, _markers = clean_ase_frame(Image.open(path))
        bbox = content_bbox(frame)
        if bbox is None:
            raise SystemExit("Aseprite frame %d is blank" % i)
        cleaned.append(frame)
        bboxes.append(bbox)
        print("ase %d: bbox %s size %dx%d" % (
            i, bbox, bbox[2] - bbox[0], bbox[3] - bbox[1]))

    # The selected final frame (source frame 12) sets the locked 120px height.
    final_h = bboxes[-1][3] - bboxes[-1][1]
    scale = TARGET_HEIGHT / final_h
    print("common Aseprite scale: %.6f" % scale)

    for i, b in enumerate(bboxes):
        size = (max(1, round((b[2] - b[0]) * scale)),
                max(1, round((b[3] - b[1]) * scale)))
        art = resize_premultiplied(cleaned[i].crop(b), size)
        screen = Image.new("RGBA", SCREEN_SIZE, (0, 0, 0, 0))
        screen.alpha_composite(art, (SCREEN_LEFT, SCREEN_BOTTOM - art.height))
        right = SCREEN_LEFT + art.width
        top = SCREEN_BOTTOM - art.height
        orb = (right + ORB_TOP_RIGHT_DX, top + ORB_TOP_RIGHT_DY)
        print("PISH %s: scaled %dx%d  orb offset %s" % (
            PISH_LETTERS[i], art.width, art.height, orb))
        save_frame(screen, i)

    # Remove any leftover frames beyond the selected rise.
    last = PISH_LETTERS[-1]
    for code in range(ord(last) + 1, ord("Z") + 1):
        old = os.path.join(SPRITES, "PISH%s0.png" % chr(code))
        if os.path.exists(old):
            os.remove(old)
    build_orb_frames()


if __name__ == "__main__":
    main()
