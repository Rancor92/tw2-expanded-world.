"""Gulvbokser for RC-skonnerten: tynne bokser som følger den synlige dekksflaten (skrog + dekksdeler + luker), i striper
på 5 enheter langs skipet. Hver stripe deles i nivåer (trinn mellom dekkene), og hvert nivå får én boks med topp i et
plan tilpasset den synlige flaten. Skriver gulvbokser.json: [[c(3), R(9, rader = lokale akser), e(3)], ...] i .phs-lokal ramme."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'fase3_dekk'))
import meshkilde as mk
src = open(os.path.join(HERE, '..', 'fase3_dekk', 'build_dekkmesh.py')).read()
g = {'np': np}; exec(src[src.index('def nedstråler('):src.index('# ---- samle deler')], g)
Vs, Fs, o = [], [], 0
for d, n, V, F, rid in mk.parts(sys.argv[1]):
    if d.startswith(('SHIP_01', 'HATCH_')):
        Vs.append(V); Fs.append(F + o); o += len(V)
V, F = np.vstack(Vs), np.vstack(Fs)
STEP, YH, GAP, TH = 1.0, float(os.environ.get("YH", 2.6)), 1.5, float(os.environ.get("TH", 0.75))
xs, ys = np.meshgrid(np.arange(-50, 50.01, STEP) - mk.O[0], np.arange(-200, 150.01, STEP) - mk.O[1]); xs, ys = xs.ravel(), ys.ravel()
z = g['nedstråler'](V, F, xs, ys)
ok = ~np.isnan(z); P = np.c_[xs[ok], ys[ok], z[ok]]
# bare der fysikken i dag mangler gulv eller ligger > 1,5 under det synlige dekket (kart fra hull_holes)
H = np.load(sys.argv[2]) - np.array([*mk.O[:2], 0, 0]) if len(sys.argv) > 2 else None
need = set(map(tuple, np.round(H[:, :2]).astype(int))) if H is not None else None
boxes, worst = [], 0.0
def fit(grp, y0, depth=0):
    global worst
    if len(grp) < 4: return
    A = np.c_[np.ones(len(grp)), grp[:, 0], grp[:, 1]]; a, b, c = np.linalg.lstsq(A, grp[:, 2], rcond=None)[0]
    res = np.abs(A @ [a, b, c] - grp[:, 2]).max()
    if res > float(os.environ.get('TOL', 0.6)) and depth < 6 and np.ptp(grp[:, 0]) > 3:
        m = np.median(grp[:, 0]); fit(grp[grp[:, 0] <= m], y0, depth + 1); fit(grp[grp[:, 0] > m], y0, depth + 1); return
    if need is not None and not any((int(round(x)), int(round(y))) in need for x, y in grp[:, :2]): return
    worst = max(worst, float(res))
    n = np.array([-b, -c, 1.0]); n /= np.linalg.norm(n)
    xa = np.array([1.0, 0, b]); xa /= np.linalg.norm(xa); ya = np.cross(n, xa)
    x0, x1 = grp[:, 0].min() - 0.5, grp[:, 0].max() + 0.5; yc = y0 + YH - 0.1; xc = (x0 + x1) / 2
    top = np.array([xc, yc, a + b * xc + c * yc]); cen = top - n * TH
    boxes.append([cen.tolist(), np.array([xa, ya, n]).ravel().tolist(), [(x1 - x0) / 2 / xa[0], YH, TH]])
for y0 in np.arange(-200, 150, 2 * YH - 0.2) - mk.O[1]:
    S = P[(P[:, 1] >= y0) & (P[:, 1] < y0 + 2 * YH - 0.2)]
    if len(S) < 4: continue
    S = S[np.argsort(S[:, 2])]; cut = np.where(np.diff(S[:, 2]) > GAP)[0]
    for grp in np.split(S, cut + 1): fit(grp, y0)
json.dump(boxes, open(os.path.join(HERE, os.environ.get('UT', 'gulvbokser.json')), 'w'))
print('gulvbokser', len(boxes), 'største planavvik', round(worst, 2))
