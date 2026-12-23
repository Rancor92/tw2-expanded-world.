"""TW2 .phs (single-actor, version 2.5) reader for the documented part: header, shape count at 0x70, shape records.
Shape record = [type i32][pos 3f][rot 3x3 9f][f32 1.0][i32 0][i32 0][i32 group][f32 -1.0][i32 0][dims] ;
box (type 0): dims = 3 half extents ; capsule (type 2): dims = radius, height ; sphere (type 1?): radius."""
import struct
DIMS = {0: 3, 1: 1, 2: 2}
def read(d):
    assert struct.unpack_from('<f', d, 0)[0] == 2.5 and d[0x10:0x15] == b'Actor'
    hdr = dict(mass=struct.unpack_from('<f', d, 0x55)[0], count=struct.unpack_from('<i', d, 0x70)[0])
    o = 0x74; shapes = []
    for k in range(hdr['count']):
        t = struct.unpack_from('<i', d, o)[0]
        pos = struct.unpack_from('<3f', d, o + 4); rot = struct.unpack_from('<9f', d, o + 16)
        one, z1, z2, grp, m1, z3 = struct.unpack_from('<fiiifi', d, o + 52)
        assert one == 1.0 and z1 == 0 and m1 == -1.0 and z3 == 0, (k, hex(o), one, z1, z2, m1, z3)
        n = DIMS[t]; dims = struct.unpack_from('<%df' % n, d, o + 76)
        shapes.append(dict(type=t, pos=pos, rot=rot, group=grp, dims=dims, off=o))
        o += 76 + 4 * n
    hdr['end'] = o
    return hdr, shapes


def buoy(d, end):
    """Trailer after the shapes: 0x49 bytes of fixed data, i32 count, then count x 52 bytes (pos 3f, rot 9f, weight f32) = buoyancy points."""
    n = struct.unpack_from('<i', d, end + 0x49)[0]
    pts = []
    o = end + 0x4d
    for k in range(n):
        pts.append(dict(pos=struct.unpack_from('<3f', d, o), rot=struct.unpack_from('<9f', d, o + 12), w=struct.unpack_from('<f', d, o + 48)[0])); o += 52
    return n, pts, o
