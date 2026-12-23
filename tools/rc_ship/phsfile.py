"""TW2 .phs (physics shape description) – reader and writer for the single-actor form (version 2.5).

Every byte of the file is held in the parsed model, either as a decoded field or as a named raw block,
so write(read(d)) can be compared byte for byte with d. Layout (offsets for the actor name "Actor"):

  header   f32 version (2.5), i32 a (1), i32 b (1), i32 name_len, name, i32 c (1), 8 B id,
           f32[3] actor pos, f32[9] actor rot (rows),
           i32 body (1), f32 mass, u8 flag_a, f32 sleep_lin, f32 sleep_ang, f32 damp_lin, f32 damp_ang,
           i32 solver, u8 flag_b, u8 flag_c, i32 shape_count
  shape    i32 type (0 box, 1 sphere, 2 capsule), f32[3] pos, f32[9] rot, f32 one (1.0), i32 z1 (0),
           i32 flags (0 in most files), i32 group, f32 minus_one (-1.0), i32 z3 (0),
           dims: box f32[3] half extents / sphere f32 radius / capsule f32 radius + f32 height
  trailer  0x49 raw bytes (identical in the files seen), i32 point_count,
           point_count x [f32[3] pos, f32[9] rot, f32 weight] (buoyancy points), raw tail (8 zero bytes in most files)

Field names marked 'flag_*', 'a', 'b', 'c', 'id', 'trailer_fixed', 'tail' are kept but not interpreted.
"""
import struct

DIMS = {0: 3, 1: 1, 2: 2}


class Reader:
    def __init__(self, d):
        self.d, self.p = d, 0

    def take(self, fmt):
        v = struct.unpack_from('<' + fmt, self.d, self.p)
        self.p += struct.calcsize('<' + fmt)
        return v

    def one(self, fmt):
        return self.take(fmt)[0]

    def raw(self, n):
        if self.p + n > len(self.d):
            raise ValueError('read past end at 0x%x (+%d)' % (self.p, n))
        v = self.d[self.p:self.p + n]
        self.p += n
        return v


def read(d):
    r = Reader(d)
    m = {}
    m['version'] = r.one('f')
    if m['version'] != 2.5:
        raise ValueError('version %.3g, not 2.5' % m['version'])
    m['a'], m['b'] = r.take('ii')
    n = r.one('i')
    if not 1 <= n <= 64:
        raise ValueError('name length %d' % n)
    m['name'] = r.raw(n)
    m['c'] = r.one('i')
    m['id'] = r.raw(8)
    m['pos'] = r.take('3f')
    m['rot'] = r.take('9f')
    m['body'] = r.one('i')
    m['mass'] = r.one('f')
    m['flag_a'] = r.one('B')
    m['sleep_lin'], m['sleep_ang'], m['damp_lin'], m['damp_ang'] = r.take('4f')
    m['solver'] = r.one('i')
    m['flag_b'], m['flag_c'] = r.take('BB')
    count = r.one('i')
    if not 0 <= count <= 256:
        raise ValueError('shape count %d' % count)
    shapes = []
    for k in range(count):
        s = {'off': r.p}
        s['type'] = r.one('i')
        if s['type'] not in DIMS:
            raise ValueError('shape %d: unknown type %d at 0x%x' % (k, s['type'], s['off']))
        s['pos'] = r.take('3f')
        s['rot'] = r.take('9f')
        s['one'], s['z1'], s['flags'], s['group'], s['minus_one'], s['z3'] = r.take('fiiifi')
        s['dims'] = r.take('%df' % DIMS[s['type']])
        shapes.append(s)
    m['shapes'] = shapes
    m['trailer_fixed'] = r.raw(0x49)
    pc = r.one('i')
    if not 0 <= pc <= 64:
        raise ValueError('buoyancy point count %d' % pc)
    m['points'] = [dict(pos=r.take('3f'), rot=r.take('9f'), weight=r.one('f')) for _ in range(pc)]
    m['tail'] = d[r.p:]
    return m


def write(m):
    o = [struct.pack('<fii', m['version'], m['a'], m['b']), struct.pack('<i', len(m['name'])), m['name'],
         struct.pack('<i', m['c']), m['id'], struct.pack('<3f', *m['pos']), struct.pack('<9f', *m['rot']),
         struct.pack('<ifB4fiBBi', m['body'], m['mass'], m['flag_a'], m['sleep_lin'], m['sleep_ang'],
                     m['damp_lin'], m['damp_ang'], m['solver'], m['flag_b'], m['flag_c'], len(m['shapes']))]
    for s in m['shapes']:
        if len(s['dims']) != DIMS[s['type']]:
            raise ValueError('dims do not fit shape type %d' % s['type'])
        o.append(struct.pack('<i3f9ffiiifi', s['type'], *s['pos'], *s['rot'], s['one'], s['z1'], s['flags'],
                             s['group'], s['minus_one'], s['z3']))
        o.append(struct.pack('<%df' % len(s['dims']), *s['dims']))
    o.append(m['trailer_fixed'])
    o.append(struct.pack('<i', len(m['points'])))
    for p in m['points']:
        o.append(struct.pack('<3f9ff', *p['pos'], *p['rot'], p['weight']))
    o.append(m['tail'])
    return b''.join(o)


def first_diff(a, b):
    for i in range(min(len(a), len(b))):
        if a[i] != b[i]:
            return i
    return None if len(a) == len(b) else min(len(a), len(b))
