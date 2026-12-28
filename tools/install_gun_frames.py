"""Install the owner's gun frames as the pistol's PISG frames.

Mapping (source frames -> sprites):
    gun-03.png -> PISGA0   idle / running
    gun-02.png -> PISGB0   transition when firing starts
    gun-01.png -> PISGC0   aim / firing base
    gun-04.png -> PISGD0   firing flash
    gun-05.png -> PISGE0   recoil peak
    gun-06.png -> PISGF0   recovery
    gun-idle-01.png -> PISGG0   idle loop frame 1
    gun-idle-02.png -> PISGH0   idle loop frame 2
    gun-idle-03.png -> PISGI0   idle loop frame 3
    gun-idle-04.png -> PISGJ0   idle loop frame 4
    gun-idle-05.png -> PISGK0   idle loop frame 5
    gun-idle-06.png -> PISGL0   idle loop frame 6
    gun-idle-07.png -> PISGM0   idle loop frame 7
    gun-idle-08.png -> PISGN0   idle loop frame 8

Charged full-charge variants (same geometry; saturated blue parts remapped to
the shield blast/rush's warmer gold).  The blue wire on the forearm gauntlet
is exempted via the per-source masks in graphics/source/forearm-wire/ so it
stays blue:
    gun-02.png      -> PICBA0   charged hold-pose / transition variant
    gun-02.png      -> PICBB0   glowing charged hold pose (pose-native bloom)
    gun-ready-02.png -> PICBC0  charged ready flick frame 1
    gun-ready-03.png -> PICBD0  charged ready flick frame 2
    gun-ready-02.png -> PIRFC0  uncharged ready flick frame 1 (recovery)
    gun-ready-03.png -> PIRFD0  uncharged ready flick frame 2 (recovery)
    gun-03.png      -> PISGO0   static idle fallback
    gun-idle-01..08 -> PISGP0..PISGW0   gold charged idle loop frames 1-8

Derived transition frames:
    gun-04.png -> orange + graphics/source/orange.pulse.png -> PISGX0
        one-tic heavy-shot orange pulse
    gun-03.png -> one-third gold + graphics/source/Y.additive.png -> PISGY0
        first idle charge-up transition
    gun-03.png -> two-thirds gold + graphics/source/Z.additive.png -> PISGZ0
        second idle charge-up transition

Heavy-shot-only recoil variants (normal D/E/F drop 4 virtual pixels):
    gun-04.png -> PISGX0 with +12 extra px (total 16) for the pulse
    gun-05.png -> PISG[0 with +16 extra px (total 20) for the peak
    gun-06.png -> PISG]0 with +8 extra px (total 12) for recovery

Heavy-only return steps (separate PIHR sprite name, same E/F art):
    gun-05.png -> PIHRA0 with +12 extra px (total 16)
    gun-06.png -> PIHRB0 with +4 extra px (total 8)
    gun-06.png -> PIHRC0 with +0 extra px (total 4)

Heavy-shot first arc on the firing flashes:
    gun-04.png -> orange D + 2nd.flash.png + heavy-arcs/first2.png -> PIHFA0
    gun-04.png -> orange D + orange.pulse.png + heavy-arcs/first.png -> PISGX0

Heavy-shot electricity from the seven unique panels of the new grid (panels 4
and 5 are the same bolt layout, so panel 5 is dropped; heavy-arcs/, rebuilt at
28% of the full grid cells so the glow fits):
    PISG[0 <- big1.png (panel 3) UNDER gun
    PIHRA0 <- big2.png (panel 4) UNDER gun
    PISG]0 <- big3.png (panel 6) UNDER gun
    PIHSA0 <- clean C + small1.png (panel 7) OVER gun
    PIHSB0 <- clean C + small2.png (panel 8) OVER gun
    PIHRB0/PIHRC0 stay clean

The firing frames B-F are not recolored.

The source PNGs live in graphics/generated/. The additive glow layers in
graphics/source/ are composited at the final sprite size. The art is anchored by its visible
left edge and bottom edge, not by the PNG canvas: the sources have different
widths and transparent margins. BASE sets
the overall size; the idle frames are BASE, the transition is enlarged relative
to it, and all four firing frames (C-F) use the firing pull. Idle puts its
visible left edge at `--left` virtual pixels; the firing pose C-F uses
`--fire-left` so its bore sits under the crosshair at x=160. The transition
pose B (gun-02) uses the midpoint of those two anchors, so the gun moves in two
steps each way. All frames put their visible bottom at `--bottom` (168 is the
top of the status bar). The default idle left edge is just clear of the health
count at 320x200.

The firing frames D/E/F are pulled down by an extra `--recoil-drop` virtual
pixels (4 by default); the aim frame C is not, so the weapon snaps back to its
normal height when the recoil cycle returns to C. This is a vertical sprite
offset only, not a repaint of the art.

Usage:
    python tools/install_gun_frames.py
    python tools/install_gun_frames.py --base 0.8
    python tools/install_gun_frames.py --left 18 --fire-left 52 --depth2 1.12 --depth1 1.20
"""
import argparse
import colorsys
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPHICS = os.path.join(ROOT, "graphics")
GENERATED = os.path.join(GRAPHICS, "generated")
SOURCE = os.path.join(GRAPHICS, "source")
SPRITES = os.path.join(ROOT, "mod", "sprites")

