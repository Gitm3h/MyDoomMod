"""Build the weapon sprite set (asset-plan chunk 2) from a parametric model.

The gun is ours: a chunky powered pistol for the operator in the industrial
setting. It is drawn in code rather than exported from Aseprite because it has to
land at four exact sizes and offsets, and the three poses are the same weapon at
three hand scales - a model keeps them consistent where hand-redrawing three
canvases drifts.

    PISG A  57x62  offset (-126,-106)   idle / ready / raised
    PISG B  79x82  offset (-104, -86)   fire, arm pulled back toward the camera
    PISG C  66x81  offset (-119, -87)   recoil, settling
    PISF A  41x38  offset (-140, -66)   muzzle flash

The canvases and offsets are the IWAD's, so the weapon sits exactly where the
pistol sat; the muzzle is at the top edge of each frame, as in the originals.

Colours come from our PLAYPAL (chunk 1) and stay in the ranges chunk 2 allows:
steel 80-111 for the weapon, ochre umber 48-79 for the glove and grip, darks 0-15
for outlines. The flash is energy: fire 208-223 and spark 224-231, never the red
cue 176-191.

Read from left to right, every shape is lit from the upper left: a light barrel
over a dark receiver, a warm glove against cool steel, a bright steel cuff between
the glove and the dark sleeve. That contrast is what makes it legible at 57x62 on
a dark industrial wall.

Sprites are RGBA PNGs, like every other sprite in the mod, with colours sampled
from the palette; there is no translation on the weapon, so an indexed file would
buy nothing.

Usage:
    python tools/make_pistol_sprites.py            # writes into mod/sprites
    python tools/make_pistol_sprites.py --preview  # also writes dist/pistol-preview-*.png at 4x
"""
import argparse
import math
import os
import struct
import zlib

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "mod", "sprites")

# --- palette indices, by role -------------------------------------------------
# Both ramps run bright -> dark, so a larger index is a darker tone.
S_HI, S_LIT, S_BASE, S_MID, S_DARK, S_DEEP = 84, 88, 94, 100, 106, 110
# Dark leather glove and grip: the shadow half of ochre umber.
G_HI, G_LIT, G_BASE, G_MID, G_DARK, G_SEAM = 54, 58, 64, 70, 76, 8
# Near-blacks for outline and seams.
K_EDGE, K_DEEP = 6, 8
# Energy: fire ramp for the flash, spark ramp for the hottest sparks.
F_CORE, F_HOT, F_MID, F_WARM, F_EMBER = 208, 210, 213, 216, 221
SP_HOT, SP_WARM = 224, 227
# Amber cell window on the weapon (hazard-yellow ramp, not reserved).
A_HOT, A_MID, A_DARK = 160, 163, 166

FRAMES = {
    # name: (canvas w, h, grAb x, y, gun scale, hand scale, muzzle x, muzzle y, tilt)
    "PISGA0": (57, 62, -126, -106, 1.00, 1.90, 33.5, 0.0, 4.0),
    "PISGB0": (79, 82, -104, -86, 1.05, 1.85, 55.5, 0.0, 7.0),
    "PISGC0": (66, 81, -119, -87, 1.12, 1.90, 41.0, 1.0, 5.5),
}
FLASH = ("PISFA0", 41, 38, -140, -66)

GRIP = (0.0, 34.0)   # where the hand sits on the weapon, model space


def palette():
    """Our authored PLAYPAL, as RGB triples."""
    with open(os.path.join(ROOT, "mod", "PLAYPAL"), "rb") as f:
        data = f.read()
    if len(data) != 768:
        raise SystemExit("mod/PLAYPAL is not 768 bytes - run tools/palette/make-playpal.py")
    return [tuple(data[i:i + 3]) for i in range(0, 768, 3)]


