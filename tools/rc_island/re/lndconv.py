"""Raven's Cry level sector (.lnd, format LN v21) -> Two Worlds II level sector (LN v3).

Layout found by running each game's own reader in an emulator (re/trace_*.py) and comparing the reads.
Sections with the same reader in both games are copied as they are; the others are rewritten.
v0: terrain only (objects are left out); the marker block is taken from a TW2 template sector
(the game skips that block when it loads a level for play)."""
import struct


class R:
    def __init__(self, d, p=0):
        self.d = d; self.p = p
    def u32(self):
        v = struct.unpack_from('<I', self.d, self.p)[0]; self.p += 4; return v
    def i32(self):
        v = struct.unpack_from('<i', self.d, self.p)[0]; self.p += 4; return v
    def u16(self):
        v = struct.unpack_from('<H', self.d, self.p)[0]; self.p += 2; return v
    def u8(self):
        v = self.d[self.p]; self.p += 1; return v
    def raw(self, n):
        v = self.d[self.p:self.p + n]; self.p += n; return v
    def str(self):
        n = self.u32(); return self.raw(n)
    def grid(self, elem):
        s = self.p; w = self.u32(); h = self.u32(); self.p += w * h * elem; return self.d[s:self.p]


def pstr(b):
    return struct.pack('<I', len(b)) + b


def strlist(r):
    n = r.u32(); g = r.u32()
    return [r.str() for _ in range(n)], g


def wstrlist(lst, g=0):
    return struct.pack('<II', len(lst), g) + b''.join(pstr(s) for s in lst)


def parse_rc(d):
    """Split an RC v21 sector into named sections (raw bytes of the parts TW2 shares)."""
    r = R(d)
    hdr = r.raw(40)
    assert hdr[:4] == b'LN\x00\x15', hdr[:4]
    S = {'hdr': hdr}
    skip = r.u32(); S['preblock'] = r.raw(skip)
    S['heights'] = r.grid(2)
    s = r.p
    for _ in range(2):
        n = r.u32(); r.p += n * 2
    S['edges'] = d[s:r.p]
    S['grid128_u16'] = r.grid(2)
    # water (liquids)
    n = r.u32(); g = r.u32()
    water = []
    for _ in range(n):
        e = {}
        e['color'] = r.u32(); e['height'] = r.raw(4); e['a'] = r.u32(); e['b'] = r.u16(); e['c'] = r.u32(); e['rc_extra'] = r.u32()
        e['liq'] = [r.u32(), r.u32(), r.raw(4), r.u32(), r.u32(), r.u32(), r.u32(), r.raw(4), r.raw(4), r.raw(4), r.u32(), r.u32(), r.u16(), r.u32()]
        e['tex1'] = r.str(); e['tex2'] = r.str()
        water.append(e)
    S['water'] = water
    S['water_tail'] = r.raw(8)          # 4 x u16
    S['weights512'] = r.grid(4)
    S['textures'], _ = strlist(r)
    S['rc_texscale'] = r.raw(64)        # 16 floats, RC only
    S['byte1'] = r.raw(1)
    s = r.p; r.grid(4); r.grid(4); S['grass'] = d[s:r.p]
    S['types'], _ = strlist(r)
    # records: list of (3 x u32 + 4x4 matrix)
    s = r.p
    n = r.u32(); g = r.u32()
    r.p += n * (12 + 64)
    S['records'] = d[s:r.p]
    s = r.p
    r.grid(1)                            # empty grid
    n = r.u32(); g = r.u32(); assert n == 0, 'list 0x78af40 not empty: %d' % n
    r.grid(21)                           # 128 x 128 x 21
    S['grid21'] = d[s:r.p]
    n = r.u32(); g = r.u32(); assert n == 0, 'list 0x79a890 not empty: %d' % n
    n = r.u32(); g = r.u32(); S['rc_lights'] = n; assert n == 0, 'light list not empty: %d' % n
    S['rc_grid8'] = r.grid(8)            # 128 x 128 x 8, RC only
    n = r.u32(); g = r.u32(); r.p += n * 12   # RC only: list of (f, f, u32)
    r.raw(12)                            # RC only
    S['g128a'] = r.grid(1)
    s = r.p; w = r.u32(); bits = r.u32(); h = r.u32()
    assert (w, bits, h) == (512, 64, 512), (w, bits, h)
    r.p = s + 12 + 131072
    S['g512'] = d[s:r.p]
    S['g32'] = r.grid(1)
    S['rc_empty2'] = r.grid(1), r.grid(1)
    S['g128b'] = r.grid(1)
    S['rc_g128c'] = r.grid(1)
    S['rc_grid8b'] = r.grid(8)
    S['rc_str'] = r.str()
    S['rc_empty3'] = r.grid(1), r.grid(1)
    S['tail8'] = r.raw(8)
    S['end'] = r.raw(4)
    S['objects_at'] = r.p
    return S


