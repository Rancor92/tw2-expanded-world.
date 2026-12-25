"""Kontroll av skonnerten med 3 kanoner per side (kanoner runde 2, 25.12) mot den forrige RC_SKONNERT_01 (fe5d37cc…):
 - par og teksturer byte-like
 - .phs: de gamle formene uendret i samme rekkefølge, nye former bare rundt de fire nye kanonene
 - .chv: de gamle mesh-nodene uendret, nye noder = de fire kanonene (samme punktantall som en eksisterende CANNON_01)
usage: check_kanon2.py <gammel ZZ_RCSkonnert_1.wd> <ny ZZ_RCSkonnert_1.wd>"""
import sys, os, struct, numpy as np
sys.path.insert(0, '/home/claude/twx')
from twx import wd
from twx.tree import load
A, B = sys.argv[1:3]
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('PASS' if ok else 'FAIL', n, info)
def files(p):
    a = wd.Archive(p); return {n: a.read(n) for n in a.names()}
fa, fb = files(A), files(B)
check('samme filliste', sorted(fa) == sorted(fb), str(sorted(fb)))
for n in fa:
    if not n.endswith(('.chv', '.phs')): check('byte-lik: ' + n, fa[n] == fb[n])
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '2b'))
import phs as phsmod
pn = [n for n in fa if n.endswith('.phs')][0]; pa, pb = fa[pn], fb[pn]
(ha, sa), (hb, sb) = phsmod.read(pa), phsmod.read(pb)
rec = lambda d, s_: d[s_['off']:s_['off'] + 76 + 4 * phsmod.DIMS[s_['type']]]
ra, rb = [rec(pa, x) for x in sa], [rec(pb, x) for x in sb]
O = np.array([1.6, -152.0, 28.5])
NYE = [(-33.9, 23.5), (-24.7, 78.4), (35.1, 22.9), (25.9, 77.5)]           # cfg x, y for de nye kanonene
ny = sb[len(sa):]
near = all(min(np.hypot(s_['pos'][0] - (x - O[0]), s_['pos'][1] - (y - O[1])) for x, y in NYE) < 16 for s_ in ny) if ny else False
# .phs-rammen = cfg - O med samme akser? sjekk både cfg-O og speilvendt x
near2 = all(min(np.hypot(-s_['pos'][0] - (x - O[0]), s_['pos'][2] - (y - O[1])) for x, y in NYE) < 16 for s_ in ny) if ny else False
check('.phs: de %d gamle formene uendret og først, %d nye former' % (len(sa), len(ny)), rb[:len(ra)] == ra and len(ny) == 20, '')
check('.phs: alle nye former ligger ved de fire nye kanonene', near or near2, 'eks. sentre %s' % [tuple(round(v, 1) for v in s_['pos']) for s_ in ny[:5]])
check('.phs: halen etter formene uendret', pa[ha['end']:] == pb[hb['end']:])
def meshes(chv):
    out = []
    def walk(items):
        for x in items:
            if x[0] != 'N': continue
            P = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
            if b'Vertexes' in P:
                out.append((P.get(b'Name', b'').split(b'\0')[0].decode('latin1'), struct.unpack('<i', P[b'NumVertexes'][:4])[0], P[b'Vertexes'], P[b'Faces']))
            walk(x[2])
    walk(load(chv)[1]); return out
cn = [n for n in fa if n.endswith('.chv')][0]
ma, mb = meshes(fa[cn]), meshes(fb[cn])
gamle = [m for m in mb if m in ma]; nye = [m for m in mb if m not in ma]
kan = [m for m in ma if 'cannon' in m[0].lower() or 'CANNON' in m[0]]
check('.chv: alle %d gamle mesh-noder finnes uendret' % len(ma), all(m in mb for m in ma), '%d -> %d noder' % (len(ma), len(mb)))
check('.chv: 4 nye noder, samme navn/punktantall som en eksisterende kanon', len(nye) == 4 and all(any(m[0] == k[0] and m[1] == k[1] and m[3] == k[3] for k in ma) for m in nye),
      str([(m[0], m[1]) for m in nye]))
print('resultat: %d/%d PASS' % (sum(res), len(res)))
