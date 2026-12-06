"""Decode Doom WAD lumps: palette + sprites (patch format). Pure stdlib."""
import struct, sys


class Wad:
    def __init__(self, path):
        self.data = open(path, "rb").read()
        magic, count, ofs = struct.unpack_from("<4sii", self.data, 0)
        assert magic in (b"IWAD", b"PWAD"), magic
        self.entries = {}
        for i in range(count):
            pos = ofs + i * 16
            fofs, size, name = struct.unpack_from("<ii8s", self.data, pos)
            name = name.decode("ascii", "replace").rstrip("\0")
            self.entries[name] = (fofs, size)
        self.order = [struct.unpack_from("<ii8s", self.data, ofs + i * 16)[2].decode("ascii", "replace").rstrip("\0") for i in range(count)]

    def has(self, name):
        return name in self.entries

    def raw(self, name):
        ofs, size = self.entries[name]
        return self.data[ofs:ofs + size]

    def palette(self, which=0):
        pal = self.raw("PLAYPAL")
        return [tuple(pal[which * 768 + i * 3: which * 768 + i * 3 + 3]) for i in range(256)]

    def patch(self, name):
        """Return (w, h, left, top, pixels) with pixels = list of (index or None) rows."""
        d = self.raw(name)
        w, h, left, top = struct.unpack_from("<hhhh", d, 0)
        colofs = struct.unpack_from("<%di" % w, d, 8)
        pixels = [[None] * w for _ in range(h)]
        for x in range(w):
            p = colofs[x]
            while True:
                topdelta = d[p]; p += 1
                if topdelta == 255:
                    break
                length = d[p]; p += 1
                p += 1  # unused pad byte
                for i in range(length):
                    y = topdelta + i
                    if 0 <= y < h:
                        pixels[y][x] = d[p + i]
                p += length + 1  # skip pad
        return w, h, left, top, pixels
