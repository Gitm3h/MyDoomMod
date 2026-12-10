#!/usr/bin/env python3
"""Author the project's PLAYPAL (asset-plan chunk 1, roadmap decision 5).

Output: mod/PLAYPAL -- 256 RGB triples, 768 bytes, no header. A PK3 is a zip, so
a root-level file named PLAYPAL becomes the PLAYPAL lump the engine reads; it
overrides the IWAD's because -file loads after -iwad.

Design rules, in order of priority:

1. The reserved index ranges (roadmap decision 5) do not move:
       176-191 red cue     192-207 blue bolt
       208-223 fire        232-239 dark ramp     240-247 dark rim
   They are listed in RANGES below and asserted by validate().
2. The 16-entry energy ramps use ONE ladder of step positions, so the
   translations in zscript.txt
       "192:207=176:191"   (incoming cue)
       "192:207=208:223, 240:247=232:239"   (heavy bolt / bloom)
   land a sprite's dither on the same step it came from. Blue and fire are also
   brightness-matched step for step -- the heavy bolt is the bolt recoloured,
   not reshaded. The red cue keeps the step positions but is deliberately less
   white at the bright end, so the cue stays red instead of washing out; it is
   a signal, not a recolour. The two 8-entry dark ramps (232-239, 240-247) share
   their own ladder for the same reason.
3. Every other ramp keeps the FUNCTIONAL place of the matching Doom ramp --
   greys here, browns there, 32 steps vs 8 -- so borrowed Doom art stays legible
   and shaded correctly while chunks 2-15 are still being replaced. The colours
   are authored, not sampled: cold industrial greys and steels, desaturated
   rusts and ochres, with saturated colour reserved for energy. That is the art
   direction in roadmap decision 4, previewed on borrowed geometry.

Regenerate with:
    python tools/palette/make-playpal.py            # writes mod/PLAYPAL
    python tools/palette/make-playpal.py --check     # validate what is on disk
    python tools/palette/make-playpal.py --preview dist/playpal-preview.png
"""

import argparse
import colorsys
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "mod", "PLAYPAL")

# index -> (count, note). The reserved entries come from roadmap decision 5 and
# must never move; the rest keep Doom's functional layout without its colours.
RANGES = [
    (176, 16, "red cue (reserved)"),
    (192, 16, "blue bolt (reserved)"),
    (208, 16, "fire (reserved)"),
    (232, 8, "dark ramp (reserved)"),
    (240, 8, "dark rim (reserved)"),
]


def ramp(start, end, n):
    """n RGB triples from start to end inclusive, linear, rounding."""

    out = []
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0.0
        out.append(tuple(round(a + (b - a) * t) for a, b in zip(start, end)))
    return out


def ladder(n):
    """Brightness position per ramp entry: 1.0 at the bright end, 0.0 at the dark.

    Shared by the three energy ramps and by the two dark ramps, which is what
    keeps a translation shading-neutral.
    """

    return [1.0 - i / (n - 1) for i in range(n)]


def energy(start, end, n=16, gamma=1.0):
    """A 16-entry ramp that follows the shared energy ladder."""

    out = []
    for t in ladder(n):
        t = t ** gamma
        out.append(tuple(round(s + (e - s) * (1.0 - t)) for s, e in zip(start, end)))
    return out