class Sprite:
    """A palette-index canvas; None means transparent."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def set(self, x, y, v):
        if 0 <= x < self.w and 0 <= y < self.h and v is not None:
            self.px[y][x] = v

    # --- rasteriser -------------------------------------------------------
    def poly(self, pts, v):
        """Fill a closed polygon, even-odd, one index."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        edges = list(zip(pts, pts[1:] + pts[:1]))
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for (ax, ay), (bx, by) in edges:
                if (ay <= yc < by) or (by <= yc < ay):
                    t = (yc - ay) / (by - ay)
                    xs.append(ax + t * (bx - ax))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(math.ceil(xs[i] - 0.5)), int(math.ceil(xs[i + 1] - 0.5))):
                    self.set(x, y, v)

    def ellipse(self, cx, cy, rx, ry, v, steps=40):
        pts = [(cx + rx * math.cos(2 * math.pi * i / steps),
                cy + ry * math.sin(2 * math.pi * i / steps)) for i in range(steps)]
        self.poly(pts, v)

    def line(self, x0, y0, x1, y1, v):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / n
            self.set(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), v)

    def bar(self, a, b, width, tones):
        """A thick bar from a to b, shaded in strips along its length.

        Strips run parallel to the axis, so the tone changes across the bar's
        width: light along one edge, mid in the middle, dark on the other. At
        this size that reads as a rounded limb or a metal tube.
        """
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        n = len(tones)
        for i in range(n):
            t0 = (i / n - 0.5) * width
            t1 = ((i + 1) / n - 0.5) * width
            self.poly([(a[0] + nx * t0, a[1] + ny * t0), (b[0] + nx * t0, b[1] + ny * t0),
                       (b[0] + nx * t1, b[1] + ny * t1), (a[0] + nx * t1, a[1] + ny * t1)],
                      tones[i])

    # --- shading ----------------------------------------------------------
    def shade(self, pts, hi, base, lo):
        """Fill, light the top-left edge, shadow the bottom-right edge."""
        m = Sprite(self.w, self.h)
        m.poly(pts, 1)
        for y in range(self.h):
            for x in range(self.w):
                if not m.get(x, y):
                    continue
                if m.get(x, y - 1) is None or m.get(x - 1, y) is None:
                    self.set(x, y, hi)
                elif m.get(x, y + 1) is None or m.get(x + 1, y) is None:
                    self.set(x, y, lo)
                else:
                    self.set(x, y, base)

    def bands(self, pts, tones):
        """Fill with vertical tone bands, left to right."""
        m = Sprite(self.w, self.h)
        m.poly(pts, 1)
        n = len(tones)
        for y in range(self.h):
            row = [x for x in range(self.w) if m.get(x, y)]
            if not row:
                continue
            x0, x1 = row[0], row[-1]
            span = max(1, x1 - x0)
            for x in row:
                self.set(x, y, tones[min(n - 1, int((x - x0) / span * n))])

    def rim(self, v=K_EDGE):
        """1px dark rim outside the silhouette, so it reads against a dark wall."""
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is not None:
                    continue
                if (self.get(x - 1, y) is not None or self.get(x + 1, y) is not None
                        or self.get(x, y - 1) is not None or self.get(x, y + 1) is not None):
                    add.append((x, y))
        for x, y in add:
            self.set(x, y, v)

    def save(self, path, pal, offset):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        p = im.load()
        for y in range(self.h):
            for x in range(self.w):
                v = self.px[y][x]
                if v is not None:
                    p[x, y] = pal[v] + (255,)
        im.save(path)
        data = open(path, "rb").read()
        out = bytearray(data[:8])
        pos = 8
        while pos < len(data):
            ln = struct.unpack(">i", data[pos:pos + 4])[0]
            typ = data[pos + 4:pos + 8]
            out += data[pos:pos + 12 + ln]
            if typ == b"IHDR":
                payload = struct.pack(">ii", offset[0], offset[1])
                crc = struct.pack(">I", zlib.crc32(b"grAb" + payload) & 0xFFFFFFFF)
                out += struct.pack(">i", len(payload)) + b"grAb" + payload + crc
            pos += 12 + ln
        open(path, "wb").write(out)

    def preview(self, path, pal, scale=4):
        import PIL.ImageDraw as D
        bg = Image.new("RGBA", (self.w * scale, self.h * scale), (86, 78, 62, 255))
        d = D.Draw(bg)
        for gx in range(0, self.w * scale, scale * 8):
            d.line([(gx, 0), (gx, self.h * scale)], fill=(96, 88, 72, 255))
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        p = im.load()
        for y in range(self.h):
            for x in range(self.w):
                v = self.px[y][x]
                if v is not None:
                    p[x, y] = pal[v] + (255,)
        bg.alpha_composite(im.resize((self.w * scale, self.h * scale), Image.NEAREST))
        bg.save(path)


class Xf:
    """Model -> canvas: rotate, scale, place the muzzle at (mx, my)."""

    def __init__(self, mx, my, s, deg):
        self.mx, self.my, self.s = mx, my, s
        a = math.radians(deg)
        self.c, self.sn = math.cos(a), math.sin(a)

    def __call__(self, p):
        x, y = p
        return (self.mx + (x * self.c - y * self.sn) * self.s,
                self.my + (x * self.sn + y * self.c) * self.s)

    def pts(self, pts):
        return [self(p) for p in pts]

    def at(self, x, y):
        return self((x, y))


