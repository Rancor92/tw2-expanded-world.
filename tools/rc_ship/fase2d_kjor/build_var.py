r"""Skonnert, diagnosepakke for vannhullet (fase 2d, variant B og C). Lager kun i en NY mappe EN wd med to nye klasser:

  RC_SKONNERT_02  hele modellen som RC_SKONNERT_01, men UTEN Box-noder (treffbokser) i .chv
  RC_SKONNERT_03  bare skroget (SHIPS\\SHIP_01\\*), MED de samme 28 Box-nodene som RC_SKONNERT_01

Fysikk (.phs) er lik RC_SKONNERT_01 for begge, saa skipet flyter likt. Teksturene ligger allerede i test9z-pakken.
Hvordan hullet i havet endrer seg mellom 01, 02 og 03 viser om det styres av boksene eller av modellens ytre ramme:
  02 uten hull / mindre hull        -> boksene styrer vannhullet
  03 med mye mindre hull enn 01     -> modellens ytre ramme (rigg, rær, baugspryd) styrer vannhullet
Med 'dekk' som 3. argument lages i stedet RC_SKONNERT_04: hele modellen + bare RCs 14 tynne dekksplater som Box-noder,
med orientert barn-node (0xffffff04: lokal TMin/TMax, SelfMatrix, ParentMatrix, SelfID 2) slik TW2-baaten har dem
(test9zx_dekk.wd). Svar: staar helten paa dekket naar han gaar ut av styringen?
Med 'dekk2' lages RC_SKONNERT_05 (test9zw_dekk2.wd): som 04 + akseparallelle Box-noder rundt faste ting paa dekket
(master nederst, ratt, tonner, kasser, hauger, kanoner, gangspill, pumpe, luker, tauholdere). Bokser som dekker
utgangspunktet (cfg x -1.4, y -138, z 33.5; exe exit40) eller ligger under z 9 tas ikke med.
Med 'skall' lages RC_SKONNERT_06 (test9zv_skall.wd): .chv som 02 (ingen Box-noder); .phs = de 28 boksene fra 02 +
24 dekksprops som 5 tynne plater hver (4 sider + topp, halv tykkelse 0,1; kandidat C, doc 31). Masse, demping, solver
og flytepunkter uendret. Props: RC-meshens 2.-98. persentil (cfg), masta: kjerne 70 % bredde, nederste 60 enheter;
props innenfor 3 enheter av utgangspunktet tas ikke med.
Med 'vegg' lages RC_SKONNERT_07 (test9zu_vegg.wd): identisk med 06 (skall), men skrogveggboksene #14, #16, #18 og #24
flyttes vannrett utover langs innerflatens normal til den synlige ripas innerkant (x-flytt 6,3 / 6,3 / 5,1 / 3,1; doc 35).
Med 'skonnert' lages den ENDELIGE skonnerten RC_SKONNERT_01 (24.12, opprydding): nøyaktig samme innhold som 'vant' (RC_SKONNERT_11,
siste godkjente runde), men klassenavn RC_SKONNERT_01, Parameters\ZZ_RCSkonnert.par og pakken ZZ_RCSkonnert_1.wd. Teksturene ligger
i ZZ_RCSkonnert_1/2/3.wd (lag_skonnertpakke.py), så de gamle testpakkene kan fjernes.
Med 'vant' lages RC_SKONNERT_11 (test9zq_vant.wd): identisk med 06 (skall, samme .phs), men undervantene SHROUD_01/03
(id 11-14) dreies rundt festet i masta og skyves langs masta slik at endene står på vantbenkene (vant_korr.json, vant_fit.py),
og den løse tauløkka ved roret (WHEEL_01, node RopeB_skn) er tatt ut. Runde 3: alle 9 taustativ (RACK_01/RACK_02, uten kollisjon)
er tatt ut, og seilduken (FLAT1-nodene i SQSAIL_01/02, SAIL_01_A, STAYSAIL_01) har fått bakside: hver trekant kopieres med motsatt
vinding og motsatt normal, så seilet synes fra begge sider uten å endre shader. Runde 4: nagleskinna rundt fremre mast
(MAST_HOLDER_02) og pumpa (PUMP_01) er tatt ut; pumpa også fra kollisjonen (.phs har da færre former enn 06).
usage: build_var.py <rc_ship_2a dir> <out dir> [dekk|dekk2|skall|vegg|enkel|gulv|kanon|vant]"""
import sys, os, struct, zlib, hashlib, json, copy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'fase2a'), os.path.join(HERE, '..', '2b'), '/home/claude/twx'):
    sys.path.insert(0, p)
import assemble_2a as asm, phsfile, phxprim
from twx import wd, parfmt
from twx.tree import load, dump
W, OUT = sys.argv[1:3]; MODE = sys.argv[3] if len(sys.argv) > 3 else ''
if os.path.exists(OUT): sys.exit('STOPP: finnes fra foer: ' + OUT)
O = np.array([1.6, -152.0, 28.5])                                   # samme origo som RC_SKONNERT_01 (doc 23.1)
AM = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
HS = {'metal.efx': 'metal_hs.efx', 'diffonly.efx': 'diffonly_hs.efx', 'lightmap.efx': 'lightmap_hs.efx', 'chrome.efx': 'chrome_hs.efx',
      'metal_alpha.efx': 'metal_alpha_hs.efx', 'metal_hs.efx': 'metal_hs.efx', 'diffonly_hs.efx': 'diffonly_hs.efx', 'lightmap_hs.efx': 'lightmap_hs.efx'}
