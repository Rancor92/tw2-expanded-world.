"""Minimal TW2 v3 sector (.lnd) reader/writer for the object list: everything before the object tail is kept as
bytes; the type list and the object tail are parsed (layout = lndconv.build_tw2)."""
import struct, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'rc_island', 're'))
from lndconv import R, strlist, wstrlist
def parse(d):
    r = R(d); r.raw(20); r.raw(r.u32())
    r.grid(2); [r.raw(r.u32() * 2) for _ in range(2)]; r.grid(2)
    n = r.u32(); r.u32()
    for _ in range(n):
        r.raw(4 + 4 + 4 + 2 + 4); r.raw(8 + 4 + 16 + 4 + 4 + 4 + 4 + 4 + 2); r.str(); r.str()
    r.raw(8); r.grid(4); strlist(r); r.raw(1); r.grid(4); r.grid(4)
    t0 = r.p; types, g = strlist(r); t1 = r.p
    n = r.u32(); r.u32(); r.p += n * 76
    r.grid(1); n2 = r.u32(); r.u32(); assert n2 == 0; r.grid(21)
    r.raw(16); r.grid(16); r.grid(1)
    s = r.p; w = r.u32(); bits = r.u32(); h = r.u32(); r.p = s + 12 + w * h * bits // 8 // 64 * 64 // 64 if False else s + 12 + 131072
    r.grid(1); r.grid(1); r.raw(16); r.raw(8); r.raw(4)
    obj = r.p
    state = struct.unpack_from('<I', d, obj)[0]; q = obj + 4 + state
    cnt = struct.unpack_from('<I', d, q)[0]; q += 8
    assert q + cnt * 128 == len(d), ('object list does not end the file', q + cnt * 128, len(d))
    recs = [d[q + i * 128:q + (i + 1) * 128] for i in range(cnt)]
    return dict(pre=d[:t0], types=types, mid=d[t1:obj], state=d[obj:obj + 4 + state], recs=recs, g=g)
def build(P):
    return P['pre'] + wstrlist(P['types'], P['g']) + P['mid'] + P['state'] + struct.pack('<II', len(P['recs']), 0) + b''.join(P['recs'])
