"""Styrbar skonnert, testpakke (fase 2d): RC-skonnerten (riggnivaa 1) som TW2-baat (CBoat) ved RC-oeya.

Lager, kun i en NY mappe:
  Models\\EQ\\RC_SKONNERT_01\\RC_SKONNERT_01.chv  alle 82 parter + skrog bakt inn i EN modell, skinnet til TW2-baatens
                                               ben 'Hull' (vekt 1), origo O (heltens plass, doc 23), _hs-shadere
  Models\\EQ\\RC_SKONNERT_01\\RC_SKONNERT_01.phs  fysikk: RCs 28 skrogbokser (SHIP_01_1..6.phx) + 2 flytepunkter
  Parameters\\ZZ_RCSkonnert.par                 klassen RC_SKONNERT_01 = klon av TW2s EQ_BOAT_01 med ny modell
  Textures\\*.dds                               de 37 RC-teksturene
  Levels\\MOD\\Map_RC_37_B02.lnd                 oeyas aktive sektor + 1 RC_SKONNERT_01 paa havet
Animasjon: TW2s egen ANI_EQ_BOAT_01.chm (benene Helm/SailMain/Flag finnes der; skonnerten bruker bare Hull).
Blend-shape-maal tas IKKE med i .chv (de ligger i en annen ramme enn grunnpunktene, se doc 24).
usage: build_kjor.py <rc_ship_2a dir> <teksturstaging> <base lnd> <out dir>"""
import sys, os, struct, zlib, hashlib, json, copy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'fase2a'), os.path.join(HERE, '..', 'fase2c_test'), os.path.join(HERE, '..', '2b'), '/home/claude/twx'):
    sys.path.insert(0, p)
import assemble_2a as asm, make_manifest_2a as mm, tw2lnd, phsfile, phxprim
from twx import wd, parfmt
from twx.tree import load, dump
W, TEXST, BASE, OUT = sys.argv[1:5]
if os.path.exists(OUT): sys.exit('STOPP: finnes fra foer: ' + OUT)
O = np.array([1.6, -152.0, 28.5])                   # baatens origo i cfg (doc 23.1)
SHIP_POS = np.array([3820.0, 2160.0, 7.5])          # cfg z=0 paa havflaten -> origo paa 7.5 + 28.5
AM = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)   # p @ AM = (-x, z, y), AM = AM^-1
MODEL = 'EQ\\RC_SKONNERT_01\\RC_SKONNERT_01'
HS = {'metal.efx': 'metal_hs.efx', 'diffonly.efx': 'diffonly_hs.efx', 'lightmap.efx': 'lightmap_hs.efx', 'chrome.efx': 'chrome_hs.efx',
      'metal_alpha.efx': 'metal_alpha_hs.efx', 'metal_hs.efx': 'metal_hs.efx', 'diffonly_hs.efx': 'diffonly_hs.efx', 'lightmap_hs.efx': 'lightmap_hs.efx'}
TW2BOAT = os.path.join(W, 'u', 'tw2', 'DLC_PIRATES_PC.wd', 'Models', 'EQ', 'BOAT_01', 'EQ_BOAT_01.chv')
rep = {}
# ------------------------------------------------------------ parts -> one skinned model
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, '..', 'fase2a', 'kandidat_skonnert_2a.tsv'))][1:]
lines = {r[1]: r for r in rows if r[1] != '-'}
def frame(r):
    tr = np.array(list(map(float, r[6:9]))); a = list(map(float, r[9:12])); s = float(r[12])
    F = np.eye(4); F[:3, :3] = asm.Rz(-a[0]) @ asm.Rx(a[1]) @ asm.Ry(-a[2]) * s; F[:3, 3] = tr
    return F if r[2] in ('0', '-') else frame(lines[r[2]]) @ F