def parse_tw2_lists(d):
    """Texture list and grass section of a TW2 v3 sector (used as stand-ins while RC textures are not copied)."""
    r = R(d); r.raw(20); n = r.u32(); r.p += n
    r.grid(2); [r.raw(r.u32() * 2) for _ in range(2)]; r.grid(2)
    n = r.u32(); r.u32()
    for _ in range(n):
        r.raw(4 + 4 + 4 + 2 + 4); r.raw(4 * 12 + 2); r.str(); r.str()
    r.raw(8); r.grid(4)
    tex, _ = strlist(r)
    return tex


def no_grass(grass):
    """Grass section with every grass cell empty (byte 0 = 255 means no grass type in RC's data)."""
    import numpy as np
    w, h = struct.unpack_from('<II', grass, 0)
    o = 8 + w * h * 4
    w2, h2 = struct.unpack_from('<II', grass, o)
    b = np.frombuffer(grass[o + 8:o + 8 + w2 * h2 * 4], np.uint8).reshape(-1, 4).copy()
    b[:, 0] = 255; b[:, 1:] = 0
    return grass[:o + 8] + b.tobytes()


def build_tw2(S, tw2_template, types=None, objtail=None, textures=None):
    """TW2 v3 sector from the parsed RC sections. The marker block comes from a TW2 template sector."""
    t = R(tw2_template)
    thdr = t.raw(20)
    tskip = t.u32(); tpre = t.raw(tskip)
    out = bytearray(b'LN\x00\x03' + struct.pack('<IIII', 128, 128, 0, 0))
    out += struct.pack('<I', len(tpre)) + tpre
    out += S['heights'] + S['edges'] + S['grid128_u16']
    out += struct.pack('<II', len(S['water']), 0)
    for e in S['water']:
        out += struct.pack('<I', e['color']) + e['height'] + struct.pack('<IHI', e['a'], e['b'], e['c'])
        L = e['liq']
        # TW2's liquid record (values TW2 uses where RC differs: -1 flags, alpha 1.0)
        out += struct.pack('<II', 0xffff0001, 0) + L[2] + struct.pack('<IIII', 0, 0, 0, 0) + L[7] + L[8] + struct.pack('<f', 1.0)
        out += struct.pack('<iiH', -1, -1, 0)
        out += pstr(e['tex1']) + pstr(e['tex2'])
    out += S['water_tail']
    out += S['weights512']
    out += wstrlist(S['textures'] if textures is None else textures)
    out += S['byte1']
    out += S['grass']
    out += wstrlist(S['types'] if types is None else types)
    out += S['records']
    out += S['grid21']
    out += struct.pack('<IIII', 0, 0, 0, 0)            # list + light list, both empty
    out += struct.pack('<II', 128, 128) + bytes(128 * 128 * 16)
    out += S['g128a'] + S['g512'] + S['g32'] + S['g128b']
    out += struct.pack('<IIII', 0, 0, 0, 0)            # two empty grids
    out += S['tail8'] + S['end']
    out += objtail if objtail is not None else struct.pack('<III', 0, 0, 0)   # default: no objects
    return bytes(out)


# ---------------------------------------------------------------- objects (v1)
# RC object record, 145 bytes:  u32 class, u32 mesh, u32 ?, u8 flag, i32 -1, 16f matrix, f, f, 3f scale,
#                               i32 variant, u32 id, 3 x i32 -1, u32, u32 state_off, u32 state_size, u32, u32, u32
# TW2 object record, 128 bytes: u32 class, u32 mesh, u8 flag, i16 -1, 16f matrix, f, f, 3f scale,
#                               u8 variant, u32 id, 3 x i32 -1, u32, u32 state_off, u32 state_size, u32
# Classes and meshes are indexes into the sector's type string list. Units with saved state (state_size 4)
# get a 4-byte slot in the state block that precedes the object list (TW2 fills it with 0xff).

