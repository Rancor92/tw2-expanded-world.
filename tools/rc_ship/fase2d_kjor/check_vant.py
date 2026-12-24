"""Kontroll av RC_SKONNERT_11 mot 06, lest tilbake fra de ferdige wd-filene:
 - .phs byte-lik 06; .chv: samme noder i samme rekkefølge, og bare punktene i de fire undervant-delene (SHROUD_01/03) er endret
 - endene (laveste punkt per krok) i 11 ligger der vant_fit.py regnet (avvik < 0,05)
 - den løse tauløkka ved roret (WHEEL_01_RopeB_skn) er den eneste noden som er tatt ut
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
check('.phs byte-lik 06', fa['RC_SKONNERT_X.phs'] == fb['RC_SKONNERT_X.phs'])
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
ma = [m for m in ma if m[0] != 'WHEEL_01_RopeB_skn']
check('ellers samme mesh-noder og navn i samme rekkefølge', [m[0] for m in ma] == [m[0] for m in mb], '%d' % len(mb))
changed = [a[0] for a, b in zip(ma, mb) if not np.array_equal(a[1], b[1]) or a[2] != b[2]]
check('bare undervantenes punkter endret', changed and all(c.startswith(('SHROUD_01_', 'SHROUD_03_')) for c in changed), '%d noder: %s' % (len(changed), sorted(set(changed))))
check('trekanter uendret overalt', all(a[2] == b[2] for a, b in zip(ma, mb)))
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