PULSE_OVERLAY = os.path.join(SOURCE, "orange.pulse.png")
SECOND_FLASH_OVERLAY = os.path.join(SOURCE, "2nd.flash.png")
HEAVY_ARC_DIR = os.path.join(SOURCE, "heavy-arcs")
FOREARM_WIRE_DIR = os.path.join(SOURCE, "forearm-wire")
FOREARM_WIRE_SOURCES = (
    {"gun-02.png", "gun-03.png", "gun-04.png",
     "gun-ready-02.png", "gun-ready-03.png"}
    | {"gun-idle-%02d.png" % i for i in range(1, 9)}
)
HEAVY_X_ARC = "first.png"
HEAVY_PIHF_ARC = "first2.png"
# Big surges are layered UNDER the gun so the weapon hides their centres; the
# late small surges are layered OVER the gun on the recovered C pose.
HEAVY_UNDER_ARCS = {
    "PISG[0": "big1.png",
    "PIHRA0": "big2.png",
    "PISG]0": "big3.png",
}
HEAVY_C_OVER_ARCS = {
    "PIHSA0": "small1.png",
    "PIHSB0": "small2.png",
}
CHARGE_FADE_STEPS = (
    ("Y", 1.0 / 3.0, os.path.join(SOURCE, "Y.additive.png")),
    ("Z", 2.0 / 3.0, os.path.join(SOURCE, "Z.additive.png")),
)

# Virtual-screen placement. Measured against the health digits in game: with
# the old left 82 a visible gap of ~215 px remained; with the visible left
# edge at x=18 the gun's visible edge lands ~3 screen px clear of the health
# digits (health ends ~251 px, gun starts ~254 px) at the current window size.
LEFT = 18
BOTTOM = 168

# Horizontal anchor for the firing pose (C-F). These four frames put their bore
# about 33.6 virtual pixels left of the crosshair at the idle `--left` anchor;
# moving them 34 px right puts the bore at x=160. The idle pose keeps its own
# anchor. Previously the engine compensated for the off-centre firing pose with
# a -10.5 world-unit lateral bolt offset; the bolt now spawns on the centre line
# with the firing pose.
FIRE_LEFT = 52
FIRE_FRAMES = {"gun-01.png", "gun-04.png", "gun-05.png", "gun-06.png"}
# The single in-between pose. The same B states play on lead-in and on release,
# so using the midpoint of the idle and firing anchors smooths both directions.
TRANSITION_FRAMES = {"gun-02.png"}

# Overall size of the installed set relative to the source PNGs. 0.85 is ~15%
# smaller than the previous full-size placement.
BASE = 0.85

# Extra downward screen offset for the firing frames D/E/F. The aim pose C is
# the reset frame and is not offset.
RECOIL_DROP = 4
DROP_FRAMES = {"gun-04.png", "gun-05.png", "gun-06.png"}

