"""Write grAb offsets as a *valid* PNG chunk.

A PNG chunk is length(4) + type(4) + data + crc(4). The earlier version inserted
only type + data and no CRC, so the chunk was malformed and the engine ignored it
- which is why moving the offsets by 10 px changed nothing on screen.
"""
import os
import struct
import sys
import zlib

ROOT = r"C:\Users\M3h\Desktop\MyDoomMod"
SPR = os.path.join(ROOT, "mod", "sprites")

# left, top per sprite prefix. Centre of a 13x13 bolt is (6,6); for the 39x41
# explosion it is (19,20).
OFFSETS = {
    "PLSS": (10, 11),   # tuned by eye: 4 px right, 5 px down from (14,16)
    "PLSR": (10, 11),
    "PLSH": (10, 11),
    "PLSE": (19, 20),   # back to centred until the explosions are tuned separately
}


def chunk(typ, data):
    return struct.pack(">i", len(data)) + typ + data + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def rewrite(path, left, top):
    data = open(path, "rb").read()
    out = bytearray(data[:8])           # PNG signature
    pos = 8
    inserted = False
    while pos < len(data):
        ln = struct.unpack(">i", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        total = 12 + ln
        if typ == b"grAb":
            pos += total                # drop any previous, valid or not
            continue
        out += data[pos:pos + total]
        if typ == b"IHDR" and not inserted:
            out += chunk(b"grAb", struct.pack(">ii", left, top))
            inserted = True
        pos += total
    if not inserted:                    # no IHDR found: refuse rather than corrupt
        raise SystemExit("no IHDR in " + path)
    open(path, "wb").write(out)
    return (left, top)


def verify(path):
    data = open(path, "rb").read()
    pos = 8
    seen = []
    while pos < len(data):
        ln = struct.unpack(">i", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        seen.append(typ.decode("ascii", "replace"))
        if typ == b"grAb":
            return struct.unpack(">ii", data[pos + 8:pos + 16]), seen
        pos += 12 + ln
    return None, seen


for name in sorted(os.listdir(SPR)):
    if not name.lower().endswith(".png"):
        continue
    prefix = name[:4].upper()
    if prefix not in OFFSETS:
        continue
    left, top = OFFSETS[prefix]
    path = os.path.join(SPR, name)
    rewrite(path, left, top)
    got, chunks = verify(path)
    print("%-14s offset=%s chunks=%s" % (name, got, chunks[:4]))
print("done")
