"""Pack the island test into mod archives (each under 24 MB so they can be copied to the PC).
   python3 pack_island.py OUTDIR rc_extract.wd [more.wd ...]"""
import sys, os, re
sys.path.insert(0, '/home/claude/island'); sys.path.insert(0, '/home/claude/re'); sys.path.insert(0, '/home/claude/twx')
import assets, lndconv, make_island
from twx import wd
wd._TAB = open('/home/claude/wdkey.bin', 'rb').read()

LND_NAME = r'Levels\MOD\Map_RC_37_B02.lnd'
LIMIT = 23 * 1024 * 1024
COLLISION = True


def collect(extracts, lnd):
    src = {}
    for p in extracts:
        a = wd.Archive(p)
        for n in a.names():
            src.setdefault(n.lower(), (a, n))
    if lndconv.AVAILABLE is None:
        lndconv.AVAILABLE = make_island.available_meshes()
    d = open(make_island.RC, 'rb').read(); S = lndconv.parse_rc(d)
    T, _, _ = lndconv.convert_objects(d, S)
    tex = make_island.rc_texture_list(S, lndconv.parse_tw2_lists(open(make_island.TPL, 'rb').read()))
    meshes = assets.island_meshes(T + tex[28:44])
    texbyname = {}
    for k, v in src.items():
        if k.startswith('textures\\'):
            texbyname.setdefault(k.rsplit('\\', 1)[1], v)
    files = [(LND_NAME, lnd)]; have = set(); missing = []; spelled = set()
    def add(k):
        if k in have: return
        a, n = src[k]; files.append((n, a.read(n))); have.add(k)
    for m in meshes:
        k = ('models\\' + m).lower()
        if k not in src:
            missing.append(m); continue
        if k not in have:
            a0, n0 = src[k]
            vdf, ch = assets.fix_shaders(a0.read(n0))
            files.append((n0, vdf)); have.add(k)
        folder = k.rsplit('\\', 1)[0] + '\\'
        for k2 in src:
            if k2.startswith(folder) and k2.endswith('.mtr') and k2.count('\\') == k.count('\\'):
                add(k2)
        for t in assets.textures_of(src[k][0].read(src[k][1])):
            if t.lower() in texbyname:
                # stored under the exact spelling the mesh uses (the texture index matches names by case)
                a2, n2 = texbyname[t.lower()]
                name = n2.rsplit('\\', 1)[0] + '\\' + t
                if name not in spelled:
                    spelled.add(name); files.append((name, a2.read(n2)))
            else: missing.append(t)
    for t in tex[:24]:
        name = t.decode().replace('/', '\\').rsplit('\\', 1)[-1].lower()
        if name in texbyname: add(texbyname[name][1].lower())
        else: missing.append(t.decode())
    # collision for the RC meshes placed as fixed objects (one file per scale used)
    import struct, numpy as np
    phys = assets.rc_physic_index()
    T2, tail, _ = lndconv.convert_objects(d, lndconv.parse_rc(d))
    n = struct.unpack_from('<I', tail, 0)[0]; q = 4 + n; cnt = struct.unpack_from('<I', tail, q)[0]; q += 8
    want = set()
    for i in range(cnt):
        r = tail[q + i * 128:q + (i + 1) * 128]
        cl, me = struct.unpack_from('<II', r, 0); sc = struct.unpack_from('<f', r, 83)[0]
        m = T2[me].decode('latin1')
        if m.lower().endswith('.vdf') and ('models\\' + m).lower() in have:
            want.add((m, round(sc, 2)))
    # meshes TW2 has itself keep TW2's own file at scale 1. At another scale TW2 cannot scale a cooked mesh at run
    # time (0x9f97b0 creates it unscaled; boxes it does scale), so those get a pre-scaled copy of TW2's own file under
    # the name the loader looks up first (<mesh>@S.SS.phx, 0x5c3a00). TW2's own sectors never scale such objects.
    tw2 = {}
    for r, _, fs in os.walk('/home/claude/x/all_Physx/Models'):
        for f in fs:
            p = os.path.join(r, f)
            tw2[os.path.relpath(p, '/home/claude/x/all_Physx/Models').replace('/', '\\').lower().split('@')[0].rsplit('.', 1)[0]] = p
    for m, sc in sorted(want if COLLISION else []):
        if m[:-4].lower() in tw2:
            ref = open(tw2[m[:-4].lower()], 'rb').read()
            if sc != 1 and b'VISBoxData' in ref:
                files.append((assets.phx_name(m, sc), assets.scaled_tw2_phx(ref, sc)))
            continue
        k = ('models\\' + m).lower()
        phx = assets.make_phx(m, sc, phys, render_vdf=src[k][0].read(src[k][1]))
        if phx:
            files.append((assets.phx_name(m, sc), phx))
    return files, sorted(set(missing))


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    flags = [x for x in sys.argv[2:] if x.startswith('--')]
    COLLISION = '--no-collision' not in flags
    lnd = make_island.build('--no-objects' not in flags, '--tw2-textures' not in flags, '--flat' not in flags)
    files, missing = collect([x for x in sys.argv[2:] if not x.startswith('--')], lnd)
    print('files', len(files), 'missing', missing)
    groups = [[]]; size = 0
    for f in files:
        import zlib
        c = len(zlib.compress(f[1], 6))
        if groups[-1] and size + c > LIMIT:
            groups.append([]); size = 0
        groups[-1].append(f); size += c
    for i, g in enumerate(groups, 1):
        p = os.path.join(out, 'ZZ_RCIsland_%d.wd' % i)
        wd.pack(g, p); print(p, len(g), os.path.getsize(p))