TW2BOAT = os.path.join(W, 'u', 'tw2', 'DLC_PIRATES_PC.wd', 'Models', 'EQ', 'BOAT_01', 'EQ_BOAT_01.chv')
VARIANTS = [('RC_SKONNERT_02', lambda r: True, False), ('RC_SKONNERT_03', lambda r: r[3].upper().startswith('SHIPS\\SHIP_01\\'), True)]
if MODE == 'dekk': VARIANTS = [('RC_SKONNERT_04', lambda r: True, 'dekk')]
if MODE == 'dekk2': VARIANTS = [('RC_SKONNERT_05', lambda r: True, 'dekk2')]
if MODE == 'skall': VARIANTS = [('RC_SKONNERT_06', lambda r: True, False)]
if MODE == 'vegg': VARIANTS = [('RC_SKONNERT_07', lambda r: True, False)]
if MODE == 'enkel': VARIANTS = [('RC_SKONNERT_08', lambda r: True, False)]
if MODE == 'gulv': VARIANTS = [('RC_SKONNERT_09', lambda r: True, False)]
if MODE == 'kanon': VARIANTS = [('RC_SKONNERT_10', lambda r: True, False)]
if MODE == 'vant': VARIANTS = [('RC_SKONNERT_11', lambda r: True, False)]
if MODE == 'skonnert': VARIANTS = [('RC_SKONNERT_01', lambda r: True, False)]
ENDELIG = MODE in ('vant', 'skonnert')
VANT = json.load(open(os.path.join(HERE, 'vant_korr.json')))['korr'] if ENDELIG else {}
FJERN_LOKKE = False          # settes først for den synlige modellen, så .phs (skall-props regnes fra modellen) blir lik 06
SEIL = ('SQSAIL_01', 'SQSAIL_02', 'SAIL_01_A', 'SAIL_01'); TOSIDIG = []
VEGG_X = {14: 6.3, 16: 6.3, 18: 5.1, 24: 3.1}
TAG = {'dekk': ('04', 'test9zx_dekk', 'Dekk'), 'dekk2': ('05', 'test9zw_dekk2', 'Dekk2'), 'skall': ('06', 'test9zv_skall', 'Skall'), 'vegg': ('07', 'test9zu_vegg', 'Vegg'), 'enkel': ('08', 'test9zt_enkel', 'Enkel'), 'gulv': ('09', 'test9zs_gulv', 'Gulv'), 'kanon': ('10', 'test9zr_kanon', 'Kanon'), 'vant': ('11', 'test9zq_vant', 'Vant'), 'skonnert': ('01', None, '')}.get(MODE)
SKALL_SEL = ('MAST_01_A', 'MAST_02_A', 'WHEEL_01', 'BARREL_', 'CRATE_', 'PILE_', 'CANNON_', 'CABSTAN_', 'PUMP_', 'HATCH_01'); SKALL_T = 0.1
FJERN = ('RACK_', 'MAST_HOLDER_', 'PUMP_')   # 'vant' runde 3-4: taustativ, nagleskinne rundt fremre mast, pumpa (Rancor 24.12)
if ENDELIG: SKALL_SEL = tuple(x for x in SKALL_SEL if x != 'PUMP_')     # pumpa er borte: heller ingen kollisjon for den
OBST = ('MAST_01_A', 'MAST_02_A', 'WHEEL_01', 'BARREL_', 'CRATE_', 'PILE_', 'CANNON_', 'CABSTAN_', 'PUMP_', 'HATCH_01', 'RACK_', 'MAST_HOLDER_', 'ANCHOR_HOLDER_')
EXITP = np.array([-1.4, -138.0, 33.5])
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, '..', 'fase2a', 'kandidat_skonnert_2a.tsv'))][1:]
if MODE == 'skonnert':                                    # kanoner runde 2 (Rancor 25.12): 3 kanoner per side i stedet for 1
    _k = [r for r in rows if r[0] == 'CANNON_01' and r[1] == '203'][0]   # RCs Ship_11_2.cfg, rigg 2 (sokkel 604/608 babord, 612/616 styrbord)
    for _id, _tr, _yaw in (('241', ('-33.90000', '23.50000', '10.30000'), '-1.51403'), ('245', ('-24.70000', '78.40000', '13.40000'), '-1.51403'),
                           ('249', ('35.10000', '22.90000', '10.50000'), '1.57080'), ('253', ('25.90000', '77.50000', '13.40000'), '1.57080')):
        rows.append(_k[:1] + [_id] + _k[2:6] + list(_tr) + [_yaw] + _k[10:])
FLYTT = {'148': (4.5, -18.6, -0.4), '151': (-1.0, -61.0, 1.5), 'CABSTAN_01': (0, -36.6, -2.1), '146': (0, 6, 0), '154': (0, 1.5, 0), 'HATCH_B': (0, 0, -1.3)} if MODE == 'skonnert' else {}
lines = {r[1]: r for r in rows if r[1] != '-'}
if MODE == 'skonnert':                                    # runde 13 (Rancor 26.12): kanonene ruller 15 enheter inn, så banen ryddes: haug 148/151 på storluka, gangspillet bak formasta, luka mellom kanon 2 senkes
    _h = max((r for r in rows if r[0] == 'HATCH_03'), key=lambda r: float(r[7]))
    for r in rows:
        d = FLYTT.get(r[1]) or FLYTT.get(r[0]) or (FLYTT['HATCH_B'] if r is _h else None)
        if d: r[6:9] = ['%.5f' % (float(v) + e) for v, e in zip(r[6:9], d)]; print('flyttet', r[0], r[1], r[6:9])
def frame(r):
    tr = np.array(list(map(float, r[6:9]))); a = list(map(float, r[9:12])); s = float(r[12])
    F = np.eye(4); F[:3, :3] = asm.Rz(-a[0]) @ asm.Rx(a[1]) @ asm.Ry(-a[2]) * s; F[:3, 3] = tr
    if r[1] in VANT and r[2] in ('0', '-'):                       # vantkorreksjon (bare 'vant'): rotasjon rundt festet + skyv langs masta
        k = VANT[r[1]]; assert np.allclose(k['pivot'], tr)
        F[:3, :3] = np.array(k['R']) @ F[:3, :3]; F[:3, 3] = tr + np.array([0, 0, k['dz']])
    if r[2] in ('0', '-'): return F
    F = frame(lines[r[2]]) @ F
    if MODE == 'skonnert' and r[0] == 'LINES_03': F[1, 3] -= 11 if F[0, 3] > 0 else 6       # taukveilene ved kanon 1 lå i rullebanen
    return F