class HandXf:
    """Hand parts scale about the grip, so a closer hand stays on the weapon."""

    def __init__(self, gun, hand_scale):
        self.gun, self.hs = gun, hand_scale

    def __call__(self, p):
        ax, ay = GRIP
        return self.gun((ax + (p[0] - ax) * self.hs, ay + (p[1] - ay) * self.hs))

    def pts(self, pts):
        return [self(p) for p in pts]

    def at(self, x, y):
        return self((x, y))


def draw_gun(sp, T):
    """The weapon: muzzle ring, barrel over a dark slide, cell window, grip."""
    # muzzle ring: dark metal with one bright arc along its top-left
    sp.bands(T.pts([(-6.4, 0.2), (6.4, -0.4), (6.8, 4.6), (-6.8, 5.2)]),
             [S_LIT, S_MID, S_DARK, S_DEEP, S_DEEP])
    sp.line(*T.at(-6.2, 0.8), *T.at(-2.2, 0.2), S_HI)
    cx, cy = T.at(0.0, 2.4)
    sp.ellipse(cx, cy, 2.9 * T.s, 2.2 * T.s, K_DEEP)
    sp.ellipse(cx, cy + 0.4 * T.s, 1.8 * T.s, 1.1 * T.s, K_EDGE)
    # sight blade on top
    sp.shade(T.pts([(-1.0, -2.8), (1.0, -3.0), (1.0, 0.6), (-1.0, 0.8)]), S_HI, S_MID, S_DARK)

    # barrel: dark steel, one lit edge on the left, shadow on the right
    sp.bands(T.pts([(-5.6, 4.6), (5.6, 4.2), (6.4, 17.4), (-6.4, 17.8)]),
             [S_HI, S_LIT, S_MID, S_DARK, S_DEEP])
    sp.line(*T.at(-5.2, 5.6), *T.at(-5.9, 17.4), S_HI)
    sp.line(*T.at(5.6, 5.2), *T.at(6.2, 17.2), K_EDGE)

    # slide: nearly parallel-sided, brighter top plane, dark body
    sp.poly(T.pts([(-10.4, 17.6), (10.4, 17.2), (12.2, 33.6), (-12.2, 34.0)]), S_MID)
    sp.poly(T.pts([(-10.4, 17.6), (10.4, 17.2), (11.2, 20.6), (-11.2, 21.0)]), S_LIT)   # top plane
    sp.line(*T.at(-10.6, 20.8), *T.at(-11.7, 33.4), S_BASE)     # lit left edge
    sp.poly(T.pts([(6.6, 21.2), (11.6, 20.9), (12.0, 33.2), (7.4, 33.5)]), S_DARK)
    for y in (24.0, 27.2, 30.4):                               # vent slits
        sp.line(*T.at(7.8, y), *T.at(11.7, y - 0.2), K_EDGE)
    sp.line(*T.at(-12.2, 33.8), *T.at(12.2, 33.4), K_DEEP)      # shadow under the slide

    # amber energy cell on the near flat, framed in black
    sp.poly(T.pts([(-8.0, 22.4), (-4.6, 22.2), (-4.6, 31.2), (-8.0, 31.4)]), K_EDGE)
    sp.poly(T.pts([(-7.4, 23.2), (-5.2, 23.0), (-5.2, 30.4), (-7.4, 30.6)]), A_MID)
    sp.poly(T.pts([(-6.9, 24.4), (-5.7, 24.3), (-5.7, 29.4), (-6.9, 29.5)]), A_HOT)

    # grip: dark leather panels, mostly hidden by the hand
    sp.bands(T.pts([(-6.0, 33.6), (2.0, 33.4), (0.2, 48.4), (-8.4, 48.6)]),
             [G_LIT, G_BASE, G_MID, G_DARK])
    for y in (36.8, 40.2, 43.6, 46.8):
        sp.line(*T.at(-7.8, y), *T.at(0.5, y - 0.3), G_SEAM)


