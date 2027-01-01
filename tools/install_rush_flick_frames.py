"""Install the two shield-rush flick frames.

The owner's Desktop images arrive as green-screen JPEGs:

    this.jpeg      -> graphics/rush-flick-1.jpeg -> PISR A
    then this.jpeg -> graphics/rush-flick-2.jpeg -> PISR B

They play once for four tics each, replacing the old weapon-switch lower/rise.
After them the rush shows the existing highest high-ready pose, PISH L, with
the charge orb appearing at that pose's final offset (140,81).

Placement: the measured gun in PISH L is about 13% larger than the cleaned
flick frames at a common 120px height.  Both flick frames are therefore scaled
against PISH L by GUN_MATCH_SCALE and aligned to the right/top edge of PISH L's
gun.  They become about 147x136 while PISH L stays 139x120, so the jump from
PISR B to PISH L no longer changes the gun's apparent size.  The extra height
extends the flick frames' forearm downward; the orb is still only shown after
the final PISH L is reached.

Run after install_high_ready_frames.py so PISH L exists.  The green backdrop
and enclosed green sight window are keyed/filled by the high-ready cleaner.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPHICS = os.path.join(ROOT, "graphics")
SPRITES = os.path.join(ROOT, "mod", "sprites")

sys.path.insert(0, HERE)
from install_high_ready_frames import (  # noqa: E402
    SCREEN_LEFT,
    SCREEN_BOTTOM,
    clean_ase_frame,
    content_bbox,
    resize_premultiplied,
)
from set_sprite_offsets import with_grab  # noqa: E402

SOURCES = [
    ("PISR A", "rush-flick-1.jpeg"),
    ("PISR B", "rush-flick-2.jpeg"),
]
PISH_FINAL = "PISHL0.png"
# Correlation-fit of the gun silhouette: PISH L's gun is 1.13x the flick
# drawings at a common source height.  Scaling the flick frames up to this
# factor removes the apparent size snap into PISH L.
GUN_MATCH_SCALE = 1.13


def main():
    final_path = os.path.join(SPRITES, PISH_FINAL)
    if not os.path.exists(final_path):
        raise SystemExit("missing PISH L reference: " + final_path +
                         " (run install_high_ready_frames.py first)")
    final = Image.open(final_path).convert("RGBA")
    final_top = SCREEN_BOTTOM - final.height
    final_right = SCREEN_LEFT + final.width
    print("PISH L %dx%d at screen left %d top %d" % (
        final.width, final.height, SCREEN_LEFT, final_top))

    for sprite, source_name in SOURCES:
        source = os.path.join(GRAPHICS, source_name)
        if not os.path.exists(source):
            raise SystemExit("missing flick source: " + source)
        frame, _markers = clean_ase_frame(Image.open(source))
        bbox = content_bbox(frame)
        if bbox is None:
            raise SystemExit("blank flick source: " + source)
        cropped = frame.crop(bbox)
        scale = (final.height / cropped.height) * GUN_MATCH_SCALE
        size = (round(cropped.width * scale), round(cropped.height * scale))
        art = resize_premultiplied(cropped, size)
        left = final_right - art.width
        top = final_top
        dst = os.path.join(SPRITES, sprite.replace(" ", "") + "0.png")
        art.save(dst)
        with_grab(dst, -left, -top)
        print("%-6s %dx%d  grAb (%d,%d)  from %s" % (
            sprite.replace(" ", ""), art.width, art.height,
            -left, -top, source_name))
    print("PISR A/B are scaled %.2fx and right/top-aligned to PISH L; orb offset stays (140,81)." % GUN_MATCH_SCALE)


if __name__ == "__main__":
    main()