# RC class -> TW2 class (None = leave the object out). Mesh-only classes keep their mesh spec.
CLASS_MAP = {
    'MID_W_SHADOW': 'MID_W',
    'MID_MESH_LIGHT': 'MID_W',
    'MID_PARTICLE_DISTLAND': None,
    'PIGEON_01_1': 'PARROT_01',          # TW2's SEAGULL is only a sound marker
    'CRAB_01_1': None,
    'CRAB_02_1': None,
    # TW2's CHEST_01/02 have no model (an invisible-chest effect): use chests with a model
    'CONTAINER_01_3_RL': '2_CHEST_01_1',
    'CHEST_01_2': '5_DRAGON_CHEST_01',  # the lootable skeleton: a pile of bones
    'CHEST_04_10-15': '1_CHEST_02_1',
}
STATEFUL = {'2_CHEST_01_1', '5_DRAGON_CHEST_01', '1_CHEST_02_1'}   # units with a 4-byte saved-state slot
CREATURES = {'PARROT_01'}
# RC physics props whose class names a fixed mesh (from RC's Main.par): placed as plain meshes
PHX_MESH = {
    'PHX_SHIPWRECK_1': r'SHIPS\SHIPWRECK_01\SHIPWRECK_01_11.vdf',
    'PHX_SHIPWRECK_2': r'SHIPS\SHIPWRECK_01\SHIPWRECK_01_24.vdf',
    'PHX_SHIPWRECK_3': r'SHIPS\SHIPWRECK_01\SHIPWRECK_01_5.vdf',
    'PHX_SHIPWRECK_4': r'SHIPS\SHIPWRECK_01\SHIPWRECK_01_8.vdf',
    'PHX_SHIPWRECK_5': r'SHIPS\SHIPWRECK_01\SHIPWRECK_01_18.vdf',
}


AVAILABLE = None   # set of lower-case mesh paths we ship; range specs are then resolved to one file each


def _resolve(spec, var, oid):
    """'X_[1-4,7].vdf' + variant -> ('X_7.vdf', -1). TW2 shows a placeholder block for a range it cannot use."""
    import re
    if AVAILABLE is None or '[' not in spec:
        return spec, var
    m = re.search(r'\[([0-9,\-]+)\]', spec)
    nums = []
    for part in m.group(1).split(','):
        a, _, b = part.partition('-')
        nums += [str(i) for i in range(int(a), int(b or a) + 1)]
    have = [n for n in nums if (spec[:m.start()] + n + spec[m.end():]).lower() in AVAILABLE]
    if not have:
        return spec, var
    pick = str(var) if str(var) in have else have[oid % len(have)]
    return spec[:m.start()] + pick + spec[m.end():], -1


def _mesh_spec(s):
    # RC's "mesh.vdf:tex.dds|tex[1-5].dds" texture-swap form: keep the mesh only
    return s.split(':', 1)[0] if s.lower().endswith('.dds') and '.vdf:' in s.lower() else s


DROP_NEAR = None   # (x, y, radius): leave out objects there (for finding a bad one in tests)


DROP_ONLY = None   # with DROP_NEAR: only drop objects whose class or mesh contains one of these words


def _near(mat, cname='', mesh=''):
    if not DROP_NEAR:
        return False
    x, y = struct.unpack_from('<ff', mat, 48)
    if (x - DROP_NEAR[0]) ** 2 + (y - DROP_NEAR[1]) ** 2 >= DROP_NEAR[2] ** 2:
        return False
    return DROP_ONLY is None or any(w in cname or w in mesh for w in DROP_ONLY)


SEA_Z = 7.5          # sea surface (water height 75 in both games' sectors = 7.5 world units)
HEIGHT_Z = 10 / 64   # terrain: z = (height - 4096) * 10/64


def _settle(mat, S):
    """RC's floating wreckage is placed above the water and left to physics, which drops it onto the sea or the
    ground. In TW2 it is a fixed mesh: put it where it would come to rest."""
    x, y, z = struct.unpack_from('<fff', mat, 48)
    w = struct.unpack_from('<I', S['heights'], 0)[0]
    hx, hy = min(max(int(round(x / 10)), 0), w - 1), min(max(int(round(y / 10)), 0), w - 1)
    ground = (struct.unpack_from('<H', S['heights'], 8 + (hy * w + hx) * 2)[0] - 4096) * HEIGHT_Z
    rest = max(SEA_Z, ground + 0.5)
    m = bytearray(mat); struct.pack_into('<f', m, 56, min(z, rest))
    return bytes(m)


