"""For TW2's own PHX files: find the exact axis mapping between the 'Vertexes' list (render axes) and the cooked
PhysX vertices."""
import sys,struct as st,numpy as np,glob,itertools,collections
sys.path.insert(0,'/home/claude/twx'); from twx.tree import load
from colvsrender import nodes
def pairs(b):
    mg,it=load(b); V=None; res=[]
    for d,P in nodes(it):
        if b'Vertexes' in P and b'VertexFormat' in P: V=np.frombuffer(P[b'Vertexes'],'<f4').reshape(-1,3)
        if b'VISBoxData' in P and V is not None:
            c=P[b'VISBoxData']
            if c[4:8]!=b'MESH': continue
            nv=st.unpack_from('<I',c,28)[0]; CV=np.frombuffer(c[36:36+nv*12],'<f4').reshape(-1,3); res.append((V,CV))
    return res
def mapping(V,CV):
    A=set(map(tuple,np.round(CV,4)))
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product((1,-1),repeat=3):
            T=V[:,perm]*np.array(sg)
            B=set(map(tuple,np.round(T,4)))
            if B==A: return perm,sg
    return None
C=collections.Counter(); n=0
for p in sorted(glob.glob('/home/claude/x/all_Physx/Models/**/*.phx',recursive=True))[::25]:
    for V,CV in pairs(open(p,'rb').read()):
        C[mapping(V,CV)]+=1; n+=1
print(n,'mesh nodes checked;',dict(C))
