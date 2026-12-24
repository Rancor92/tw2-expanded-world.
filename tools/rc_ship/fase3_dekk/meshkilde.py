"""Henter synlige trekanter (LOD 0) for alle RC-skonnertdeler i .phs-lokal ramme (cfg - O), samme plassering som
RC_SKONNERT_02/06 (build_var.py). Brukes av build_dekkmesh.py."""
import sys, os, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, '..', 'fase2a'), '/home/claude/twx'): sys.path.insert(0, p)
import assemble_2a as asm
from twx.tree import load
O = np.array([1.6, -152.0, 28.5])
AM = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, '..', 'fase2a', 'kandidat_skonnert_2a.tsv'))][1:]
lines = {r[1]: r for r in rows if r[1] != '-'}
def frame(r):
    tr = np.array(list(map(float, r[6:9]))); a = list(map(float, r[9:12])); s = float(r[12])
    F = np.eye(4); F[:3, :3] = asm.Rz(-a[0]) @ asm.Rx(a[1]) @ asm.Ry(-a[2]) * s; F[:3, 3] = tr
    return F if r[2] in ('0', '-') else frame(lines[r[2]]) @ F
def mat(v): return np.frombuffer(v[:64], np.float32).reshape(4, 4).astype(np.float64)
def parts(W):
    """yield (delnavn, nodenavn, V (n,3) i .phs-lokal ramme, F (m,3) int, forekomst-id)"""
    for r in rows:
        F4 = np.eye(4) if r[1] == '-' else frame(r)
        rel = r[3].split('\\', 1)[1].replace('\\', '/')
        src = os.path.join(W, 'cand_seil', 'Models', 'SHIPS', rel) if r[4] == 'cand' else os.path.join(W, 'conv', 'rc', 'graphics.wd', 'Models', 'SHIPS', rel)
        out = []
        def walk(items):
            for x in items:
                if x[0] != 'N': continue
                Pp = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
                if b'VertexFormat' in Pp and b'Vertexes' in Pp and b'Faces' in Pp:
                    if struct.unpack('<i', Pp.get(b'LODLevel', b'\0' * 4)[:4])[0] == 0:
                        n = struct.unpack('<i', Pp[b'NumVertexes'][:4])[0]; st = len(Pp[b'Vertexes']) // n
                        pos = np.frombuffer(Pp[b'Vertexes'], np.uint8).reshape(n, st)[:, :12].copy().view(np.float32).reshape(n, 3).astype(np.float64)
                        N = np.eye(4)
                        if b'SelfMatrix' in Pp: N = N @ mat(Pp[b'SelfMatrix'])
                        if b'ParentMatrix' in Pp: N = N @ np.linalg.inv(mat(Pp[b'ParentMatrix']))
                        H = np.c_[pos, np.ones(n)] @ N                                  # modellrom for delen (radvektorer)
                        cfg = (H[:, :3] @ AM) @ F4[:3, :3].T + F4[:3, 3]              # RC-modellakser -> cfg (som build_var), ingen vindingsflipp (TW2-praksis)
                        idx = np.frombuffer(Pp[b'Faces'], np.uint16).astype(np.int64)
                        tri = idx[:len(idx) // 3 * 3].reshape(-1, 3)
                        nm = Pp.get(b'Name', b'mesh').split(b'\0')[0].decode('latin1')
                        out.append((r[0], nm, cfg - O, tri, r[1] + ':' + r[0]))
                walk(x[2])
        walk(load(open(src, 'rb').read())[1])
        yield from out
