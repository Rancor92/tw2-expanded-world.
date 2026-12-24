"""Vantkorreksjon for RC_SKONNERT_11 (build_var.py ... vant).

Problem (målt i den statiske sammensettingen, samme plassering som build_var/meshkilde): de nederste endene (jomfruer og kroker)
på undervantene treffer ikke vantbenkene. SHROUD_03 (fremre mast) slutter inntil skrogsiden, ved benkens indre kant; SHROUD_01
(aktre mast) slutter 3-5 over benken, og rekka går skjevt. Ingen av 48 rotasjonstolkninger (6 rekkefølger x 8 fortegn, med og
uten speiling) gir mer enn 12/16 ender på benkene, så avviket forklares ikke av konvensjonen.

Retting: hvert vantsett flyttes som et stivt legeme: dreies rundt sitt eget feste i masta (cfg-translasjonen fra Ship_11_2.cfg)
og kan i tillegg skyves loddrett langs masta (toppen blir sittende i mastas akse). Endene lander da midt på benken (midt mellom
indre og ytre kant). Rene rotasjoner er ikke nok: de aktre endene ligger allerede nær det laveste punktet på kula rundt festet.
Tilpasses for styrbord (id 12 og 14) med minste kvadraters metode; babord (11 og 13) får speilbildet. Ingenting annet flyttes.
Fremre mast (SHROUD_03), runde 2 etter spilltest 24.12 kl. 12:56: endene skal ligge midt på den SYNLIGE delen av benken (mellom
skrogsiden og benkens ytterkant; benkens indre del ligger inne i skroget), og tauene skal gå fri av rekka (minst 1,0 utenfor skrogets
ytterflate mellom benken og z 40). Aktre mast er godkjent i spillet og regnes som før.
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
loc = {}; hull = []
for d, n, V, F, rid in mk.parts(W):
    k = rid.split(':')[0]
    if k in PAR or k in PAR.values(): loc.setdefault(k, []).append(V + mk.O)
    if d.startswith('SHIP_01'): hull.append(V + mk.O)
mk.frame = orig
loc = {k: np.vstack(v) for k, v in loc.items()}
hull = np.vstack(hull); hp = hull[hull[:, 0] > 0]
HY0, HZ0 = -260, -40; HX = np.full((560, 300), -1e9)                  # største skrog-x (styrbord) per 1x1-rute i (y, z)
np.maximum.at(HX, (np.clip(np.floor(hp[:, 1] - HY0).astype(int), 0, 559), np.clip(np.floor(hp[:, 2] - HZ0).astype(int), 0, 299)), hp[:, 0])
def hullx(y, z, dy=1, dz=1):
    iy, iz = int(np.floor(y - HY0)), int(np.floor(z - HZ0))
    return HX[max(iy - dy, 0):iy + dy + 1, max(iz - dz, 0):iz + dz + 1].max()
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
SYNLIG = {'12'}                                                          # vant der endene skal midt på synlig benk + fri av rekka
def outer_x(sk, y):
    """|x| for benkens ytterkant ved y: kanten i benkens egne akser (lengde lmin..lmax, bredde = den enden som ligger lengst ut)"""
    if not hasattr(sk, 'oy'):
        ls = np.linspace(sk.lmin, sk.lmax, 60); best = None
        for w in (sk.wmin, sk.wmax):
            q = np.zeros((60, 3)); q[:, sk.la] = ls; q[:, sk.wa] = w; q[:, 2] = sk.ztop
            c = q @ sk.F3.T + sk.t
            if best is None or np.abs(c[:, 0]).mean() > np.abs(best[:, 0]).mean(): best = c
        o = np.argsort(best[:, 1]); sk.oy, sk.ox = best[o, 1], np.abs(best[o, 0])
    return float(np.interp(y, sk.oy, sk.ox))
def solve(vk):
    sk = Shelf(PAR[vk]); L = loc[vk]; hk = hooks_local(L); P = cfg(vk, L[hk]); piv = F[vk][:3, 3]
    ztop_cfg = sk.C[:, 2].max()
    rope = cfg(vk, L[::7]); rope = rope[rope[:, 2] > ztop_cfg - 3]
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
            if vk in SYNLIG:
                qc = piv + R @ (p - piv) + dz
                wres = qc[0] - (hullx(qc[1], ztop_cfg + 4, 2, 6) + outer_x(sk, qc[1])) / 2
            else:
                wres = (q[sk.wa] - wmid) * sk.sc
            out += [wres, ((q[2] - sk.ztop) * sk.sc + 0.75) * 2,
                    max(0, sk.lmin + 4 / sk.sc - q[sk.la]) * sk.sc * 3, max(0, q[sk.la] - (sk.lmax - 4 / sk.sc)) * sk.sc * 3]
        if vk in SYNLIG:
            rr = (rope - piv) @ R.T + piv + dz; m = (rr[:, 2] > ztop_cfg) & (rr[:, 2] < 40)
            out += [max(0, hullx(y, z) + 1.5 - x) * 3 for x, y, z in rr[m]]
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
            if vk in ("11", "12"):                                     # fremre: på midtre del av den synlige benken (± 2,5 av ca. 11 bredde)
                hx = hullx(abs(q[1]) * 0 + q[1], sk.C[:, 2].max() + 4, 2, 6); ox = outer_x(sk, q[1])
                dw = abs(q[0]) - (hx + ox) / 2; good = good and abs(dw) <= 2.5
            if when == 'etter': ok_all &= good
            rapport.append('%s vant %s krok cfg (%6.1f %7.1f %5.1f)  over benken %+5.1f  fra benkens midtlinje %+5.1f  %s' %
                           (when, vk, q[0], q[1], q[2], dz, dw, 'PÅ' if good else ('innenfor, feil høyde' if inside else 'UTENFOR')))
    # toppen (festet i masta) skal ikke flytte seg
    if vk in ('11', '12'):                                             # klaring mot rekka (begge sider, speilet)
        rr = (cfg(vk, L[::3]) - piv) @ R.T + piv + D; zt = sk.C[:, 2].max(); m = (rr[:, 2] > zt) & (rr[:, 2] < 40)
        kl = min(abs(x) - hullx(y, z) for x, y, z in rr[m])
        ok_all &= kl >= 1.0
        rapport.append('   vant %s: minste klaring mellom tau og skrogets ytterflate (z %.1f..40): %+.2f %s' % (vk, zt, kl, 'OK' if kl >= 1.0 else 'FOR LITE'))
    top = L[np.argmax(L[:, 2])]; tp = cfg(vk, top[None])[0]; tp2 = piv + R @ (tp - piv) + D
    rapport.append('   vant %s: dreid %.2f grader rundt festet (%.1f %.1f %.1f), skjøvet %+.2f langs masta; toppunktet flyttet vannrett %.2f' % (vk, korr[vk]['grader'], *piv, korr[vk]['dz'], np.linalg.norm((tp2 - tp)[:2])))
print('\n'.join(rapport))
print('ALLE 16 PÅ BENKEN' if ok_all else 'STOPP: ikke alle ender på benken')
json.dump(dict(korr=korr, ok=bool(ok_all)), open(OUT, 'w'), indent=1)
if not ok_all: sys.exit(1)
