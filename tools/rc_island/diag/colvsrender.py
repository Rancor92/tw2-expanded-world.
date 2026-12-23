"""Compare a mesh's collision vertices (PHX) with its render vertices (VDF LOD0): bounding boxes and how far
collision points sit outside/inside the render surface (signed distance via nearest render triangle)."""
import sys, struct as st, numpy as np
sys.path.insert(0,'/home/claude/twx'); sys.path.insert(0,'/home/claude/island')
from twx import wd; from twx.tree import load
import assets
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
def nodes(it, depth=0):
    for x in it:
        if x[0]=='N':
            P={p[2]:p[3] for p in x[2] if p[0]=='P'}
            yield depth,P
            yield from nodes(x[2],depth+1)
def phx_parts(path_or_bytes):
    b=path_or_bytes if isinstance(path_or_bytes,bytes) else open(path_or_bytes,'rb').read()
    mg,it=load(b); out=[]
    for d,P in nodes(it):
        if b'Vertexes' in P:
            V=np.frombuffer(P[b'Vertexes'],'<f4').reshape(-1,3)
            M=np.frombuffer(P[b'SelfMatrix'],'<f4').reshape(4,4) if b'SelfMatrix' in P else None
            out.append((V,M,P.get(b'Name',b'')))
    return out
def render(name):
    a=wd.Archive('/home/claude/rcis/graphics_utdrag.wd')
    b=a.read(name); mg,it=load(b)
    mats=[]
    for d,P in nodes(it):
        if b'Vertexes' in P and b'SelfMatrix' in P: mats.append(np.frombuffer(P[b'SelfMatrix'],'<f4').reshape(4,4))
    return assets._render_parts(b,1.0), mats
def dist_to_mesh(P, V, F):
    # unsigned distance from each point to nearest render vertex/triangle centroid (cheap proxy)
    C=np.vstack([V, V[F].mean(1)])
    from scipy.spatial import cKDTree
    return cKDTree(C).query(P)[0]
if __name__=='__main__':
    vdf, phx = sys.argv[1], sys.argv[2]
    parts, rmats = render(vdf)
    RV=np.vstack([v for v,f in parts]); off=0; RF=[]
    for v,f in parts: RF.append(f+off); off+=len(v)
    RF=np.vstack(RF)
    print('render parts',len(parts),'verts',len(RV),'AABB',RV.min(0).round(3),RV.max(0).round(3))
    print('render node matrices (non-identity?)',[bool(not np.allclose(m,np.eye(4))) for m in rmats][:8])
    data=open(phx,'rb').read() if not phx.startswith('ours:') else None
    for V,M,nm in phx_parts(phx):
        print('phx node',nm,'verts',len(V),'AABB',V.min(0).round(3),V.max(0).round(3),'SelfMatrix identity:',None if M is None else bool(np.allclose(M,np.eye(4))))
        d=dist_to_mesh(V,RV,RF)
        ext=(RV.max(0)-RV.min(0)); cext=(V.max(0)-V.min(0))
        print('   extent ratio collision/render per axis',(cext/ext).round(3),' point-to-render distance mean %.3f max %.3f'%(d.mean(),d.max()))
