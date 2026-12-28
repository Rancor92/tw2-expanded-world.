"""ZZ_RCVendor_1.wd: skipshandler (vendor steg 1, Rancor 28.12). Engelske navn i spillet.
- RC_SHIP_VENDOR: klon av NPC_TRADER_01 med RC-sjømannen (MOD\\RC\\MANN_[1-6].chv fra ZZ_RCSkonnert_6.wd, som piratene). Butikken får han av exe-en ved Create (fiende.c c_vend).
- RC_CANNONBALL: klon av LOCKPICK (enkel stablebar gjenstand) med RCs kanonkule (Models\\SHIPS\\PARTS\\CANNONBALL.vdf, 3x størrelse) og RCs teksturer.
- RC_CREW: klon av LOCKPICK med TW2s rull (EQ\\TOOLS\\SCROLL.vdf) = mannskapskontrakt.
usage: make_vendor.py <TwoWorlds.par> <RC CANNONBALL.vdf> <RC CANNON_02.DDS> <RC CANNON_02_BUMP.DDS> <ZZ_RCPirat_1.wd (lan-hode)> <ut.wd>"""
import sys, os, struct, copy, numpy as np
sys.path[:0] = ['/home/claude/twx', '/home/claude']
from twx import wd, parfmt
from twx.tree import load, dump
import lanfmt
PAR, BALL, T0, T1, PIR, OUT = sys.argv[1:7]; assert not os.path.exists(OUT)
rd = lambda p: open(p, 'rb').read()
BUTIKK, PT_KULE, PT_MANN = 50, 91, 92  # 24m: ingen av spillets butikker selger 91/92 (24j-forsøket med 65/66 skyldtes innholdsflagget, se under)
base = parfmt.parse_full(rd(PAR))
def hent(p, n, ny, over):
    o = copy.deepcopy([x for x in p['objs'] if x['name'] == n][0]); o['name'] = ny; nav = lambda v: None if v is None or v <= 0 else p['objs'][v]['name']
    o['vals'] = [over[i] if i in over else ('S', parfmt.pstr(p['pool'], v)) if t == 5 else ('R', nav(v)) if t == 4 else ('RA', [nav(x) for x in v]) if t == 11 and v is not None else v for i, (t, v) in enumerate(zip(o['types'], o['vals']))]
    o['reuse'] = 0; return o
nul = copy.deepcopy([x for x in base['objs'] if x['name'] == '--NULL--'][0]); nul['name'] = '--NULL--extRC_Vendor'
objs = [nul,
        hent(base, 'NPC_TRADER_01', 'RC_SHIP_VENDOR', {1: ('R', 'RC_SHIP_VENDOR'), 2: ('S', 'MOD\\RC\\MANN_[1-6].chv')}),
        hent(base, 'LOCKPICK', 'RC_CANNONBALL', {2: ('S', 'MOD\\RC\\CANNONBALL.vdf'), 27: PT_KULE, 30: 35000}),  # 24p (Rancor 12:56: kjøpes i bulk, «x100 på item ikonet»): pakke à 100 kuler, 100 x ca. 175 -> 35000

        hent(base, 'LOCKPICK', 'RC_CREW', {2: ('S', 'MOD\\RC\\CREW_CONTRACT.vdf'), 27: PT_MANN, 30: 5000})]  # 24p: pakke à 5 mann, 5 x 500 -> 5000
# 24g (Rancor 01:18: «alle vendors er av samme class, men har ulike item tables»): spillets varetabeller er SP_-postene (felt 0 = 16385,
# 1 = butikktype, 2 = pristype, 3 = prosent av prisen, 4 = ?, 5-6 = min/maks antall). Gjenstandens pristype står i felt 27 (dirken 38, pigmentene 61).
# Butikktype 50 og pristypene 91/92 er ledige (ingen SP-post eller gjenstand bruker dem). Handleren får butikktype 50 av exe-en.
for _n, _pt, _lo, _hi in (('SP_RC_SHIP_01', 0, 0, 0), ('SP_RC_SHIP_02', PT_KULE, 3, 8), ('SP_RC_SHIP_03', PT_MANN, 2, 5)):
    objs.append(hent(base, 'SP_101', _n, {1: BUTIKK, 2: _pt, 3: 100, 4: 15 if _pt else 10, 5: _lo, 6: _hi}))
lok = {q['name']: i for i, q in enumerate(objs)}; hale = []; pool = bytearray(b'\0')
def s_(v):
    if v is None: return -1
    b = v.encode('latin1') + b'\0'; k = pool.find(b)
    if k >= 0 and (k == 0 or pool[k - 1] == 0): return k
    k = len(pool); pool.extend(b); return k
def r_(n):
    if n is None: return 0
    if n in lok: return lok[n]
    if n not in hale: hale.append(n)
    return len(objs) + hale.index(n)