# Off by default. A test maps RC's floating wreck pieces to TW2's own physics props (which float), e.g.
# {'PHX_SHIPWRECK_1': 'PHX_CRATE_01', ...}; then they are not turned into fixed MID_W wreck meshes.
PHX_TO_TW2 = None
PHX_Z = None        # {TW2 class: world z} to place a prop's pivot (e.g. so it starts half in the water)


def convert_objects(d, S):
    """RC object list -> (TW2 type string list, TW2 object tail bytes, report)."""
    T = [t.decode('latin1') for t in S['types']]
    p = S['objects_at']
    n = struct.unpack_from('<I', d, p)[0]; q = p + 4 + n
    cnt = struct.unpack_from('<I', d, q)[0]; q += 8
    assert q + cnt * 145 == len(d), 'object list does not end the file'
    types = []
    def ti(s):
        if s not in types: types.append(s)
        return types.index(s)
    out = []; state = 0; report = {}
    for i in range(cnt):
        r = d[q + i * 145:q + (i + 1) * 145]
        cl, me, _x = struct.unpack_from('<III', r, 0); flag = r[12]
        mat = r[17:81]; ab = r[81:89]; scale = r[89:101]
        var, oid = struct.unpack_from('<iI', r, 101)
        w = struct.unpack_from('<6I', r, 121)
        cname, mesh = T[cl], _mesh_spec(T[me])
        if PHX_TO_TW2 and cname in PHX_TO_TW2:
            # floating prop: TW2's own physics class at RC's place on the water (TW2 writes b = z for PHX_* objects)
            new, mesh, var, flag = PHX_TO_TW2[cname], '', -1, 0
            if PHX_Z and new in PHX_Z:
                mat = mat[:56] + struct.pack('<f', PHX_Z[new]) + mat[60:]
            ab = ab[:4] + mat[56:60]
        elif cname in PHX_MESH:
            new, mesh, var, flag = 'MID_W', PHX_MESH[cname], -1, 1
            mat = _settle(mat, S)
        else:
            new = CLASS_MAP.get(cname, cname)
        mesh, var = _resolve(mesh, var, oid)
        report[(cname, new)] = report.get((cname, new), 0) + 1
        if new is None or _near(mat, cname, mesh):
            continue
        size = 4 if (new in STATEFUL or (PHX_TO_TW2 and new in PHX_TO_TW2.values())) else 0
        if new in CREATURES:
            flag = 0
        off = state if size else 0
        state += size
        rec = struct.pack('<IIBh', ti(new), ti(mesh), flag, -1) + mat + ab + scale
        rec += struct.pack('<BI', var & 0xff, oid) + struct.pack('<iii', -1, -1, -1)
        rec += struct.pack('<IIII', w[0], off, size, w[3])
        assert len(rec) == 128
        out.append(rec)
    tail = struct.pack('<I', state) + b'\xff' * state + struct.pack('<II', len(out), 0) + b''.join(out)
    # the fixed-placement records (u32 class, u32 mesh, u32 variant, 4x4 matrix) index the same type list
    R = S['records']; rn = struct.unpack_from('<I', R, 0)[0]; recs = bytearray(R[:8])
    for i in range(rn):
        o = 8 + i * 76
        cl, me, var = struct.unpack_from('<IIi', R, o)
        cname, mesh = T[cl], _mesh_spec(T[me])
        if cname in PHX_MESH:
            cname, mesh = 'MID_W', PHX_MESH[cname]
        new = CLASS_MAP.get(cname, cname)
        mesh, var = _resolve(mesh, var, i)
        if new is None or _near(R[o + 12:o + 76], 'REC ' + cname, 'REC ' + mesh):
            continue
        recs += struct.pack('<IIi', ti(new), ti(mesh), var) + R[o + 12:o + 76]
        report[('record', cname, mesh)] = report.get(('record', cname, mesh), 0) + 1
    struct.pack_into('<I', recs, 0, (len(recs) - 8) // 76)
    S['records'] = bytes(recs)
    return [t.encode('latin1') for t in types], tail, report
