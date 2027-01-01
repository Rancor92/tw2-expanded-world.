"""Which RC files the island needs: meshes (with range specs expanded), their textures, terrain/grass textures,
and RC collision files for them."""
import re, sys
sys.path.insert(0, '/home/claude/twx')
from twx.tree import load


def expand(spec):
    """'A\\B_[1-4,7].vdf' -> ['A\\B_1.vdf', ..., 'A\\B_7.vdf'];  'X_0[1-9].vdf' -> X_01..X_09."""
    m = re.search(r'\[([0-9,\-]+)\]', spec)
    if not m:
        return [spec]
    out = []
    for part in m.group(1).split(','):
        if '-' in part:
            a, b = part.split('-'); out += [str(i) for i in range(int(a), int(b) + 1)]
        else:
            out.append(part)
    res = []
    for v in out:
        res += expand(spec[:m.start()] + v + spec[m.end():])
    return res


def textures_of(vdf):
    names = []
    def walk(items):
        for x in items:
            if x[0] == 'P' and isinstance(x[2], bytes) and x[2].startswith(b'TexS') and isinstance(x[3], bytes):
                t = x[3].split(b'\0')[0].decode('latin1')
                if t and t not in names:
                    names.append(t)
            elif x[0] == 'N':
                walk(x[2])
    walk(load(vdf)[1])
    return names


def island_meshes(types):
    out = []
    for t in types:
        s = t.decode('latin1') if isinstance(t, bytes) else t
        if s.lower().endswith('.vdf'):
            for p in expand(s):
                if p not in out:
                    out.append(p)
    return out


# RC shaders that TW2 does not have -> (TW2 shader, texture slots kept)
SHADER_MAP = {
    b'metal_and_detail.efx': (b'metal.efx', (b'TexS0', b'TexS1')),
    b'multimetal.efx': (b'metal.efx', (b'TexS0', b'TexS1')),
    b'chrome_window.efx': (b'chrome.efx', None),
    # RC's wind shader reads its sway data differently: TW2 stretches the palm trunk into a huge column
    b'metal_wind.efx': (b'metal.efx', (b'TexS0', b'TexS1')),
}


def fix_shaders(vdf):
    """Swap RC-only shaders for TW2 ones (TW2 draws an unknown shader as flat, untextured)."""
    from twx.tree import load, dump
    mg, items = load(vdf)
    changed = []
    def walk(lst):
        for x in lst:
            if x[0] != 'N':
                continue
            props = [p for p in x[2] if p[0] == 'P']
            sh = next((p for p in props if p[2] == b'ShaderName'), None)
            if sh is not None:
                cur = sh[3].split(b'\0')[0]
                m = SHADER_MAP.get(cur.lower())
                if m:
                    new, keep = m
                    sh[3] = new + sh[3][len(cur):]
                    if keep:
                        x[2] = [p for p in x[2] if not (p[0] == 'P' and p[2].startswith(b'TexS') and p[2] not in keep)]
                    changed.append(cur)
            walk(x[2])
    walk(items)
    # vertex format 2 (44 bytes: 3 UV sets, used by RC's multimetal) is not drawn by TW2: keep position, normal,
    # tangent, first UV and the third UV -> format 1 (36 bytes)
    def walk2(lst):
        for x in lst:
            if x[0] != 'N':
                continue
            P = {p[2]: p for p in x[2] if p[0] == 'P'}
            if b'VertexFormat' in P and P[b'VertexFormat'][3][:1] == b'\x02':
                nv = int.from_bytes(P[b'NumVertexes'][3][:4], 'little')
                V = P[b'Vertexes'][3]
                if nv and len(V) == nv * 44:
                    import numpy as np
                    A = np.frombuffer(V, np.uint8).reshape(nv, 44)
                    P[b'Vertexes'][3] = np.concatenate([A[:, :28], A[:, 36:44]], axis=1).tobytes()
                    P[b'VertexFormat'][3] = b'\x01' + P[b'VertexFormat'][3][1:]
                    changed.append(b'vf2')
            walk2(x[2])
    walk2(items)
    return dump(mg, items), changed


