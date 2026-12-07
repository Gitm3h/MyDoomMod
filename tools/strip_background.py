"""Remove the white background from exported weapon PNGs.

Uses a flood fill from the image border restricted to near-white pixels, so
specular highlights inside the art survive as long as they are not connected to
the outside. Results are written to tools/_bg/ first for inspection.
"""
import os
import numpy as np
from PIL import Image

ROOT = r"C:\Users\M3h\Desktop\MyDoomMod"
OUT = os.path.join(ROOT, "tools", "_bg")
os.makedirs(OUT, exist_ok=True)

NAMES = ["plasma-pistol-first.png", "plasma-pistol-second.png",
         "plasma-pistol-third.png", "plasma-pistol-last.png"]

WHITE_MIN = 244      # every channel at least this bright
WHITE_SPREAD = 10    # and no channel far from the others


def dilate(mask):
    out = mask.copy()
    out[1:, :] |= mask[:-1, :]
    out[:-1, :] |= mask[1:, :]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


for name in NAMES:
    path = os.path.join(ROOT, name)
    if not os.path.exists(path):
        print(name, "missing")
        continue

    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    rgb = arr[:, :, :3].astype(np.int16)
    alpha_in = arr[:, :, 3]

    lo = rgb.min(axis=2)
    hi = rgb.max(axis=2)
    # The Aseprite exports come in two flavours: plain white background, or the
    # white/201 checkerboard that gets baked in when 'transparent' was displayed
    # as a pattern. The checkerboard has blend pixels between its two levels, so
    # for those images the mask has to be much wider or the flood fill stops on
    # the seams and leaves islands behind.
    border = np.concatenate([rgb[0, :, :], rgb[-1, :, :], rgb[:, 0, :], rgb[:, -1, :]])
    border_grey = border[(border.max(axis=1) - border.min(axis=1)) <= 6]
    checkerboard = (len(border_grey) > 0 and
                    np.median(border_grey.min(axis=1)) < 230)
    if checkerboard:
        whiteish = ((hi - lo) <= 14) & (lo >= 185)
    else:
        whiteish = ((hi - lo) <= WHITE_SPREAD) & (lo >= WHITE_MIN)

    seeds = np.zeros_like(whiteish)
    seeds[0, :] = whiteish[0, :]
    seeds[-1, :] = whiteish[-1, :]
    seeds[:, 0] = whiteish[:, 0]
    seeds[:, -1] = whiteish[:, -1]

    region = seeds
    for i in range(4000):
        grown = dilate(region) & whiteish
        if np.array_equal(grown, region):
            break
        region = grown

    removed = int(region.sum())
    total = region.size

    out = arr.copy()
    out[:, :, 3] = np.where(region, 0, alpha_in)
    res = Image.fromarray(out, "RGBA")
    res.save(os.path.join(OUT, name))

    ys, xs = np.where(out[:, :, 3] > 0)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    print(f"{name}: cleared {removed}/{total} px ({removed/total:.1%}), "
          f"content bbox {bbox}, iterations {i}")
