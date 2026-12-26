"""ZZ_RCPirat_1.wd: pirat med muskett. Bygger på TW2s egen bueskytende banditt (BANDIT_05_V), muskettens klasse fra ZZ_RCMusket.wd og RCs musketbevegelser.
HUMAN_RC_MUSKET.act arver alt fra spillets HUMAN.act (baseFilename) og bytter bare ut bue- og armbrøsttilstandene. Krever ZZ_RCMusket.wd (muskett, kuler, lyd) og ZZ_RCSkonnert_6.wd (MANN_1-6).
usage: make_pirat.py <ZZ_RCMusket.wd> <TwoWorlds.par> <HUMAN.act (Update20)> <HERO.act (med FIGHT7)> <RCs HUMAN.act> <RCs MOCAP/RAVENSCRY/MUSKET> <SM_HUMAN_NEW.smt> <ut.wd>"""
import sys, os, re, struct, copy, tempfile, numpy as np
HER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = ['/home/claude/twx', os.path.join(HER, '..', 'rc_ship', 'mannskap'), '/home/claude/tw2-expanded-world._/twx']
from twx import wd, parfmt; from twx.tree import load, dump
import fk
MUS, PAR, HUM, HERO, RCH, MOC, SM, OUT = sys.argv[1:9]; assert not os.path.exists(OUT)
M = 'MOD\\RC\\PIRAT\\'; rd = lambda p: open(p, 'rb').read(); tx = lambda p: rd(p).decode('latin1').replace('\r\n', '\n')
# ---- animasjoner ----
N = {n: rd(os.path.join(MOC, n + '.chm')) for n in ('MUSKET_SHOOT', 'MUSKET_TIGHTENED_1', 'MUSKET_SHOOT_1_R', 'N_MUSKET_WALK', 'N_MUSKET_RUN')}
def hvile():
    """MUSKET_KLAR: RC-filene vi har mangler hvilestillingen med muskett. Lages av siktbildet 0 i MUSKET_SHOOT_1_R (klar stilling) + pusten fra RCs siktløkke (små dreininger, 130 bilder)."""
    K, T = fk.ani(os.path.join(MOC, 'MUSKET_SHOOT_1_R.chm')), fk.ani(os.path.join(MOC, 'MUSKET_TIGHTENED_1.chm')); mg, r = load(N['MUSKET_SHOOT_1_R']); st = [0.0]
    def mul(a, b): x, y, z, w = a; X, Y, Z, W_ = b; return np.array([w*X + x*W_ + y*Z - z*Y, w*Y - x*Z + y*W_ + z*X, w*Z + x*Y - y*X + z*W_, w*W_ - x*X - y*Y - z*Z])
    nrm = lambda q: q / np.linalg.norm(q); inv = lambda q: q * np.array([-1, -1, -1, 1])
    def w(it):
        for x in it:
            if x[0] != 'N': continue
            P = {p[2]: p for p in x[2] if p[0] == 'P'}
            if b'Name' in P:
                n = P[b'Name'][3].split(b'\0')[0].decode()
                for c in x[2]:
                    if c[0] == 'N' and c[1] == 0xffffff01:
                        Q = {p[2]: p for p in c[2]}
                        if b'FramedataROT' not in Q: continue
                        q0 = nrm(fk.samp(K[n]['ROT'], 0)); t = T.get(n, {}); ny = []; f0 = None
                        for f in range(0, 131, 5):
                            q = q0
                            if 'ROT' in t and len(t['ROT'][0]) > 1 and n not in ('Hips',):
                                a, b = nrm(fk.samp(t['ROT'], 0)), nrm(fk.samp(t['ROT'], f % 130)); q = nrm(mul(mul(b, inv(a)), q0)); q = q if q @ q0 > 0 else -q; st[0] = max(st[0], 2 * np.degrees(np.arccos(min(1, abs(q @ q0)))))
                            ny.append(struct.pack('<I4f', f, *q))
                        Q[b'FramedataROT'][3] = b''.join(ny); Q[b'FramedataRNM'][3] = struct.pack('<I', len(ny))
                        tr = fk.samp(K[n]['TRN'], 0); Q[b'FramedataTRN'][3] = struct.pack('<I4f', 0, *tr); Q[b'FramedataTNM'][3] = struct.pack('<I', 1)
            w(x[2])
    w(r); print('hvile: største pustutslag %.1f grader' % st[0]); return dump(mg, r)
