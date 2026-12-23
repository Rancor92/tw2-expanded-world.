import sys,struct,numpy as np
sys.path.insert(0,'/home/claude/twx'); from twx.tree import load
def mat(v): return np.frombuffer(v[:64],np.float32).reshape(4,4).astype(np.float64)
def points(path, lod0=True):
    """Drawn mesh points of a vdf in model space: V * SelfMatrix * ParentMatrix^-1 (row vectors)."""
    m,it=load(open(path,'rb').read()); out=[]
    def walk(items):
        for x in items:
            if x[0]!='N': continue
            P={p[2]:p[3] for p in x[2] if p[0]=='P'}
            if b'VertexFormat' in P and b'Vertexes' in P and (not lod0 or struct.unpack('<i',P.get(b'LODLevel',b'\0'*4)[:4])[0]==0):
                n=struct.unpack('<i',P[b'NumVertexes'][:4])[0]; st=len(P[b'Vertexes'])//n
                V=np.frombuffer(P[b'Vertexes'],np.uint8).reshape(n,st)[:,:12].copy().view(np.float32).reshape(n,3).astype(np.float64)
                H=np.c_[V,np.ones(n)]
                if b'SelfMatrix' in P: H=H@mat(P[b'SelfMatrix'])
                if b'ParentMatrix' in P: H=H@np.linalg.inv(mat(P[b'ParentMatrix']))
                out.append(H[:,:3])
            walk(x[2])
    walk(it)
    return np.vstack(out) if out else np.zeros((0,3))