# Heavy shots get their own deeper versions of the recoil poses. These are extra
# pixels on top of the normal drop above; the totals with the defaults are
# 16 px for the pulse, 20 px for the peak and 12 px for recovery (double the
# first heavy pass of 8/10/6).
HEAVY_X_EXTRA_DROP = 12
HEAVY_E_EXTRA_DROP = 16
HEAVY_F_EXTRA_DROP = 8
HEAVY_RECOIL_FRAMES = {
    "gun-05.png": ("PISG[0", HEAVY_E_EXTRA_DROP),
    "gun-06.png": ("PISG]0", HEAVY_F_EXTRA_DROP),
}
# Steps back up toward the aim pose. Each tuple is (sprite, extra pixels beyond
# the normal firing drop). They use a separate sprite name because all 28
# usable PISG frame letters (A-Z, [, ]) are already taken.
HEAVY_RETURN_FRAMES = {
    "gun-05.png": (("PIHRA0", 12),),
    "gun-06.png": (("PIHRB0", 4), ("PIHRC0", 0)),
}

# Depth pull relative to BASE: gun-03 idle is the baseline, gun-02 comes toward
# the viewer, and the firing pose plus all three recoil frames use the same
# firing pull.
SCALES = {
    "gun-03.png": 1.0,
    "gun-02.png": 1.12,
    "gun-01.png": 1.20,
    "gun-04.png": 1.20,
    "gun-05.png": 1.20,
    "gun-06.png": 1.20,
    "gun-idle-01.png": 1.0,
    "gun-idle-02.png": 1.0,
    "gun-idle-03.png": 1.0,
    "gun-idle-04.png": 1.0,
    "gun-idle-05.png": 1.0,
    "gun-idle-06.png": 1.0,
    "gun-idle-07.png": 1.0,
    "gun-idle-08.png": 1.0,
}

JOBS = [
    ("gun-03.png", "PISGA0"),   # idle / running
    ("gun-02.png", "PISGB0"),   # transition
    ("gun-01.png", "PISGC0"),   # aim / firing base
    ("gun-04.png", "PISGD0"),   # firing flash
    ("gun-05.png", "PISGE0"),   # recoil peak
    ("gun-06.png", "PISGF0"),   # recovery
    ("gun-idle-01.png", "PISGG0"),   # idle loop 1
    ("gun-idle-02.png", "PISGH0"),   # idle loop 2
    ("gun-idle-03.png", "PISGI0"),   # idle loop 3
    ("gun-idle-04.png", "PISGJ0"),   # idle loop 4
    ("gun-idle-05.png", "PISGK0"),   # idle loop 5
    ("gun-idle-06.png", "PISGL0"),   # idle loop 6
    ("gun-idle-07.png", "PISGM0"),   # idle loop 7
    ("gun-idle-08.png", "PISGN0"),   # idle loop 8
]

# Full-charge art. These are derived from the blue frames above, not separate
# hand-drawn sources; keep them in step with any idle/transition-art update.
CHARGED_JOBS = {
    "gun-02.png": "PICBA0",	# charged hold-pose variant of transition frame B
    "gun-03.png": "PISGO0",
    "gun-idle-01.png": "PISGP0",
    "gun-idle-02.png": "PISGQ0",
    "gun-idle-03.png": "PISGR0",
    "gun-idle-04.png": "PISGS0",
    "gun-idle-05.png": "PISGT0",
    "gun-idle-06.png": "PISGU0",
    "gun-idle-07.png": "PISGV0",
    "gun-idle-08.png": "PISGW0",
}

# Ready-flick frames.  The charged versions sit between the ready pose (PICB A)
# and the glow pulse: ready -> flick 1 -> flick 2 -> glow.  The uncharged
# versions play during the shield-blast recovery while the gun rises.
# Each source maps to (uncharged sprite, charged sprite).
READY_FLICK_FRAMES = {
    "gun-ready-02.png": ("PIRFC0", "PICBC0"),
    "gun-ready-03.png": ("PIRFD0", "PICBD0"),
}

# Selective blue-to-orange remap. Blue hues 180-270 degrees (the sky/plasma
# ramp) are remapped onto an orange ramp: light cyan -> light orange, deep blue
# -> red-orange. Saturation and value are preserved so the glow keeps its
# brightness. Warm glove/armor pixels and neutral steel never match the hue and
# saturation gate. These values were tuned against the idle gun's previews.
BLUE_HUE_LOW = 0.50
BLUE_HUE_HIGH = 0.75
BLUE_MIN_SAT = 0.35
BLUE_MIN_VALUE = 0.15
ORANGE_HUE_LIGHT = 0.10
ORANGE_HUE_DARK = 0.02
# Charged idle glow, tuned to the shield blast/rush palette: deeper red-orange
# in the dark channels, brighter gold in the highlights, with the saturation
# raised toward the explosion's hot filaments.
GOLD_HUE_BASE = 0.04
GOLD_HUE_PER_VALUE = 0.055
GOLD_SAT_SCALE = 1.5
GOLD_SAT_ADD = 0.12
# The shield-blast hold pose uses a glow built from its own charged energy
# pixels.  Do not apply the idle Y/Z additive layers here: those were painted
# for the idle pose's geometry and float off this hold pose.

