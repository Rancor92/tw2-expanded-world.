"""The RC schooner RC_SKONNERT_01 (from tools/rc_ship/fase2d_kjor/build_var.py, mode 'skonnert'; was ZZ_RCSkonnert_1.wd).

The 50 rig-level-1 parts of RC's schooner (data/skonnert_deler.tsv: part, id, parent, model, transform) are converted to TW2's
format (shaders, vertex format), placed in one skinned .chv in the frame of TW2's own boat, with the final changes from the test
rounds: 3 cannons per side (drawn by KANON.chv from the crew recipe, so taken out here), props moved off the cannons' path, shrouds
corrected (data/skonnert_vant.json), rope racks, mast rail and pump removed, two-sided sail cloth, the two hanging lanterns as their
own model (MOD\\RC\\LANTERNE.chv). Physics (.phs): RC's 28 hull boxes plus thin plates around deck props, mass scaled from TW2's
boat. The par holds the ship class and its effect, sound and missile classes; the RC particles are converted to TW2's format."""
import copy, io, json, os, struct
import numpy as np
from .. import parfmt, prt
from ..tree import load, dump
from ..dds import save_dxt5
from . import phsfile, phxprim

O = np.array([1.6, -152.0, 28.5])                                   # origin, same as RC_SKONNERT_01
AM = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
HS = {'metal.efx': 'metal_hs.efx', 'diffonly.efx': 'diffonly_hs.efx', 'lightmap.efx': 'lightmap_hs.efx', 'chrome.efx': 'chrome_hs.efx',
      'metal_alpha.efx': 'metal_alpha_hs.efx', 'metal_hs.efx': 'metal_hs.efx', 'diffonly_hs.efx': 'diffonly_hs.efx', 'lightmap_hs.efx': 'lightmap_hs.efx'}
SHADERS = {b'lightmap_sss.efx': b'lightmap.efx', b'chrome_glass.efx': b'chrome.efx', b'chrome_window.efx': b'chrome.efx'}
SEIL = ('SQSAIL_01', 'SQSAIL_02', 'SAIL_01_A', 'SAIL_01')
SKALL_SEL = ('MAST_01_A', 'MAST_02_A', 'WHEEL_01', 'BARREL_', 'CRATE_', 'PILE_', 'CANNON_', 'CABSTAN_', 'HATCH_01'); SKALL_T = 0.1
FJERN = ('RACK_', 'MAST_HOLDER_', 'PUMP_')
EXITP = np.array([-1.4, -138.0, 33.5])
FLYTT = {'148': (4.5, -18.6, -0.4), '151': (-1.0, -61.0, 1.5), 'CABSTAN_01': (0, -36.6, -2.1), '146': (0, 6, 0), '154': (0, 1.5, 0), 'HATCH_B': (0, 0, -1.3)}
LANT = ('163', '164')
# RC particle files (RC path under Particles\\) and the textures they need that the musket pack does not have
CANNON_PRT = ('shoot.prt', 'smoke.prt', 'expl_ground.prt', 'explw.prt')
SHIP_PRT = ('SHIP/ship_crash.prt', 'ShipBurn/ship_burn1.prt', 'ShipBurn/ship_burnB1.prt', 'SHIP/mast_smoke1.prt', 'CANNON/ship_big_expl.prt',
            'SHIP/splash1.prt', 'SHIP/splashLeft.prt', 'SHIP/splashRight.prt', 'SHIP/splashBack.prt')
PART_TEX = ('RC/SMOKE03.DDS', 'RC/SMOKE_03.DDS', 'RC/water_splah.dds', 'RC/SMOKE_02.DDS', 'RC/fire_01.dds', 'particles_003.dds')
RC_TEX = ('BUILDING_GEN_WINDOWS_GLASS_01.DDS', 'BUILDING_GEN_WINDOWS_GLASS_01_BUMP.DDS', 'BUILDING_GEN_WINDOWS_GLASS_02.DDS',
          'BUILDING_GEN_WINDOWS_NIGHT_ILLUMINATION_01.dds', 'CANNON_01.DDS')


