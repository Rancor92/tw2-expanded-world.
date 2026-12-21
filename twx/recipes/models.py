"""Weapon models: Raven's Cry static weapon meshes (.vdf) turned into TW2 weapon models.

- shorten_musket: drops the bayonet and compresses the barrel of an RC long musket (muzzle at z=10.5).
- to_crossbow_chv: puts an RC mesh into the PotFF crossbow's skinned .chv layout (all weight on bone 0), so the
  hero holds it like the crossbow, with the given texture name."""
import struct, collections
import numpy as np
from ..tree import load, dump


def _mesh_nodes(items, acc):
    for x in items:
        if x[0] == 'N':
            if any(p[0] == 'P' and p[2] == b'Vertexes' for p in x[2]):
                acc.append(x)
            _mesh_nodes(x[2], acc)
    return acc


def shorten_musket(vdf, target=10.5):
    mg, items = load(vdf)
    node = _mesh_nodes(items, [])[0]
    P_ = {p[2]: p for p in node[2] if p[0] == 'P'}
    nv = struct.unpack('<I', P_[b'NumVertexes'][3])[0]
    V = np.frombuffer(P_[b'Vertexes'][3], np.uint8).reshape(nv, 36).copy()
    pos = V[:, :12].view('<f4').reshape(nv, 3)
    F = np.frombuffer(P_[b'Faces'][3], '<u2').reshape(-1, 3)
    parent = list(range(nv))

    def f(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in F:
        for u, v in ((a, b), (b, c)):
            ru, rv = f(u), f(v)
            if ru != rv:
                parent[ru] = rv
    comp = collections.defaultdict(list)
    for i in range(nv):
        comp[f(i)].append(i)
    drop = set()
    for idx in comp.values():
        q = pos[idx]
        if q[:, 2].min() >= 13.4 and q[:, 0].min() < -0.15:   # bayonet + its socket
            drop.update(idx)
    keep = np.array([not (a in drop or b in drop or c in drop) for a, b, c in F])
    F2 = F[keep]
    muzzle = pos[[i for i in range(nv) if i not in drop], 2].max()
    k = (target - 3.0) / (muzzle - 3.0)
    z = pos[:, 2]
    m = z > 3.0
    z[m] = 3.0 + (z[m] - 3.0) * k
    for p in node[2]:
        if p[0] != 'P':
            continue
        if p[2] == b'Vertexes':
            p[3] = V.tobytes()
        elif p[2] == b'Faces':
            p[3] = F2.astype('<u2').tobytes()
        elif p[2] == b'NumFaces':
            p[3] = struct.pack('<I', F2.size)
    return dump(mg, items)


def to_crossbow_chv(vdf, template_chv, tex):
    _, si = load(vdf)
    sm = _mesh_nodes(si, [])
    assert len(sm) == 1, len(sm)
    sp = {p[2]: p for p in sm[0][2] if p[0] == 'P'}
    nv = struct.unpack('<I', sp[b'NumVertexes'][3])[0]
    V = np.frombuffer(sp[b'Vertexes'][3], np.uint8).reshape(nv, 36)
    W = np.zeros((nv, 52), np.uint8)
    W[:, :12] = V[:, :12]
    W[:, 12:28] = np.frombuffer(struct.pack('<4f', 1, 0, 0, 0), np.uint8)
    W[:, 28:52] = V[:, 12:36]
    mg, ti = load(template_chv)
    tm = _mesh_nodes(ti, [])[0]
    for p in tm[2]:
        if p[0] != 'P':
            continue
        if p[2] == b'Vertexes':
            p[3] = W.tobytes()
        elif p[2] == b'NumVertexes':
            p[3] = struct.pack('<I', nv)
        elif p[2] == b'Faces':
            p[3] = sp[b'Faces'][3]
        elif p[2] == b'NumFaces':
            p[3] = sp[b'NumFaces'][3]

    def settex(items):
        for x in items:
            if x[0] == 'P' and x[2] == b'TexS0':
                x[3] = tex.encode()
            elif x[0] == 'N':
                settex(x[2])
    settex(tm[2])
    return dump(mg, ti)


def bullet(arrow_vdf, mesh_blob):
    """The PotFF arrow missile (its pivots and trail points) carrying the mod's own lead ball mesh
    (data/bullet_mesh.bin: a 0.22-radius sphere, 99 vertices, 160 triangles)."""
    assert mesh_blob[:4] == b'TWXB'
    nv, nf, lv, lf = struct.unpack_from('<IIII', mesh_blob, 4)
    V = mesh_blob[20:20 + lv]
    F = mesh_blob[20 + lv:20 + lv + lf]
    mg, items = load(arrow_vdf)
    node = _mesh_nodes(items, [])[0]
    for p in node[2]:
        if p[0] != 'P':
            continue
        if p[2] == b'Vertexes':
            p[3] = V
        elif p[2] == b'Faces':
            p[3] = F
        elif p[2] == b'NumVertexes':
            p[3] = struct.pack('<I', nv)
        elif p[2] == b'NumFaces':
            p[3] = struct.pack('<I', nf)
    return dump(mg, items)
