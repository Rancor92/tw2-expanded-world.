"""Runde 13: kanonenes rullebane (0-15,1 inn) mot resten av den nye skipsmodellen. usage: sjekk_rekyl.py <gammel wd_1 med faste kanoner> <ny wd_1>"""
import sys, struct, numpy as np
sys.path.insert(0, '/home/claude/twx'); from twx import wd; from twx.tree import load
N = 'Models\\EQ\\RC_SKONNERT_01\\RC_SKONNERT_01.chv'
def deler(p):
    o = []
    for x in [y for y in load(wd.Archive(p).read(N))[1] if y[0] == 'N'][0][2]:
        if x[0] != 'N': continue
        P = {q[2]: q[3] for q in x[2] if q[0] == 'P'}; nv = struct.unpack('<i', P[b'NumVertexes'][:4])[0]
        o.append((P[b'Name'].split(b'\0')[0].decode(), np.frombuffer(P[b'Vertexes'], np.uint8).reshape(nv, -1)[:, :12].copy().view('<f4').reshape(nv, 3)))
    return o
a, b = deler(sys.argv[1]), deler(sys.argv[2]); print('deler', len(a), '->', len(b), 'kanoner igjen i skroget:', sum('CANNON' in n for n, _ in b))
for c in [v for n, v in a if 'CANNON' in n]:
    s = 1 if c[0, 0] > 0 else -1; R = {}
    for d in (0, 3, 6, 9, 12, 15.1):
        cc = c - [s * d, 0, 0]
        for n, v in b:
            if n.startswith(('SHIP_', 'SHROUD')): continue
            q = v[np.all((v > cc.min(0)) & (v < cc.max(0)), 1)]
            if len(q):
                w = (np.sqrt(((q[:, None] - cc[::4][None]) ** 2).sum(2)).min(1) < .7).sum()
                if w: R.setdefault(n.split('_$')[0], []).append((d, int(w)))
    print('kanon', c.mean(0).round(), R or 'fri bane')
