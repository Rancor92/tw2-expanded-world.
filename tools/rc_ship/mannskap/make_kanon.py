"""Runde 13: ZZ_RCSkonnert_6.wd = mannskapspakka + KANON.chv (RCs CANNON_01, egen modell) + ANI_KANONREKYL.chm (417 bilder, samme bildetall som mannskapets).
Kurven er lest ut av mannskapets hender: når begge hender skyver i fast grep (bilde 375-396) må kanonen følge dem. Kulehaug og dekksbolter står stille; tauene strekkes mellom bolt og lavett (to bein: Hips stille, Spine ruller). Hvile 0-150, rekyl 150-166, inne til 375, skyves ut, hvile fra 396.
usage: make_kanon.py <wd_6 inn> <CANNON_01.vdf (konvertert)> <wd_1 med faste kanoner> <ut.wd>"""
import sys, os, struct, copy, numpy as np
sys.path.insert(0, '/home/claude/twx'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twx import wd; from twx.tree import load, dump
import fk, tempfile
IN, VDF, WD1, OUT = sys.argv[1:5]; assert not os.path.exists(OUT)
A = wd.Archive(IN); M = 'Models\\MOD\\RC\\'
props = lambda x: {p[2]: p for p in x[2] if p[0] == 'P'}
# kurven
def hender(n):
    f = tempfile.NamedTemporaryFile(delete=False); f.write(A.read(M + 'ANI_KANON%d.chm' % n)); f.close(); B = fk.ani(f.name); os.unlink(f.name)
    return np.array([fk.pose(B, i)['LeftHand'][2] for i in range(417)])
H = np.array([hender(n) for n in (1, 2, 3)]); print('avvik mellom de tre animasjonene, bilde 375-396:', np.abs(H[:, 375:397] - H[:, 375:397].mean(0)).max().round(3))
h = H.mean(0); d = np.zeros(417); D = h[375] - h[396]; print('rekyl', round(float(D), 2))
for i in range(417):
    if 150 < i < 166: u = (i - 150) / 16; d[i] = D * (1 - (1 - u) ** 2)
    elif 166 <= i < 375: d[i] = D
    elif 375 <= i < 396: d[i] = min(0.0, h[i] - h[396])
assert (np.diff(d[375:397]) >= 0).all() and d[130] == d[416] == 0
print('kurve', [(i, round(float(d[i]), 1)) for i in (130, 150, 154, 158, 166, 300, 375, 380, 385, 390, 396, 416)])
# animasjonen: to bein (Hips står, Spine ruller), laget av mannskapets egen fil
mg, r = load(A.read(M + 'ANI_KANON1.chm')); top = r[0]; hips = [x for x in top[2] if x[0] == 'N'][0]; spine = [x for x in hips[2] if x[0] == 'N' and x[1] == 0 and props(x)[b'Name'][3].startswith(b'Spine')][0]
def spor(nd, tr):
    q = props([x for x in nd[2] if x[0] == 'N' and x[1] == 0xffffff01][0])
    q[b'FramedataTNM'][3] = struct.pack('<I', len(tr)); q[b'FramedataTRN'][3] = b''.join(struct.pack('<I4f', i, 0, 0, float(v), 1) for i, v in enumerate(tr))
    q[b'FramedataSNM'][3] = struct.pack('<I', 1); q[b'FramedataSCL'][3] = struct.pack('<I4f', 0, 1, 1, 1, 1)
    q[b'FramedataRNM'][3] = struct.pack('<I', 1); q[b'FramedataROT'][3] = struct.pack('<I4f', 0, 0, 0, 0, 1)
# alle underbeina MÅ bli stående: spillet (0xb14e48) åpner bein 0..ChildCount-1 og leser søppel hvis ett mangler (krasj 0xb964d0, 26.12 kl. 17:11)
spor(hips, [0.0]); spor(spine, d)
def beinfeil(it):
    r = []
    for x in it:
        if x[0] != 'N': continue
        c = [struct.unpack('<I', q[3])[0] for q in x[2] if q[0] == 'P' and q[2] == b'ChildCount']; n = sorted(q[1] for q in x[2] if q[0] == 'N' and q[1] < 0x1000)
        if x[1] < 0x1000 and n != list(range(c[0] if c else 0)): r.append((c, n))
        r += beinfeil(x[2])
    return r
assert not beinfeil([top]), beinfeil([top])
chm = dump(mg, [top]); print('bilder', [struct.unpack('<I', x[3])[0] for x in top[2] if x[0] == 'P'])
# modellen: skipets egen kanonnode (samme shader og format som i dag), regnet tilbake til kanonens eget akserom via RC-meshen
smg, sr = load(wd.Archive(WD1).read('Models\\EQ\\RC_SKONNERT_01\\RC_SKONNERT_01.chv')); root = [x for x in sr if x[0] == 'N'][0]
node = copy.deepcopy([x for x in root[2] if x[0] == 'N' and props(x)[b'Name'][3].startswith(b'CANNON')][0]); P = props(node)
n = struct.unpack('<i', P[b'NumVertexes'][3][:4])[0]; V = np.frombuffer(P[b'Vertexes'][3], np.uint8).reshape(n, 52).copy()
baked = V[:, :12].copy().view('<f4').reshape(n, 3).astype(float); loc = None
def walk(it):
    global loc
    for x in it:
        if x[0] != 'N': continue
        p = props(x)
        if b'Vertexes' in p and struct.unpack('<i', p[b'NumVertexes'][3][:4])[0] == n and struct.unpack('<i', p.get(b'LODLevel', [0, 0, 0, b'\0' * 4])[3][:4])[0] == 0:
            v = np.frombuffer(p[b'Vertexes'][3], np.uint8).reshape(n, -1)[:, :12].copy().view('<f4').reshape(n, 3).astype(float); m = lambda k: np.frombuffer(p[k][3][:64], '<f4').reshape(4, 4).astype(float) if k in p else np.eye(4)
            N = m(b'SelfMatrix') @ np.linalg.inv(m(b'ParentMatrix')); loc = v @ N[:3, :3] + N[3, :3]
        walk(x[2])
walk(load(open(VDF, 'rb').read())[1])
X = np.c_[loc, np.ones(n)]; T = np.linalg.lstsq(X, baked, rcond=None)[0]; R = T[:3]; print('største avvik modell/skip', np.abs(X @ T - baked).max().round(4), 'det', np.linalg.det(R).round(4), 'plass', T[3].round(2))
assert abs(np.linalg.det(R) - 1) < 1e-3
print('eget akserom', loc.min(0).round(1), loc.max(0).round(1))
V[:, :12] = loc.astype('<f4').view(np.uint8).reshape(n, 12)
def snu(k):                                             # normal/tangent: samme pakking som build_var
    b = V[:, k:k + 4]; v = (b[:, [2, 1, 0]].astype(float) - 127.5) / 127.5 @ R.T; v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-12
    V[:, [k + 2, k + 1, k]] = np.clip(np.round(v * 127.5 + 127.5), 0, 255).astype(np.uint8)
snu(28); snu(32)
# hvilke deler ruller
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components, dijkstra
F = np.frombuffer(P[b'Faces'][3], '<u2').reshape(-1, 3); u, ix = np.unique(np.round(loc, 2), axis=0, return_inverse=True); g = ix.ravel()[F]
ka, kb = np.r_[g[:, 0], g[:, 1], g[:, 2]], np.r_[g[:, 1], g[:, 2], g[:, 0]]; G = coo_matrix((np.linalg.norm(u[ka] - u[kb], axis=1) + 1e-6, (ka, kb)), (len(u),) * 2).tocsr(); G = G.maximum(G.T)
k, lab = connected_components(G, directed=False); w = np.zeros(len(u)); tau = 0; still = 0
for c in range(k):
    m = np.where(lab == c)[0]; q = np.abs(u[m, 0])
    if q.max() < 5.4: w[m] = 1                                        # løp og lavett
    elif q.min() < 5 and q.max() > 12: s = dijkstra(G, indices=m[q.argmin()], directed=False)[m]; ende = s[(q < 8.3) & (u[m, 2] > 4)].max(); w[m] = np.clip(1 - s / ende, 0, 1); tau += 1      # tau
    else: still += 1
assert tau == 2; print('løse deler', k, 'tau', tau, 'stille', still, 'punkter som ruller helt', int((w == 1).sum()))
w = w[ix.ravel()].astype('<f4'); V[:, 12:16] = (1 - w).astype('<f4').view(np.uint8).reshape(n, 4); V[:, 16:20] = w.view(np.uint8).reshape(n, 4); V[:, 20:24] = 0; V[:, 24:28] = (0, 1, 0, 0)
ident = struct.pack('<16f', *np.eye(4).ravel()); P[b'NumBones'][3] = struct.pack('<I', 2); P[b'BindMatrix'][3] = ident * 2
P[b'Vertexes'][3] = V.tobytes(); node[1] = 0; P[b'SelfID'][3] = struct.pack('<I', 0); P[b'Name'][3] = b'CANNON_01'; P[b'BoneIDS'][3] = b'Hips'.ljust(512, b'\0') + b'Spine'.ljust(512, b'\0')
lods = [x for x in root[2] if x[0] == 'P' and x[2] == b'LODScaler']
chv = dump(smg, [['N', root[1], copy.deepcopy(lods) + [node]]]); assert dump(*load(chv)) == chv
wd.pack([(x, A.read(x)) for x in A.names()] + [(M + 'KANON.chv', chv), (M + 'ANI_KANONREKYL.chm', chm)], OUT)
B = wd.Archive(OUT); assert all(B.read(x) == A.read(x) for x in A.names()); print(OUT, os.path.getsize(OUT), len(chv), len(chm))