sys.path.insert(0, HERE)
from set_sprite_offsets import with_grab  # noqa: E402


def resize_premultiplied(im, size):
    """Scale in premultiplied alpha so transparent black cannot darken edges."""
    return im.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")


def forearm_wire_mask(src_name, size):
    """Return the blue forearm-wire mask for this source, fitted to `size`."""
    if src_name not in FOREARM_WIRE_SOURCES:
        return None
    path = os.path.join(FOREARM_WIRE_DIR, src_name)
    if not os.path.exists(path):
        raise SystemExit("missing forearm-wire mask: " + path)
    mask = Image.open(path).convert("L")
    if mask.size != size:
        mask = mask.resize(size, Image.Resampling.LANCZOS)
        mask = mask.point(lambda p: 255 if p > 64 else 0)
    return mask


def recolor_blue_parts(im, gold=False, preserve_mask=None):
    """Remap saturated blue/cyan parts to orange (or charged-idle gold).

    `preserve_mask` marks the blue forearm wire that stays blue in charged art.
    """
    out = im.copy()
    pixels = out.load()
    preserved = preserve_mask.load() if preserve_mask is not None else None
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = pixels[x, y]
            if a == 0:
                continue
            if preserved is not None and preserved[x, y]:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s < BLUE_MIN_SAT or v < BLUE_MIN_VALUE:
                continue
            if h < BLUE_HUE_LOW or h > BLUE_HUE_HIGH:
                continue
            t = (h - BLUE_HUE_LOW) / (BLUE_HUE_HIGH - BLUE_HUE_LOW)
            if gold:
                new_h = GOLD_HUE_BASE + v * GOLD_HUE_PER_VALUE
                new_s = min(1.0, s * GOLD_SAT_SCALE + GOLD_SAT_ADD)
            else:
                new_h = ORANGE_HUE_LIGHT + t * (ORANGE_HUE_DARK - ORANGE_HUE_LIGHT)
                new_s = s
            nr, ng, nb = colorsys.hsv_to_rgb(new_h, new_s, v)
            pixels[x, y] = (round(nr * 255), round(ng * 255), round(nb * 255), a)
    return out


def mix_frames(base, target, amount):
    """Blend one sprite toward another; alpha is the union of both frames."""
    out = base.copy()
    bp = out.load()
    tp = target.load()
    for y in range(out.height):
        for x in range(out.width):
            br, bg, bb, ba = bp[x, y]
            tr, tg, tb, ta = tp[x, y]
            bp[x, y] = (
                round(br * (1.0 - amount) + tr * amount),
                round(bg * (1.0 - amount) + tg * amount),
                round(bb * (1.0 - amount) + tb * amount),
                max(ba, ta),
            )
    return out


def add_glow_layer(base, glow):
    """Add an additive glow layer already in (or sized to) the frame."""
    if glow.size != base.size:
        glow = resize_premultiplied(glow, base.size)
    out = base.copy()
    bp = out.load()
    gp = glow.load()
    for y in range(out.height):
        for x in range(out.width):
            br, bg, bb, ba = bp[x, y]
            gr, gg, gb, ga = gp[x, y]
            if ga == 0:
                continue
            a = ga / 255.0
            bp[x, y] = (
                min(255, round(br + gr * a)),
                min(255, round(bg + gg * a)),
                min(255, round(bb + gb * a)),
                max(ba, ga),
            )
    return out


def add_overlay(base, path):
    """Add an additive glow layer (resizing it to the installed frame size)."""
    if not os.path.exists(path):
        raise SystemExit("missing glow layer: " + path)
    glow = Image.open(path).convert("RGBA")
    return add_glow_layer(base, glow)


