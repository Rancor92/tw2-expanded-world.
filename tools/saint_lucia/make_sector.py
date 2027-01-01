"""Saint Lucia: one TW2 sector from one RC sector (island tiles and the tavern interior).
   python3 make_sector.py RC.lnd TEMPLATE.lnd OUT.lnd [--objects] [--rc-textures]
Builds on island/make_island.py (Dead Man's Treasure) with: interiors (header flag), static lights converted
from RC (RC 100 byte + string + 8  ->  TW2 92 byte + string), roads left out."""
import sys, struct
sys.path[:0] = ['/home/claude/re', '/home/claude/island', '/home/claude/sl']
import lndconv, rcsect

def lights_tw2(raw):
    """RC light list -> TW2 light list. Same fields in the same order up to the cone angle; RC's flags/type follow
    three floats later; TW2 has no RC extras (f19, E..H, the trailing u32 + float). Intensity: TW2's own lights use
    0.27..1.1 where RC uses 1..3 (ANTATT same quantity, scaled by 1/4). Projector textures left out (TW2 has none)."""
    n, g = struct.unpack_from('<II', raw, 0); q = 8; out = [struct.pack('<II', n, 0)]
    for _ in range(n):
        u = struct.unpack_from('<25I', raw, q); f = struct.unpack_from('<25f', raw, q)
        L, = struct.unpack_from('<I', raw, q + 100)
        assert u[0] == 0xffff0011
        inten = min(1.1, max(0.25, f[20] / 4.0))
        out.append(struct.pack('<II', 0xffff0007, u[1]) + raw[q + 8:q + 56]      # pos, rot, 2 floats, colour rgba
                   + raw[q + 56:q + 68]                                          # inner, outer, cone
                   + struct.pack('<III', u[17] & 0xfff, u[18], 0) + struct.pack('<ff', inten, 1.0)
                   + struct.pack('<I', 0))
        q += 100 + 4 + L + 8
    assert q == len(raw)
    return b''.join(out)

def build(rc, tpl, objects=False, rc_textures=False):
    d = open(rc, 'rb').read(); t = open(tpl, 'rb').read()
    interior = struct.unpack_from('<I', d, 16)[0] == 1
    S = rcsect.parse_rc(d)
    tpl_tex = lndconv.parse_tw2_lists(t) if not interior else None
    import make_island
    if not interior:
        S['g32'] = make_island.fill(S['g32'], 12); S['g128a'] = make_island.fill(S['g128a'], 122); S['g128b'] = make_island.fill(S['g128b'], 25)
        G = S['grid21']; w0, h0 = struct.unpack_from('<II', G, 0); off = 8 + w0 * h0 + 8
        w, h = struct.unpack_from('<II', G, off)
        S['grid21'] = G[:off + 8] + bytes(w * h * 21) + G[off + 8 + w * h * 21:]
        import numpy as np
        gg = S['g512']; A = np.frombuffer(gg[12:], np.uint8); lo, hi = A & 15, A >> 4
        lo = np.where(lo > 2, 1, lo); hi = np.where(hi > 2, 1, hi)
        S['g512'] = gg[:12] + (lo | (hi << 4)).astype(np.uint8).tobytes()
        g = S['grid128_u16']; wm = np.frombuffer(g[8:], '<u2').copy(); wm[wm == 0xffff] = 0
        S['grid128_u16'] = g[:8] + wm.tobytes()
    tex = (make_island.rc_texture_list(S, tpl_tex) if rc_textures else tpl_tex) if not interior else S['textures']
    types = tail = None
    if objects:
        if lndconv.AVAILABLE is None: lndconv.AVAILABLE = make_island.available_meshes()
        types, tail, rep = lndconv.convert_objects(d, S)
    out = bytearray(build_tw2(S, t, types=types, objtail=tail, textures=tex, lights=lights_tw2(S['rc_lights_raw']),
                              interior=interior))
    return bytes(out), S

# lndconv.build_tw2 with: interior header flag, the converted light list (roads stay empty), and for interiors
# an empty 16-byte grid (TW2's own interiors: 0 x 0) in place of the 128 x 128 one.
import inspect as _i
_src = _i.getsource(lndconv.build_tw2)
_a = "    out += struct.pack('<IIII', 0, 0, 0, 0)            # list + light list, both empty\n    out += struct.pack('<II', 128, 128) + bytes(128 * 128 * 16)\n"
_b = "    out += struct.pack('<II', 0, 0) + lights\n    out += struct.pack('<II', 0, 0) if interior else struct.pack('<II', 128, 128) + bytes(128 * 128 * 16)\n"
assert _src.count(_a) == 1
_src = _src.replace(_a, _b).replace('def build_tw2(S, tw2_template, types=None, objtail=None, textures=None):',
        'def build_tw2(S, tw2_template, types=None, objtail=None, textures=None, lights=None, interior=False):')
_src = _src.replace("out = bytearray(b'LN\\x00\\x03' + struct.pack('<IIII', 128, 128, 0, 0))",
                    "out = bytearray(b'LN\\x00\\x03' + struct.pack('<IIII', 128, 128, 1 if interior else 0, 0))")
assert 'interior else 0' in _src
_ns = dict(lndconv.__dict__); exec(_src, _ns); build_tw2 = _ns['build_tw2']

if __name__ == '__main__':
    a = sys.argv[1:]
    out, S = build(a[0], a[1], '--objects' in a, '--rc-textures' in a)
    open(a[2], 'wb').write(out); print(a[2], len(out), 'lys i RC', S['rc_lights'])
