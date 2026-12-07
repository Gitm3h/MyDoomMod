"""Write a grAb (graphics offset) chunk into sprite PNGs.

UZDoom reads left/top offsets from a 'grAb' chunk; without it a sprite is drawn
with its left edge at a fixed screen position, which is why the pistol sat at
the far left. The offsets use the same convention as WAD patch offsets.
"""
import struct
import sys
import zlib

PNG_SIG = b"\x89PNG\r\n\x1a\n"


def read_chunks(data):
    pos = 8
    chunks = []
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        crc = data[pos + 8 + length:pos + 12 + length]
        chunks.append((ctype, payload, crc))
        pos += 12 + length
    return chunks


def write_chunks(chunks):
    out = bytearray(PNG_SIG)
    for ctype, payload, crc in chunks:
        out += struct.pack(">I", len(payload))
        out += ctype
        out += payload
        out += crc
    return bytes(out)


def with_grab(path, xoff, yoff, out_path=None):
    data = open(path, "rb").read()
    if not data.startswith(PNG_SIG):
        raise ValueError(f"{path} is not a PNG")
    chunks = read_chunks(data)

    # drop any existing grAb
    chunks = [c for c in chunks if c[0] != b"grAb"]

    # grAb is 8 bytes: two big-endian 32-bit ints (x, y)
    payload = struct.pack(">ii", xoff, yoff)
    crc = struct.pack(">I", zlib.crc32(b"grAb" + payload) & 0xFFFFFFFF)
    grab = (b"grAb", payload, crc)

    insert_at = 1  # right after IHDR
    for i, (ctype, _, _) in enumerate(chunks):
        if ctype == b"IHDR":
            insert_at = i + 1
            break
    chunks.insert(insert_at, grab)

    out_path = out_path or path
    open(out_path, "wb").write(write_chunks(chunks))
    return out_path


if __name__ == "__main__":
    xoff, yoff = int(sys.argv[1]), int(sys.argv[2])
    for p in sys.argv[3:]:
        with_grab(p, xoff, yoff)
        print(f"{p}: grAb {xoff},{yoff}")
