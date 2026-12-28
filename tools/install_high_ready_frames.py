"""Build the PISH high-ready shield-rush rise frames.

The shield-rush opening is the engine-style weapon lower/recover handled in
ZScript (the charged idle art slides off-screen).  This tool builds only the
slow high-ready rise that follows:

    PISH A-G  four frames exported from graphics/high-ready-raise.ase plus
              three generated in-between frames

The owner's four key drawings are kept at PISH A, C, E and G.  The frames at
B, D and F are generated midpoints between the adjacent key drawings (A->B,
B->C, C->D in source order): each is an alpha-weighted 50/50 blend resized to
the midpoint of the two key drawings' footprints.  These are generated
in-betweens, not hand-drawn art, and they keep the same lower-left anchor.

The rise is anchored at the owner's pull-down point (-15 left / +30 down): the
frames are placed at that lower-left point instead of the old 150px high-ready
screen position.  The arm therefore runs out of the bottom of the view, and the
runtime weapon offset can carry the rise in from below it.

The current Aseprite file marks the desired plasma position with a white disc
in each frame.  Those discs are not artwork: they are detected, removed from
the gun frames, and reported as the per-frame plasma locations.  The weapon
ZScript uses those locations for the layer-9 PLOR charge orb.  The orb layer
uses PSPF_ADDWEAPON, so the printed offsets are weapon-relative; the engine
adds its WEAPONTOP baseline and the rush's weapon-layer drop when drawing it.
The green backdrop and enclosed green sight window are keyed/filled as before.

There are no bob or lunge variants: PISH G is the static high-ready pose used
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
    for i in range(4)
]

TARGET_HEIGHT = 150
ORB_SOURCE = os.path.join(SPRITES, "PLSH%s0.png")
PISH_LETTERS = "ABCDEFG"
# Final high-ready footprint.  The rise stays anchored at the pull-down point;
# ZScript supplies the downward weapon offset for the entrance from off-screen.
SCREEN_LEFT = 3
SCREEN_BOTTOM = 198
SCREEN_SIZE = (320, 220)
# Owner-tuned orb placement: every PLOR offset printed below (and used by
# ZScript) is shifted this many screen pixels right/down from the marker centre.
ORB_NUDGE_X = 8
ORB_NUDGE_Y = 0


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


def make_in_between(a, b):
    """Blend adjacent key drawings into a midpoint drawing.

    Both drawings are resampled to the midpoint footprint so their lower-left
    anchors line up.  Color is alpha-weighted; alpha is the union of the two
    silhouettes so the in-between does not turn semi-transparent.
    """
    size = ((a.width + b.width + 1) // 2,
            (a.height + b.height + 1) // 2)
    aa = resize_premultiplied(a, size)
    bb = resize_premultiplied(b, size)
    A = np.asarray(aa).astype(np.float32) / 255.0
    B = np.asarray(bb).astype(np.float32) / 255.0
    a_alpha = A[:, :, 3:4]
    b_alpha = B[:, :, 3:4]
    weight_a = 0.5 * a_alpha
    weight_b = 0.5 * b_alpha
    denom = np.maximum(weight_a + weight_b, 1e-6)
    alpha = np.maximum(a_alpha, b_alpha)
    rgb = (A[:, :, :3] * weight_a + B[:, :, :3] * weight_b) / denom
    out = np.concatenate([np.clip(rgb, 0, 1), alpha], axis=2)
    return Image.fromarray((out * 255 + 0.5).clip(0, 255).astype(np.uint8), "RGBA")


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


def orb_content_center():
    """Visible centre of the 27px PLOR orb inside its overlay frame."""
    im = Image.open(ORB_SOURCE % "A").convert("RGBA")
    bbox = content_bbox(im)
    return ((bbox[0] + bbox[2] - 1) / 2.0,
            (bbox[1] + bbox[3] - 1) / 2.0)


def build_orb_frames():
    """Copy the gold heavy-bolt sprites into offset-zero PLOR overlay frames."""
    for letter in "ABC":
        src = Image.open(ORB_SOURCE % letter).convert("RGBA")
        dst = os.path.join(SPRITES, "PLOR%s0.png" % letter)
        src.save(dst)
        with_grab(dst, 0, 0)
        print("PLOR%s   %dx%d  grAb (0,0)" % (letter, src.width, src.height))


def main():
    cleaned = []
    bboxes = []
    all_markers = []
    for i, path in enumerate(RAISE_SOURCES):
        if not os.path.exists(path):
            raise SystemExit("missing Aseprite frame export: " + path)
        frame, markers = clean_ase_frame(Image.open(path))
        if len(markers) != 1:
            raise SystemExit("expected one plasma marker in frame %d, found %d"
                             % (i, len(markers)))
        bbox = content_bbox(frame)
        if bbox is None:
            raise SystemExit("Aseprite frame %d is blank" % i)
        cleaned.append(frame)
        bboxes.append(bbox)
        all_markers.append(markers[0])
        print("ase %d: bbox %s size %dx%d marker (%0.1f,%0.1f)" % (
            i, bbox, bbox[2] - bbox[0], bbox[3] - bbox[1],
            markers[0][0], markers[0][1]))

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

    # Keyframe marker centres in screen space.  The rise adds one generated
    # in-between between each pair of adjacent key drawings; its marker
    # position is the midpoint of the two key markers.
    ocx, ocy = orb_content_center()
    key_screens = []
    key_markers = []
    for i in range(4):
        art = ase_scaled[i]
        screen = Image.new("RGBA", SCREEN_SIZE, (0, 0, 0, 0))
        screen.alpha_composite(art, (SCREEN_LEFT, SCREEN_BOTTOM - art.height))
        key_screens.append(screen)
        mx, my = all_markers[i]
        b = bboxes[i]
        sx = SCREEN_LEFT + (mx - b[0]) * scale
        sy = SCREEN_BOTTOM - (b[3] - my) * scale
        key_markers.append((sx, sy))

    sequence = []
    for i in range(4):
        sequence.append((key_screens[i], key_markers[i],
                         "key %d" % i))
        if i < 3:
            art = make_in_between(ase_scaled[i], ase_scaled[i + 1])
            screen = Image.new("RGBA", SCREEN_SIZE, (0, 0, 0, 0))
            screen.alpha_composite(art, (SCREEN_LEFT, SCREEN_BOTTOM - art.height))
            mid = ((key_markers[i][0] + key_markers[i + 1][0]) / 2.0,
                   (key_markers[i][1] + key_markers[i + 1][1]) / 2.0)
            sequence.append((screen, mid, "in-between %d-%d" % (i, i + 1)))

    if len(sequence) != len(PISH_LETTERS):
        raise SystemExit("unexpected frame count: %d" % len(sequence))

    for i, (screen, (sx, sy), label) in enumerate(sequence):
        top_left = (round(sx - ocx + ORB_NUDGE_X),
                    round(sy - ocy + ORB_NUDGE_Y))
        # Weapon-relative: ZScript leaves PSPF_ADDWEAPON on for this layer.
        print("PISH %s (%s): centre screen (%0.2f,%0.2f) orb offset %s"
              % (PISH_LETTERS[i], label, sx, sy, top_left))

    for i, (screen, _marker, _label) in enumerate(sequence):
        save_frame(screen, i)
    # The old layout had a pull-down frame and extra hold/lunge variants.
    for letter in "HIJKLMN":
        old = os.path.join(SPRITES, "PISH%s0.png" % letter)
        if os.path.exists(old):
            os.remove(old)
    build_orb_frames()


if __name__ == "__main__":
    main()