def draw_hand(sp, H, hs):
    """A gloved fist seen from behind: back of the hand, a row of knuckles, the
    finger tabs curling round the far side of the grip, thumb over the near side.

    Grooves across the back of the hand read as stripes; knuckles and curling
    tabs are what the eye actually uses to see a grip.
    """
    # --- sleeve, into the bottom-left corner ---
    a = H.at(-11.0, 47.0)
    sp.bar(a, (a[0] - 44.0, a[1] + 32.0), 26.0, [G_LIT, G_BASE, G_MID, G_DARK])
    sp.line(*H.at(-9.0, 53.5), *H.at(-28.0, 66.0), G_SEAM)

    # --- back of the hand: one mass, dark at both edges ---
    fist = H.pts([(-19.0, 44.0), (-14.0, 38.0), (-6.0, 35.5), (2.0, 36.0),
                  (4.0, 41.0), (3.0, 47.5), (-2.0, 51.5), (-13.0, 52.5), (-20.0, 48.0)])
    sp.bands(fist, [G_MID, G_BASE, G_LIT, G_BASE, G_MID])

    # knuckle row along the top edge, each lit on top and separated in black
    for kx, ky, kr in ((-5.6, 37.6, 2.3), (-1.6, 36.9, 2.4), (2.2, 37.6, 2.2)):
        cx, cy = H.at(kx, ky)
        sp.ellipse(cx, cy, kr * hs, kr * hs * 0.85, G_LIT)
        sp.ellipse(cx, cy - 0.8 * hs, kr * 0.8 * hs, kr * 0.5 * hs, G_HI)
        sp.set(int(cx - kr * hs), int(cy + 0.8 * hs), K_EDGE)

    # finger tabs curling round the far side of the grip
    for i, ty in enumerate((39.4, 42.0, 44.6)):
        top = H.at(3.0, ty)
        bot = H.at(3.9, ty + 2.0)
        sp.line(*top, *bot, K_EDGE)
        sp.line(top[0] + 1, top[1], bot[0] + 1, bot[1], G_BASE)

    # thumb over the near side of the grip
    thumb = H.pts([(-11.0, 43.4), (-7.0, 38.8), (-2.4, 39.4), (-2.8, 43.8), (-8.2, 45.2)])
    sp.shade(thumb, G_HI, G_LIT, G_MID)

    # --- bright steel cuff, separating glove from sleeve ---
    sp.bar(H.at(-16.8, 50.8), H.at(-0.6, 49.8), 5.4,
           [S_HI, S_LIT, S_BASE, S_MID, S_DARK])
    sp.line(*H.at(-15.6, 51.0), *H.at(-1.0, 50.0), K_EDGE)


def draw_flash(sp):
    """A hot plasma discharge: white-hot core, amber body, ember spikes, sparks."""
    cx, cy = 19.5, 19.0
    star = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        rad = 15.5 if i % 2 == 0 else 8.6
        star.append((cx + rad * math.cos(a) * 1.05, cy + rad * math.sin(a) * 0.9))
    sp.poly(star, F_EMBER)
    mid = []
    for i in range(16):
        a = 2 * math.pi * i / 16 + math.pi / 16
        rad = 10.4 if i % 2 == 0 else 6.0
        mid.append((cx + rad * math.cos(a) * 1.05, cy + rad * math.sin(a) * 0.92))
    sp.poly(mid, F_WARM)
    inner = []
    for i in range(12):
        a = 2 * math.pi * i / 12
        rad = 6.6 if i % 2 == 0 else 4.6
        inner.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    sp.poly(inner, F_MID)
    sp.ellipse(cx, cy, 3.6, 3.2, F_HOT)
    sp.ellipse(cx - 0.4, cy - 0.4, 2.2, 1.9, F_CORE)
    for (sx, sy, i) in ((6, 6, SP_WARM), (32, 9, SP_HOT), (30, 30, SP_WARM),
                        (8, 31, SP_HOT), (24, 3, SP_WARM), (14, 34, SP_WARM)):
        sp.set(sx, sy, i)
        sp.set(sx + 1, sy, i)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    pal = palette()

    for name, (w, h, ox, oy, gs, hs, mx, my, tilt) in FRAMES.items():
        sp = Sprite(w, h)
        T = Xf(mx, my, gs, tilt)
        H = HandXf(T, hs)
        draw_gun(sp, T)
        draw_hand(sp, H, hs)
        sp.rim()
        path = os.path.join(SPRITES, name + ".png")
        sp.save(path, pal, (ox, oy))
        filled = sum(1 for row in sp.px for v in row if v is not None)
        print("%-8s %2dx%-2d offset(%d,%d) %4d px  -> %s" % (name, w, h, ox, oy, filled, path))
        if args.preview:
            sp.preview(os.path.join(ROOT, "dist", "pistol-preview-%s.png" % name), pal)

    name, w, h, ox, oy = FLASH
    sp = Sprite(w, h)
    draw_flash(sp)
    path = os.path.join(SPRITES, name + ".png")
    sp.save(path, pal, (ox, oy))
    print("%-8s %2dx%-2d offset(%d,%d) -> %s" % (name, w, h, ox, oy, path))
    if args.preview:
        sp.preview(os.path.join(ROOT, "dist", "pistol-preview-%s.png" % name), pal)
    print("done")


if __name__ == "__main__":
    main()