def build():
    pal = [None] * 256

    def put(first, colors, note):
        for i, c in enumerate(colors):
            assert pal[first + i] is None, f"overlap at {first + i} ({note})"
            pal[first + i] = c

    # --- 0-15: the grab bag at the head of the palette -----------------------
    # Doom put black, white, a mid grey, near-blacks and a few darks here; UI and
    # outlines reach for them by name, so they keep their roles.
    put(0, [(0, 0, 0)], "black")
    put(1, ramp((30, 26, 22), (21, 18, 15), 2), "outline umber")
    put(3, [(72, 78, 84)], "mid steel")
    put(4, [(255, 255, 255)], "white")
    put(5, ramp((31, 34, 37), (9, 10, 12), 4), "near-black cool")
    put(9, ramp((40, 50, 48), (14, 22, 22), 4), "dark teal-steel")
    put(13, ramp((78, 68, 60), (58, 50, 44), 3), "dark warm steel")

    # --- 16-47: red, 32 steps: oxidised signal red, dusty not demonic -------
    put(16, ramp((238, 186, 174), (64, 20, 18), 32), "oxide red")

    # --- 48-79: pale warm -> umber, 32 steps: aged paint, sand, rust --------
    put(48, ramp((254, 238, 216), (44, 36, 26), 32), "ochre umber")

    # --- 80-111: the main steel ramp, cool-biased so it reads as our metal --
    put(80, ramp((228, 238, 246), (30, 35, 41), 32), "cold steel grey")

    # --- 112-127: green, kept for borrowed greens: muted jade --------------
    put(112, ramp((132, 206, 166), (12, 32, 22), 16), "jade")

    # --- 128-143: warm concrete / khaki -----------------------------------
    put(128, ramp((198, 184, 166), (86, 76, 66), 16), "concrete khaki")

    # --- 144-151: darker ochre / rust --------------------------------------
    put(144, ramp((170, 142, 110), (70, 56, 40), 8), "rust ochre")

    # --- 152-159: olive drab ----------------------------------------------
    put(152, ramp((122, 128, 106), (54, 60, 46), 8), "olive drab")

    # --- 160-167: hazard yellow -> cured brown ----------------------------
    put(160, ramp((250, 214, 96), (118, 78, 24), 8), "hazard yellow")

    # --- 168-175: white -> hot red highlight (168 must stay white) ---------
    put(168, ramp((255, 255, 255), (233, 60, 50), 8), "hot highlight")

    # --- 176-191: RESERVED red cue ---------------------------------------
    # A cue has to shout: a hot saturated red core that does not wash out to
    # white, falling to near-black so it reads against cold grey in any light.
    put(176, energy((255, 88, 74), (74, 16, 12)), "red cue (reserved)")

    # --- 192-207: RESERVED blue bolt -------------------------------------
    # The hero colour of the game: near-white cyan core down to deep navy rim.
    put(192, energy((214, 240, 255), (6, 18, 42)), "blue bolt (reserved)")

    # --- 208-223: RESERVED fire ------------------------------------------
    # Brightness-matched to the blue ramp step for step, hot white -> amber ->
    # ember, for the every-fifth-shot bolt and the shield bloom.
    put(208, energy((255, 246, 198), (128, 36, 8)), "fire (reserved)")

    # --- 224-231: warm white -> caution yellow (sparks, puffs) -------------
    put(224, ramp((255, 255, 250), (240, 212, 96), 8), "warm spark")

    # --- 232-239: RESERVED dark ramp -------------------------------------
    # Ember dark; target of 240:247 in the heavy-bolt translation.
    ember = ramp((150, 62, 20), (34, 14, 6), 8)
    put(232, ember, "dark ramp (reserved)")

    # --- 240-247: RESERVED dark rim --------------------------------------
    # Dark energy navy; its own 8-step ladder, ending in black at 247.
    put(240, ramp((8, 24, 58), (0, 0, 0), 8), "dark rim (reserved)")

    # --- 248-255: specials -----------------------------------------------
    put(248, [(255, 170, 92)], "amber")
    put(249, [(255, 236, 124)], "warm yellow")
    put(250, ramp((238, 166, 255), (78, 26, 104), 5), "violet")
    put(255, [(152, 124, 116)], "warm grey-brown")

    assert all(c is not None for c in pal), "palette has holes"
    return pal


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def validate(pal):
    """Structural rules the rest of the project depends on. Raises on failure."""

    errors = []

    def expect(cond, msg):
        if not cond:
            errors.append(msg)

    expect(len(pal) == 256, "palette is not 256 entries")
    for i, c in enumerate(pal):
        expect(len(c) == 3 and all(0 <= v <= 255 for v in c), f"entry {i} out of range: {c}")

    expect(pal[0] == (0, 0, 0), "index 0 is not black")
    expect(pal[4] == (255, 255, 255), "index 4 is not white")
    expect(pal[168] == (255, 255, 255), "index 168 is not white")
    expect(pal[247] == (0, 0, 0), "index 247 (dark rim end) is not black")

    spans = {"red": (176, 16), "blue": (192, 16), "fire": (208, 16),
             "dark": (232, 8), "rim": (240, 8)}
    for name, (first, n) in spans.items():
        seq = pal[first:first + n]
        levels = [lum(c) for c in seq]
        expect(all(a > b for a, b in zip(levels, levels[1:])),
               f"{name} ramp is not strictly darker towards its last index: "
               f"{[round(v) for v in levels]}")
        expect(len(set(seq)) == n, f"{name} ramp repeats a colour")

    # Hue identity of the reserved ramps, so a wrong-hue edit fails loudly.
    for i in range(16):
        r, g, b = pal[176 + i]
        expect(r > g + 12 and r > b + 12, f"red cue {176 + i} is not red: {(r, g, b)}")
        r, g, b = pal[192 + i]
        expect(b > r + 12 and b > g + 12, f"blue bolt {192 + i} is not blue: {(r, g, b)}")
        r, g, b = pal[208 + i]
        expect(r >= g > b and r > b + 40, f"fire {208 + i} is not fire: {(r, g, b)}")
    for i in range(8):
        r, g, b = pal[232 + i]
        expect(r > g >= b, f"dark ramp {232 + i} is not ember: {(r, g, b)}")
        r, g, b = pal[240 + i]
        expect(b >= g >= r, f"dark rim {240 + i} is not cool dark: {(r, g, b)}")

    # The point of the shared ladder: blue and fire must be brightness-matched
    # step for step, because 192:207=208:223 recolours the heavy bolt and must
    # not reshade it. The red cue keeps the steps but not the brightness: it is
    # a signal, and staying red is what makes it one.
    for i in range(16):
        lb, lf = lum(pal[192 + i]), lum(pal[208 + i])
        expect(abs(lb - lf) <= 45,
               f"blue and fire disagree about brightness at step {i}: "
               f"{round(lb)} vs {round(lf)}")

    if errors:
        for e in errors:
            print("  FAIL:", e)
        raise SystemExit(1)
    print(f"  ok: 256 entries, {len(RANGES)} reserved ranges intact")

    # Informational: what the reserved ramps actually look like.
    for name, (first, n) in spans.items():
        print(f"  {name:5s} {first}-{first + n - 1}: "
              f"{pal[first]} .. {pal[first + n - 1]}")