def mat(v): return np.frombuffer(v[:64], np.float32).reshape(4, 4).astype(np.float64)
def dec(b): return (b[:, [2, 1, 0]].astype(np.float64) - 127.5) / 127.5          # packed normal, BGRA order
def enc(v, w): v = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-12); out = np.empty((len(v), 4), np.uint8); out[:, [2, 1, 0]] = np.clip(np.round(v * 127.5 + 127.5), 0, 255); out[:, 3] = w; return out
P = lambda name, vt, val: ['P', vt, name.encode('latin1'), val]
i32 = lambda v: struct.pack('<i', v)
boat = load(open(TW2BOAT, 'rb').read()); broot = [x for x in boat[1] if x[0] == 'N'][0]
bm = [x for x in broot[2] if x[0] == 'N' and any(p[0] == 'P' and p[2] == b'Name' and p[3] == b'Boat_msh' for p in x[2])][0]
bprops = {p[2]: p for p in bm[2] if p[0] == 'P'}
meshes = []; allpos = []; nverts = 0; skipped = {'blendshape-maal': 0, 'LOD>0': 0}
for r in rows:
    F = np.eye(4) if r[1] == '-' else frame(r)
    rel = r[3].split('\\', 1)[1].replace('\\', '/')
    src = os.path.join(W, 'cand_seil', 'Models', 'SHIPS', rel) if r[4] == 'cand' else os.path.join(W, 'conv', 'rc', 'graphics.wd', 'Models', 'SHIPS', rel)
    s = float(np.cbrt(np.linalg.det(F[:3, :3]))); Rw = F[:3, :3] / s
    Lrot = AM @ (s * Rw.T) @ AM; Ltr = (F[:3, 3] - O) @ AM                       # model-rom -> baat-modellrom (rad-vektorer)
    def walk(items):
        for x in items:
            if x[0] != 'N': continue
            Pp = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
            if b'VertexFormat' in Pp and b'Vertexes' in Pp:
                if struct.unpack('<i', Pp.get(b'LODLevel', b'\0' * 4)[:4])[0] != 0: skipped['LOD>0'] += 1; continue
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
                body = V[:, nb:]                                                 # normal, tangent, uv1, uv2
                nrm = enc(dec(body[:, 0:4]) @ R3, body[:, 3]); tan = enc(dec(body[:, 4:8]) @ R3, body[:, 7])
                skin = np.zeros((n, 16), np.uint8); skin[:, 0:4] = np.frombuffer(struct.pack('<f', 1.0), np.uint8)
                Vn = np.concatenate([newpos.astype(np.float32).view(np.uint8).reshape(n, 12), skin, nrm, tan, body[:, 8:]], axis=1)
                assert Vn.shape[1] == 52
                mt = [c for c in x[2] if c[0] == 'N' and c[1] == 0xffffff03]
                mt = copy.deepcopy(mt[0])
                for p in mt[2]:
                    if p[0] == 'P' and p[2] == b'ShaderName':
                        cur = p[3].split(b'\0')[0].decode(); new = HS[cur.lower()]; p[3] = new.encode() + p[3][len(cur):]
                skipped['blendshape-maal'] += sum(1 for c in x[2] if c[0] == 'N' and c[1] == 0xffff0010)
                name = Pp.get(b'Name', b'mesh').split(b'\0')[0]
                meshes.append(dict(name=(r[0] + '_' + name.decode('latin1'))[:60], faces=Pp[b'Faces'], nf=Pp[b'NumFaces'], n=n, V=Vn.tobytes(),
                                   floor=Pp.get(b'Floor', bprops[b'Floor'][3]), mat=mt))
                allpos.append(newpos)
            walk(x[2])
    walk(load(open(src, 'rb').read())[1])
PTS = np.vstack(allpos)
# hit boxes (Type 2) like the TW2 boat's Box1..18: one per RC hull box (axis-aligned in model space)
hull_boxes = []                                                                        # (centre z-up local, R rows, half)
for k in range(1, 7):
    for pr in phxprim.prims(open('/home/claude/rc/x_physic/Physic/SHIPS/SHIP_01/SHIP_01_%d.phx' % k, 'rb').read()):
        if pr['self'] is None or pr['ctmax'] is None: continue
        L = np.array(pr['self']) @ np.linalg.inv(np.array(pr['parent']))
        sc = np.linalg.norm(L[:3, :3], axis=1); R = L[:3, :3] / sc[:, None]; e = np.array(pr['ctmax']) * sc
        c = L[3, :3] @ AM - O                                                        # SHIP_01_n staar i cfg-origo
        Rz = R @ AM
        if np.linalg.det(Rz) < 0: Rz[0] *= -1
        hull_boxes.append((c, Rz, e))