for o in objs[1:]: o['vals'] = [(s_(v[1]) if v[0] == 'S' else r_(v[1]) if v[0] == 'R' else [r_(x) for x in v[1]]) if isinstance(v, tuple) else v for v in o['vals']]
# 24m: andre tall i par-hodet er innholdsflagget (TwoWorlds.par 1, PotFF 2, NET_ADV 4, DLC2 16). Kampanjen tar bare med par-filer med flagg i
# ParametersContentFlag (CAMPAIGN_CONFIG: «shop, random etc. parameters: base + DLC») når butikker og tilfeldige gjenstander fylles. 8 var med i ingen.
par = parfmt.build(dict(h=(0, 1), guid=b"RCVENDR\x08tw2mod1\x00", pool=bytes(pool), counts=(len(objs), len(objs), 0), objs=objs, tail=hale, tailz=0))
chk = parfmt.parse_full(par); assert parfmt.build(chk) == par
finnes = {x['name'] for x in base['objs']}; print('referanser utenfor pakka', hale); print('mangler i TwoWorlds.par:', [h for h in hale if h not in finnes])
for o in chk['objs'][1:]: print(o['name'], [parfmt.pstr(chk['pool'], v) for t, v in zip(o['types'], o['vals']) if t == 5 and v > 0], 'pris', o['vals'][30] if o['nf'] == 52 else '-', 'pristype', o['vals'][27] if o['nf'] == 52 else '-', 'SP', o['vals'] if o['nf'] == 7 else '')
# kanonkula: 3x størrelse (RC-kula har radius 1,7)
mg, r = load(rd(BALL)); nv = 0
def w(l):
    global nv
    for x in l:
        if x[0] != 'N': continue
        P = {p[2]: p for p in x[2] if p[0] == 'P'}
        if b'Vertexes' in P:
            n = struct.unpack('<i', P[b'NumVertexes'][3][:4])[0]; V = np.frombuffer(P[b'Vertexes'][3], np.uint8).reshape(n, -1).copy()
            V[:, :12] = (V[:, :12].copy().view(np.float32) * 3).view(np.uint8); P[b'Vertexes'][3] = V.tobytes(); nv += n
        w(x[2])
w(r); ball = dump(mg, r); assert load(ball); print('kanonkule-hjørner', nv)
ver, _, tail = lanfmt.parse(wd.Archive(PIR).read('Language\\GAME_DATA_RCPIRAT.lan'))
navn = [('RC_SHIP_VENDOR', 'Shipwright'), ('RC_CANNONBALL', 'Cannonballs (x100)'), ('RC_CREW', 'Crew Contract (x5)')]
lan = lanfmt.build(ver, navn, tail); assert lanfmt.parse(lan)[1] == navn
# 24n: inventarikoner (Rancor 12:46: skjermbilde med «?»). TW2 henter ikonet fra Textures\INV\MODELS\<modellsti>.dds (256x256 DXT5, som musketikonene
# i twx/recipes/icon.py). RCs egne ikoner: kanonkula = cellen (0,0)-(256,256) i ship_icon.dds, mannskap = hodeskallen med hatt i BOARDING.dds,
# rombe rundt (47,209) med radius 41. Mannskapskontrakten får egen modellsti (kopi av kanonkula) så TW2s egen rull ikke får nytt ikon.
from PIL import Image
from twx.dds import save_dxt5
RCI = '/home/claude/icons/rc2/x/Textures/PARTICLES/INTERFACE/'
ik = Image.open(RCI + 'ship_icon.dds').convert('RGBA').crop((0, 0, 256, 256))
bo = Image.open(RCI + 'BOARDING.dds').convert('RGBA')
cx, cy, r = 47, 209, 41
im = bo.crop((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2)).copy(); px = im.load()
for y in range(im.size[1]):
    for x in range(im.size[0]):
        if abs(x - (r + 2)) + abs(y - (r + 2)) > r + 1: px[x, y] = (0, 0, 0, 0)
im = im.resize((256, 256), Image.LANCZOS)
from PIL import ImageDraw, ImageFont
def merk(im, tekst):  # 24p: antall i pakken oppe til venstre (spillet skriver antall stk nede til høyre), hvit med svart kant
    im = im.copy(); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)
    d.text((8, 0), tekst, font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
    return im
ik, im = merk(ik, 'x100'), merk(im, 'x5')
IK, IM = save_dxt5(ik), save_dxt5(im)
assert IK[:4] == b'DDS ' and IM[:4] == b'DDS '
ik.save('/tmp/ikon_kule.png'); im.save('/tmp/ikon_mann.png')
files = [('Parameters\\ZZ_RCVendor.par', par), ('Models\\MOD\\RC\\CREW_CONTRACT.vdf', ball),
         ('Textures\\INV\\MODELS\\MOD\\RC\\CANNONBALL.dds', IK), ('Textures\\INV\\MODELS\\MOD\\RC\\CREW_CONTRACT.dds', IM), ('Language\\GAME_DATA_RCVENDOR.lan', lan), ('Models\\MOD\\RC\\CANNONBALL.vdf', ball),
         ('Textures\\CANNON_02.DDS', rd(T0)), ('Textures\\CANNON_02_BUMP.DDS', rd(T1))]
wd.pack(files, OUT); a = wd.Archive(OUT); assert all(a.read(n) == b for n, b in files)
print(OUT, os.path.getsize(OUT), [(n, len(b)) for n, b in files])
