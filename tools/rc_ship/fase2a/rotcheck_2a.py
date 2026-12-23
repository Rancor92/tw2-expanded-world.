"""Fase 2b control round: how much do rotation order and the x mirror change the assembled level-1 ship?
For each part: max point displacement between the 6 Euler orders (signs as fitted), and whether it has an
asymmetric shape (its own mirror image differs from itself). usage: rotcheck_2a.py <conv dir> <Main.par> <cfg>"""
import sys, os, itertools, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import assemble_2a as asm, make_manifest_2a as mm
from scipy.spatial import cKDTree
conv, par, cfg = sys.argv[1:4]
base, refs = mm.level1_refs(par, cfg); model_of = {n: m for m, ns in refs.items() for n in ns}
lines = {t[2]: t for t in base}
def frame(t, order):
    tr = np.array(list(map(float, t[9:12]))); r = list(map(float, t[12:15])); s = float(t[15])
    M = {'Y': asm.Rz(-r[0]), 'P': asm.Rx(r[1]), 'R': asm.Ry(-r[2])}
    F = np.eye(4); F[:3, :3] = M[order[0]] @ M[order[1]] @ M[order[2]] * s; F[:3, 3] = tr
    return F if t[3] == '0' else frame(lines[t[3]], order) @ F
cache = {}
rows = []
for t in base:
    m = model_of[t[1]]
    if m not in cache: cache[m] = asm.points(os.path.join(conv, 'rc', 'graphics.wd', 'Models', *m.split('\\')))
    p = cache[m]; H = np.c_[asm.A(p), np.ones(len(p))]
    W = {o: (H @ frame(t, o).T)[:, :3] for o in map(''.join, itertools.permutations('YPR'))}
    d = max(np.linalg.norm(W[a] - W[b], axis=1).max() for a in W for b in W)
    nz = sum(abs(float(x)) > 1e-4 for x in t[12:15])
    # own asymmetry across model x (= ship across axis after A): distance from mirrored points to nearest point
    q = p.copy(); q[:, 0] *= -1
    asym = float(cKDTree(p).query(q)[0].max()) if len(p) else 0.0
    rows.append((t[1], t[2], nz, d, asym, float(t[15])))
print('%-18s %4s %5s %22s %24s' % ('part', 'id', 'vinkl', 'maks flytt mellom 6 rekkef.', 'egen asymmetri (speil, maks)'))
for r in sorted(rows, key=lambda r: -r[3]):
    if r[3] > 0.05 or r[4] > 1: print('%-18s %4s %5d %22.2f %24.2f' % (r[0], r[1], r[2], r[3], r[4]))
print('\nparter med >1 vinkel: %d; maks flytt mellom rekkefolger: %.2f enheter; parter med flytt > 1 enhet: %d' % (
    sum(r[2] > 1 for r in rows), max(r[3] for r in rows), sum(r[3] > 1 for r in rows)))
print('parter som er asymmetriske i egen modell (> 1 enhet): %d av %d' % (sum(r[4] > 1 for r in rows), len(rows)))
