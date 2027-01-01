"""Saint Lucia: RC sectors with roads and lights. parse_rc from lndconv, but the roads list (RC reader 0x79a890 /
0x86ccf5) and the light list (0x795bd5, 112-byte entries) are read and kept aside instead of asserted empty.
TW2 gets both lists empty, as lndconv writes them (roads and static lights are left out for now)."""
import sys, struct
sys.path.insert(0, '/home/claude/re')
import lndconv

def skip_roads(d, p, n):
    for i in range(n):
        assert d[p + 2:p + 4] == b'\xff\xff', ('road hdr', hex(p))
        p += 20
        for _ in range(3):
            L, = struct.unpack_from('<I', d, p); p += 4 + L
        npts, = struct.unpack_from('<I', d, p + 12); p += 16 + 40 * npts
        assert d[p:p + 4] == b'\xff\xff\xff\xff', ('road end', i, hex(p)); p += 4
    return p

def skip_lights(d, p, n):
    for i in range(n):
        assert d[p:p + 4] == b'\x11\x00\xff\xff', ('light', i, hex(p))
        L, = struct.unpack_from('<I', d, p + 100); p += 100 + 4 + L + 8   # projector texture (often empty) + u32 + float
    return p

_src = open('/home/claude/re/lndconv.py').read()
_a = "    n = r.u32(); g = r.u32(); assert n == 0, 'list 0x79a890 not empty: %d' % n\n    n = r.u32(); g = r.u32(); S['rc_lights'] = n; assert n == 0, 'light list not empty: %d' % n\n"
_b = ("    s0 = r.p; n = r.u32(); g = r.u32(); r.p = skip_roads(d, r.p, n); S['rc_roads'] = (n, d[s0:r.p])\n"
      "    s0 = r.p; n = r.u32(); g = r.u32(); r.p = skip_lights(d, r.p, n); S['rc_lights'] = n; S['rc_lights_raw'] = d[s0:r.p]\n")
assert _src.count(_a) == 1
_wa = "    S['water_tail'] = r.raw(8)          # 4 x u16\n"
_wb = "    S['water_tail'] = r.raw(8) if n else b''   # interiors (no liquids): no tail (RC reader, Saint Lucia 3_B02_2)\n"
assert _src.count(_wa) == 1; _src = _src.replace(_wa, _wb)
_ga = "    assert (w, bits, h) == (512, 64, 512), (w, bits, h)\n    r.p = s + 12 + 131072\n"
_gb = "    assert (w, bits, h) in ((512, 64, 512), (0, 0, 0)), (w, bits, h)\n    r.p = s + 12 + (131072 if w else 0)   # interiors: empty\n"
assert _src.count(_ga) == 1; _src = _src.replace(_ga, _gb)
_ns = dict(lndconv.__dict__); _ns['skip_roads'] = skip_roads; _ns['skip_lights'] = skip_lights
exec(compile(_src.split('def parse_rc(d):')[0][:0] + 'def parse_rc(d):' + _src.split('def parse_rc(d):')[1].split('\ndef ')[0].replace(_a, _b), 'rcsect', 'exec'), _ns)
parse_rc = _ns['parse_rc']
