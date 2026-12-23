import glob, os, sys, numpy as np
sys.path.insert(0, '.'); import phs, phxprim
A = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
def box_pts(c, R, e):
    return [c + np.array([sx, sy, sz]) * e @ R for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
def phs_aabb(shapes):
    P = []
    for x in shapes:
        R = np.array(x['rot']).reshape(3, 3); c = np.array(x['pos'])
        if x['type'] == 0: P += box_pts(c, R, np.array(x['dims']))
        elif x['type'] == 2:
            r, h = x['dims']; ax = np.array([0, 1, 0]) @ R
            for t in (-1, 1): P += [c + ax * t * (h / 2) + d for d in list(np.eye(3) * r) + list(-np.eye(3) * r)]
        else:
            r = x['dims'][0]; P += [c + d for d in list(np.eye(3) * r) + list(-np.eye(3) * r)]
    P = np.array(P); return P.min(0), P.max(0)
def phx_aabb(prims, mapA=True):
    P = []
    for p in prims:
        if p['self'] is None: continue
        L = np.array(p['self']) @ np.linalg.inv(np.array(p['parent']))
        sc = np.linalg.norm(L[:3, :3], axis=1); R = L[:3, :3] / sc[:, None]; e = np.array(p['ctmax']) * sc
        pts = box_pts(L[3, :3], R, e)
        P += [q @ A if mapA else q for q in pts]
    P = np.array(P); return P.min(0), P.max(0)
if __name__ == '__main__':
    base = '/home/claude/x/all_Physx/'
    for b in sorted(os.path.splitext(f)[0] for f in glob.glob(base + '**/*.phs', recursive=True)):
        if not os.path.exists(b + '.phx'): continue
        try: h, s = phs.read(open(b + '.phs', 'rb').read())
        except Exception: continue
        pr = phxprim.prims(open(b + '.phx', 'rb').read())
        if not s or not any(p['self'] is not None for p in pr): continue
        a0, a1 = phs_aabb(s); bA0, bA1 = phx_aabb(pr, True); b0, b1 = phx_aabb(pr, False)
        size = np.maximum(a1 - a0, 1e-3)
        errA = np.abs(np.r_[a0 - bA0, a1 - bA1]).max(); err0 = np.abs(np.r_[a0 - b0, a1 - b1]).max()
        print('%-48s phs %s..%s | phx@A %s..%s | maxdiff with A %.2f, without A %.2f (size %s)' % (
            b.split('all_Physx/')[1][-48:], np.round(a0, 1), np.round(a1, 1), np.round(bA0, 1), np.round(bA1, 1), errA, err0, np.round(size, 1)))