def make_hold_pose_glow(blue, charged, preserve_mask=None):
    """Build a glow for the hold pose from its own charged energy pixels.

    The idle charge-up additive layers were painted around the idle gun's
    geometry and do not line up with the hold pose.  Pixels that changed in the
    blue->gold charge remap identify this pose's energy cells/coils, so blur
    those pixels outward and brighten their cores.  Same geometry as *charged*.

    `preserve_mask` restores the forearm wire after the orange bloom has been
    composited, so the glow cannot tint the blue wire.
    """
    b = np.array(blue.convert("RGBA")).astype(np.float32)
    g = np.array(charged.convert("RGBA")).astype(np.float32)
    diff = np.abs(g[:, :, :3] - b[:, :, :3]).sum(axis=2)
    mask = (diff > 18.0) & (g[:, :, 3] > 0)

    source = np.zeros_like(g)
    source[mask, :3] = g[mask, :3]
    source[mask, 3] = 255.0

    def blur(radius):
        im = Image.fromarray(np.clip(source, 0, 255).astype(np.uint8), "RGBA")
        im = im.convert("RGBa").filter(ImageFilter.GaussianBlur(radius)).convert("RGBA")
        return np.array(im).astype(np.float32)

    frame = g.copy()
    frame[mask, :3] = np.clip(g[mask, :3] * 1.18, 0, 255)
    glow = np.clip(blur(1.2) * 0.9 + blur(3.5) * 0.8, 0, 255)
    a = glow[:, :, 3:4] / 255.0
    frame[:, :, :3] = np.clip(frame[:, :, :3] + glow[:, :, :3] * a, 0, 255)
    frame[:, :, 3] = np.maximum(frame[:, :, 3], glow[:, :, 3])
    if preserve_mask is not None:
        keep = np.array(preserve_mask.convert("L")) > 0
        frame[keep] = b[keep]
    return Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8), "RGBA")


def load_heavy_arc(name):
    path = os.path.join(HEAVY_ARC_DIR, name)
    if not os.path.exists(path):
        raise SystemExit("missing heavy arc: " + path)
    return Image.open(path).convert("RGBA")


def add_layer_over(base, overlay):
    """Normal alpha-composite an effect layer over the sprite."""
    if overlay.size != base.size:
        overlay = resize_premultiplied(overlay, base.size)
    out = base.copy()
    out.alpha_composite(overlay)
    return out


