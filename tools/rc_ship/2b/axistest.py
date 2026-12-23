"""Axis test: TW2 objects that have both a .phs (dynamic actor) and a .phx (primitives). Hypothesis:
phs.pos = A(local_draw_pos), phs.rot = R_draw(3x3, rows) * A ... with A(x,y,z) = (-x, z, y);
local_draw = SelfMatrix * ParentMatrix^-1 ; box half extents equal (child TMax)."""
import glob, os, sys, struct, numpy as np
sys.path.insert(0, '.'); import phs, phxprim
P = '/home/claude/x/all_Physx/'
A = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)   # row-vector map: v_phs = v_draw @ A
s = set(os.path.splitext(f)[0] for f in glob.glob(P + '**/*.phs', recursive=True))
both = sorted(b for b in s if os.path.exists(b + '.phx'))
res = []
for b in both:
    try:
        h, shp = phs.read(open(b + '.phs', 'rb').read())
    except Exception as e:
        res.append((b, 'phs variant', str(e)[:30])); continue
    pr = phxprim.prims(open(b + '.phx', 'rb').read())
    pr = [p for p in pr if p['self'] is not None]
    if not pr: res.append((b, 'phx has no primitives', '')); continue
    best = []
    for sh in shp:
        R = np.array(sh['rot']).reshape(3, 3); pos = np.array(sh['pos'])
        errs = []
        for p in pr:
            S = np.array(p['self']); Pm = np.array(p['parent'])
            L = S @ np.linalg.inv(Pm)
            sc = np.linalg.norm(L[:3, :3], axis=1)
            Rd = L[:3, :3] / sc[:, None]; td = L[3, :3]
            ext = np.array(p['ctmax']) * sc
            e_pos = np.abs(td @ A - pos).max()
            e_rot = np.abs(Rd @ A - R).max()
            n = len(sh['dims'])
            e_dim = np.abs(np.sort(ext)[:n] - np.sort(sh['dims'])[:n]).max() if sh['type'] == 0 else np.nan
            errs.append((e_pos + e_rot, e_pos, e_rot, e_dim, p['name']))
        best.append(min(errs))
    res.append((b, 'ok', best))
for b, st, v in res:
    nm = b.split('all_Physx/')[1]
    if st != 'ok': print(nm, st, v); continue
    print(nm, ' '.join('pos%.3g/rot%.3g/dim%.3g' % (e[1], e[2], e[3]) for e in v))