def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def convert(data, sail=False):
    """RC part -> TW2: shader names, vertex format 2 -> 1 (third UV dropped); sails get TW2's cloth bump (fase2a convert + cand_sails)."""
    mg, items = load(data)

    def walk(lst):
        for x in lst:
            if x[0] != 'N': continue
            for p in x[2]:
                if p[0] == 'P' and p[2] == b'ShaderName':
                    cur = p[3].split(b'\0')[0]; new = SHADERS.get(cur.lower())
                    if new: p[3] = new + p[3][len(cur):]
            P = {p[2]: p for p in x[2] if p[0] == 'P'}
            if b'VertexFormat' in P and P[b'VertexFormat'][3][:1] == b'\x02':
                n = struct.unpack('<i', P[b'NumVertexes'][3][:4])[0]; V = P[b'Vertexes'][3]
                assert len(V) == n * 44
                P[b'Vertexes'][3] = b''.join(V[i * 44:i * 44 + 36] for i in range(n))
                P[b'VertexFormat'][3] = b'\x01' + P[b'VertexFormat'][3][1:]
            walk(x[2])
    walk(items)
    if sail:
        data = dump(mg, items); mg, items = load(data)
        OLD, NEW = b'SHIP_SAIL_DEST.dds', b'Eq_boat_sail_bump.dds'

        def walk2(lst):
            for x in lst:
                if x[0] != 'N': continue
                P = {p[2]: p for p in x[2] if p[0] == 'P'}
                if P.get(b'ShaderName', [0, 0, 0, b''])[3].split(b'\0')[0] == b'lightmap.efx' and b'TexS1' in P and P[b'TexS1'][3].split(b'\0')[0] == OLD:
                    v = P[b'TexS1'][3]; P[b'TexS1'][3] = NEW + v[len(OLD):]
                walk2(x[2])
        walk2(items)
    return dump(mg, items)


def parts(data_dir):
    rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(data_dir, 'skonnert_deler.tsv'))][1:]
    return rows


def part_keys(data_dir):
    """Source keys for the RC parts: rc.ship.<path under Models/SHIPS>."""
    return sorted({'rc.ship.' + r[3].split('\\', 1)[1].replace('\\', '/') for r in parts(data_dir)})


