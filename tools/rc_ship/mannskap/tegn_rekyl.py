"""Kanon + mann i samme bilde, regnet ut av de ferdige filene. usage: tegn_rekyl.py <wd_6> <ut.png>"""
import sys, struct, numpy as np, os; sys.path[:0] = ['/home/claude/twx', os.path.dirname(os.path.abspath(__file__))]
from twx import wd; from twx.tree import load; import fk, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
A = wd.Archive(sys.argv[1]); M = 'Models\\MOD\\RC\\'
def ani(k): open('/tmp/_a.chm', 'wb').write(A.read(M + 'ANI_%s.chm' % k)); return fk.ani('/tmp/_a.chm')
def nett(k):
    for x in load(A.read(M + k))[1][0][2]:
        if x[0] != 'N': continue
        P = {q[2]: q[3] for q in x[2] if q[0] == 'P'}
        if P[b'LODLevel'][:1] != b'\0': continue
        n = struct.unpack('<i', P[b'NumVertexes'][:4])[0]; V = np.frombuffer(P[b'Vertexes'], np.uint8).reshape(n, 52); nb = struct.unpack('<i', P[b'NumBones'][:4])[0]
        yield V[:, :12].copy().view('<f4').reshape(n, 3), V[:, 12:24].copy().view('<f4').reshape(n, 3), V[:, 24:28], [P[b'BoneIDS'][512 * i:512 * i + 512].split(b'\0')[0].decode() for i in range(nb)], np.frombuffer(P[b'BindMatrix'], '<f4').reshape(-1, 4, 4)
def mats(B, f):
    W = {}
    def g(n):
        if n in W: return W[n]
        d = B[n]; m = np.eye(4)
        if 'ROT' in d: q = fk.samp(d['ROT'], f); m[:3, :3] = fk.rot(q / np.linalg.norm(q)); m[3, :3] = fk.samp(d['TRN'], f)[:3]
        if d['par'] in B: m = m @ g(d['par'])
        W[n] = m; return m
    for n in B: g(n)
    return W
def pos(k, W):
    o = []
    for v, w, i, bn, bm in nett(k):
        w = np.c_[w, 1 - w.sum(1)]; X = np.c_[v, np.ones(len(v))]; r = np.zeros((len(v), 3))
        for j in range(4):
            for b in np.unique(i[:, j]):
                m = i[:, j] == b
                if b < len(bn): r[m] += w[m, j:j + 1] * (X[m] @ np.linalg.inv(bm[b]) @ W[bn[b]])[:, :3]
        o.append(r)
    return np.vstack(o)
B, K = ani('KANON1'), ani('KANONREKYL'); F = [130, 148, 156, 166, 220, 295, 350, 375, 385, 396]; fig, ax = plt.subplots(4, 5, figsize=(26, 19))
for j, f in enumerate(F):
    C, Q = pos('KANON.chv', mats(K, f)), pos('MANN_1.chv', mats(B, f))
    for i, (a, b) in enumerate(((2, 1), (2, 0))):
        X = ax[i + 2 * (j // 5), j % 5]; X.scatter(C[:, a], C[:, b], s=1.5, c='#444'); X.scatter(Q[::3, a], Q[::3, b], s=.6, c='#d33'); X.set_xlim(-32, 18); X.set_ylim((-2, 20) if i == 0 else (-20, 14)); X.set_aspect('equal'); X.set_title('bilde %d' % f)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=55)
