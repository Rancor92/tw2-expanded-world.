"""Vantkorreksjon for RC_SKONNERT_11 (build_var.py ... vant).

Problem (målt i den statiske sammensettingen, samme plassering som build_var/meshkilde): de nederste endene (jomfruer og kroker)
på undervantene treffer ikke vantbenkene. SHROUD_03 (fremre mast) slutter inntil skrogsiden, ved benkens indre kant; SHROUD_01
(aktre mast) slutter 3-5 over benken, og rekka går skjevt. Ingen av 48 rotasjonstolkninger (6 rekkefølger x 8 fortegn, med og
uten speiling) gir mer enn 12/16 ender på benkene, så avviket forklares ikke av konvensjonen.

Retting: hvert vantsett flyttes som et stivt legeme: dreies rundt sitt eget feste i masta (cfg-translasjonen fra Ship_11_2.cfg)
og kan i tillegg skyves loddrett langs masta (toppen blir sittende i mastas akse). Endene lander da midt på benken (midt mellom
indre og ytre kant). Rene rotasjoner er ikke nok: de aktre endene ligger allerede nær det laveste punktet på kula rundt festet.
Tilpasses for styrbord (id 12 og 14) med minste kvadraters metode; babord (11 og 13) får speilbildet. Ingenting annet flyttes.
Krav: alle 16 ender innenfor benkens omriss (sett ovenfra) og innenfor den midterste 80 % av bredden, og hver ende høyst 1,0
over / 2,5 under benkens overside (jomfruens kjetting går ned i benken, men ingen ende skal sveve).
usage: vant_fit.py <rc_ship_2a dir> <ut.json>"""
import sys, os, json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import Delaunay
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'fase3_dekk'))
import meshkilde as mk
W, OUT = sys.argv[1:3]
rows = {r[1]: r for r in mk.rows}
PAR = {'12': '174', '11': '175', '14': '176', '13': '177'}           # vant-id -> vantbenk-id (samme side)
orig = mk.frame
mk.frame = lambda r: np.eye(4) if r[1] in PAR or r[1] in PAR.values() else orig(r)
loc = {}
for d, n, V, F, rid in mk.parts(W):
    k = rid.split(':')[0]
    if k in PAR or k in PAR.values(): loc.setdefault(k, []).append(V + mk.O)
mk.frame = orig
loc = {k: np.vstack(v) for k, v in loc.items()}
F = {k: orig(rows[k]) for k in loc}
cfg = lambda k, L: L @ F[k][:3, :3].T + F[k][:3, 3]
def hooks_local(L):
    """nederste punkt per krok (gruppert langs y i modellrom), som indekser i L"""
    lo = L[:, 2].min(); idx = np.where(L[:, 2] < lo + 4)[0]; idx = idx[np.argsort(L[idx, 1])]
    groups = [[idx[0]]]
    for i in idx[1:]:
        (groups[-1].append(i) if L[i, 1] - L[groups[-1][-1], 1] <= 3 else groups.append([i]))
    return [g[int(np.argmin(L[g, 2]))] for g in groups]
class Shelf:
    def __init__(s, k):
        L = loc[k]; s.k = k
        s.F3 = F[k][:3, :3]; s.t = F[k][:3, 3]
        s.sc = np.cbrt(abs(np.linalg.det(s.F3)))
        # benkens egne akser i modellrom: lengde = lengste vannrette akse, bredde = den andre
        ext = L.max(0) - L.min(0); la = 0 if ext[0] > ext[1] else 1; wa = 1 - la
        s.la, s.wa = la, wa
        s.lmin, s.lmax = L[:, la].min(), L[:, la].max()
        s.wmin, s.wmax = L[:, wa].min(), L[:, wa].max()
        s.ztop = L[:, 2].max()
        C = cfg(k, L); s.C = C; s.tri = Delaunay(C[:, :2])
    def to_local(s, p): return np.linalg.solve(s.F3, p - s.t)
