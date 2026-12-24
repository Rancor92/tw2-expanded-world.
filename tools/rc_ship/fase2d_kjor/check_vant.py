"""Kontroll av RC_SKONNERT_11 mot 06, lest tilbake fra de ferdige wd-filene:
 - .phs byte-lik 06; .chv: samme noder i samme rekkefølge, og bare punktene i de fire undervant-delene (SHROUD_01/03) er endret
 - endene (laveste punkt per krok) i 11 ligger der vant_fit.py regnet (avvik < 0,05)
 - den løse tauløkka ved roret (WHEEL_01_RopeB_skn) og alle taustativ (RACK_*) er tatt ut, ingenting annet
 - seilduken (FLAT1 i de fire seildelene) er tosidig: originalen urørt + en kopi med motsatt normal og motsatt vinding
usage: check_vant.py <06.wd> <11.wd> <vant_korr.json>"""
import sys, os, struct, json, numpy as np
sys.path.insert(0, '/home/claude/twx')
from twx import wd
from twx.tree import load
A, B, K = sys.argv[1:4]
AM = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float); O = np.array([1.6, -152.0, 28.5])
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('PASS' if ok else 'FAIL', n, info)
def files(p):
    a = wd.Archive(p); return {n.split('\\')[-1].replace('_06', '_X').replace('_11', '_X'): a.read(n) for n in a.names()}
fa, fb = files(A), files(B)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '2b'))
import phs as phsmod
pa, pb = fa['RC_SKONNERT_X.phs'], fb['RC_SKONNERT_X.phs']
(ha, sa), (hb, sb) = phsmod.read(pa), phsmod.read(pb)
rec = lambda d, s_: d[s_['off']:s_['off'] + 76 + 4 * phsmod.DIMS[s_['type']]]
ra, rb = [rec(pa, x) for x in sa], [rec(pa if False else pb, x) for x in sb]
borte = [i for i, r in enumerate(ra) if r not in rb]
# pumpa: former med sentrum innenfor pumpas omriss i .phs-rammen (PUMP_01 sitter ved cfg (-12.5, 31.9))
check('.phs: 11 er 06 uten pumpas former (samme rekkefølge, resten byte-likt)', rb == [r for i, r in enumerate(ra) if i not in borte] and 0 < len(borte) <= 8
      and ha['mass'] == hb['mass'] and pa[ha['end']:] == pb[hb['end']:], '%d -> %d former, %d borte: sentre %s' % (len(sa), len(sb), len(borte),
      [tuple(round(v, 1) for v in sa[i]['pos']) for i in borte]))
def meshes(chv):
    out = []
    def walk(items):
        for x in items:
            if x[0] != 'N': continue
            P = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
            if b'Vertexes' in P:
                n = struct.unpack('<i', P[b'NumVertexes'][:4])[0]
                V = np.frombuffer(P[b'Vertexes'], np.uint8).reshape(n, -1)
                out.append((P.get(b'Name', b'').split(b'\0')[0].decode('latin1'), V, P[b'Faces']))
            walk(x[2])
    walk(load(chv)[1]); return out
ma, mb = meshes(fa['RC_SKONNERT_X.chv']), meshes(fb['RC_SKONNERT_X.chv'])
gone = [m for m in ma if m[0] == 'WHEEL_01_RopeB_skn']
check('tauløkka ved roret finnes i 06 og er tatt ut i 11', len(gone) == 1 and not any(m[0] == 'WHEEL_01_RopeB_skn' for m in mb), '%d punkter' % (len(gone[0][1]) if gone else 0))
racks = [m for m in ma if m[0].startswith('RACK_')]
check('taustativene (RACK_*) finnes i 06 og er tatt ut i 11', racks and not any(m[0].startswith('RACK_') for m in mb), '%d noder, %d punkter' % (len(racks), sum(len(m[1]) for m in racks)))
for pref, navn in (('MAST_HOLDER_', 'nagleskinna rundt fremre mast'), ('PUMP_', 'pumpa')):
    g = [m for m in ma if m[0].startswith(pref)]
    check('%s (%s*) finnes i 06 og er tatt ut i 11' % (navn, pref), g and not any(m[0].startswith(pref) for m in mb), '%d noder, %d punkter' % (len(g), sum(len(m[1]) for m in g)))