N['MUSKET_KLAR'] = hvile()
# ---- handlingene ----
act = lambda s: {m[1]: m[0] for m in re.finditer(r'    <ACTION stateNodeId="([^"]*)".*?</ACTION>\n', s, re.S)}
hs = tx(HUM); U, H, R = act(hs), act(tx(HERO)), act(tx(RCH)); ids = set(re.findall(r'<STATE id="\d+" textid="([^"]*)"', tx(SM)))
def lenker(k, nullstill):
    l = re.findall(r'        <LINK [^>]*/>\n', U[k])
    return ''.join(re.sub(r' (startFrame|redSpot|greenSpot)="[^"]*"', '', x) if nullstill else x for x in l)
def hode(k, fil, L, a, b, **kw):
    h = re.match(r'    <ACTION [^>]*>\n', U[k])[0]; at = dict(re.findall(r'(\w+)="([^"]*)"', h)); at.update(file=M + fil + '.chm', date='2014-03-14 12:37:31', length='%.2f' % L, start='-0.00'); at['from'] = '%.2f' % a; at['to'] = '%.2f' % b; at.update(kw)
    return '    <ACTION ' + ' '.join('%s="%s"' % x for x in at.items()) + '>\n'
MULT = '        <VELOCITYMUL min="%.2f" threshold="0.40" max="%.2f" />\n'; HOT = '        <HOTSPOT from="%.2f" to="%.2f" type="%s"%s />\n'; SLUTT = '    </ACTION>\n'
def enkel(k, fil, L, a, b, br, ekstra='', v=1.0): return hode(k, fil, L, a, b) + MULT % (v, v) + HOT % (*br, 'HST_BREAKABLE', '') + ekstra + lenker(k, 1) + ('        <SCALLERS head="1" />\n' if 'SCALLERS' in U[k] else '') + SLUTT
def gang(k, rk, fil, L, bak=False):
    r = R[rk]; at = dict(re.findall(r'(\w+)="([^"]*)"', re.match(r'    <ACTION [^>]*>\n', r)[0])); kw = {'linearSpeedZ': at['linearSpeedZ'], 'mask': at['mask']}
    if bak: kw['dir'] = '-1'
    hot = re.findall(r'        <HOTSPOT [^>]*/>\n', r); hot += [HOT % (0, L, 'HST_BREAKABLE', '')] * (7 - len(hot))          # TW2s egne lenker peker på punkt 0-4
    return hode(k, fil, L, 0, L, **kw) + '        <MOVEINFLUENCE z="%s" />\n' % ('-1' if bak else '1') + MULT % (.8, 1.2) + ''.join(hot) + lenker(k, 1) + '        <SCALLERS head="1" />\n' + ''.join(re.findall(r'        <FRAMES? [^>]*/>\n', r)) + SLUTT
def fra_helt(k, hk):                                       # DLC-ens armbrøstbevegelser (samme grep, våpenet i høyre hånd) med tilstandens egne lenker
    h = H[hk]; body = re.sub(r'        <LINK [^>]*/>\n', '', h).replace('stateNodeId="%s"' % hk, 'stateNodeId="%s"' % k).replace(' linkedVelOrient="1"', ''); i = body.index('        <FRAMES') if '<FRAMES' in body else body.index(SLUTT)
    return body[:i] + (lenker(k, 1) if k != 'x' else '') + body[i:]