# ---------------------------------------------------------------- collision (.phx)
# TW2 looks up Models\<mesh>[@scale].phx (scale written "@%d.%02d", e.g. @0.60). A .phx holds nodes of
# Type 2 (box: TMin/TMax + a child with the oriented box) and Type 1 (triangle mesh: Vertexes/Faces plus the
# PhysX-cooked copy in a child node, VISBoxData). RC's boxes are TW2's format; RC's meshes are cooked for PhysX 3,
# so they are cooked again for TW2's PhysX 2.8.3 with NVIDIA's cooking library (run in an emulator: nxcook.py).
import os as _os
RENDER_COLLISION = False
PREFER_RENDER_MESH = True
# meshes with no RC collision file: collision cooked from the named render parts only (hull, decks, keel,
# debris; not sails, ropes, rigging or carvings)
RENDER_PARTS = {}
# meshes left without collision, as in RC (the sunken galleon: its hull blocked the beach in TW2)
NO_COLLISION_MESHES = {'ships\\shipwreck_02\\shipwreck_02_1'}
NO_COLLISION = ('OUTSOURCING\\GRASSES', 'OUTSOURCING\\GROUND_01', '\\BUSH_')
_COOKER = None


def _cooker():
    global _COOKER
    if _COOKER is None:
        sys.path.insert(0, '/home/claude/physx/py')
        import nxcook
        _COOKER = nxcook.Cooker()
    return _COOKER


def _P(name, vt, val):
    return ['P', vt, name, val]


def _scale_box(node, s):
    import struct as st
    for x in node[2]:
        if x[0] == 'P' and x[2] in (b'TMin', b'TMax'):
            v = st.unpack('<4f', x[3]); x[3] = st.pack('<4f', v[0] * s, v[1] * s, v[2] * s, v[3])
        elif x[0] == 'P' and x[2] == b'SelfMatrix':
            m = list(st.unpack('<16f', x[3])); m[12] *= s; m[13] *= s; m[14] *= s; x[3] = st.pack('<16f', *m)
        elif x[0] == 'N':
            _scale_box(x, s)


def _normalize_box(node, s=1.0):
    """RC writes a box as a unit cube stretched by its matrix (and a ParentMatrix offset); TW2's boxes carry
    their real size in TMin/TMax with a pure rotation + position. Rewrite into TW2's form (times scale s)."""
    import struct as st, numpy as np
    ch = [y for y in node[2] if y[0] == 'N'][0]
    Q = {x[2]: x for x in ch[2] if x[0] == 'P'}
    S = np.array(st.unpack('<16f', Q[b'SelfMatrix'][3])).reshape(4, 4)
    PM = np.array(st.unpack('<16f', Q[b'ParentMatrix'][3])).reshape(4, 4)
    M = S @ np.linalg.inv(PM)                     # box space -> mesh space (row vectors)
    lo = np.array(st.unpack('<3f', Q[b'TMin'][3][:12])); hi = np.array(st.unpack('<3f', Q[b'TMax'][3][:12]))
    axes = M[:3, :3]; scale = np.linalg.norm(axes, axis=1); R = axes / scale[:, None]
    center = ((lo + hi) / 2) @ M[:3, :3] + M[3, :3]
    half = (hi - lo) / 2 * scale * s
    center = center * s
    N = np.eye(4); N[:3, :3] = R; N[3, :3] = center
    corners = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * half @ R + center
    q4 = lambda v: st.pack('<4f', v[0], v[1], v[2], 0.0)
    Q[b'TMin'][3] = q4(-half); Q[b'TMax'][3] = q4(half)
    Q[b'SelfMatrix'][3] = st.pack('<16f', *N.ravel()); Q[b'ParentMatrix'][3] = st.pack('<16f', *np.eye(4).ravel())
    for x in node[2]:
        if x[0] == 'P' and x[2] == b'TMin': x[3] = q4(corners.min(0))
        if x[0] == 'P' and x[2] == b'TMax': x[3] = q4(corners.max(0))