def make(get, data_dir):
    """Returns [(path, bytes)] in the order of the hand-built pack. Afterwards make.cannon_chv holds a .chv with the cannons (for KANON.chv)."""
    VANT = json.load(open(os.path.join(data_dir, 'skonnert_vant.json')))['korr']
    rows = parts(data_dir)
    _k = [r for r in rows if r[0] == 'CANNON_01' and r[1] == '203'][0]      # 3 cannons per side (RC Ship_11_2.cfg, rig 2)
    for _id, _tr, _yaw in (('241', ('-33.90000', '23.50000', '10.30000'), '-1.51403'), ('245', ('-24.70000', '78.40000', '13.40000'), '-1.51403'),
                           ('249', ('35.10000', '22.90000', '10.50000'), '1.57080'), ('253', ('25.90000', '77.50000', '13.40000'), '1.57080')):
        rows.append(_k[:1] + [_id] + _k[2:6] + list(_tr) + [_yaw] + _k[10:])
    lines = {r[1]: r for r in rows if r[1] != '-'}
    _h = max((r for r in rows if r[0] == 'HATCH_03'), key=lambda r: float(r[7]))
    for r in rows:                                                       # clear the cannons' recoil path
        d = FLYTT.get(r[1]) or FLYTT.get(r[0]) or (FLYTT['HATCH_B'] if r is _h else None)
        if d: r[6:9] = ['%.5f' % (float(v) + e) for v, e in zip(r[6:9], d)]
    cache = {}

    def src(r):
        rel = r[3].split('\\', 1)[1].replace('\\', '/')
        if rel not in cache: cache[rel] = convert(get('rc.ship.' + rel), sail=(r[4] == 'cand'))
        return cache[rel]

    def frame(r):
        tr = np.array(list(map(float, r[6:9]))); a = list(map(float, r[9:12])); s = float(r[12])
        F = np.eye(4); F[:3, :3] = Rz(-a[0]) @ Rx(a[1]) @ Ry(-a[2]) * s; F[:3, 3] = tr
        if r[1] in VANT and r[2] in ('0', '-'):
            k = VANT[r[1]]; assert np.allclose(k['pivot'], tr)
            F[:3, :3] = np.array(k['R']) @ F[:3, :3]; F[:3, 3] = tr + np.array([0, 0, k['dz']])
        if r[2] in ('0', '-'): return F
        F = frame(lines[r[2]]) @ F
        if r[0] == 'LINES_03': F[1, 3] -= 11 if F[0, 3] > 0 else 6
        return F

    def mat(v): return np.frombuffer(v[:64], np.float32).reshape(4, 4).astype(np.float64)
    def dec(b): return (b[:, [2, 1, 0]].astype(np.float64) - 127.5) / 127.5

    def enc(v, w):
        v = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-12); out = np.empty((len(v), 4), np.uint8)
        out[:, [2, 1, 0]] = np.clip(np.round(v * 127.5 + 127.5), 0, 255); out[:, 3] = w; return out
    P = lambda name, vt, val: ['P', vt, name.encode('latin1'), val]
    i32 = lambda v: struct.pack('<i', v)
    boat = load(get('tw2.boat_chv')); broot = [x for x in boat[1] if x[0] == 'N'][0]
    bm = [x for x in broot[2] if x[0] == 'N' and any(p[0] == 'P' and p[2] == b'Name' and p[3] == b'Boat_msh' for p in x[2])][0]
    bprops = {p[2]: p for p in bm[2] if p[0] == 'P'}
    lods = [p for p in broot[2] if p[0] == 'P' and p[2] == b'LODScaler'][0][3]
    st_ = {'fjern': False, 'fjern_t': FJERN}

    def build_meshes(keep):
        meshes = []; allpos = []
        for r in rows:
            if not keep(r): continue
            F = np.eye(4) if r[1] == '-' else frame(r)
            s = float(np.cbrt(np.linalg.det(F[:3, :3]))); Rw = F[:3, :3] / s
            Lrot = AM @ (s * Rw.T) @ AM; Ltr = (F[:3, 3] - O) @ AM

            def walk(items):
                for x in items:
                    if x[0] != 'N': continue
                    Pp = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
                    if b'VertexFormat' in Pp and b'Vertexes' in Pp:
                        if struct.unpack('<i', Pp.get(b'LODLevel', b'\0' * 4)[:4])[0] != 0: continue
                        if st_['fjern'] and r[0].startswith(st_['fjern_t']): continue
                        if st_['fjern'] and r[0] == 'WHEEL_01' and Pp.get(b'Name', b'').split(b'\0')[0] == b'RopeB_skn': continue
                        n = struct.unpack('<i', Pp[b'NumVertexes'][:4])[0]; st = len(Pp[b'Vertexes']) // n
                        V = np.frombuffer(Pp[b'Vertexes'], np.uint8).reshape(n, st)
                        pos = V[:, :12].copy().view(np.float32).reshape(n, 3).astype(np.float64)
                        N = np.eye(4)
                        if b'SelfMatrix' in Pp: N = N @ mat(Pp[b'SelfMatrix'])
                        if b'ParentMatrix' in Pp: N = N @ np.linalg.inv(mat(Pp[b'ParentMatrix']))
                        M3 = N[:3, :3] @ Lrot; t3 = N[3, :3] @ Lrot + Ltr
                        newpos = pos @ M3 + t3
                        R3 = M3 / np.cbrt(abs(np.linalg.det(M3)))
                        nb = 12 if st == 36 else 28
                        body = V[:, nb:]
                        nrm = enc(dec(body[:, 0:4]) @ R3, body[:, 3]); tan = enc(dec(body[:, 4:8]) @ R3, body[:, 7])
                        skin = np.zeros((n, 16), np.uint8); skin[:, 0:4] = np.frombuffer(struct.pack('<f', 1.0), np.uint8)
                        Vn = np.concatenate([newpos.astype(np.float32).view(np.uint8).reshape(n, 12), skin, nrm, tan, body[:, 8:]], axis=1)
                        assert Vn.shape[1] == 52
                        faces, nf = Pp[b'Faces'], Pp[b'NumFaces']
                        if st_['fjern'] and r[0] in SEIL and Pp.get(b'Name', b'').split(b'\0')[0] == b'FLAT1':     # two-sided sail cloth
                            k = struct.unpack('<i', nf[:4])[0]; assert len(faces) >= 2 * k and 2 * n <= 65535
                            I = np.frombuffer(faces[:2 * k], np.uint16).reshape(-1, 3).astype(np.int64)
                            back = Vn.copy(); back[:, 28:32] = enc(-(dec(body[:, 0:4]) @ R3), body[:, 3])
                            Vn = np.concatenate([Vn, back]); I2 = np.concatenate([I, I[:, [0, 2, 1]] + n])
                            faces = I2.astype(np.uint16).tobytes(); nf = struct.pack('<i', 2 * k) + nf[4:]; n = 2 * n
                        mt = copy.deepcopy([c for c in x[2] if c[0] == 'N' and c[1] == 0xffffff03][0])
                        for p in mt[2]:
                            if p[0] == 'P' and p[2] == b'ShaderName':
                                cur = p[3].split(b'\0')[0].decode(); new = HS[cur.lower()]; p[3] = new.encode() + p[3][len(cur):]
                        name = Pp.get(b'Name', b'mesh').split(b'\0')[0]
                        meshes.append(dict(rid=r[1], part=r[0], del_=name.decode('latin1'), name=(r[0] + '_' + name.decode('latin1'))[:60], faces=faces, nf=nf, n=n,
                                           V=Vn.tobytes(), floor=Pp.get(b'Floor', bprops[b'Floor'][3]), mat=mt))
                        allpos.append(newpos)
                    walk(x[2])
            walk(load(src(r))[1])
        return meshes, np.vstack(allpos)

    hull_boxes = []
    for k in range(1, 7):
        for pr in phxprim.prims(get('rc.ship.phx.%d' % k)):
            if pr['self'] is None or pr['ctmax'] is None: continue
            L = np.array(pr['self']) @ np.linalg.inv(np.array(pr['parent']))
            sc = np.linalg.norm(L[:3, :3], axis=1); R = L[:3, :3] / sc[:, None]; e = np.array(pr['ctmax']) * sc
            c = L[3, :3] @ AM - O
            Rz_ = R @ AM
            if np.linalg.det(Rz_) < 0: Rz_[0] *= -1
            hull_boxes.append((c, Rz_, e))

    def box_pts(c, R, e): return np.array([c + np.array([sx, sy, sz]) * e @ R for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])

    def build_chv(meshes, with_boxes, bein=b'Hull'):
        sid = 1000; nid = 0; kids = []
        if with_boxes:
            for i, (c, R, e) in enumerate(hull_boxes):
                q = box_pts(c, R, e) @ AM
                kids.append(['N', nid, [P('Type', 18, i32(2)), P('SelfID', 18, i32(sid)), P('Name', 22, ('Box%d' % (i + 1)).encode()),
                                       P('TMin', 20, struct.pack('<4f', *q.min(0), 0)), P('TMax', 20, struct.pack('<4f', *q.max(0), 0)), P('BarrelBase', 18, i32(8388608))]])
                nid += 1; sid += 1
        ident = struct.pack('<16f', *np.eye(4).ravel()); bone = bein.ljust(512, b'\0')
        for m in meshes:
            kids.append(['N', nid, [P('Type', 18, i32(1)), P('SubName', 22, b''), P('CloakMesh', 22, b''), P('Name', 22, m['name'].encode('latin1')),
                                   P('SelfID', 18, i32(sid)), P('Floor', 17, m['floor']), P('LODLevel', 18, i32(0)), P('Faces', 23, m['faces']),
                                   P('VertexFormat', 18, i32(1)), P('NumVertexes', 18, i32(m['n'])), P('Vertexes', 23, m['V']), P('NumFaces', 18, m['nf']),
                                   P('Skinned', 17, i32(1)), P('SelfMatrix', 21, ident), P('PAffected', 17, bprops[b'PAffected'][3]),
                                   P('NumBones', 18, i32(1)), P('BoneIDS', 23, bone), P('BonesByName', 18, i32(1)), P('BindMatrix', 23, ident),
                                   P('NotWalkable', 17, bprops[b'NotWalkable'][3]), m['mat']]])
            nid += 1; sid += 1
        chv = dump(boat[0], [['N', 0xffffffff, [P('LODScaler', 19, lods)] + kids]])
        assert dump(*load(chv)) == chv
        return chv

    # physics: RC's hull boxes, mass from TW2's boat, two float points, thin plates around deck props
    ph = phsfile.read(get('tw2.boat_phs'))
    tpl = [s for s in ph['shapes'] if s['type'] == 0][0]
    shapes = []
    for c, R, e in hull_boxes:
        s = dict(tpl); s['pos'] = tuple(map(float, c)); s['rot'] = tuple(map(float, R.ravel())); s['dims'] = tuple(map(float, e)); shapes.append(s)
    vol_tw2 = sum(8 * np.prod(s['dims']) for s in ph['shapes'] if s['type'] == 0); vol_new = sum(8 * np.prod(e) for _, _, e in hull_boxes)
    ph2 = copy.deepcopy(ph); ph2['shapes'] = shapes; ph2['mass'] = float(ph['mass'] * vol_new / vol_tw2)
    hb = np.vstack([box_pts(c, R, e) for c, R, e in hull_boxes])
    y0, y1 = hb[:, 1].min(), hb[:, 1].max(); xh = max(abs(hb[:, 0].min() + O[0]), abs(hb[:, 0].max() + O[0])); zwl = -O[2]
    p1 = (float(-0.82 * xh - O[0]), float(y0 + 0.46 * (y1 - y0)), float(zwl)); p2 = (float(-O[0]), float(y0 + 0.92 * (y1 - y0)), float(zwl))
    ph2['points'] = [dict(pos=p1, rot=ph['points'][0]['rot'], weight=1.0), dict(pos=p2, rot=ph['points'][1]['rot'], weight=1.0)]
    for r in rows:
        if not r[0].startswith(SKALL_SEL): continue
        _, pts = build_meshes(lambda q, rid=r[1], nm=r[0]: q[1] == rid and q[0] == nm)
        c3 = pts @ AM + O
        lo, hi = np.percentile(c3, 2, axis=0), np.percentile(c3, 98, axis=0)
        if r[0].startswith('MAST_0'):
            hi[2] = lo[2] + 60; m = (lo + hi) / 2; hw = (hi - lo) / 2; hw[:2] *= 0.7; lo, hi = m - hw, m + hw
        if np.all(EXITP > lo - 3) and np.all(EXITP < hi + 3): continue
        c, e, t = (lo + hi) / 2 - O, (hi - lo) / 2, SKALL_T
        plates = [(c + np.array([sx * (e[0] - t), 0, 0]), np.array([t, e[1], e[2]])) for sx in (-1, 1)] + \
                 [(c + np.array([0, sy * (e[1] - t), 0]), np.array([e[0] - 2 * t, t, e[2]])) for sy in (-1, 1)] + \
                 [(c + np.array([0, 0, e[2] - t]), np.array([e[0] - 2 * t, e[1] - 2 * t, t]))]
        for pc, pe in plates:
            sh = dict(tpl); sh['pos'] = tuple(map(float, pc)); sh['rot'] = tuple(map(float, np.eye(3).ravel())); sh['dims'] = tuple(map(float, np.maximum(pe, 0.05)))
            ph2['shapes'].append(sh)
    phs = phsfile.write(ph2); assert phsfile.write(phsfile.read(phs)) == phs

    # classes: the ship (clone of EQ_BOAT_01) and its effect, sound and missile classes
    base = parfmt.parse_full(get('tw2.par_base'))
    pot = parfmt.parse_full(get('tw2.par_potff'))
    B = {o['name']: o for o in base['objs']}
    nul = copy.deepcopy({q['name']: q for q in pot['objs']}['--NULL--extDLC_PotFF']); nul['name'] = '--NULL--extRC_Skonnert'
    objs = [nul]
    o = copy.deepcopy(B['EQ_BOAT_01']); o['name'] = 'RC_SKONNERT_01'; vals = []
    for i, (t, v) in enumerate(zip(o['types'], o['vals'])):
        if t == 5: v = ('S', 'EQ\\RC_SKONNERT_01\\RC_SKONNERT_01.chv?EQ\\BOAT_01\\ANI_EQ_BOAT_01.chm' if i == 2 else parfmt.pstr(base['pool'], v))
        elif t == 4: v = ('R', base['objs'][v]['name'] if v > 0 else None)
        elif t == 11 and v is not None: v = ('RA', [base['objs'][x]['name'] if x > 0 else None for x in v])
        vals.append(v)
    o['vals'] = vals; objs.append(o)

    def klon(base_name, new_name, over):
        o = copy.deepcopy(B[base_name]); o['name'] = new_name; vals = []
        for i, (t, v) in enumerate(zip(o['types'], o['vals'])):
            if i in over: v = over[i]
            elif t == 5: v = ('S', parfmt.pstr(base['pool'], v))
            elif t == 4: v = ('R', base['objs'][v]['name'] if v > 0 else None)
            elif t == 11 and v is not None: v = ('RA', [base['objs'][x]['name'] if x > 0 else None for x in v])
            vals.append(v)
        o['vals'] = vals; objs.append(o)
    klon('MIS_SMOKE_COMMON', 'MIS_SMOKE_RC_KANON', {2: ('S', 'MOD\\RC\\musket_shot.prt')})
    klon('SND_TRAP_BOMB_01', 'SND_RC_KANON', {0: ('S', 'MUSKET_CRIT'), 2: 600, 3: 6000})
    klon('SND_TRAP_BOMB_01', 'SND_RC_KANON_TREFF', {2: 600, 3: 6000})
    klon('SND_TRAP_BOMB_01', 'SND_RC_KANON_VANN', {1: 180, 2: 400, 3: 4000})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_KANON_SKUDD', {2: ('S', 'MOD\\RC\\kanon_skudd.prt'), 4: ('R', 'SND_RC_KANON')})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_KANON_LAND', {2: ('S', 'MOD\\RC\\kanon_land.prt'), 4: ('R', 'SND_RC_KANON_TREFF')})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_KANON_VANN', {2: ('S', 'MOD\\RC\\kanon_vann.prt'), 4: ('R', 'SND_RC_KANON_VANN')})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_SKIP_TREFF', {2: ('S', 'MOD\\RC\\skip_treff.prt'), 4: ('R', 'SND_RC_KANON_TREFF')})
    klon('TT_FIRE1', 'FX_RC_SKIP_BRANN1', {2: ('S', 'MOD\\RC\\skip_brann1.prt'), 4: ('R', None)})
    klon('TT_FIRE1', 'FX_RC_SKIP_BRANN2', {2: ('S', 'MOD\\RC\\skip_brann2.prt'), 4: ('R', None)})
    klon('TT_FIRE1', 'FX_RC_SKIP_ROYK', {2: ('S', 'MOD\\RC\\skip_royk.prt'), 4: ('R', None)})
    for _n, _f in (('BAUG', 'baug'), ('V', 'venstre'), ('H', 'hoyre'), ('AKTER', 'akter')):
        klon('TT_FIRE1', 'FX_RC_SPRUT_' + _n, {2: ('S', 'MOD\\RC\\sprut_%s.prt' % _f), 4: ('R', None)})
    for _s in range(1, 7):
        for _d in (1, 2, 3): klon('AXE', 'FX_RC_SKADE_%d%d' % (_s, _d), {2: ('S', 'EQ\\RC_SKADE\\SKADE_%d%d.vdf' % (_s, _d)), 4: ('R', None)})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_SKIP_DOD', {2: ('S', 'MOD\\RC\\skip_dod.prt'), 4: ('R', 'SND_RC_KANON_TREFF')})
    klon('TT_FIRE1', 'FX_RC_LANTERNE_LYS', {2: ('S', 'DLC2\\InsideLights\\Generic.prt'), 4: ('R', None)})
    klon('MIS_STONE', 'MIS_RC_KANONKULE', {33: ('RA', ['MIS_SMOKE_RC_KANON'] * 6), 34: ('RA', [None]), 35: None})
    local = {q['name']: i for i, q in enumerate(objs)}; tail = []; pool = bytearray(b'\0')

    def sidx(s):
        if s is None: return -1
        b = s.encode('latin1') + b'\0'; k = pool.find(b)
        if k >= 0 and (k == 0 or pool[k - 1] == 0): return k
        k = len(pool); pool.extend(b); return k

    def ridx(nm):
        if nm is None: return 0
        if nm in local: return local[nm]
        if nm not in tail: tail.append(nm)
        return len(objs) + tail.index(nm)
    for o in objs[1:]:
        o['vals'] = [(sidx(v[1]) if v[0] == 'S' else ridx(v[1]) if v[0] == 'R' else [ridx(x) for x in v[1]]) if isinstance(v, tuple) else v for v in o['vals']]
    for q in objs: q['reuse'] = 0
    par = parfmt.build(dict(h=(0, 8), guid=b'RCSKONN\x01tw2mod1\x00', pool=bytes(pool), counts=(len(objs), len(objs), 0), objs=objs, tail=tail, tailz=0))
    assert parfmt.build(parfmt.parse_full(par)) == par
    files = [('Parameters\\ZZ_RCSkonnert.par', par)]

    # the visible model: parts removed, cannons drawn by KANON.chv, lanterns their own model
    st_['fjern'] = True; st_['fjern_t'] = FJERN + ('CANNON_',)
    tex = {n: get('rc.ship.tex.' + n) for n in RC_TEX}

    def gloed():
        """LANTERNE_GLOED.dds: the glass panes (alpha > 0 in BUILDING_GEN_WINDOWS_GLASS_01) warm orange, the lead frames dark."""
        from PIL import Image
        im = Image.open(io.BytesIO(tex['BUILDING_GEN_WINDOWS_GLASS_01.DDS'])).convert('RGBA').resize((512, 512), Image.LANCZOS); A = np.asarray(im).astype(float)
        lum = A[..., :3].mean(2) / 255; al = A[..., 3]; msk = np.clip(al / max(1, np.percentile(al[al > 8], 90)), 0, 1)
        varm = np.array([235, 110, 22.0])
        ut = varm * ((0.7 + 0.25 * lum).clip(0, 1) * msk)[..., None] + A[..., :3] * 0.25 * (1 - msk)[..., None]
        o = np.dstack([np.clip(ut, 0, 255), np.full(lum.shape, 255.0)]).astype(np.uint8)
        return save_dxt5(Image.fromarray(o, 'RGBA'))

    def lanterner(meshes):
        def cfg(p): return p @ AM + O
        lam = [m for m in meshes if m['part'] == 'LAMP_02' and m['rid'] in LANT and m['del_'] != '$Merged$']
        rest = [m for m in meshes if m not in lam]
        info = {}
        def pos(m): return np.frombuffer(m['V'], np.uint8).reshape(m['n'], 52)[:, :12].copy().view('<f4').reshape(-1, 3).astype(float)
        for rid in LANT:
            mm = {m['del_']: m for m in lam if m['rid'] == rid and m['del_'] != 'Lampa_klosz'}
            tau = cfg(pos(mm['Lampa_Lina1'])); H = tau[tau[:, 2] > tau[:, 2].max() - 0.4].mean(0)
            kl = np.vstack([cfg(pos(m)) for m in lam if m['rid'] == rid and m['del_'] == 'Lampa_klosz']); C = (kl.min(0) + kl.max(0)) / 2
            a = (C - H) / np.linalg.norm(C - H); b = np.array([0, 0, -1.0]); v = np.cross(a, b); c = a @ b
            K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); Q = np.eye(3) + K + K @ K / (1 + c)
            info[rid] = dict(krok=(H - O).round(3).tolist(), Q=Q)
        q = info[LANT[0]]; H = np.array(q['krok']) + O; Q = q['Q']; Qm = AM @ Q @ AM
        ut = []
        for m in lam:
            if m['rid'] != LANT[0]: continue
            V = np.frombuffer(m['V'], np.uint8).reshape(m['n'], 52).copy(); p = V[:, :12].copy().view('<f4').reshape(-1, 3).astype(float)
            p = (p - (H - O) @ AM) @ Qm.T; V[:, :12] = p.astype('<f4').view(np.uint8).reshape(-1, 12)
            for k in (28, 32): V[:, k:k + 4] = enc(dec(V[:, k:k + 4]) @ Qm.T, V[:, k + 3])
            ut.append(dict(m, V=V.tobytes(), name='LANTERNE_' + m['del_']))
        def _pp(m): return {p[2]: p for p in m['mat'][2] if p[0] == 'P'}
        tre = [m for m in ut if m['del_'] == 'Lampa_klosz' and b'GLASS' not in _pp(m)[b'TexS0'][3].upper()][0]
        under = []
        for m in ut:                         # a plain copy under the glowing glass (TW2 switches hdrlight surfaces off by day)
            if m['del_'] not in ('Lampa_klosz', 'pCylinder1', 'polySurface843') or b'GLASS' not in _pp(m)[b'TexS0'][3].upper(): continue
            k = copy.deepcopy(m); k['mat'] = copy.deepcopy(tre['mat']); k['name'] = m['name'] + '_U'
            V = np.frombuffer(m['V'], np.uint8).reshape(-1, 52).copy()
            P_ = V[:, :12].copy().view('<f4').reshape(-1, 3); P_[:, 0] *= 0.98; P_[:, 2] *= 0.98
            V[:, :12] = P_.astype('<f4').view(np.uint8).reshape(-1, 12); k['V'] = V.tobytes()
            _pp(k)[b'TexS0'][3] = b'LANTERNE_GLOED.dds'
            under.append(k)
        for m in ut:
            if m['del_'] not in ('Lampa_klosz', 'pCylinder1', 'polySurface843'): continue
            mt = m['mat']; pp = {p[2]: p for p in mt[2] if p[0] == 'P'}
            if b'GLASS' not in pp[b'TexS0'][3].upper(): continue
            pp[b'ShaderName'][3] = b'hdrlight_hs.efx'; pp[b'TexS0'][3] = b'LANTERNE_GLOED.dds'
            pp[b'SpecColor'][3] = struct.pack('<4f', 1.0, 0.55, 0.2, 200.0)
            mt[2] = [p for p in mt[2] if not (p[0] == 'P' and p[2] in (b'TexS1', b'TexS2', b'TexS3', b'TexS4'))]
        ut += under
        return rest, build_chv(ut, False, b'Hips')

    # the ship model with its cannons still in it: KANON.chv (crew recipe) is made from the first cannon node of it
    st_['fjern_t'] = FJERN
    make.cannon_chv = build_chv(build_meshes(lambda r: r[0].startswith('CANNON_'))[0], False)
    st_['fjern_t'] = FJERN + ('CANNON_',)
    meshes, _ = build_meshes(lambda r: True)
    meshes, lant = lanterner(meshes)
    chv = build_chv(meshes, False)
    files += [('Models\\EQ\\RC_SKONNERT_01\\RC_SKONNERT_01.chv', chv), ('Models\\EQ\\RC_SKONNERT_01\\RC_SKONNERT_01.phs', phs),
              ('Models\\MOD\\RC\\LANTERNE.chv', lant), ('Textures\\LANTERNE_GLOED.dds', gloed())]
    files += [('Textures\\' + n, tex[n]) for n in RC_TEX]
    # RC particles, converted to TW2's format
    prt.V2A = prt.V2B = prt.V3 = prt.strlist
    _r = lambda n: prt.rc_to_tw2(get('rc.prt.CANNON/' + n))
    _q = lambda n: prt.rc_to_tw2(get('rc.prt.' + n))
    files += [('Particles\\MOD\\RC\\kanon_skudd.prt', prt.merge(_r('shoot.prt'), _r('smoke.prt'))), ('Particles\\MOD\\RC\\kanon_land.prt', _r('expl_ground.prt')),
              ('Particles\\MOD\\RC\\kanon_vann.prt', _r('explw.prt'))]
    files += [('Particles\\MOD\\RC\\skip_treff.prt', prt.merge(_r('expl_ground.prt'), _q('SHIP/ship_crash.prt'))), ('Particles\\MOD\\RC\\skip_brann1.prt', _q('ShipBurn/ship_burn1.prt')),
              ('Particles\\MOD\\RC\\skip_brann2.prt', _q('ShipBurn/ship_burnB1.prt')), ('Particles\\MOD\\RC\\skip_royk.prt', _q('SHIP/mast_smoke1.prt')), ('Particles\\MOD\\RC\\skip_dod.prt', _q('CANNON/ship_big_expl.prt'))]
    _fl = lambda d: d.replace(b'Textures\\PARTICLES\\FIRE_NEW\\FIRE_FLAMES.DDS', b'Textures\\PARTICLES\\RC\\SPRUT_FIRE_FLAMES.DDS')   # own path, TW2's texture stays
    files += [('Particles\\MOD\\RC\\sprut_baug.prt', _q('SHIP/splash1.prt')), ('Particles\\MOD\\RC\\sprut_venstre.prt', _fl(_q('SHIP/splashLeft.prt'))),
              ('Particles\\MOD\\RC\\sprut_hoyre.prt', _fl(_q('SHIP/splashRight.prt'))), ('Particles\\MOD\\RC\\sprut_akter.prt', _q('SHIP/splashBack.prt')),
              ('Textures\\PARTICLES\\RC\\SPRUT_FIRE_FLAMES.DDS', get('rc.ptex.FIRE_NEW/FIRE_FLAMES.DDS'))]
    for _t in PART_TEX:
        files.append(('Textures\\PARTICLES\\' + _t.replace('/', '\\'), get('rc.ptex.' + _t)))
    return files