def mat(v): return np.frombuffer(v[:64], np.float32).reshape(4, 4).astype(np.float64)
def dec(b): return (b[:, [2, 1, 0]].astype(np.float64) - 127.5) / 127.5
def enc(v, w): v = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-12); out = np.empty((len(v), 4), np.uint8); out[:, [2, 1, 0]] = np.clip(np.round(v * 127.5 + 127.5), 0, 255); out[:, 3] = w; return out
P = lambda name, vt, val: ['P', vt, name.encode('latin1'), val]
i32 = lambda v: struct.pack('<i', v)
boat = load(open(TW2BOAT, 'rb').read()); broot = [x for x in boat[1] if x[0] == 'N'][0]
bm = [x for x in broot[2] if x[0] == 'N' and any(p[0] == 'P' and p[2] == b'Name' and p[3] == b'Boat_msh' for p in x[2])][0]
bprops = {p[2]: p for p in bm[2] if p[0] == 'P'}
lods = [p for p in broot[2] if p[0] == 'P' and p[2] == b'LODScaler'][0][3]

def build_meshes(keep):
    meshes = []; allpos = []
    for r in rows:
        if not keep(r): continue
        F = np.eye(4) if r[1] == '-' else frame(r)
        rel = r[3].split('\\', 1)[1].replace('\\', '/')
        src = os.path.join(W, 'cand_seil', 'Models', 'SHIPS', rel) if r[4] == 'cand' else os.path.join(W, 'conv', 'rc', 'graphics.wd', 'Models', 'SHIPS', rel)
        s = float(np.cbrt(np.linalg.det(F[:3, :3]))); Rw = F[:3, :3] / s
        Lrot = AM @ (s * Rw.T) @ AM; Ltr = (F[:3, 3] - O) @ AM
        def walk(items):
            for x in items:
                if x[0] != 'N': continue
                Pp = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
                if b'VertexFormat' in Pp and b'Vertexes' in Pp:
                    if struct.unpack('<i', Pp.get(b'LODLevel', b'\0' * 4)[:4])[0] != 0: continue
                    if FJERN_LOKKE and r[0].startswith(FJERN): continue                           # fjernede deler (Rancor 24.12, runde 3-4)
                    if FJERN_LOKKE and r[0] == 'WHEEL_01' and Pp.get(b'Name', b'').split(b'\0')[0] == b'RopeB_skn': continue   # løs tauløkke ved roret (Rancor 24.12)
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
                    if FJERN_LOKKE and r[0] in SEIL and Pp.get(b'Name', b'').split(b'\0')[0] == b'FLAT1':   # tosidig seilduk
                        k = struct.unpack('<i', nf[:4])[0]; assert len(faces) >= 2 * k and 2 * n <= 65535
                        I = np.frombuffer(faces[:2 * k], np.uint16).reshape(-1, 3).astype(np.int64)
                        back = Vn.copy(); back[:, 28:32] = enc(-(dec(body[:, 0:4]) @ R3), body[:, 3])
                        Vn = np.concatenate([Vn, back]); I2 = np.concatenate([I, I[:, [0, 2, 1]] + n])
                        faces = I2.astype(np.uint16).tobytes(); nf = struct.pack('<i', 2 * k) + nf[4:]; n = 2 * n
                        TOSIDIG.append((r[1], r[0], k // 3))
                    mt = copy.deepcopy([c for c in x[2] if c[0] == 'N' and c[1] == 0xffffff03][0])
                    for p in mt[2]:
                        if p[0] == 'P' and p[2] == b'ShaderName':
                            cur = p[3].split(b'\0')[0].decode(); new = HS[cur.lower()]; p[3] = new.encode() + p[3][len(cur):]
                    name = Pp.get(b'Name', b'mesh').split(b'\0')[0]
                    meshes.append(dict(rid=r[1], part=r[0], del_=name.decode('latin1'), name=(r[0] + '_' + name.decode('latin1'))[:60], faces=faces, nf=nf, n=n, V=Vn.tobytes(),
                                       floor=Pp.get(b'Floor', bprops[b'Floor'][3]), mat=mt))
                    allpos.append(newpos)
                walk(x[2])
        walk(load(open(src, 'rb').read())[1])
    return meshes, np.vstack(allpos)

hull_boxes = []
for k in range(1, 7):
    for pr in phxprim.prims(open('/home/claude/rc/x_physic/Physic/SHIPS/SHIP_01/SHIP_01_%d.phx' % k, 'rb').read()):
        if pr['self'] is None or pr['ctmax'] is None: continue
        L = np.array(pr['self']) @ np.linalg.inv(np.array(pr['parent']))
        sc = np.linalg.norm(L[:3, :3], axis=1); R = L[:3, :3] / sc[:, None]; e = np.array(pr['ctmax']) * sc
        c = L[3, :3] @ AM - O
        Rz = R @ AM
        if np.linalg.det(Rz) < 0: Rz[0] *= -1
        hull_boxes.append((c, Rz, e))
def box_pts(c, R, e): return np.array([c + np.array([sx, sy, sz]) * e @ R for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])

# dekksplater: RC-boksene der den mest loddrette aksen er tynn (halv tykkelse < 5), dvs. ikke skrogvegger
deck_plates = [(c, R, e) for c, R, e in hull_boxes if e[int(np.argmax(np.abs(R[:, 2])))] < 5]
obstacles = []; obst_rep = []
if MODE == 'dekk2':
    for r in rows:
        if not r[0].startswith(OBST): continue
        _, pts = build_meshes(lambda q, rid=r[1], nm=r[0]: q[1] == rid and q[0] == nm)
        c3 = pts @ AM + O                                                   # cfg
        lo, hi = c3.min(0), c3.max(0)
        if r[0].startswith('MAST_0'): hi[2] = min(hi[2], lo[2] + 60)        # bare nederste del av masta
        if np.all(EXITP > lo - 3) and np.all(EXITP < hi + 3): obst_rep.append((r[1], r[0], 'utelatt: dekker utgangspunktet')); continue
        cen = (lo + hi) / 2 - O; e = (hi - lo) / 2
        obstacles.append((cen, np.eye(3), e)); obst_rep.append((r[1], r[0], lo.round(1).tolist(), hi.round(1).tolist()))
def build_chv(meshes, with_boxes, bein=b'Hull'):
    sid = 1000; nid = 0; kids = []
    if with_boxes in ('dekk', 'dekk2'):
        for i, (c, R, e) in enumerate(deck_plates + (obstacles if with_boxes == 'dekk2' else [])):
            q = box_pts(c, R, e) @ AM
            Rm = R @ AM
            if np.linalg.det(Rm) < 0: Rm[0] *= -1                                  # ren rotasjon (boksen er symmetrisk)
            S = np.eye(4); S[:3, :3] = Rm; S[3, :3] = c @ AM
            child = ['N', 0xffffff04, [P('TMin', 20, struct.pack('<4f', *(-e), 0)), P('TMax', 20, struct.pack('<4f', *e, 0)),
                                       P('SelfMatrix', 21, struct.pack('<16f', *S.ravel())), P('ParentMatrix', 21, struct.pack('<16f', *np.eye(4).ravel())),
                                       P('SelfID', 18, i32(2))]]
            kids.append(['N', nid, [P('Type', 18, i32(2)), P('SelfID', 18, i32(sid)), P('Name', 22, ('Box%d' % (i + 1)).encode()),
                                   P('TMin', 20, struct.pack('<4f', *q.min(0), 0)), P('TMax', 20, struct.pack('<4f', *q.max(0), 0)), P('BarrelBase', 18, i32(8388608)), child]])
            nid += 1; sid += 1
    elif with_boxes:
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

# fysikk: identisk oppskrift som build_kjor (samme bokser, masse og flytepunkter)
ph = phsfile.read(open('/home/claude/x/all_Physx/Models/EQ/Boat_01/EQ_BOAT_01.phs', 'rb').read())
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
skall_rep = []
if MODE in ('skall', 'vegg', 'enkel', 'gulv', 'kanon', 'vant', 'skonnert'):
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
        skall_rep.append((r[1], r[0], lo.round(1).tolist(), hi.round(1).tolist()))
vegg_rep = []
if MODE == 'vegg':
    for k, tx in VEGG_X.items():
        sk = ph2['shapes'][k]; c = np.array(sk['pos']); R = np.array(sk['rot']).reshape(3, 3)
        inward = np.array([-np.sign(c[0] + O[0]), 0, 0])
        n = max([sg * R[j] for j in range(3) for sg in (1, -1)], key=lambda v: v @ inward)   # innerflatens normal
        h = np.array([n[0], n[1], 0.0]); h /= np.linalg.norm(h); d = tx / abs(n[0])
        sk['pos'] = tuple(map(float, c - h * d)); vegg_rep.append((k, round(d, 3), np.round(-h, 4).tolist()))
enkel_rep = []
if MODE in ('enkel', 'gulv'):
    # skrogveggene #14/#16/#18/#24 kuttes ved dekkshøyde (de stakk inn over dekket og ga fall ved rekka);
    # rekka blir i stedet tynne plater langs den synlige innerkanten (78 stk., rekkeplater_v10.json)
    def trim(c, R, e):
        """kutt boksen fra toppen til ingen hjørner ligger over (laveste dekk over boksens lengde) - 0,5"""
        cor = box_pts(c, R, e); ylo, yhi = cor[:, 1].min(), cor[:, 1].max()
        tops = [pc[2] + pe[int(np.argmax(np.abs(pR[:, 2])))] for pc, pR, pe in deck_plates
                if box_pts(pc, pR, pe)[:, 1].max() > ylo and box_pts(pc, pR, pe)[:, 1].min() < yhi]
        if not tops: return c, e, None
        zcut = min(tops) - 0.5; j = int(np.argmax(np.abs(R[:, 2]))); sgn = np.sign(R[j, 2])
        def cut(t):
            e2 = e.copy(); e2[j] = (t + e[j]) / 2; return c + sgn * R[j] * (t - e[j]) / 2, e2
        lo_t, hi_t = -e[j] + 0.2, e[j]
        if box_pts(*cut(lo_t)[:1], R, cut(lo_t)[1])[:, 2].max() > zcut: return None, None, zcut
        if box_pts(c, R, e)[:, 2].max() <= zcut: return c, e, zcut
        for _ in range(60):
            mid = (lo_t + hi_t) / 2; cc, ee = cut(mid)
            if box_pts(cc, R, ee)[:, 2].max() <= zcut: lo_t = mid
            else: hi_t = mid
        c2, e2 = cut(lo_t); return c2, e2, zcut
    NSEG = 6                                          # hver vegg deles i 6 langs lengden, så kuttet følger dekkshøyden
    nye = []
    for k in sorted(VEGG_X, reverse=True):
        sk = ph2['shapes'].pop(k); c = np.array(sk['pos']); R = np.array(sk['rot']).reshape(3, 3); e = np.array(sk['dims'])
        L_ = int(np.argmax(e)); es = e.copy(); es[L_] = e[L_] / NSEG
        for i in range(NSEG):
            cs = c + R[L_] * (-e[L_] + es[L_] * (2 * i + 1))
            c2, e2, zc = trim(cs, R, es)
            if c2 is None: enkel_rep.append((k, i, 'fjernet')); continue
            sh = dict(sk); sh['pos'] = tuple(map(float, c2)); sh['dims'] = tuple(map(float, e2)); nye.append(sh)
            enkel_rep.append((k, i, round(float(zc + O[2]), 1) if zc is not None else None, round(float(box_pts(c2, R, e2)[:, 2].max() + O[2]), 1)))
    ph2['shapes'] += nye
    for kind, lab, pc, pR, pe, g in json.load(open(os.path.join(HERE, 'rekkeplater_v8.json' if MODE == 'gulv' else 'rekkeplater_v10.json'))):   # 09: 52 plater (holder formantallet <= 256)
        sh = dict(tpl); sh['pos'] = tuple(map(float, pc)); sh['rot'] = tuple(map(float, pR)); sh['dims'] = tuple(map(float, pe)); ph2['shapes'].append(sh)
if MODE == 'gulv':
    # gulvbokser der fysikken manglet gulv under det synlige dekket (gulvbokser.py; stripen innenfor rekka akter og bak roret)
    for pc, pR, pe in json.load(open(os.path.join(HERE, 'gulvbokser.json'))):
        sh = dict(tpl); sh['pos'] = tuple(map(float, pc)); sh['rot'] = tuple(map(float, pR)); sh['dims'] = tuple(map(float, pe)); ph2['shapes'].append(sh)
kanon_rep = []
if MODE == 'kanon':
    # 06 uendret geometrisk, men hver boks skrives med aksene ordnet slik at rotasjonen er nærmest identitet:
    # da blir boksen (nesten) lik uansett om TW2 leser rotasjonen som rader eller kolonner
    import itertools
    for i, sk in enumerate(ph2['shapes']):
        R = np.array(sk['rot']).reshape(3, 3); e = np.array(sk['dims']); best = None
        for perm in itertools.permutations(range(3)):
            for sg in itertools.product((1, -1), repeat=3):
                R2 = np.array([sg[k] * R[perm[k]] for k in range(3)])
                if np.linalg.det(R2) < 0: continue
                if best is None or np.trace(R2) > best[0]: best = (np.trace(R2), R2, e[list(perm)])
        _, R2, e2 = best
        c = np.array(sk['pos']); før = np.abs(box_pts(c, R, e) - box_pts(c, R.T, e)).max(); etter = np.abs(box_pts(c, R2, e2) - box_pts(c, R2.T, e2)).max()
        assert np.allclose(np.sort(box_pts(c, R, e), 0), np.sort(box_pts(c, R2, e2), 0), atol=1e-4)
        sk['rot'] = tuple(map(float, R2.ravel())); sk['dims'] = tuple(map(float, e2))
        kanon_rep.append((i, round(float(før), 1), round(float(etter), 1)))
phs = phsfile.write(ph2); assert phsfile.write(phsfile.read(phs)) == phs

# klasser: kloner av EQ_BOAT_01 med hver sin modell
base = parfmt.parse_full(open('/home/claude/wm/x_ASTER_MALE_1./parameters/TwoWorlds.par', 'rb').read())
pot = parfmt.parse_full(open('/home/claude/wm/x_ASTER_MALE_1./parameters/TwoWorldsDLC_PotFF.par', 'rb').read())
B = {o['name']: o for o in base['objs']}
nul = copy.deepcopy({q['name']: q for q in pot['objs']}['--NULL--extDLC_PotFF']); nul['name'] = '--NULL--extRC_Skonnert' + TAG[2] if TAG else '--NULL--extRC_SkonnertVar'
objs = [nul]
for cls, _, _ in VARIANTS:
    o = copy.deepcopy(B['EQ_BOAT_01']); o['name'] = cls; vals = []
    model = 'EQ\\%s\\%s' % (cls, cls)
    for i, (t, v) in enumerate(zip(o['types'], o['vals'])):
        if t == 5: v = ('S', model + '.chv?EQ\\BOAT_01\\ANI_EQ_BOAT_01.chm' if i == 2 else parfmt.pstr(base['pool'], v))
        elif t == 4: v = ('R', base['objs'][v]['name'] if v > 0 else None)
        elif t == 11 and v is not None: v = ('RA', [base['objs'][x]['name'] if x > 0 else None for x in v])
        vals.append(v)
    o['vals'] = vals; objs.append(o)
def klon(base_name, new_name, over):            # kanoner runde 4 (Rancor 25.12): egne effekt- og missilklasser, samme konvertering som båtklassen
    o = copy.deepcopy(B[base_name]); o['name'] = new_name; vals = []
    for i, (t, v) in enumerate(zip(o['types'], o['vals'])):
        if i in over: v = over[i]
        elif t == 5: v = ('S', parfmt.pstr(base['pool'], v))
        elif t == 4: v = ('R', base['objs'][v]['name'] if v > 0 else None)
        elif t == 11 and v is not None: v = ('RA', [base['objs'][x]['name'] if x > 0 else None for x in v])
        vals.append(v)
    o['vals'] = vals; objs.append(o)
if MODE == 'skonnert':
    klon('MIS_SMOKE_COMMON', 'MIS_SMOKE_RC_KANON', {2: ('S', 'MOD\\RC\\musket_shot.prt')})      # samme røykspor som musketten (fila ligger i ZZ_RCMusket.wd)
    # runde 7 (Rancor 25.12): RCs egne kanoneffekter og TW2-lyd (overlapper, 3D) i stedet for PlaySoundA
    klon('SND_TRAP_BOMB_01', 'SND_RC_KANON', {0: ('S', 'MUSKET_CRIT'), 2: 600, 3: 6000})            # RCs SHOT_CANNONS_1-12 (lydbanken i ZZ_RCMusket)
    klon('SND_TRAP_BOMB_01', 'SND_RC_KANON_TREFF', {2: 600, 3: 6000})                              # TW2s BOMB_1
    klon('SND_TRAP_BOMB_01', 'SND_RC_KANON_VANN', {1: 180, 2: 400, 3: 4000})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_KANON_SKUDD', {2: ('S', 'MOD\\RC\\kanon_skudd.prt'), 4: ('R', 'SND_RC_KANON')})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_KANON_LAND', {2: ('S', 'MOD\\RC\\kanon_land.prt'), 4: ('R', 'SND_RC_KANON_TREFF')})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_KANON_VANN', {2: ('S', 'MOD\\RC\\kanon_vann.prt'), 4: ('R', 'SND_RC_KANON_VANN')})
    # fiendeskip runde 3 (Rancor 26.12): RCs treff i treverk, skipsbrann, mastrøyk og stor eksplosjon (festes til skipet av exe-en)
    klon('EXP_TRAP_BOMB_01', 'FX_RC_SKIP_TREFF', {2: ('S', 'MOD\\RC\\skip_treff.prt'), 4: ('R', 'SND_RC_KANON_TREFF')})
    klon('TT_FIRE1', 'FX_RC_SKIP_BRANN1', {2: ('S', 'MOD\\RC\\skip_brann1.prt'), 4: ('R', None)})
    klon('TT_FIRE1', 'FX_RC_SKIP_BRANN2', {2: ('S', 'MOD\\RC\\skip_brann2.prt'), 4: ('R', None)})
    klon('TT_FIRE1', 'FX_RC_SKIP_ROYK', {2: ('S', 'MOD\\RC\\skip_royk.prt'), 4: ('R', None)})
    # runde 16 (Rancor 27.12: «partikler av vann som spruter rundt skroget når man seiler, fra RC»): RCs plask ved WATER_01/LEFT/RIGHT/BACK i SHIP_01.vdf (festes av exe-en)
    for _n, _f in (('BAUG', 'baug'), ('V', 'venstre'), ('H', 'hoyre'), ('AKTER', 'akter')):
        klon('TT_FIRE1', 'FX_RC_SPRUT_' + _n, {2: ('S', 'MOD\\RC\\sprut_%s.prt' % _f), 4: ('R', None)})
    for _s in range(1, 7):
        for _d in (1, 2, 3): klon('AXE', 'FX_RC_SKADE_%d%d' % (_s, _d), {2: ('S', 'EQ\\RC_SKADE\\SKADE_%d%d.vdf' % (_s, _d)), 4: ('R', None)})
    klon('EXP_TRAP_BOMB_01', 'FX_RC_SKIP_DOD', {2: ('S', 'MOD\\RC\\skip_dod.prt'), 4: ('R', 'SND_RC_KANON_TREFF')})
    klon('TT_FIRE1', 'FX_RC_LANTERNE_LYS', {2: ('S', 'DLC2\\InsideLights\\Generic.prt'), 4: ('R', None)})   # TW2s eget dynamiske lys (lysemitter, Update20), festes i lanterna av exe-en
    klon('MIS_STONE', 'MIS_RC_KANONKULE', {33: ('RA', ['MIS_SMOKE_RC_KANON'] * 6), 34: ('RA', [None]), 35: None})   # treff-effektene lager exe-en
local = {q['name']: i for i, q in enumerate(objs)}; tail = []; pool = bytearray(b'\0')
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
for o in objs[1:]:
    o['vals'] = [(sidx(v[1]) if v[0] == 'S' else ridx(v[1]) if v[0] == 'R' else [ridx(x) for x in v[1]]) if isinstance(v, tuple) else v for v in o['vals']]
for q in objs: q['reuse'] = 0
par = parfmt.build(dict(h=(0, 8), guid=(b'RCSKONN' + bytes([int(TAG[0])]) + b'tw2mod1\x00' if TAG else b'RCSKONN\x02tw2mod1\x00'), pool=bytes(pool), counts=(len(objs), len(objs), 0), objs=objs, tail=tail, tailz=0))
chk = parfmt.parse_full(par); assert parfmt.build(chk) == par

rep = {'par': dict(klasser=[q['name'] for q in chk['objs'][1:]], modeller=[parfmt.pstr(chk['pool'], q['vals'][2]) for q in chk['objs'][1:]], referanser=tail)}
files = [('Parameters\\ZZ_RCSkonnert%s.par' % TAG[2] if TAG else 'Parameters\\ZZ_RCSkonnertVar.par', par)]
FJERN_LOKKE = ENDELIG
if MODE == 'skonnert': FJERN += ('CANNON_',)               # runde 13: kanonene tegnes som egne modeller (KANON.chv i ZZ_RCSkonnert_6.wd) så de kan rekylere; kollisjonen over er uendret
def gloed():
    """LANTERNE_GLOED.dds (512x512, DXT5): glassfeltene (alfa > 0 i BUILDING_GEN_WINDOWS_GLASS_01) varmt gule, blyrammene mørke"""
    from PIL import Image; import io; from twx import dds as _dds
    a_ = wd.Archive(os.path.join(W, 'tex_kjorbar_1.wd')); n_ = [n for n in a_.names() if n.upper().endswith('BUILDING_GEN_WINDOWS_GLASS_01.DDS')][0]
    im = Image.open(io.BytesIO(a_.read(n_))).convert('RGBA').resize((512, 512), Image.LANCZOS); A = np.asarray(im).astype(float)
    lum = A[..., :3].mean(2) / 255; al = A[..., 3]; msk = np.clip(al / max(1, np.percentile(al[al > 8], 90)), 0, 1)
    varm = np.array([235, 110, 22.0])  # 15d: mer oransje, litt mørkere (spillet bleket 255,178,82 nesten hvitt)
    ut = varm * ((0.7 + 0.25 * lum).clip(0, 1) * msk)[..., None] + A[..., :3] * 0.25 * (1 - msk)[..., None]
    o = np.dstack([np.clip(ut, 0, 255), np.full(lum.shape, 255.0)]).astype(np.uint8)
    return _dds.save_dxt5(Image.fromarray(o, 'RGBA'))
LANT = ('163', '164')                                     # lanternene som henger fra mastene (LAMP_02); lanterna akter (LAMP_01) står fast
def lanterner(meshes):
    """Lanterner (Rancor 26.12): tau, glass, lys og ramme i de to LAMP_02 tas ut av skipet (holderen på masta blir stående) og blir
    MOD\\RC\\LANTERNE.chv med origo i kroken (tauets øverste punkt), rettet opp så lanterna henger loddrett under kroken. Exe-en lar den svinge."""
    global LANT_INFO
    def cfg(p): return p @ AM + O
    lam = [m for m in meshes if m['part'] == 'LAMP_02' and m['rid'] in LANT and m['del_'] != '$Merged$']
    rest = [m for m in meshes if m not in lam]
    LANT_INFO = {}
    def pos(m): return np.frombuffer(m['V'], np.uint8).reshape(m['n'], 52)[:, :12].copy().view('<f4').reshape(-1, 3).astype(float)
    for rid in LANT:
        mm = {m['del_']: m for m in lam if m['rid'] == rid and m['del_'] != 'Lampa_klosz'}
        tau = cfg(pos(mm['Lampa_Lina1'])); H = tau[tau[:, 2] > tau[:, 2].max() - 0.4].mean(0)
        kl = np.vstack([cfg(pos(m)) for m in lam if m['rid'] == rid and m['del_'] == 'Lampa_klosz']); C = (kl.min(0) + kl.max(0)) / 2
        lys = cfg(pos(mm['pCylinder1'])).mean(0)
        a = (C - H) / np.linalg.norm(C - H); b = np.array([0, 0, -1.0]); v = np.cross(a, b); c = a @ b
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); Q = np.eye(3) + K + K @ K / (1 + c)      # Q @ a = b
        LANT_INFO[rid] = dict(krok=(H - O).round(3).tolist(), lengde=round(float(np.linalg.norm(C - H)), 3), lys=round(float(-(Q @ (lys - H))[2]), 3),
                              skjev_grader=round(float(np.degrees(np.arccos(np.clip(c, -1, 1)))), 2), Q=Q)
    q = LANT_INFO[LANT[0]]; H = np.array(q['krok']) + O; Q = q['Q']; Qm = AM @ Q @ AM        # modellrom = cfg-ramme @ AM (radvektorer)
    ut = []
    for m in lam:
        if m['rid'] != LANT[0]: continue
        V = np.frombuffer(m['V'], np.uint8).reshape(m['n'], 52).copy(); p = V[:, :12].copy().view('<f4').reshape(-1, 3).astype(float)
        p = (p - (H - O) @ AM) @ Qm.T; V[:, :12] = p.astype('<f4').view(np.uint8).reshape(-1, 12)
        for k in (28, 32): V[:, k:k + 4] = enc(dec(V[:, k:k + 4]) @ Qm.T, V[:, k + 3])
        ut.append(dict(m, V=V.tobytes(), name='LANTERNE_' + m['del_']))
    # runde 15b (Rancor 26.12: «det manglet et emissive material på glasset»): TW2s chrome_hs bruker ikke RCs nattlys-plass (TexS4), så glasset og lyset
    # får TW2s lysskygge hdrlight_hs (eneste tekstur TexS0, egen materialtype i den utsatte belysningen) med en varm tekstur laget av glassets egen alfamaske
    # 15f (Rancor 23:13, skjermbilde: bare taket og tauet synes, glass, lys og flamme borte): TW2 tegner hdrlight-flater som nattlys som slås av, slik
    # vinduene i husene har et vanlig glass under (ANTATT). Glasset og flammen får derfor en tett kopi under med vanlig materiale (metal_hs, samme
    # tekstur), krympet 2 % inn mot lanternas akse så den ikke kniver med lysflaten.
    def _pp(m): return {p[2]: p for p in m['mat'][2] if p[0] == 'P'}
    tre = [m for m in ut if m['del_'] == 'Lampa_klosz' and b'GLASS' not in _pp(m)[b'TexS0'][3].upper()][0]
    under = []
    for m in ut:
        if m['del_'] not in ('Lampa_klosz', 'pCylinder1', 'polySurface843') or b'GLASS' not in _pp(m)[b'TexS0'][3].upper(): continue
        k = copy.deepcopy(m); k['mat'] = copy.deepcopy(tre['mat']); k['name'] = m['name'] + '_U'
        V = np.frombuffer(m['V'], np.uint8).reshape(-1, 52).copy()
        P_ = V[:, :12].copy().view('<f4').reshape(-1, 3); P_[:, 0] *= 0.98; P_[:, 2] *= 0.98
        V[:, :12] = P_.astype('<f4').view(np.uint8).reshape(-1, 12); k['V'] = V.tobytes()
        _pp(k)[b'TexS0'][3] = b'LANTERNE_GLOED.dds'
        under.append(k)
    for m in ut:
        # 15c (Rancor 22:49: «på nært hold hvit og svart stygg tekstur»): det indre glasset polySurface843 (chrome_hs, HOUSE_FUR_GLASS) satt igjen inni lanterna
        if m['del_'] not in ('Lampa_klosz', 'pCylinder1', 'polySurface843'): continue
        mt = m['mat']; pp = {p[2]: p for p in mt[2] if p[0] == 'P'}
        if b'GLASS' not in pp[b'TexS0'][3].upper(): continue
        pp[b'ShaderName'][3] = b'hdrlight_hs.efx'; pp[b'TexS0'][3] = b'LANTERNE_GLOED.dds'
        pp[b'SpecColor'][3] = struct.pack('<4f', 1.0, 0.55, 0.2, 200.0)
        mt[2] = [p for p in mt[2] if not (p[0] == 'P' and p[2] in (b'TexS1', b'TexS2', b'TexS3', b'TexS4'))]
        LANT_INFO.setdefault('glod', []).append(m['del_'])
    ut += under; LANT_INFO['under'] = [k['name'] for k in under]
    LANT_INFO['chv'] = build_chv(ut, False, b'Hips')
    for rid in LANT: LANT_INFO[rid].pop('Q')
    print('lanterner', {k: v for k, v in LANT_INFO.items() if k != 'chv'}, 'deler', len(ut), 'fjernet fra skipet', len(lam))
    return rest