def add_layer_under(gun, overlay):
    """Normal alpha-composite the effect layer, then draw the gun over it."""
    if overlay.size != gun.size:
        overlay = resize_premultiplied(overlay, gun.size)
    out = Image.new("RGBA", gun.size, (0, 0, 0, 0))
    out.alpha_composite(overlay)
    out.alpha_composite(gun)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--left", type=int, default=LEFT)
    ap.add_argument("--fire-left", type=int, default=FIRE_LEFT,
                    help="visible-left anchor for firing frames C-F; default 52 puts the bore at x=160")
    ap.add_argument("--bottom", type=int, default=BOTTOM)
    ap.add_argument("--base", type=float, default=BASE)
    ap.add_argument("--recoil-drop", type=int, default=RECOIL_DROP,
                    help="extra downward virtual pixels for firing frames D/E/F; C resets")
    ap.add_argument("--depth3", "--scale3", dest="depth3", type=float, default=SCALES["gun-03.png"])
    ap.add_argument("--depth2", "--scale2", dest="depth2", type=float, default=SCALES["gun-02.png"])
    ap.add_argument("--depth1", "--scale1", dest="depth1", type=float, default=SCALES["gun-01.png"])
    args = ap.parse_args()
    scales = {
        "gun-03.png": args.base * args.depth3,
        "gun-02.png": args.base * args.depth2,
        "gun-01.png": args.base * args.depth1,
        "gun-04.png": args.base * args.depth1,
        "gun-05.png": args.base * args.depth1,
        "gun-06.png": args.base * args.depth1,
        "gun-idle-01.png": args.base * args.depth3,
        "gun-idle-02.png": args.base * args.depth3,
        "gun-idle-03.png": args.base * args.depth3,
        "gun-idle-04.png": args.base * args.depth3,
        "gun-idle-05.png": args.base * args.depth3,
        "gun-idle-06.png": args.base * args.depth3,
        "gun-idle-07.png": args.base * args.depth3,
        "gun-idle-08.png": args.base * args.depth3,
        "gun-ready-02.png": args.base * args.depth2,
        "gun-ready-03.png": args.base * args.depth2,
    }

    transition_left = (args.left + args.fire_left) // 2
    for src_name, sprite in JOBS:
        src_path = os.path.join(GENERATED, src_name)
        if not os.path.exists(src_path):
            raise SystemExit("missing source: " + src_path)
        src = Image.open(src_path).convert("RGBA")
        scale = scales[src_name]
        if scale != 1.0:
            size = (max(1, round(src.width * scale)), max(1, round(src.height * scale)))
            out = resize_premultiplied(src, size)
        else:
            out = src
        bbox = out.getchannel("A").getbbox()
        if bbox is None:
            raise SystemExit("blank source: " + src_path)
        l, t, r, b = bbox
        if src_name in FIRE_FRAMES:
            anchor_left = args.fire_left
        elif src_name in TRANSITION_FRAMES:
            anchor_left = transition_left
        else:
            anchor_left = args.left
        frame_left = anchor_left - l
        frame_top = args.bottom - b + (args.recoil_drop if src_name in DROP_FRAMES else 0)
        dst = os.path.join(SPRITES, sprite + ".png")
        out.save(dst)
        with_grab(dst, -frame_left, -frame_top)
        print("%-8s <- %-12s %dx%d  grAb (%d,%d)" % (
            sprite, src_name, out.width, out.height, -frame_left, -frame_top))

        # Heavy-shot small surges on the recovered C pose: arcs OVER the gun.
        # The normal C frame stays clean for every other use.
        if src_name == "gun-01.png":
            for surge_sprite, arc_name in HEAVY_C_OVER_ARCS.items():
                surge_base = add_layer_over(out, load_heavy_arc(arc_name))
                surge_dst = os.path.join(SPRITES, surge_sprite + ".png")
                surge_base.save(surge_dst)
                with_grab(surge_dst, -frame_left, -frame_top)
                print("%-8s <- %-12s C + %s over gun" % (
                    surge_sprite, src_name, arc_name))

        charged_sprite = CHARGED_JOBS.get(src_name)
        orange = None
        charged_gold = None
        if charged_sprite is not None or src_name == "gun-03.png":
            wire = forearm_wire_mask(src_name, out.size)
            charged_gold = recolor_blue_parts(out, gold=True, preserve_mask=wire)
        if src_name == "gun-04.png":
            wire = forearm_wire_mask(src_name, out.size)
            orange = recolor_blue_parts(out, preserve_mask=wire)
        if charged_sprite is not None:
            charged_dst = os.path.join(SPRITES, charged_sprite + ".png")
            charged_gold.save(charged_dst)
            with_grab(charged_dst, -frame_left, -frame_top)
            print("%-8s <- %-12s gold charged variant" % (charged_sprite, src_name))

        # Shield-blast glowing hold pose: a glow generated from this pose's own
        # charged energy pixels, not the idle Y/Z overlays.  It shares B's
        # geometry and anchor so the recoil sequence can swap art without moving
        # the event.
        if src_name == "gun-02.png":
            blast_glow = make_hold_pose_glow(
                out, charged_gold,
                forearm_wire_mask(src_name, out.size))
            blast_dst = os.path.join(SPRITES, "PICBB0.png")
            blast_glow.save(blast_dst)
            with_grab(blast_dst, -frame_left, -frame_top)
            print("%-8s <- %-12s pose-native charge glow" % (
                "PICBB0", src_name))

        # Heavy-shot pulse X: orange version of the firing flash plus the
        # owner's additive muzzle glow. It replaces D for one heavy-shot tic.
        if src_name == "gun-04.png":
            pulse = add_layer_over(
                add_overlay(orange, PULSE_OVERLAY),
                load_heavy_arc(HEAVY_X_ARC))
            pulse_dst = os.path.join(SPRITES, "PISGX0.png")
            pulse_top = frame_top + HEAVY_X_EXTRA_DROP
            pulse.save(pulse_dst)
            with_grab(pulse_dst, -frame_left, -pulse_top)
            print("%-8s <- %-12s orange pulse + first arc over gun, heavy drop" % (
                "PISGX0", src_name))

            # Heavy-shot secondary flash: same orange firing pose at the same
            # drop, but with the distinct second muzzle-flash shape and the
            # next grid arc over the gun.
            second = add_layer_over(
                add_overlay(orange, SECOND_FLASH_OVERLAY),
                load_heavy_arc(HEAVY_PIHF_ARC))
            second_dst = os.path.join(SPRITES, "PIHFA0.png")
            second_top = frame_top + HEAVY_X_EXTRA_DROP
            second.save(second_dst)
            with_grab(second_dst, -frame_left, -second_top)
            print("%-8s <- %-12s orange + 2nd.flash.png + first arc 2 over gun, heavy drop" % (
                "PIHFA0", src_name))

        # Idle charge-up frames Y/Z: blue A mixed toward charged-gold A, plus the
        # owner's additive coil glows.
        if src_name == "gun-03.png":
            for label, amount, overlay_path in CHARGE_FADE_STEPS:
                mixed = mix_frames(out, charged_gold, amount)
                fade = add_overlay(mixed, overlay_path)
                fade_dst = os.path.join(SPRITES, "PISG" + label + "0.png")
                fade.save(fade_dst)
                with_grab(fade_dst, -frame_left, -frame_top)
                print("%-8s <- %-12s idle fade %.0f%% + %s" % (
                    "PISG" + label + "0", src_name, amount * 100,
                    os.path.basename(overlay_path)))

        # Heavy-shot-only recoil poses: same E/F art, deeper grAb offsets.
        heavy_variant = HEAVY_RECOIL_FRAMES.get(src_name)
        if heavy_variant is not None:
            heavy_sprite, extra_drop = heavy_variant
            heavy_dst = os.path.join(SPRITES, heavy_sprite + ".png")
            heavy_top = frame_top + extra_drop
            heavy_base = out
            under_arc = HEAVY_UNDER_ARCS.get(heavy_sprite)
            if under_arc is not None:
                heavy_base = add_layer_under(out, load_heavy_arc(under_arc))
            heavy_base.save(heavy_dst)
            with_grab(heavy_dst, -frame_left, -heavy_top)
            print("%-8s <- %-12s heavy recoil +%d px%s" % (
                heavy_sprite, src_name, extra_drop,
                " + %s under gun" % under_arc if under_arc is not None else ""))

        for return_sprite, extra_drop in HEAVY_RETURN_FRAMES.get(src_name, ()):
            return_dst = os.path.join(SPRITES, return_sprite + ".png")
            return_top = frame_top + extra_drop
            return_base = out
            under_arc = HEAVY_UNDER_ARCS.get(return_sprite)
            if under_arc is not None:
                return_base = add_layer_under(out, load_heavy_arc(under_arc))
            return_base.save(return_dst)
            with_grab(return_dst, -frame_left, -return_top)
            print("%-8s <- %-12s heavy return +%d px%s" % (
                return_sprite, src_name, extra_drop,
                " + %s under gun" % under_arc if under_arc is not None else ""))

    # Ready-flick frames use the transition anchor and depth.  The charged
    # versions are used before the glow pulse; the uncharged versions play
    # during the shield-blast recovery.
    for src_name, (blue_sprite, charged_sprite) in READY_FLICK_FRAMES.items():
        src_path = os.path.join(GENERATED, src_name)
        if not os.path.exists(src_path):
            raise SystemExit("missing source: " + src_path)
        src = Image.open(src_path).convert("RGBA")
        scale = scales[src_name]
        if scale != 1.0:
            size = (max(1, round(src.width * scale)), max(1, round(src.height * scale)))
            out = resize_premultiplied(src, size)
        else:
            out = src
        bbox = out.getchannel("A").getbbox()
        if bbox is None:
            raise SystemExit("blank source: " + src_path)
        l, t, r, b = bbox
        frame_left = transition_left - l
        frame_top = args.bottom - b
        blue_dst = os.path.join(SPRITES, blue_sprite + ".png")
        out.save(blue_dst)
        with_grab(blue_dst, -frame_left, -frame_top)
        print("%-8s <- %-12s uncharged ready flick" % (blue_sprite, src_name))
        wire = forearm_wire_mask(src_name, out.size)
        charged = recolor_blue_parts(out, gold=True, preserve_mask=wire)
        charged_dst = os.path.join(SPRITES, charged_sprite + ".png")
        charged.save(charged_dst)
        with_grab(charged_dst, -frame_left, -frame_top)
        print("%-8s <- %-12s charged ready flick" % (charged_sprite, src_name))


if __name__ == "__main__":
    main()