O = {}
for n in '57':
    f = 'SM_STATE_Fight%s' % n; g = 'STATE_Fight%s' % n
    O[f + 'Idle'] = enkel(f + 'Idle', 'MUSKET_KLAR', 130, 0, 130, (0, 130))
    O[f + 'Tighten'] = enkel(f + 'Tighten', 'MUSKET_SHOOT', 45, 0, 11, (9, 11), HOT % (3, 5, 'HST_ACTION', ' bone="RightHand2"'))
    O[f + 'Tightened'] = enkel(f + 'Tightened', 'MUSKET_TIGHTENED_1', 130, 0, 130, (0, 130))
    O[f + 'Shoot'] = enkel(f + 'Shoot', 'MUSKET_SHOOT_1_R', 130, 19, 130, (124, 130))
    O[f + 'Walk'] = gang(f + 'Walk', 'STATE_Strike2_Walk', 'N_MUSKET_WALK', 65); O[f + 'WalkBack'] = gang(f + 'WalkBack', 'STATE_Strike2_Walk', 'N_MUSKET_WALK', 65, True)
    O[f + 'Run'] = gang(f + 'Run', 'STATE_Strike2_Run', 'N_MUSKET_RUN', 22)
    O['STATE_Block' + n] = enkel('STATE_Block' + n, 'MUSKET_KLAR', 130, 0, 130, (0, 130))
    for d in ('Left', 'Right'): O[f + 'Walk' + d] = fra_helt(f + 'Walk' + d, 'STATE_Fight7Tightened_Walk' + d)
    for d in ('Walk', 'WalkBack', 'WalkLeft', 'WalkRight'): O[g + 'Tightened_' + d] = fra_helt(g + 'Tightened_' + d, 'STATE_Fight7Tightened_' + d)
    O[g + '_JumpBack'] = fra_helt(g + '_JumpBack', 'STATE_Fight7_JumpBack')
    a = H['SM_STATE_Arming7'].replace('SM_STATE_Arming7', 'SM_STATE_Arming' + n); O['SM_STATE_Arming' + n] = a
top = re.search(r'.*?(?=    <ACTION )', hs, re.S)[0]; top = re.sub(r'textid="ACT_SET_HUMAN"', 'textid="ACT_SET_HUMAN_GUARD" baseFilename="HUMAN.act"', top)
xml = top + ''.join(O.values()) + '</SCRIPT>\n'
# spillet har faste navnelister (0x7c7bee og 0x7c8ba1). Et sett med hodevridning (SCALLER) og ukjent navn krasjer i 0x7c26a5 (26.12 kl. 17:20)
LISTE = {'ACT_SET_HERO', 'ACT_SET_HUMAN', 'ACT_SET_ORC_ASSASIN', 'ACT_SET_HUMAN_FEMALE', 'ACT_SET_HUMAN_GUARD', 'ACT_SET_HUMAN_STATUE'}
assert re.search(r'<SCRIPT [^>]*?textid="([^"]*)"', xml)[1] in LISTE
import xml.dom.minidom as X; X.parseString(xml.encode('latin1'))
assert set(O) <= set(U) and set(O) <= ids and len(O) == 32, len(O)
assert all(s in U or s in O for s in re.findall(r'srcTextId="([^"]*)"', xml)) and 'linkedVelOrient' not in xml
ln = {k: len(re.findall('<LINK', v)) for k, v in O.items()}; assert all(ln[k] == U[k].count('<LINK') for k in O if 'Arming' not in k)
print('tilstander byttet', len(O))
# ---- klassene ----
a = wd.Archive(MUS); mus = parfmt.parse_full([a.read(n) for n in a.names() if n.lower().endswith('.par')][0]); base = parfmt.parse_full(rd(PAR))
def hent(p, n, ny, over):
    o = copy.deepcopy([x for x in p['objs'] if x['name'] == n][0]); o['name'] = ny; nav = lambda v: None if v is None or v <= 0 else p['objs'][v]['name'] if v < len(p['objs']) else p['tail'][v - len(p['objs'])]
    o['vals'] = [over[i] if i in over else ('S', parfmt.pstr(p['pool'], v)) if t == 5 else ('R', nav(v)) if t == 4 else ('RA', [nav(x) for x in v]) if t == 11 and v is not None else v for i, (t, v) in enumerate(zip(o['types'], o['vals']))]
    o['reuse'] = 0; return o
