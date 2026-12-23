"""Verify, on TW2's own PHX files, the transform that turns a mesh node's 'Vertexes' into its cooked PhysX
vertices. Each mesh node is paired with the cooked blob in its OWN child node (0xffff0001)."""
import sys, glob, struct as st, numpy as np, collections
sys.path.insert(0,'/home/claude/twx'); from twx.tree import load
from scipy.spatial import cKDTree
AX=np.array([[-1,0,0],[0,0,1],[0,1,0]],float)          # (x,y,z) -> (-x, z, y), row vectors: v @ AX
def mesh_nodes(it):
    for x in it:
        if x[0]!='N': continue
        P={p[2]:p[3] for p in x[2] if p[0]=='P'}
        kids=[y for y in x[2] if y[0]=='N']
        blob=None
        for y in kids:
            Q={p[2]:p[3] for p in y[2] if p[0]=='P'}
            if b'VISBoxData' in Q: blob=Q[b'VISBoxData']
        if b'Vertexes' in P and blob is not None and blob[4:8]==b'MESH':
            yield P, blob
        yield from mesh_nodes(kids)
def cooked_verts(blob):
    nv=st.unpack_from('<I',blob,28)[0]; return np.frombuffer(blob[36:36+nv*12],'<f4').reshape(-1,3).astype(float)
def M(P,k): return np.frombuffer(P[k],'<f4').reshape(4,4).astype(float) if k in P else np.eye(4)
def hyps(P):
    V=np.frombuffer(P[b'Vertexes'],'<f4').reshape(-1,3).astype(float)
    S=M(P,b'SelfMatrix'); PM=M(P,b'ParentMatrix'); h=lambda A: np.c_[V,np.ones(len(V))]@A
    return {'map(V)':V@AX,
            'map(V*Self) [row]':h(S)[:,:3]@AX,
            'map(V*Self^T) [col]':h(S.T)[:,:3]@AX,
            'map(V*Self*inv(Parent))':h(S@np.linalg.inv(PM))[:,:3]@AX,
            'map(V)*Self':(np.c_[V@AX,np.ones(len(V))]@S)[:,:3]}, S, PM
if __name__=='__main__':
    files=sorted(glob.glob('/home/claude/x/all_Physx/Models/**/*.phx',recursive=True))
    C=collections.Counter(); n=0; nonid=0; fail=[]
    for p in files:
        mg,it=load(open(p,'rb').read())
        for P,blob in mesh_nodes(it):
            CV=cooked_verts(blob); t=cKDTree(CV); H,S,PM=hyps(P); n+=1
            ident=np.allclose(S,np.eye(4),atol=1e-6); nonid+= not ident
            scale=max(1.0,np.abs(CV).max())
            ok=[k for k,X in H.items() if len(X)==len(CV) and t.query(X)[0].max()<1e-4*scale]
            C[(('identity Self' if ident else 'non-identity Self'),tuple(ok))]+=1
            if not ok and len(fail)<5: fail.append((p.split('all_Physx/')[1],len(P[b'Vertexes'])//12,len(CV)))
    print(len(files),'files,',n,'mesh nodes,',nonid,'with non-identity SelfMatrix')
    for k,v in C.most_common(): print('  ',v,k)
    print('unmatched examples (file, Vertexes count, cooked count):',fail)
