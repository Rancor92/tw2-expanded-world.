"""Statiske kontroller av RC_SKONNERT_06 (test9zv_skall.wd) mot RC_SKONNERT_02 (test9zy_varianter.wd). Leser bare de
ferdige wd-filene. Tyngdepunkt/treghet: PhysX-basert ANTAKELSE (masse fordelt etter formvolum, lik tetthet, skalert til
aktoermassen; .phs har ingen felt for tyngdepunkt eller treghet). Tynne plater maa bekreftes i spill.
usage: check_skall.py <06 wd> <02 wd>"""
import sys, os, struct, hashlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..')); sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
import phsfile
from twx import wd
from twx.tree import load, dump
W06, W02 = sys.argv[1:3]
res = []
def check(n, ok, info=''): res.append(ok); print('%s %s %s' % ('PASS' if ok else 'FAIL', n, info))
def get(p, suf):
    a = wd.Archive(p); n = [x for x in a.names() if x.upper().endswith(suf)]; return a.read(n[0]), a.names()
chv6, names6 = get(W06, 'RC_SKONNERT_06.CHV'); phs6, _ = get(W06, 'RC_SKONNERT_06.PHS')
chv2, _ = get(W02, 'RC_SKONNERT_02.CHV'); phs2, _ = get(W02, 'RC_SKONNERT_02.PHS')
check('wd inneholder bare par + chv + phs for 06', sorted(n.upper() for n in names6) == sorted(['PARAMETERS\\ZZ_RCSKONNERTSKALL.PAR', 'MODELS\\EQ\\RC_SKONNERT_06\\RC_SKONNERT_06.CHV', 'MODELS\\EQ\\RC_SKONNERT_06\\RC_SKONNERT_06.PHS']), str(names6))
check('.chv 06 byte-lik .chv 02', chv6 == chv2, 'sha %s' % hashlib.sha256(chv6).hexdigest()[:16])
t = load(chv6); n2 = []
def walk(items):
    for x in items:
        if x[0] == 'N':
            P = {q[2]: q[3] for q in x[2] if q[0] == 'P'}
            if b'Type' in P and struct.unpack('<i', P[b'Type'][:4])[0] == 2: n2.append(1)
            walk(x[2])
walk(t[1])
check('.chv har null Type 2 (Box) noder', len(n2) == 0, str(len(n2)))
check('.chv round-trip byte-likt', dump(*t) == chv6)
p6, p2 = phsfile.read(phs6), phsfile.read(phs2)
check('.phs round-trip byte-likt', phsfile.write(p6) == phs6, 'sha %s' % hashlib.sha256(phs6).hexdigest()[:16])
check('.phs 148 former (28 + 24*5)', len(p6['shapes']) == 148, str(len(p6['shapes'])))
check('de 28 forste formene identiske med 02', p6['shapes'][:28] == p2['shapes'])
check('alle nye former er bokser med identitetsrotasjon', all(s['type'] == 0 and np.allclose(s['rot'], np.eye(3).ravel()) for s in p6['shapes'][28:]))
th = [min(s['dims']) for s in p6['shapes'][28:]]
check('platetykkelse (halv) 0,1', np.allclose(th, 0.1), 'min %.3f maks %.3f' % (min(th), max(th)))
same = all(p6[k] == p2[k] for k in ('mass', 'damp_lin', 'damp_ang', 'sleep_lin', 'sleep_ang', 'solver', 'body', 'pos', 'rot', 'points'))
check('masse, demping, sleep, solver, aktoerposisjon og flytepunkter uendret', same, 'masse %.4f' % p6['mass'])
check('formfeltene one/minus_one/group/flags som 02-malen', all((s['one'], s['minus_one'], s['group'], s['flags']) == (p2['shapes'][0]['one'], p2['shapes'][0]['minus_one'], p2['shapes'][0]['group'], p2['shapes'][0]['flags']) for s in p6['shapes'][28:]))
O = np.array([1.6, -152.0, 28.5]); EXITP = np.array([-1.4, -138.0, 33.5]) - O
def dist_box(p, c, e): return np.linalg.norm(np.maximum(np.abs(p - c) - e, 0))
dmin = min(dist_box(EXITP, np.array(s['pos']), np.array(s['dims'])) for s in p6['shapes'][28:])
check('ingen ny plate innenfor 3 enheter av utgangspunktet', dmin > 3, 'naermeste %.1f' % dmin)
def body(m):
    V = np.array([8 * np.prod(s['dims']) for s in m['shapes']]); ms = m['mass'] * V / V.sum()
    C = np.array([s['pos'] for s in m['shapes']]); com = (ms[:, None] * C).sum(0) / m['mass']; I = np.zeros((3, 3))
    for s, mi in zip(m['shapes'], ms):
        R = np.array(s['rot']).reshape(3, 3); a, b, c = 2 * np.array(s['dims'])
        Iw = R.T @ (mi / 12 * np.diag([b * b + c * c, a * a + c * c, a * a + b * b])) @ R; d = np.array(s['pos']) - com
        I += Iw + mi * (d @ d * np.eye(3) - np.outer(d, d))
    return com, I
c2, I2 = body(p2); c6, I6 = body(p6); dI = 100 * (np.diag(I6) - np.diag(I2)) / np.diag(I2)
check('tyngdepunkt flyttet <= 0,60 (ANTATT, PhysX)', np.linalg.norm(c6 - c2) <= 0.605, 'flytting %s = %.2f' % ((c6 - c2).round(2).tolist(), np.linalg.norm(c6 - c2)))
check('treghet Ixx/Iyy/Izz endret < 1 % (ANTATT, PhysX)', np.all(np.abs(dI) < 1), '%+.2f / %+.2f / %+.2f %%' % tuple(dI))
V2 = sum(8 * np.prod(s['dims']) for s in p2['shapes']); V6 = sum(8 * np.prod(s['dims']) for s in p6['shapes'])
print('INFO formvolum 02 %.0f -> 06 %.0f (+%.1f %%)' % (V2, V6, 100 * (V6 - V2) / V2))
print('RESULTAT', 'ALLE PASS' if all(res) else 'FEIL', '%d/%d' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