def solve(vk):
    sk = Shelf(PAR[vk]); L = loc[vk]; hk = hooks_local(L); P = cfg(vk, L[hk]); piv = F[vk][:3, 3]
    # bredde: midt mellom benkens indre kant (mot skroget) og ytre kant
    wmid = (sk.wmin + sk.wmax) / 2
    def rot(a):
        th = np.linalg.norm(a)
        if th < 1e-12: return np.eye(3)
        k = a / th; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K
    def res(x):
        R = rot(x[:3]); dz = np.array([0, 0, x[3]]); out = []
        for p in P:
            q = sk.to_local(piv + R @ (p - piv) + dz)
            out += [(q[sk.wa] - wmid) * sk.sc, ((q[2] - sk.ztop) * sk.sc + 0.75) * 2,
                    max(0, sk.lmin + 4 / sk.sc - q[sk.la]) * sk.sc * 3, max(0, q[sk.la] - (sk.lmax - 4 / sk.sc)) * sk.sc * 3]
        return out
    r = least_squares(res, np.zeros(4))
    return rot(r.x[:3]), piv, r.x[3]
S = np.diag([-1.0, 1, 1])
korr = {}
for vk, mvk in (('12', '11'), ('14', '13')):
    R, piv, dz = solve(vk)
    korr[vk] = dict(R=R.tolist(), pivot=piv.tolist(), dz=float(dz), grader=float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))))
    korr[mvk] = dict(R=(S @ R @ S).tolist(), pivot=F[mvk][:3, 3].tolist(), dz=float(dz), grader=korr[vk]['grader'])
# kontroll for alle fire, også speilbildene
ok_all = True; rapport = []
for vk in ('11', '12', '13', '14'):
    sk = Shelf(PAR[vk]); L = loc[vk]; hk = hooks_local(L); R = np.array(korr[vk]['R']); piv = np.array(korr[vk]['pivot'])
    assert np.allclose(piv, F[vk][:3, 3])
    D = np.array([0, 0, korr[vk]['dz']])
    for when, RR, DD in (('før', np.eye(3), 0 * D), ('etter', R, D)):
        for p in cfg(vk, L[hk]):
            q = piv + RR @ (p - piv) + DD; ql = sk.to_local(q)
            inside = sk.tri.find_simplex([q[:2]])[0] >= 0 and sk.lmin <= ql[sk.la] <= sk.lmax
            dz = (ql[2] - sk.ztop) * sk.sc; dw = (ql[sk.wa] - (sk.wmin + sk.wmax) / 2) * sk.sc
            wfrac = abs(ql[sk.wa] - (sk.wmin + sk.wmax) / 2) / ((sk.wmax - sk.wmin) / 2)
            good = inside and -2.5 <= dz <= 1.0 and wfrac <= 0.8
            if when == 'etter': ok_all &= good
            rapport.append('%s vant %s krok cfg (%6.1f %7.1f %5.1f)  over benken %+5.1f  fra benkens midtlinje %+5.1f  %s' %
                           (when, vk, q[0], q[1], q[2], dz, dw, 'PÅ' if good else ('innenfor, feil høyde' if inside else 'UTENFOR')))
    # toppen (festet i masta) skal ikke flytte seg
    top = L[np.argmax(L[:, 2])]; tp = cfg(vk, top[None])[0]; tp2 = piv + R @ (tp - piv) + D
    rapport.append('   vant %s: dreid %.2f grader rundt festet (%.1f %.1f %.1f), skjøvet %+.2f langs masta; toppunktet flyttet vannrett %.2f' % (vk, korr[vk]['grader'], *piv, korr[vk]['dz'], np.linalg.norm((tp2 - tp)[:2])))
print('\n'.join(rapport))
print('ALLE 16 PÅ BENKEN' if ok_all else 'STOPP: ikke alle ender på benken')
json.dump(dict(korr=korr, ok=bool(ok_all)), open(OUT, 'w'), indent=1)
if not ok_all: sys.exit(1)
