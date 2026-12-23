"""Fase 2b control round: can the ship's own geometry decide the x mirror or the Euler order?
 1) hull symmetry: the 7 hull models together vs their mirror image across x = 0
 2) one-sided parts: distance from each part to the hull with A = (-x,z,y) and with A = (x,z,y)
 3) Euler order: shroud lower ends vs the nearest point of the assembled shroud shelves, for all 6 orders
usage: mirrorcheck_2a.py <conv dir> <Main.par> <cfg>"""
import sys, os, itertools, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import assemble_2a as asm, make_manifest_2a as mm
from scipy.spatial import cKDTree
conv, par, cfg = sys.argv[1:4]
base, refs = mm.level1_refs(par, cfg); model_of = {n: m for m, ns in refs.items() for n in ns}
lines = {t[2]: t for t in base}; cache = {}
def pts(m):
    if m not in cache: cache[m] = asm.points(os.path.join(conv, 'rc', 'graphics.wd', 'Models', *m.split('\\')))
    return cache[m]
def frame(t, order='YPR'):
    tr = np.array(list(map(float, t[9:12]))); r = list(map(float, t[12:15])); s = float(t[15])
    M = {'Y': asm.Rz(-r[0]), 'P': asm.Rx(r[1]), 'R': asm.Ry(-r[2])}
    F = np.eye(4); F[:3, :3] = M[order[0]] @ M[order[1]] @ M[order[2]] * s; F[:3, 3] = tr
    return F if t[3] == '0' else frame(lines[t[3]], order) @ F
def world(t, mx=-1, order='YPR', m=None):
    p = pts(m or model_of[t[1]]); a = np.c_[mx * p[:, 0], p[:, 2], p[:, 1]]
    return (np.c_[a, np.ones(len(a))] @ frame(t, order).T)[:, :3] if t is not None else a
hullm = ['SHIPS\\SHIP_01\\SHIP_01.vdf'] + [model_of['SHIP_01_%d' % i] for i in range(1, 7)]
def hull(mx): return np.vstack([np.c_[mx * pts(m)[:, 0], pts(m)[:, 2], pts(m)[:, 1]] for m in hullm])
H = hull(-1); Hm = H.copy(); Hm[:, 0] *= -1
d = cKDTree(H).query(Hm)[0]
print('1) Skrog (7 modeller, %d punkter) mot eget speilbilde: median %.2f, 99 %% %.2f, maks %.2f enheter' % (len(H), np.median(d), np.percentile(d, 99), d.max()))
print('\n2) Ensidige parter: avstand til skroget (median av partens 10 %% naermeste punkter)')
T = {mx: cKDTree(hull(mx)) for mx in (-1, 1)}
for t in base:
    if abs(float(t[9])) > 5 and t[1] not in ('SHROUD_03', 'SHROUD_01', 'SHROUD_10', 'SHROUD_SHELF_02', 'SHROUD_SHELF_03', 'CANNON_01'):
        r = []
        for mx in (-1, 1):
            dd = np.sort(T[mx].query(world(t, mx))[0]); r.append(np.median(dd[:max(1, len(dd) // 10)]))
        print('   %-16s id%-4s x=%6.1f   A=(-x,z,y): %5.2f   A=(x,z,y): %5.2f' % (t[1], t[2], float(t[9]), r[0], r[1]))
print('\n3) Vantenes nedre ende mot naermeste punkt paa sammensatte vantbenker, per rekkefolge')
for order in map(''.join, itertools.permutations('YPR')):
    shel = cKDTree(np.vstack([world(t, -1, order) for t in base if t[1].startswith('SHROUD_SHELF')]))
    e = []
    for t in base:
        if t[1] in ('SHROUD_03', 'SHROUD_01'):
            W = world(t, -1, order); low = W[W[:, 2] < W[:, 2].min() + 3]
            e.append(shel.query(low)[0].min())
    print('   %s  snitt %.2f  maks %.2f  (%s)' % (order, np.mean(e), np.max(e), ' '.join('%.1f' % x for x in e)))