# TW2's own .phx files keep a mesh node's 'Vertexes' in the render mesh's axes and cook them in world axes:
# cooked = (V * SelfMatrix * inverse(ParentMatrix)) mapped (x, y, z) -> (-x, z, y), row vectors. Verified on all
# 1450 mesh nodes of TW2's x/all_Physx (diag/order.py). Our nodes carry identity matrices.
AXES = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))


def _mesh_node(V, F, sid, name):
    import struct as st, numpy as np
    V = np.asarray(V, '<f4').reshape(-1, 3); F = np.asarray(F).reshape(-1, 3)
    cooked = _cooker().cook((V.astype(float) @ np.array(AXES, float)).astype('<f4'), F)
    ident = st.pack('<16f', 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)
    return ['N', len(name) and 0 or 0, [
        _P(b'Type', 18, st.pack('<I', 1)), _P(b'Name', 22, name), _P(b'SelfID', 18, st.pack('<I', sid)),
        _P(b'SelfMatrix', 21, ident), _P(b'ParentMatrix', 21, ident),
        _P(b'BarrelBase', 18, st.pack('<I', 0)), _P(b'PAffected', 17, st.pack('<I', 0)),
        _P(b'NumFaces', 18, st.pack('<I', F.size)), _P(b'NumVertexes', 18, st.pack('<I', len(V))),
        _P(b'Faces', 23, F.astype('<u2').tobytes()),
        ['N', 0xffff0001, [_P(b'VISBoxSize', 18, st.pack('<I', len(cooked))), _P(b'VISBoxData', 23, cooked)]],
        _P(b'Vertexes', 23, V.tobytes()), _P(b'VertexFormat', 18, b'\x01\xff\xff\x00')]]


def rc_physic_index(root='/home/claude/rc/x_physic/Physic'):
    out = {}
    for r, _, fs in _os.walk(root):
        for f in fs:
            out[_os.path.relpath(_os.path.join(r, f), root).replace('/', '\\').lower()] = _os.path.join(r, f)
    return out


# shaders whose surfaces are see-through cut-outs (leaves, grass, nets): no collision for those parts
SEE_THROUGH = (b'metal_leafs', b'diffonly_alpha', b'leafs', b'grass', b'blend')


def _render_parts(render_vdf, s):
    """(vertices, triangles) of every visible LOD-0 part of a render mesh, scaled by s, minus see-through parts."""
    import struct as st, numpy as np
    from twx.tree import load
    mg, it = load(render_vdf); out = []
    def walk(lst):
        for x in lst:
            if x[0] != 'N':
                continue
            P = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
            if b'Vertexes' in P and st.unpack('<I', P.get(b'LODLevel', b'\0\0\0\0')[:4])[0] == 0:
                shaders = [{q[2]: q[3] for q in y[2] if q[0] == 'P'}.get(b'ShaderName', b'').lower() for y in x[2] if y[0] == 'N']
                if not any(k in sh for sh in shaders for k in SEE_THROUGH):
                    nv = st.unpack('<I', P[b'NumVertexes'][:4])[0]
                    stride = len(P[b'Vertexes']) // nv
                    V = np.frombuffer(P[b'Vertexes'], np.uint8).reshape(nv, stride)[:, :12].copy().view('<f4').reshape(-1, 3)
                    F = np.frombuffer(P[b'Faces'], '<u2').reshape(-1, 3).astype(np.int64)
                    M = np.eye(4)
                    if b'SelfMatrix' in P:
                        M = np.frombuffer(P[b'SelfMatrix'], '<f4').reshape(4, 4).astype(float)
                    if b'ParentMatrix' in P:
                        M = M @ np.linalg.inv(np.frombuffer(P[b'ParentMatrix'], '<f4').reshape(4, 4).astype(float))
                    if not np.allclose(M, np.eye(4)):
                        V = (np.c_[V, np.ones(len(V))] @ M)[:, :3].astype('<f4')
                    if len(F):
                        out.append((V * s, F))
            walk(x[2])
    walk(it)
    return out