def write(pal, path):
    data = b"".join(struct.pack("<BBB", *c) for c in pal)
    assert len(data) == 768, len(data)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    print(f"  wrote {path} ({len(data)} bytes, 256 RGB triples, no header)")


def read(path):
    with open(path, "rb") as f:
        data = f.read()
    assert len(data) == 768, f"{path} is {len(data)} bytes, expected 768"
    return [tuple(data[i:i + 3]) for i in range(0, 768, 3)]


def preview(pal, path):
    from PIL import Image, ImageDraw

    cell, cols = 26, 16
    img = Image.new("RGB", (cols * cell, 16 * cell + 20), (12, 12, 14))
    d = ImageDraw.Draw(img)
    for i, c in enumerate(pal):
        x, y = (i % cols) * cell, (i // cols) * cell
        d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=c)
        d.text((x + 1, y + cell - 9), str(i), fill=(0, 0, 0) if sum(c) > 300 else (255, 255, 255))
    d.text((4, 16 * cell + 4), "PLAYPAL 0-255 (row = 16 indices)", fill=(200, 200, 200))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    img.save(path)
    print(f"  preview {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="validate mod/PLAYPAL instead of writing")
    ap.add_argument("--preview", metavar="PNG", help="also write a swatch image")
    args = ap.parse_args()

    pal = build()
    validate(pal)

    if args.check:
        on_disk = read(OUT)
        if on_disk != pal:
            print(f"  FAIL: {OUT} does not match the generator; run without --check")
            raise SystemExit(1)
        print(f"  ok: {OUT} matches the generator")

    if args.preview:
        preview(pal, args.preview)

    if not args.check:
        write(pal, OUT)


if __name__ == "__main__":
    main()