ma = [m for m in ma if m[0] != 'WHEEL_01_RopeB_skn' and not m[0].startswith(('RACK_', 'MAST_HOLDER_', 'PUMP_'))]
check('ellers samme mesh-noder og navn i samme rekkefølge', [m[0] for m in ma] == [m[0] for m in mb], '%d' % len(mb))
SEIL = ('SQSAIL_01_FLAT1', 'SQSAIL_02_FLAT1', 'SAIL_01_A_FLAT1', 'SAIL_01_FLAT1')
def dec(b): return (b[:, [2, 1, 0]].astype(np.float64) - 127.5) / 127.5
ok2 = True; nseil = 0
for a, b in zip(ma, mb):
    if a[0] not in SEIL: continue
    nseil += 1; n = len(a[1]); I = np.frombuffer(a[2], np.uint16).reshape(-1, 3); J = np.frombuffer(b[2], np.uint16).reshape(-1, 3)
    ok2 &= len(b[1]) == 2 * n and np.array_equal(b[1][:n], a[1]) and np.array_equal(b[1][n:, :28], a[1][:, :28]) and np.array_equal(b[1][n:, 32:], a[1][:, 32:])
    ok2 &= np.abs(dec(b[1][n:, 28:32]) + dec(a[1][:, 28:32])).max() < 0.02
    ok2 &= len(J) == 2 * len(I) and np.array_equal(J[:len(I)], I) and np.array_equal(J[len(I):], I[:, [0, 2, 1]] + n)
check('seilduk tosidig: originalen urørt + kopi med motsatt normal og motsatt vinding', ok2 and nseil == 7, '%d noder' % nseil)
changed = [a[0] for a, b in zip(ma, mb) if a[0] not in SEIL and (not np.array_equal(a[1], b[1]) or a[2] != b[2])]
check('ellers bare undervantenes punkter endret', changed and all(c.startswith(('SHROUD_01_', 'SHROUD_03_')) for c in changed), '%d noder: %s' % (len(changed), sorted(set(changed))))
check('trekanter uendret utenom seilduken', all(a[2] == b[2] for a, b in zip(ma, mb) if a[0] not in SEIL))
# endene: laveste punkt per krok per del, i cfg
def ends(mlist, pref):
    out = []
    for nm, V, _ in mlist:
        if not nm.startswith(pref): continue
        p = V[:, :12].copy().view(np.float32).reshape(-1, 3).astype(np.float64) @ AM + O
        out.append(p)
    return out
kor = json.load(open(K))['korr']
for pref in ('SHROUD_01_', 'SHROUD_03_'):
    ea, eb = ends(ma, pref), ends(mb, pref)
    # forvent: hvert punkt i 11 = pivot + R (p06 - pivot) + dz for den siden punktet hører til
    worst = 0
    for pa, pb in zip(ea, eb):
        for vid, k in kor.items():
            pv = np.array(k['pivot']); R = np.array(k['R']); d = np.array([0, 0, k['dz']])
            pred = (pa - pv) @ R.T + pv + d
            e = np.abs(pred - pb).max(1)
            if np.median(e) < 0.05: worst = max(worst, e.max()); break
        else: worst = np.inf
    check('%s: hvert punkt i 11 = 06 dreid/skjøvet som vant_korr.json' % pref.rstrip('_'), worst < 0.05, 'maks avvik %.4f' % worst)
print('resultat: %d/%d PASS' % (sum(res), len(res)))
if not all(res): sys.exit('STOPP')
