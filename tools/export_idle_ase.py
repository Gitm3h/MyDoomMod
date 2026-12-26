"""Export the owner's idle.ase animation to the raw idle PNGs.

`graphics/idle.ase` is the source of truth for the idle animation: the owner
edits each frame there to remove drift, then the game derives its sprites from
that. This script runs Aseprite in batch mode to composite the visible layers of
all eight untrimmed 1152x888 frames, then writes them as:

    graphics/idle.1.png .. graphics/idle.8.png

Those are the raw frames consumed by process_gun_raw.py and
install_gun_frames.py. Existing raw frames whose pixels already match the
Aseprite frame are left untouched. The script only exports the frames; it
deliberately does not choose the in-game frame duration (the weapon state uses
its own 2-tic cadence).
"""
import argparse
import json
import os
import shutil
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPHICS = os.path.join(ROOT, "graphics")
DEFAULT_ASEPRITE = r"C:\Program Files (x86)\Steam\steamapps\common\Aseprite\Aseprite.exe"
FRAME_COUNT = 8
FRAME_SIZE = (1152, 888)


def find_aseprite(explicit):
    if explicit:
        if not os.path.exists(explicit):
            raise SystemExit("Aseprite not found: " + explicit)
        return explicit
    found = shutil.which("aseprite")
    if found:
        return found
    if os.path.exists(DEFAULT_ASEPRITE):
        return DEFAULT_ASEPRITE
    raise SystemExit(
        "Aseprite not found; pass --aseprite with the executable path")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=os.path.join(GRAPHICS, "idle.ase"),
                    help="Aseprite source file (default: graphics/idle.ase)")
    ap.add_argument("--aseprite", default=None,
                    help="Aseprite executable; defaults to PATH or the Steam install")
    args = ap.parse_args()

    aseprite = find_aseprite(args.aseprite)
    if not os.path.exists(args.source):
        raise SystemExit("missing Aseprite source: " + args.source)

    # Aseprite is an external process and may not be able to write to a
    # tempfile-created directory under the sandbox. Use a normal workspace
    # folder (dist/ is build output) and clean it up afterwards.
    tmp = os.path.join(ROOT, "dist", "_idle-ase-export")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp, exist_ok=True)
    try:
        sheet_path = os.path.join(tmp, "sheet.png")
        data_path = os.path.join(tmp, "sheet.json")
        cmd = [
            aseprite, "-b", args.source,
            "--sheet", sheet_path, "--data", data_path, "--format", "json-array",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise SystemExit(
                "Aseprite export failed (%d): %s" % (
                    result.returncode, (result.stderr or result.stdout).strip()))

        with open(data_path, encoding="utf-8") as f:
            data = json.load(f)
        frames = data.get("frames", [])
        if len(frames) != FRAME_COUNT:
            raise SystemExit(
                "expected %d frames in %s, found %d" % (
                    FRAME_COUNT, args.source, len(frames)))

        sheet = Image.open(sheet_path).convert("RGBA")
        for i, info in enumerate(frames, start=1):
            rect = info["frame"]
            x, y, w, h = rect["x"], rect["y"], rect["w"], rect["h"]
            frame = sheet.crop((x, y, x + w, y + h))
            if frame.size != FRAME_SIZE:
                raise SystemExit(
                    "frame %d is %dx%d, expected %dx%d" % (
                        i, frame.width, frame.height, FRAME_SIZE[0], FRAME_SIZE[1]))
            dst = os.path.join(GRAPHICS, "idle.%d.png" % i)
            unchanged = False
            if os.path.exists(dst):
                try:
                    old = Image.open(dst).convert("RGBA")
                    unchanged = old.size == frame.size and old.tobytes() == frame.tobytes()
                except OSError:
                    unchanged = False
            if unchanged:
                print("idle.%d.png unchanged (matches idle frame %d)" % (i, i - 1))
            else:
                frame.save(dst)
                print("idle.%d.png <- idle frame %d  %dx%d" % (
                    i, i - 1, frame.width, frame.height))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
