"""Two Worlds II / Raven's Cry .wd archives: streaming reader (archives can be several GB) and writer.

The entry cipher uses a 195-byte table that is part of both games' own exe. It is read from the user's exe at
install time (KEYTAB_SHA256 checks that the right bytes were found); the installer does not carry it.
"""
import os, struct, zlib, hashlib, time

KEYTAB_SHA256 = None  # filled in by data/sources.json (key.sha256)
_TAB = None


def set_key_from_exe(exe_path, offset, sha256):
    """Read the 195-byte table at `offset` of the user's game exe and check it."""
    global _TAB
    with open(exe_path, 'rb') as f:
        f.seek(offset)
        tab = f.read(195)
    if hashlib.sha256(tab).hexdigest() != sha256:
        raise RuntimeError('Archive key not found in %s (unexpected game version?)' % exe_path)
    _TAB = tab


def _derive(key, g):
    a = (struct.unpack_from('<H', g, 4)[0] ^ struct.unpack_from('<H', g, 6)[0] ^ 0xbf8d ^ struct.unpack_from('<I', g, 0)[0]) & 0xffffffff
    key ^= a
    b = ((g[15] ^ g[11]) << 24) | ((g[14] ^ g[10]) << 16) | ((g[13] ^ g[9]) << 8) | (g[12] ^ g[8])
    return ((b ^ key ^ 0x6e6dd675) & 0xffffffff) or 1


def _crypt(buf, seed):
    if _TAB is None:
        raise RuntimeError('archive key not loaded')
    s = (seed ^ 0x19730811) & 0xffffffff
    if s & 0x80000000:
        s = (-s) & 0xffffffff
    n = len(buf)
    i = ((n // 3 + s + 13) & 0xffffffff) % 195
    ks = (_TAB * (n // 195 + 2))[i:i + n]
    return bytes(a ^ b for a, b in zip(buf, ks))


class Archive:
    """Read-only view of one .wd file. Entries: name -> (flags, offset, csize, usize, hash)."""

    def __init__(self, path):
        self.path = path
        self.f = open(path, 'rb')
        head = self.f.read(0x1000)
        if head[:2] != b'WD':
            raise ValueError('not a wd archive: ' + path)
        self.guid = head[4:20]
        if head[3] == 3:
            dp, csz = 0x30, struct.unpack_from('<I', head, 0x2c)[0]
        else:
            L = struct.unpack_from('<I', head, 0x24)[0]
            p = 0x28 + L + 4
            if p + 4 > len(head):
                self.f.seek(0)
                head = self.f.read(p + 8)
            dp, csz = p + 4, struct.unpack_from('<I', head, p)[0]
        self.f.seek(dp)
        raw = zlib.decompressobj().decompress(self.f.read(csz + 64))
        n = struct.unpack_from('<I', raw, 0)[0]
        p = 4
        self.entries = {}
        for _ in range(n):
            L = raw[p]; p += 1
            name = raw[p:p + L].decode('latin1'); p += L
            fl = raw[p]; p += 1
            off, cs, us, h = struct.unpack_from('<QIII', raw, p); p += 20
            self.entries[name.lower()] = (name, fl, off, cs, us, h)

    def names(self):
        return [e[0] for e in self.entries.values()]

    def has(self, name):
        return name.replace('/', '\\').lower() in self.entries

    def read(self, name):
        e = self.entries[name.replace('/', '\\').lower()]
        _, fl, off, cs, us, h = e
        self.f.seek(off)
        blob = self.f.read(cs)
        if h:
            blob = _crypt(blob, _derive(h, self.guid))
        if cs == us:
            return blob
        return zlib.decompress(blob)

    def close(self):
        self.f.close()


def pack(files, out_path, guid=None, filetime=None):
    """files: list of (archive_name, bytes). Plain (unencrypted) zlib entries, 0x800 aligned (TW2 v3 layout).
    The header time is the build time: the game reuses cached data while an archive looks unchanged."""
    if filetime is None:
        filetime = int((time.time() + 11644473600) * 10 ** 7)
    guid = guid or os.urandom(16)
    comp = [zlib.compress(x, 9) for _, x in files]

    def build_dir(offsets):
        r = bytearray(struct.pack('<I', len(files)))
        for (n, x), c, o in zip(files, comp, offsets):
            nb = n.encode('latin1')
            r += bytes([len(nb)]) + nb + bytes([1]) + struct.pack('<QIII', o, len(c), len(x), 0)
        return zlib.compress(bytes(r), 9)

    offs = [0] * len(files)
    dz = build_dir(offs)
    pos = (0x30 + len(dz) * 2 + 4096 + 0x7ff) & ~0x7ff
    for i, c in enumerate(comp):
        offs[i] = pos
        pos = (pos + len(c) + 0x7ff) & ~0x7ff
    dz = build_dir(offs)
    hdr = b'WD\x01\x03' + guid + struct.pack('<QIIIII', filetime, 0, 1, 0, 0, len(dz))
    buf = bytearray(pos)
    buf[0:len(hdr)] = hdr
    buf[0x30:0x30 + len(dz)] = dz
    for o, c in zip(offs, comp):
        buf[o:o + len(c)] = c
    tmp = out_path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(buf)
    os.replace(tmp, out_path)
