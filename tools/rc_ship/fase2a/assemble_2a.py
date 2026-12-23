"""Fase 2b step 3 (static): assemble rig level 1 (82 parts) of the RC schooner from Ship_11_2.cfg, measure it,
and draw three orthographic point views. Nothing is written to the game.

Transform per part (cfg frame: x across, y forward, z up), parent chain applied first:
    world = t + R(rx, ry, rz) * s * A(p),  A(x, y, z) = (-x, z, y)  [model y is up, model z is forward]
    R = Rz(-rx) * Rx(ry) * Ry(-rz)   (rx = yaw about up, ry = pitch, rz = roll; signs fitted on the shrouds)
Model points = drawn mesh nodes, LOD 0, V * SelfMatrix * ParentMatrix^-1 (island rule).
usage: assemble_2a.py <converted dir> <Main.par> <Ship_11_2.cfg> <out prefix>"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import make_manifest_2a as mm
import cv2, struct
sys.path.insert(0, '/home/claude/twx'); from twx.tree import load

def mat(v): return np.frombuffer(v[:64], np.float32).reshape(4, 4).astype(np.float64)
def points(path):
    _, it = load(open(path, 'rb').read()); out = []
    def walk(items):
        for x in items:
            if x[0] != 'N': continue
            P = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
            if b'VertexFormat' in P and b'Vertexes' in P and struct.unpack('<i', P.get(b'LODLevel', b'\0' * 4)[:4])[0] == 0:
                n = struct.unpack('<i', P[b'NumVertexes'][:4])[0]; st = len(P[b'Vertexes']) // n
                V = np.frombuffer(P[b'Vertexes'], np.uint8).reshape(n, st)[:, :12].copy().view(np.float32).reshape(n, 3)
                H = np.c_[V.astype(np.float64), np.ones(n)]
                if b'SelfMatrix' in P: H = H @ mat(P[b'SelfMatrix'])
                if b'ParentMatrix' in P: H = H @ np.linalg.inv(mat(P[b'ParentMatrix']))
                out.append(H[:, :3])
            walk(x[2])
    walk(it); return np.vstack(out) if out else np.zeros((0, 3))
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
A = lambda p: np.c_[-p[:, 0], p[:, 2], p[:, 1]]

if __name__ == '__main__':
    conv, par, cfg, out = sys.argv[1:5]
    base, refs = mm.level1_refs(par, cfg)
    model_of = {n: m for m, ns in refs.items() for n in ns}
    lines = {t[2]: t for t in base}
    def frame(t):
        tr = np.array(list(map(float, t[9:12]))); r = list(map(float, t[12:15])); s = float(t[15])
        M = np.eye(4); M[:3, :3] = Rz(-r[0]) @ Rx(r[1]) @ Ry(-r[2]) * s; M[:3, 3] = tr
        return M if t[3] == '0' else frame(lines[t[3]]) @ M
    cache = {}; parts = []; allp = []
    hullfile = 'SHIPS\\SHIP_01\\SHIP_01.vdf'
    for t in [None] + base:
        name = 'SHIP_01 (skrog)' if t is None else t[1]
        m = hullfile if t is None else model_of[t[1]]
        f = os.path.join(conv, 'rc', 'graphics.wd', 'Models', *m.split('\\'))
        if m not in cache: cache[m] = points(f)
        M = np.eye(4) if t is None else frame(t)
        W = (np.c_[A(cache[m]), np.ones(len(cache[m]))] @ M.T)[:, :3]
        parts.append((name, m, W)); allp.append(W)
    P = np.vstack(allp)
    hull = np.vstack([W for n, m, W in parts if m.startswith('SHIPS\\SHIP_01\\')])
    rig = np.vstack([W for n, m, W in parts if any(k in m for k in ('MASTS', 'TOPS', 'SAIL', 'SHROUD', 'FLAG'))])
    rep = {'parts': len(base), 'models': len(cache), 'points': int(len(P)),
           'hull_min': hull.min(0).round(1).tolist(), 'hull_max': hull.max(0).round(1).tolist(),
           'hull_size_xyz': (hull.max(0) - hull.min(0)).round(1).tolist(),
           'all_min': P.min(0).round(1).tolist(), 'all_max': P.max(0).round(1).tolist(),
           'all_size_xyz': (P.max(0) - P.min(0)).round(1).tolist(), 'rig_top_z': round(float(rig[:, 2].max()), 1),
           'per_part': [(n, m, W.min(0).round(1).tolist(), W.max(0).round(1).tolist()) for n, m, W in parts]}
    json.dump(rep, open(out + '.json', 'w'), indent=1)
    for k in ('parts', 'models', 'points', 'hull_min', 'hull_max', 'hull_size_xyz', 'all_min', 'all_max', 'all_size_xyz', 'rig_top_z'):
        print('%-14s %s' % (k, rep[k]))
    # three views, 2 px per unit, hull grey, everything else dark
    views = [('side (y forover, z opp)', 1, 2), ('top (y forover, x tvers)', 1, 0), ('front (x tvers, z opp)', 0, 2)]
    imgs = []
    lo, hi = P.min(0) - 10, P.max(0) + 10; k = 2.0
    for title, a, b in views:
        w, h = int((hi[a] - lo[a]) * k), int((hi[b] - lo[b]) * k)
        img = np.full((h + 30, w, 3), 255, np.uint8)
        for n, m, W in parts:
            col = (150, 150, 150) if m.startswith('SHIPS\\SHIP_01\\') else (40, 40, 40)
            u = ((W[:, a] - lo[a]) * k).astype(int); v = (h - (W[:, b] - lo[b]) * k).astype(int) + 30
            img[np.clip(v, 0, h + 29), np.clip(u, 0, w - 1)] = col
        z0 = int(h - (0 - lo[b]) * k) + 30 if b == 2 else None
        if z0 is not None: cv2.line(img, (0, z0), (w, z0), (0, 0, 200), 1)
        cv2.putText(img, title, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
        imgs.append(img)
    W = max(i.shape[1] for i in imgs)
    sheet = np.vstack([np.pad(i, ((0, 10), (0, W - i.shape[1]), (0, 0)), constant_values=255) for i in imgs])
    cv2.imwrite(out + '.png', sheet)
