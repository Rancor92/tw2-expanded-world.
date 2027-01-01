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
    t, _, _ = with_rc_markers(t, d, EMPTY_INTERIOR_REST if interior else None)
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
    S['_tw2_types'], S['_tw2_tail'] = types, tail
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


# ---------------------------------------------------------------- markers (start of the preblock)
# TW2 (reader 0x57663b..): str class, u32 num, 3f pos, u8 angle, str, str, u32 0, u32 id, u32 1
# RC  (reader 0x746977..): str class, u32 num, 3f pos, u8 angle, u32, str, u32, u32 id, u32 1
TW2_MARKERS = None

def _tw2_marker_classes():
    import re
    b = open('/home/claude/x/all_Startup/Parameters/TwoWorlds.par', 'rb').read()
    return {m.group().decode() for m in re.finditer(rb'MARKER[A-Z0-9_]*', b)}

def _rs(d, p):
    L, = struct.unpack_from('<I', d, p); return d[p + 4:p + 4 + L], p + 4 + L

def rc_markers(d):
    """RC marker list at the start of the preblock -> list of dicts; returns (markers, end offset)."""
    p = 44; n, g = struct.unpack_from('<II', d, p); p += 8; out = []
    for _ in range(n):
        name, p = _rs(d, p); num, x, y, z = struct.unpack_from('<Ifff', d, p); p += 16; ang = d[p]; p += 1
        extra, = struct.unpack_from('<I', d, p); p += 4
        s1, p = _rs(d, p); a, mid, one = struct.unpack_from('<III', d, p); p += 12
        out.append(dict(name=name, num=num, pos=(x, y, z), ang=ang, extra=extra, s1=s1, a=a, id=mid, one=one))
    return out, p

def tw2_marker_list(ms):
    global TW2_MARKERS
    if TW2_MARKERS is None: TW2_MARKERS = _tw2_marker_classes()
    keep = [m for m in ms if m['name'].decode() in TW2_MARKERS]
    o = [struct.pack('<II', len(keep), 0)]
    for m in keep:
        o.append(struct.pack('<I', len(m['name'])) + m['name'] + struct.pack('<Ifff', m['num'], *m['pos']) + bytes([m['ang']])
                 + struct.pack('<I', len(m['s1'])) + m['s1'] + struct.pack('<I', 0) + struct.pack('<iII', m['a'] if m['a'] < 0x80000000 else -1, m['id'], m['one']))
    return b''.join(o), keep

def tw2_marker_end(t):
    """End of the marker list in a TW2 template (offset in the file)."""
    p = 24; n, g = struct.unpack_from('<II', t, p); p += 8
    for _ in range(n):
        _, p = _rs(t, p); p += 17; _, p = _rs(t, p); _, p = _rs(t, p); p += 12
    return p

# Rest of a TW2 interior preblock, empty: list (n, g), boxes (n, g), u32, AI path graphs (n), u32, u32
# (TW2 readers 0x5b9a15, 0x5b1345, 0x42b06c, 0x8c98e4, 0x8c99e2, 0x734ab4 in Map_6_A03_1).
EMPTY_INTERIOR_REST = bytes(32)

def with_rc_markers(tpl, d, rest=None):
    """Template sector bytes with its marker list replaced by the RC sector's markers. The rest of the preblock
    is the template's unless `rest` is given. Marker field 'a' (room number inside an interior, -1 outside) is
    the same in both games (TW2's own Map_3_a03_2 / Map_3_A03)."""
    ms, _ = rc_markers(d); ml, keep = tw2_marker_list(ms)
    e = tw2_marker_end(tpl); skip, = struct.unpack_from('<I', tpl, 20)
    pre = ml + (tpl[e:24 + skip] if rest is None else rest)
    return tpl[:20] + struct.pack('<I', len(pre)) + pre + tpl[24 + skip:], keep, ms


if __name__ == '__main__':
    a = sys.argv[1:]
    out, S = build(a[0], a[1], '--objects' in a, '--rc-textures' in a)
    open(a[2], 'wb').write(out); print(a[2], len(out), 'lys i RC', S['rc_lights'])