for cls, keep, with_boxes in VARIANTS:
    meshes, pts = build_meshes(keep)
    if MODE == 'skonnert': meshes = lanterner(meshes)
    chv = build_chv(meshes, with_boxes)
    files += [('Models\\EQ\\%s\\%s.chv' % (cls, cls), chv), ('Models\\EQ\\%s\\%s.phs' % (cls, cls), phs)]
    if MODE == 'skonnert': files.append(('Models\\MOD\\RC\\LANTERNE.chv', LANT_INFO['chv'])); files.append(('Textures\\LANTERNE_GLOED.dds', gloed())); rep['lanterner'] = {k: v for k, v in LANT_INFO.items() if k != 'chv'}
    if TOSIDIG: print('tosidig seilduk (id, del, trekanter):', TOSIDIG)
    rep[cls] = dict(mesh_noder=len(meshes), punkter=int(sum(m['n'] for m in meshes)), treffbokser=len(deck_plates) + (len(obstacles) if with_boxes == 'dekk2' else 0) if with_boxes in ('dekk', 'dekk2') else len(hull_boxes) if with_boxes else 0,
                    min=pts.min(0).round(1).tolist(), max=pts.max(0).round(1).tolist(), chv_bytes=len(chv))
os.makedirs(OUT)
p = os.path.join(OUT, 'ZZ_RCSkonnert_1.wd' if MODE == 'skonnert' else 'ZZ_RCIsland_%s.wd' % TAG[1] if TAG else 'ZZ_RCIsland_test9zy_varianter.wd')
if MODE == 'skonnert':                                              # de 5 teksturene som lå i kjorbar_1 følger med modellen
    sys.path.insert(0, '/home/claude/twx'); from twx import wd as _wd
    _a = _wd.Archive(os.path.join(W, 'tex_kjorbar_1.wd')); files += [(n, _a.read(n)) for n in _a.names() if n.lower().endswith('.dds')]
    # runde 7: RC-partikler (Particles\\CANNON, konvertert med twx.prt.rc_to_tw2) og de tre teksturene ZZ_RCMusket.wd ikke har
    from twx import prt as _prt
    _prt.V2A = _prt.V2B = _prt.V3 = _prt.strlist
    _K = '/home/claude/kanonrc'
    _r = lambda n: _prt.rc_to_tw2(open(os.path.join(_K, 'Particles', 'CANNON', n), 'rb').read())
    files += [('Particles\\MOD\\RC\\kanon_skudd.prt', _prt.merge(_r('shoot.prt'), _r('smoke.prt'))), ('Particles\\MOD\\RC\\kanon_land.prt', _r('expl_ground.prt')),
              ('Particles\\MOD\\RC\\kanon_vann.prt', _r('explw.prt'))]
    _S = '/home/claude/skiprc'
    _q = lambda n: _prt.rc_to_tw2(open(os.path.join(_S, 'Particles', n), 'rb').read())
    files += [('Particles\\MOD\\RC\\skip_treff.prt', _prt.merge(_r('expl_ground.prt'), _q('SHIP/ship_crash.prt'))), ('Particles\\MOD\\RC\\skip_brann1.prt', _q('ShipBurn/ship_burn1.prt')),
              ('Particles\\MOD\\RC\\skip_brann2.prt', _q('ShipBurn/ship_burnB1.prt')), ('Particles\\MOD\\RC\\skip_royk.prt', _q('SHIP/mast_smoke1.prt')), ('Particles\\MOD\\RC\\skip_dod.prt', _q('CANNON/ship_big_expl.prt'))]
    def _dxt5(p_):
        from PIL import Image as _I
        from twx import dds as _dds
        return _dds.save_dxt5(_I.open(p_).convert('RGBA'), mipmaps=False)
    _fl = lambda d: d.replace(b'Textures\\PARTICLES\\FIRE_NEW\\FIRE_FLAMES.DDS', b'Textures\\PARTICLES\\RC\\SPRUT_FIRE_FLAMES.DDS')   # egen sti, så TW2s egen tekstur ikke byttes ut
    files += [('Particles\\MOD\\RC\\sprut_baug.prt', _q('SHIP/splash1.prt')), ('Particles\\MOD\\RC\\sprut_venstre.prt', _fl(_q('SHIP/splashLeft.prt'))),
              ('Particles\\MOD\\RC\\sprut_hoyre.prt', _fl(_q('SHIP/splashRight.prt'))), ('Particles\\MOD\\RC\\sprut_akter.prt', _q('SHIP/splashBack.prt')),
              # runde 18: RCs HUD-teksturer (bredsidehjulet og stolpene), egne navn så TW2s egne ikke byttes ut
              # 18c: RCs filer er ukomprimert A8R8G8B8; TW2 tegnet dem uten gjennomsiktighet (svart firkant). Lagres som DXT5.
              ('Textures\\Interface\\RC_HUD2.dds', _dxt5('/home/claude/icons/rc2/x/Textures/PARTICLES/INTERFACE/HUD2.dds')),
              ('Textures\\Interface\\RC_DIALOGS.dds', _dxt5('/home/claude/rc/x_update0/Textures/PARTICLES/INTERFACE/DIALOGS.dds')),
              ('Textures\\PARTICLES\\RC\\SPRUT_FIRE_FLAMES.DDS', open(os.path.join(_S, 'Textures', 'PARTICLES', 'FIRE_NEW', 'FIRE_FLAMES.DDS'), 'rb').read())]
    for _t in ('RC/SMOKE03.DDS', 'RC/SMOKE_03.DDS', 'RC/water_splah.dds'):
        files.append(('Textures\\PARTICLES\\' + _t.replace('/', '\\'), open(os.path.join(_S, 'Textures', 'PARTICLES', _t), 'rb').read()))
    for _t in ('RC/SMOKE_02.DDS', 'RC/fire_01.dds', 'particles_003.dds'):
        files.append(('Textures\\PARTICLES\\' + _t.replace('/', '\\'), open(os.path.join(_K, 'Textures', 'PARTICLES', _t), 'rb').read()))
wd.pack(files, p)
if obst_rep: rep['hindringer'] = obst_rep
if vegg_rep: rep['vegg_flytt'] = vegg_rep
if enkel_rep: rep['vegg_kuttet_cfg_z'] = enkel_rep
if kanon_rep: rep['transponert_avvik_foer_etter'] = [r for r in kanon_rep if r[1] > 1]
if skall_rep: rep['skall_props'] = skall_rep; rep['phs'] = dict(former=len(ph2['shapes']), masse=ph2['mass'], sha256=hashlib.sha256(phs).hexdigest())
rep['wd'] = dict(wd=os.path.basename(p), bytes=os.path.getsize(p), sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), filer=[n for n, _ in files])
json.dump(rep, open(os.path.join(OUT, 'pakke_%s.json' % MODE if TAG else 'pakke_var.json'), 'w'), indent=1)
for k, v in rep.items(): print(k, v)