def box_pts(c, R, e): return np.array([c + np.array([sx, sy, sz]) * e @ R for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
items = [P('LODScaler', 19, [p for p in broot[2] if p[0] == 'P' and p[2] == b'LODScaler'][0][3])]
sid = 1000; nid = 0; kids = []
for i, (c, R, e) in enumerate(hull_boxes):
    q = box_pts(c, R, e) @ AM                                                      # z-up -> modellrom
    kids.append(['N', nid, [P('Type', 18, i32(2)), P('SelfID', 18, i32(sid)), P('Name', 22, ('Box%d' % (i + 1)).encode()),
                           P('TMin', 20, struct.pack('<4f', *q.min(0), 0)), P('TMax', 20, struct.pack('<4f', *q.max(0), 0)), P('BarrelBase', 18, i32(8388608))]])
    nid += 1; sid += 1
ident = struct.pack('<16f', *np.eye(4).ravel())
bone = b'Hull'.ljust(512, b'\0')
for m in meshes:
    kids.append(['N', nid, [P('Type', 18, i32(1)), P('SubName', 22, b''), P('CloakMesh', 22, b''), P('Name', 22, m['name'].encode('latin1')),
                           P('SelfID', 18, i32(sid)), P('Floor', 17, m['floor']), P('LODLevel', 18, i32(0)), P('Faces', 23, m['faces']),
                           P('VertexFormat', 18, i32(1)), P('NumVertexes', 18, i32(m['n'])), P('Vertexes', 23, m['V']), P('NumFaces', 18, m['nf']),
                           P('Skinned', 17, i32(1)), P('SelfMatrix', 21, ident), P('PAffected', 17, bprops[b'PAffected'][3]),
                           P('NumBones', 18, i32(1)), P('BoneIDS', 23, bone), P('BonesByName', 18, i32(1)), P('BindMatrix', 23, ident),
                           P('NotWalkable', 17, bprops[b'NotWalkable'][3]), m['mat']]])
    nid += 1; sid += 1

root = ['N', 0xffffffff, [P('LODScaler', 19, [p for p in broot[2] if p[0] == 'P' and p[2] == b'LODScaler'][0][3])] + kids]
chv = dump(boat[0], [root])
assert dump(*load(chv)) == chv
rep['chv'] = dict(mesh_noder=len(meshes), punkter=int(sum(m['n'] for m in meshes)), treffbokser=len(hull_boxes), utelatt=skipped, bytes=len(chv),
                  min=PTS.min(0).round(1).tolist(), max=PTS.max(0).round(1).tolist())
# ------------------------------------------------------------ physics (.phs)
ph = phsfile.read(open('/home/claude/x/all_Physx/Models/EQ/Boat_01/EQ_BOAT_01.phs', 'rb').read())
tpl = [s for s in ph['shapes'] if s['type'] == 0][0]
shapes = []
for c, R, e in hull_boxes:
    s = dict(tpl); s['pos'] = tuple(map(float, c)); s['rot'] = tuple(map(float, R.ravel())); s['dims'] = tuple(map(float, e)); shapes.append(s)
vol_tw2 = sum(8 * np.prod(s['dims']) for s in ph['shapes'] if s['type'] == 0); vol_new = sum(8 * np.prod(e) for _, _, e in hull_boxes)
ph2 = copy.deepcopy(ph); ph2['shapes'] = shapes; ph2['mass'] = float(ph['mass'] * vol_new / vol_tw2)
hb = np.vstack([box_pts(c, R, e) for c, R, e in hull_boxes])                       # z-up lokalt
y0, y1 = hb[:, 1].min(), hb[:, 1].max(); xh = max(abs(hb[:, 0].min() + O[0]), abs(hb[:, 0].max() + O[0]))
zwl = -O[2]                                                                         # cfg z = 0 (vannlinja) i lokal ramme
p1 = (float(-0.82 * xh - O[0]), float(y0 + 0.46 * (y1 - y0)), float(zwl))           # TW2-baatens proporsjoner (doc 8.3)
p2 = (float(-O[0]), float(y0 + 0.92 * (y1 - y0)), float(zwl))
ph2['points'] = [dict(pos=p1, rot=ph['points'][0]['rot'], weight=1.0), dict(pos=p2, rot=ph['points'][1]['rot'], weight=1.0)]
phs = phsfile.write(ph2); assert phsfile.write(phsfile.read(phs)) == phs
rep['phs'] = dict(former=len(shapes), masse=round(ph2['mass'], 1), masse_tw2=ph['mass'], flytepunkter=[np.round(p1, 1).tolist(), np.round(p2, 1).tolist()],
                  bokser_min=hb.min(0).round(1).tolist(), bokser_max=hb.max(0).round(1).tolist(), bytes=len(phs))
# ------------------------------------------------------------ class (.par)
base = parfmt.parse_full(open('/home/claude/wm/x_ASTER_MALE_1./parameters/TwoWorlds.par', 'rb').read())
pot = parfmt.parse_full(open('/home/claude/wm/x_ASTER_MALE_1./parameters/TwoWorldsDLC_PotFF.par', 'rb').read())
B = {o['name']: o for o in base['objs']}
o = copy.deepcopy(B['EQ_BOAT_01']); o['name'] = 'RC_SKONNERT_01'; vals = []
for i, (t, v) in enumerate(zip(o['types'], o['vals'])):
    if t == 5: v = ('S', MODEL + '.chv?EQ\\BOAT_01\\ANI_EQ_BOAT_01.chm' if i == 2 else parfmt.pstr(base['pool'], v))
    elif t == 4: v = ('R', base['objs'][v]['name'] if v > 0 else None)
    elif t == 11 and v is not None: v = ('RA', [base['objs'][x]['name'] if x > 0 else None for x in v])
    vals.append(v)
o['vals'] = vals
nul = copy.deepcopy({q['name']: q for q in pot['objs']}['--NULL--extDLC_PotFF']); nul['name'] = '--NULL--extRC_Skonnert'
objs = [nul, o]; local = {q['name']: i for i, q in enumerate(objs)}; tail = []; pool = bytearray(b'\0')
def sidx(s):
    global pool
    if s is None: return -1
    b = s.encode('latin1') + b'\0'; k = pool.find(b)
    if k >= 0 and (k == 0 or pool[k - 1] == 0): return k
    k = len(pool); pool += b; return k
def ridx(nm):
    if nm is None: return 0
    if nm in local: return local[nm]
    if nm not in tail: tail.append(nm)
    return len(objs) + tail.index(nm)
o['vals'] = [(sidx(v[1]) if v[0] == 'S' else ridx(v[1]) if v[0] == 'R' else [ridx(x) for x in v[1]]) if isinstance(v, tuple) else v for v in o['vals']]
for q in objs: q['reuse'] = 0
par = parfmt.build(dict(h=(0, 8), guid=b'RCSKONN\x01tw2mod1\x00', pool=bytes(pool), counts=(len(objs), len(objs), 0), objs=objs, tail=tail, tailz=0))
chk = parfmt.parse_full(par); assert parfmt.build(chk) == par
rep['par'] = dict(klasse='RC_SKONNERT_01', modell=parfmt.pstr(chk['pool'], chk['objs'][1]['vals'][2]), referanser_til_TwoWorlds_par=tail)
# ------------------------------------------------------------ sector: island + one boat
d = open(BASE, 'rb').read(); L = tw2lnd.parse(d); types = [t.decode('latin1') for t in L['types']]
def ti(s):
    if s not in types: types.append(s)
    return types.index(s)
oid = max(struct.unpack_from('<I', r, 96)[0] for r in L['recs']) + 1
Mw = np.eye(4); Mw[3, :3] = SHIP_POS + O                                           # cfg-ramme = verdensramme, baugen mot +y
rec = struct.pack('<IIBh', ti('RC_SKONNERT_01'), ti(''), 1, -1) + struct.pack('<16f', *Mw.ravel()) + struct.pack('<2f', 0.0, 0.0)
rec += struct.pack('<3f', 1, 1, 1) + struct.pack('<BI', 255, oid) + struct.pack('<iii', -1, -1, -1) + struct.pack('<IIII', 255, 0, 0, 0)
L['recs'].append(rec); L['types'] = [t.encode('latin1') for t in types]
lnd = tw2lnd.build(L)
rep['sektor'] = dict(objekter_foer=len(L['recs']) - 1, ny=1, posisjon=(SHIP_POS + O).tolist())
# ------------------------------------------------------------ pack
files = [('Models\\' + MODEL + '.chv', chv), ('Models\\' + MODEL + '.phs', phs), ('Parameters\\ZZ_RCSkonnert.par', par), ('Levels\\MOD\\Map_RC_37_B02.lnd', lnd)]
tex = [l.split('\t')[1] for l in open(os.path.join(HERE, '..', 'fase2b_tex', 'manifest_tex_2b.tsv'), encoding='ascii') if l.startswith('RC\t')]
for n in tex: files.append((n, zlib.decompress(open(os.path.join(TEXST, 'rc', *n.split('\\')) + '.raw', 'rb').read())))
os.makedirs(OUT)
groups = [[]]; size = 0
for f in files:
    c = len(zlib.compress(f[1], 6))
    if groups[-1] and size + c > 22 * 1024 * 1024: groups.append([]); size = 0
    groups[-1].append(f); size += c
rep['wd'] = []
for i, g in enumerate(groups, 1):
    p = os.path.join(OUT, 'ZZ_RCIsland_test9z_kjorbar_%d.wd' % i); wd.pack(g, p)
    rep['wd'].append(dict(wd=os.path.basename(p), bytes=os.path.getsize(p), sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), filer=[n for n, _ in g]))
json.dump(rep, open(os.path.join(OUT, 'pakke_kjor.json'), 'w'), indent=1)
for k, v in rep.items():
    if k != 'wd': print(k, v)
for w in rep['wd']: print(w['wd'], w['bytes'], w['sha256'][:16], len(w['filer']), 'filer')
