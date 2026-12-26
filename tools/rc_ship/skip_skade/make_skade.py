"""ZZ_RCSkonnert_4.wd: RCs skadelag for skroget (SHIP_01_<sone>_D<nivaa>, lagene med SHIP_DAMAGE_01 / _BURN_01) som egne modeller,
i samme ramme som skonnertens .chv (posisjon + (-O)@AM). Festes til skipet som effektklasser FX_RC_SKADE_<sone><nivaa> (par i ZZ_RCSkonnert_1.wd).
usage: make_skade.py <skiprc> <ut.wd>"""
import sys, os, struct, copy, numpy as np
sys.path.insert(0, '/home/claude/twx')
from twx import wd
from twx.tree import load, dump
SRC, OUT = sys.argv[1:3]
O = np.array([1.6, -152.0, 28.5]); AM = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float); T = -O @ AM
UT = 0.5                                                    # skyves ut langs normalen, så laget ligger utenpå det hele skroget
TEX = {b'SHIP_DAMAGE_01.dds': b'SHIP_DAMAGE_01.dds', b'SHIP_DAMAGE_BURN_01.dds': b'SHIP_DAMAGE_BURN_01.dds'}
def halver(b):                                              # 4096 -> 2048: øverste mip fjernes, resten er urørt
    h = bytearray(b[:128]); H, W, L = struct.unpack_from('<3I', h, 12); mips = struct.unpack_from('<I', h, 28)[0]; blk = {b'DXT1': 8, b'DXT5': 16, b'DXT3': 16}[bytes(h[84:88])]
    n = (W // 4) * (H // 4) * blk; assert W == H == 4096 and mips > 1, (W, H, mips)
    struct.pack_into('<3I', h, 12, H // 2, W // 2, n // 4); struct.pack_into('<I', h, 28, mips - 1); return bytes(h) + b[128 + n:]
files = []; rap = []
for s in range(1, 7):
    for d in (1, 2, 3):
        mg, r = load(open('%s/Models/SHIPS/SHIP_01/SHIP_01_%d_D%d.vdf' % (SRC, s, d), 'rb').read())
        rot = [x for x in r if x[0] == 'N'][0]; ut = []; k = 0
        for x in rot[2]:
            if x[0] == 'P':
                if x[2] != b'AniFileName': ut.append(x)
                continue
            P = {p[2]: p for p in x[2] if p[0] == 'P'}
            if b'Vertexes' not in P: continue
            m = [c for c in x[2] if c[0] == 'N' and c[1] == 0xffffff03][0]; M = {p[2]: p for p in m[2] if p[0] == 'P'}
            tx = M.get(b'TexS0', [0, 0, 0, b''])[3].split(b'\0')[0]
            if struct.unpack('<i', P[b'LODLevel'][3][:4])[0] != 0 or tx not in TEX: continue
            assert b'SelfMatrix' not in P and b'ParentMatrix' not in P and P[b'VertexFormat'][3][:1] == b'\1'
            n = struct.unpack('<i', P[b'NumVertexes'][3][:4])[0]; V = np.frombuffer(P[b'Vertexes'][3], np.uint8).reshape(n, 36).copy()
            p = V[:, :12].copy().view(np.float32).reshape(n, 3).astype(float); nr = (V[:, [14, 13, 12]].astype(float) - 127.5) / 127.5
            nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
            V[:, :12] = (p + T + UT * nr).astype(np.float32).view(np.uint8).reshape(n, 12); P[b'Vertexes'][3] = V.tobytes()
            sn = M[b'ShaderName']; cur = sn[3].split(b'\0')[0]; sn[3] = b'diffonly_alpha.efx' + sn[3][len(cur):]
            m[2] = [q for q in m[2] if not (q[0] == 'P' and q[2] in (b'TexS1', b'TexS2'))]
            x[1] = k; k += 1; ut.append(x)
        assert k, (s, d); rot[2] = ut; b = dump(mg, r); files.append(('Models\\EQ\\RC_SKADE\\SKADE_%d%d.vdf' % (s, d), b)); rap.append((s, d, k, len(b)))
for t in TEX: files.append(('Textures\\' + t.decode(), halver(open('%s/Textures/%s' % (SRC, t.decode()), 'rb').read())))
wd.pack(files, OUT); print(rap); print(OUT, os.path.getsize(OUT))
