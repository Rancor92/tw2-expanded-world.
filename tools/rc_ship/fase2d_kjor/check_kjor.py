"""Fase 2d: nodvendige kontroller av kjoerbar-pakken (bare det nye)."""
import sys, os, json, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'fase2c_test'), '/home/claude/twx'): sys.path.insert(0, p)
import phsfile, tw2lnd
from twx import wd, parfmt
from twx.tree import load
OUT, MODS = sys.argv[1:3]
J = json.load(open(os.path.join(OUT, 'pakke_kjor.json'))); res = []
def chk(ok, m): res.append(ok); print(('OK    ' if ok else 'AVVIK ') + m)
pkg = {}
for w in J['wd']:
    a = wd.Archive(os.path.join(OUT, w['wd'])); n = a.names()
    for x in n: pkg[x.lower()] = a.read(x)
    chk(sorted(n) == sorted(w['filer']), '%s leses tilbake (%d filer)' % (w['wd'], len(n)))
O = np.array([1.6, -152.0, 28.5]); AM = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
mn, mx = np.array(J['chv']['min']) @ AM + O, np.array(J['chv']['max']) @ AM + O
lo, hi = np.minimum(mn, mx), np.maximum(mn, mx)
A2 = json.load(open(os.path.join(HERE, '..', 'fase2a', 'assemble_2a_level1.json')))
chk(np.allclose(lo, A2['all_min'], atol=0.2) and np.allclose(hi, A2['all_max'], atol=0.2), '.chv tilbake i cfg = kontrollert sammensetting (%s..%s)' % (lo.round(1).tolist(), hi.round(1).tolist()))
_, it = load(pkg['models\\eq\\rc_skonnert_01\\rc_skonnert_01.chv']); root = [x for x in it if x[0] == 'N'][0]
ms = [x for x in root[2] if x[0] == 'N' and any(p[0] == 'P' and p[2] == b'Skinned' for p in x[2])]
ok = all(len({p[2]: p[3] for p in m[2] if p[0] == 'P'}[b'Vertexes']) == 52 * struct.unpack('<i', {p[2]: p[3] for p in m[2] if p[0] == 'P'}[b'NumVertexes'])[0] for m in ms)
sh = set()
for m in ms:
    for c in m[2]:
        if c[0] == 'N':
            for p in c[2]:
                if p[0] == 'P' and p[2] == b'ShaderName': sh.add(p[3].split(b'\0')[0].decode())
tw2sh = {os.path.splitext(n)[0].lower() for n in os.listdir('/home/claude/x/all_Startup/Shaders')}
chk(ok and all(s[:-4].lower() in tw2sh and s.endswith('_hs.efx') for s in sh), '%d meshnoder: 52 B/punkt (skinnet), shadere %s finnes i TW2' % (len(ms), sorted(sh)))
ph = phsfile.read(pkg['models\\eq\\rc_skonnert_01\\rc_skonnert_01.phs'])
chk(len(ph['shapes']) == 28 and len(ph['points']) == 2 and all(abs(p['pos'][2] + 28.5) < 1e-4 for p in ph['points']), '.phs: 28 bokser, 2 flytepunkter paa lokal z -28.5 (= cfg-vannlinje)')
hero = O + np.array([-3, -26, 5]); rud = O + np.array([0, -40, 0])
chk(np.allclose(hero, [-1.4, -178, 33.5]) and -198 < rud[1] < -185, 'heltens plass cfg %s (bak rattet), rorpunkt cfg y %.0f (akter)' % (hero.tolist(), rud[1]))
par = parfmt.parse_full(pkg['parameters\\zz_rcskonnert.par'])
chk(parfmt.pstr(par['pool'], par['objs'][1]['vals'][2]).lower().startswith('eq\\rc_skonnert_01\\rc_skonnert_01.chv?'), 'klasse RC_SKONNERT_01 peker paa den nye modellen')
L = tw2lnd.parse(pkg['levels\\mod\\map_rc_37_b02.lnd']); B = tw2lnd.parse(open('/home/claude/rc_ship_2a/pkg/base_Map_RC_37_B02.lnd', 'rb').read())
chk(L['recs'][:-1] == B['recs'] and L['pre'] == B['pre'] and L['mid'] == B['mid'], 'sektor = oeyas aktive + 1 objekt (RC_SKONNERT_01)')
names = {n.lower() for p in ['ZZ_RCIsland_2.wd', 'ZZ_RCIsland_3.wd', 'ZZ_RCIsland_4.wd', 'ZZ_RCIsland_5.wd', 'ZZ_RCIsland_6.wd', 'ZZ_RCIsland_7_PHXFIX_test.wd', 'ZZ_RCIsland_test.wd', 'ZZ_RCIsland_test2.wd', 'ZZ_RCIsland_test3.wd', 'ZZ_RCIsland_test5_crabs.wd', 'ZZ_RCMusket.wd'] for n in wd.Archive(os.path.join(MODS, p)).names()}
newpaths = [k for k in pkg if k not in names and not k.startswith('textures\\')]
chk(sorted(newpaths) == sorted(['models\\eq\\rc_skonnert_01\\rc_skonnert_01.chv', 'models\\eq\\rc_skonnert_01\\rc_skonnert_01.phs', 'parameters\\zz_rcskonnert.par']), 'nye stier: modell, fysikk, klasse; ellers bare sektoren og RC-teksturer')
chk(all(w['wd'].lower() > 'zz_rcisland_test9_skonnert_3.wd' for w in J['wd']), 'sorterer etter test9_skonnert (sektoren herfra vinner)')
print('AVVIK: %d' % (len(res) - sum(res)))
