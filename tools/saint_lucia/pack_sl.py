"""Saint Lucia: pack sectors + models, textures and collision from the RC extract folder (/home/claude/slx) into
mod archives under 23 MB. usage: pack_sl.py OUTDIR PREFIX SECTOR_SPEC... [--no-collision]
   SECTOR_SPEC = rc_file:template:tw2_name[:obj]   e.g. update0__map_3_b02_2.lnd:tw_Map_6_A03_1.lnd:Map_30_B02_2:obj"""
import sys, os, struct, zlib
sys.path[:0] = ['/home/claude/sl', '/home/claude/re', '/home/claude/island', '/home/claude/twx']
import lndconv, rcsect, assets, make_sector
from twx import wd
wd._TAB = open('/home/claude/wdkey.bin', 'rb').read()
SRC = '/home/claude/slx'
LIMIT = 23 * 1024 * 1024
# TW2 classes for RC's object classes; every other RC class (RC's NPCs, rats, dice tables, chests...) is left out.
# Particle classes (candle flames, smoke) are left out until RC's .prt files are checked against TW2's format;
# the converted static lights still light the rooms. RC's MID_PHX props become fixed meshes (no physics file).
KEEP = {'MID_S': 'MID_S', 'MID_W': 'MID_W', 'MID_W_SHADOW': 'MID_W', 'MID_MESH_LIGHT': 'MID_W', 'MID_PHX': 'MID_W'}

TOC = '/var/lib/claude-uploads/1581a994bd15607e.disk/E:--SteamLibrary--steamapps--common--Two Worlds II/RCMusket_staging/skonnert_2a/toc/'
def tw2_names():
    sys.path.insert(0, '/home/claude/tw2-expanded-world._/tools/rc_ship/fase2a'); from make_manifest_2a import read_dir
    out = set()
    for f in ('Graphics.wd', 'DLC_PIRATES_PC.wd', 'Update11.wd', 'Update12.wd', 'Update13.wd', 'Update20.wd'):
        e, _ = read_dir(open(TOC + f + '.toc.bin', 'rb').read()); out |= {x[0].lower() for x in e}
    return out

def set_class_map(S):
    m = dict(lndconv.CLASS_MAP)
    for t in S['types']:
        s = t.decode('latin1'); m[s] = KEEP.get(s)
    lndconv.CLASS_MAP = m

def main(out, prefix, specs, collision=True):
    idx = {}
    for r, _, fs in os.walk(SRC):
        for f in fs:
            p = os.path.join(r, f); idx[os.path.relpath(p, SRC).replace('/', '\\').lower()] = p
    rel = {k: os.path.relpath(v, SRC).replace('/', '\\') for k, v in idx.items()}
    lndconv.AVAILABLE = {k[7:] for k in idx if k.startswith('models\\') and k.endswith('.vdf')}
    texbyname = {}
    for k in idx:
        if k.startswith('textures\\'): texbyname.setdefault(k.rsplit('\\', 1)[1], k)
    files = []; have = set(); missing = set(); spelled = set(); want = set()
    # files TW2 has itself under the same name are not shipped (ours would replace TW2's everywhere)
    tw2 = tw2_names()
    def add(k):
        if k not in have and k not in tw2: files.append((rel[k], open(idx[k], 'rb').read())); have.add(k)
    for spec in specs:
        rc, tpl, name = spec.split(':')[:3]; objects = ':obj' in spec
        d = open('/home/claude/lvl/sl/' + rc, 'rb').read()
        if objects: set_class_map(rcsect.parse_rc(d))
        trimmed = d[:-16] if d[-16:] == bytes(16) else d
        open('/tmp/_sl_rc.lnd', 'wb').write(trimmed)
        lnd, S = make_sector.build('/tmp/_sl_rc.lnd', '/home/claude/lvl/' + tpl, objects=objects, rc_textures=':rctex' in spec)
        files.append(('Levels\\' + name + '.lnd', lnd))
        for t in S['textures']:
            tn = t.decode('latin1').replace('/', '\\').rsplit('\\', 1)[-1].lower()
            if tn.endswith('.dds'):
                if tn in texbyname: add(texbyname[tn])
                else: missing.add(tn)
        if not objects: continue
        T2, tail = S['_tw2_types'], S['_tw2_tail']
        n = struct.unpack_from('<I', tail, 0)[0]; q = 4 + n; cnt = struct.unpack_from('<I', tail, q)[0]; q += 8
        for i in range(cnt):
            r = tail[q + i * 128:q + (i + 1) * 128]
            me = struct.unpack_from('<I', r, 4)[0]; sc = struct.unpack_from('<f', r, 83)[0]
            m = T2[me].decode('latin1')
            if m.lower().endswith('.vdf'): want.add((m, round(sc, 2)))
    for m in sorted({m for m, _ in want}):
        k = ('models\\' + m).lower()
        if k not in idx: missing.add(m); continue
        if k not in have:
            if k not in tw2: vdf, ch = assets.fix_shaders(open(idx[k], 'rb').read()); files.append((rel[k], vdf))
            have.add(k)
        folder = k.rsplit('\\', 1)[0] + '\\'
        for k2 in idx:
            if k2.startswith(folder) and k2.endswith('.mtr') and k2.count('\\') == k.count('\\'): add(k2)
        for t in assets.textures_of(open(idx[k], 'rb').read()):
            tl = t.lower().rsplit('\\', 1)[-1]
            if tl in texbyname:
                k3 = texbyname[tl]; nm = rel[k3].rsplit('\\', 1)[0] + '\\' + t.rsplit('\\', 1)[-1]
                if nm not in spelled and nm.lower() not in tw2: spelled.add(nm); files.append((nm, open(idx[k3], 'rb').read()))
            else: missing.add(t)
    nphx = 0
    if collision:
        for m, sc in sorted(want):
            k = ('models\\' + m).lower()
            if k not in idx: continue
            phx = assets.make_phx(m, sc, None, render_vdf=open(idx[k], 'rb').read())
            if phx: files.append((assets.phx_name(m, sc), phx)); nphx += 1
    print('filer', len(files), 'modeller', len({m for m, _ in want}), 'kollisjon', nphx, 'mangler', len(missing), sorted(missing)[:20])
    os.makedirs(out, exist_ok=True); groups = [[]]; size = 0
    for f in files:
        c = len(zlib.compress(f[1], 6))
        if groups[-1] and size + c > LIMIT: groups.append([]); size = 0
        groups[-1].append(f); size += c
    paths = []
    for i, g in enumerate(groups, 1):
        p = os.path.join(out, '%s_%d.wd' % (prefix, i)); wd.pack(g, p); paths.append(p); print(p, len(g), os.path.getsize(p))
    return paths

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(a[0], a[1], a[2:], '--no-collision' not in sys.argv)