nul = copy.deepcopy([x for x in mus['objs'] if x['name'].startswith('--NULL--')][0]); nul['name'] = '--NULL--extRC_Pirat'
W = 'WP_BOW_01-WP_MUSKET_01'; Q = 'AR_QUIVER_36-AR_BULLETS_01'
objs = [nul, hent(mus, W, 'WP_RC_PIRATMUSKETT', {56: 100, 57: 100, 29: 8})]      # skade 100 som alle buer fiender bruker (spillerens muskett har 2200)
F = {2: ('S', 'MOD\\RC\\MANN_[1-6].chv'), 18: ('R', 'WP_RC_PIRATMUSKETT'), 21: ('R', Q), 45: ('S', 'HUMAN_RC_MUSKET.act'), 1: ('R', None)}
objs += [hent(base, 'BANDIT_05_V', 'RC_PIRAT_MUSKETT_01', {**F, 27: 400}), hent(base, 'BANDIT_05_V', 'RC_PIRAT_MUSKETT_02', {**F, 25: 40, 26: 24140, 27: 804, 28: 1029})]      # 01: skade 400 (før 36: 27 per kule før rustning); mot helten styres skaden av exe-en (fiende.c c_pirat). 02: tallene til PotFFs SEAGUY_01 (nivå 40)
assert all(x['vals'][23] == 20 for x in objs[2:])          # part 20 = bandittene, fiendtlig mot helten
for x in objs[2:]: x['types'] = objs[2]['types']
def bygg(objs):
    lok = {q['name']: i for i, q in enumerate(objs)}; hale = []; pool = bytearray(b'\0')
    def s(v):
        if v is None: return -1
        b = v.encode('latin1') + b'\0'; k = pool.find(b)
        if k >= 0 and (k == 0 or pool[k - 1] == 0): return k
        k = len(pool); pool.extend(b); return k
    def r(n):
        if n is None: return 0
        if n in lok: return lok[n]
        if n not in hale: hale.append(n)
        return len(objs) + hale.index(n)
    for o in objs[1:]: o['vals'] = [(s(v[1]) if v[0] == 'S' else r(v[1]) if v[0] == 'R' else [r(x) for x in v[1]]) if isinstance(v, tuple) else v for v in o['vals']]
    p = parfmt.build(dict(h=(0, 8), guid=b'RCPIRAT\x01tw2mod1\x00', pool=bytes(pool), counts=(len(objs), len(objs), 0), objs=objs, tail=hale, tailz=0)); assert parfmt.build(parfmt.parse_full(p)) == p; return p, hale
par, hale = bygg(objs); finnes = {x['name'] for x in base['objs']} | {x['name'] for x in mus['objs']}; print('referanser utenfor pakka', len(hale)); print('må finnes i DLC-ene:', [h for h in hale if h not in finnes])
chk = parfmt.parse_full(par)
for o in chk['objs'][1:]: print(o['name'], [parfmt.pstr(chk['pool'], v) for t, v in zip(o['types'], o['vals']) if t == 5 and v > 0])
# ---- navn ----
import lanfmt
ver, it, hal = lanfmt.parse(a.read('Language\\GAME_DATA_RCMUSKET.lan'))
lan = lanfmt.build(ver, [('RC_PIRAT_MUSKETT_01', 'Pirate Musketeer'), ('RC_PIRAT_MUSKETT_02', 'Pirate Musketeer'), ('WP_RC_PIRATMUSKETT', 'Pirate Musket')], hal)
files = [('Parameters\\ZZ_RCPirat.par', par), ('ActionSets\\HUMAN_RC_MUSKET.act', xml.replace('\n', '\r\n').encode('latin1')), ('Language\\GAME_DATA_RCPIRAT.lan', lan)] + [('Models\\' + M + n + '.chm', b) for n, b in N.items()]
wd.pack(files, OUT); print(OUT, os.path.getsize(OUT), [(n, len(x)) for n, x in files])