def _chunks(parts, limit=20000):
    """Split parts into pieces of at most `limit` vertices (the cooked format uses 16-bit indexes)."""
    import numpy as np
    for V, F in parts:
        start = 0
        while start < len(F):
            used = {}; tris = []
            for t in F[start:]:
                new = list(dict.fromkeys(v for v in t if v not in used))   # degenerate triangles repeat a vertex
                if len(used) + len(new) > limit:
                    break
                for v in new:
                    used[v] = len(used)
                tris.append([used[v] for v in t]); start += 1
            order = np.empty(len(used), np.int64)
            for old, k in used.items():
                order[k] = old
            yield V[order], np.array(tris, np.int64)


def make_phx(mesh, scale, phys_index=None, render_vdf=None, tw2_phx=None):
    """TW2 .phx for an RC mesh at a scale, or None. One rule for every mesh: the collision is the visible
    geometry itself (cooked for PhysX 2.8.3), without see-through parts."""
    from twx.tree import dump
    base = mesh[:-4].lower(); s = round(scale, 2)
    if any(k.lower() in mesh.lower() for k in NO_COLLISION) or render_vdf is None:
        return None
    nodes = []
    for V, F in _chunks(_render_parts(render_vdf, s)):
        try:
            nodes.append(_mesh_node(V, F, len(nodes) + 1, b'Mesh'))
        except RuntimeError:
            pass
    if not nodes:
        return None
    for i, n in enumerate(nodes):
        n[1] = i
    return dump(b'\x9f\x99f\xf6', [['N', 0xffffffff, nodes]])


def scaled_tw2_phx(data, s):
    """A copy of TW2's own .phx scaled by s: every mesh node's points baked through its matrices, times s, recooked
    (identity matrices after); box nodes scaled in place. None if the file holds no mesh or box node."""
    import struct as st, numpy as np
    from twx.tree import load, dump
    magic, it = load(data); nodes = []
    def walk(lst):
        for x in lst:
            if x[0] != 'N':
                continue
            P = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
            typ = st.unpack('<I', P[b'Type'][:4])[0] if b'Type' in P else None
            if typ == 1 and b'Vertexes' in P:
                V = np.frombuffer(P[b'Vertexes'], '<f4').reshape(-1, 3).astype(float)
                M = np.frombuffer(P[b'SelfMatrix'], '<f4').reshape(4, 4).astype(float) if b'SelfMatrix' in P else np.eye(4)
                if b'ParentMatrix' in P:
                    M = M @ np.linalg.inv(np.frombuffer(P[b'ParentMatrix'], '<f4').reshape(4, 4).astype(float))
                V = (np.c_[V, np.ones(len(V))] @ M)[:, :3] * s
                F = np.frombuffer(P[b'Faces'], '<u2').reshape(-1, 3)
                nodes.append(_mesh_node(V.astype('<f4'), F, len(nodes) + 1, P.get(b'Name', b'Mesh')))
            elif typ == 2:
                import copy
                b = copy.deepcopy(x); _scale_box(b, s); nodes.append(b)
            else:
                walk(x[2])
    walk(it)
    if not nodes:
        return None
    for i, n in enumerate(nodes):
        n[1] = i
    return dump(magic, [['N', 0xffffffff, nodes]])


def phx_name(mesh, scale):
    s = round(scale, 2)
    return 'Models\\' + mesh[:-4] + ('' if s == 1 else '@%d.%02d' % (int(s), round((s - int(s)) * 100))) + '.phx'
