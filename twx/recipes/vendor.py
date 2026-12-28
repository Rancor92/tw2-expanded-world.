"""Ship vendor (from tools/vendor/make_vendor.py + prisjuster.py; was ZZ_RCVendor_1.wd). English names in game.
- RC_SHIP_VENDOR: clone of NPC_TRADER_01 with the RC sailor (MOD\\RC\\MANN_[1-6].chv, the crew recipe). The exe gives him his shop at Create.
- RC_CANNONBALL: clone of LOCKPICK with RC's cannonball (3x size), a pack of 100, base price 290.
- RC_CREW: clone of LOCKPICK, crew contract (5 men), base price 1020.
Shop type 50 and price types 91/92 are unused by the game. The count marks on the icons ('x100', 'x5') are stored as glyph masks
(data/static/count_*.png, DejaVu Sans Bold 64) so no font is needed on the player's PC."""
import copy, io, os, struct
import numpy as np
from PIL import Image, ImageDraw
from .. import parfmt, lanfmt
from ..tree import load, dump
from ..dds import save_dxt5

SHOP, PT_BALL, PT_CREW = 50, 91, 92
PRICE_BALL, PRICE_CREW = 290, 1020
# glyph offsets from ImageFont.getmask2 (stroke 5 / no stroke), text drawn at (8, 0)
MARKS = {'x100': ((-5, 7), (0, 12)), 'x5': ((-5, 8), (0, 13))}


def _par(base_b):
    base = parfmt.parse_full(base_b)

    def hent(n, ny, over):
        o = copy.deepcopy([x for x in base['objs'] if x['name'] == n][0]); o['name'] = ny
        nav = lambda v: None if v is None or v <= 0 else base['objs'][v]['name']
        o['vals'] = [over[i] if i in over else ('S', parfmt.pstr(base['pool'], v)) if t == 5 else ('R', nav(v)) if t == 4 else ('RA', [nav(x) for x in v]) if t == 11 and v is not None else v
                     for i, (t, v) in enumerate(zip(o['types'], o['vals']))]
        o['reuse'] = 0; return o
    nul = copy.deepcopy([x for x in base['objs'] if x['name'] == '--NULL--'][0]); nul['name'] = '--NULL--extRC_Vendor'
    objs = [nul,
            hent('NPC_TRADER_01', 'RC_SHIP_VENDOR', {1: ('R', 'RC_SHIP_VENDOR'), 2: ('S', 'MOD\\RC\\MANN_[1-6].chv')}),
            hent('LOCKPICK', 'RC_CANNONBALL', {2: ('S', 'MOD\\RC\\CANNONBALL.vdf'), 27: PT_BALL, 30: PRICE_BALL}),
            hent('LOCKPICK', 'RC_CREW', {2: ('S', 'MOD\\RC\\CREW_CONTRACT.vdf'), 27: PT_CREW, 30: PRICE_CREW})]
    for n, pt, lo, hi in (('SP_RC_SHIP_01', 0, 0, 0), ('SP_RC_SHIP_02', PT_BALL, 3, 8), ('SP_RC_SHIP_03', PT_CREW, 2, 5)):
        objs.append(hent('SP_101', n, {1: SHOP, 2: pt, 3: 100, 4: 15 if pt else 10, 5: lo, 6: hi}))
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
    for o in objs[1:]:
        o['vals'] = [(s_(v[1]) if v[0] == 'S' else r_(v[1]) if v[0] == 'R' else [r_(x) for x in v[1]]) if isinstance(v, tuple) else v for v in o['vals']]
    # content flag 1 (as TwoWorlds.par), so the campaign uses this par when it fills shops
    par = parfmt.build(dict(h=(0, 1), guid=b"RCVENDR\x08tw2mod1\x00", pool=bytes(pool), counts=(len(objs), len(objs), 0), objs=objs, tail=hale, tailz=0))
    assert parfmt.build(parfmt.parse_full(par)) == par
    return par


def _ball(vdf):
    mg, r = load(vdf)

    def w(l):
        for x in l:
            if x[0] != 'N': continue
            P = {p[2]: p for p in x[2] if p[0] == 'P'}
            if b'Vertexes' in P:
                n = struct.unpack('<i', P[b'NumVertexes'][3][:4])[0]; V = np.frombuffer(P[b'Vertexes'][3], np.uint8).reshape(n, -1).copy()
                V[:, :12] = (V[:, :12].copy().view(np.float32) * 3).view(np.uint8); P[b'Vertexes'][3] = V.tobytes()
            w(x[2])
    w(r); return dump(mg, r)


def _mark(im, text, data_dir):
    im = im.copy(); d = ImageDraw.Draw(im); (sx, sy), (fx, fy) = MARKS[text]
    d.bitmap((8 + sx, sy), Image.open(os.path.join(data_dir, 'static', 'count_%s_stroke.png' % text)), fill=(0, 0, 0, 255))
    d.bitmap((8 + fx, fy), Image.open(os.path.join(data_dir, 'static', 'count_%s_fill.png' % text)), fill=(255, 255, 255, 255))
    return im


def _icons(ship_icon, boarding, data_dir):
    ik = Image.open(io.BytesIO(ship_icon)).convert('RGBA').crop((0, 0, 256, 256))       # RC's cannonball cell
    bo = Image.open(io.BytesIO(boarding)).convert('RGBA')                                  # RC's skull with hat, diamond around (47, 209)
    cx, cy, r = 47, 209, 41
    im = bo.crop((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2)).copy(); px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            if abs(x - (r + 2)) + abs(y - (r + 2)) > r + 1: px[x, y] = (0, 0, 0, 0)
    im = im.resize((256, 256), Image.LANCZOS)
    return save_dxt5(_mark(ik, 'x100', data_dir)), save_dxt5(_mark(im, 'x5', data_dir))


def make(par_base, lan_header, rc_ball_vdf, rc_cannon_dds, rc_cannon_bump_dds, rc_ship_icon, rc_boarding, data_dir):
    """lan_header = any of the mod's .lan files (version and tail are copied). Returns [(path, bytes)] in the pack's order."""
    ball = _ball(rc_ball_vdf)
    IK, IM = _icons(rc_ship_icon, rc_boarding, data_dir)
    ver, _, tail = lanfmt.parse(lan_header)
    lan = lanfmt.build(ver, [('RC_SHIP_VENDOR', 'Shipwright'), ('RC_CANNONBALL', 'Cannonballs (x100)'), ('RC_CREW', 'Crew Contract (x5)')], tail)
    return [('Parameters\\ZZ_RCVendor.par', _par(par_base)), ('Models\\MOD\\RC\\CREW_CONTRACT.vdf', ball),
            ('Textures\\INV\\MODELS\\MOD\\RC\\CANNONBALL.dds', IK), ('Textures\\INV\\MODELS\\MOD\\RC\\CREW_CONTRACT.dds', IM),
            ('Language\\GAME_DATA_RCVENDOR.lan', lan), ('Models\\MOD\\RC\\CANNONBALL.vdf', ball),
            ('Textures\\CANNON_02.DDS', rc_cannon_dds), ('Textures\\CANNON_02_BUMP.DDS', rc_cannon_bump_dds)]
