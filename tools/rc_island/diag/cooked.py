"""Find where the PHX 'Vertexes' list sits inside the cooked PhysX data (VISBoxData) and compare."""
import sys, numpy as np, struct as st
sys.path.insert(0,'/home/claude/twx'); from twx.tree import load
from colvsrender import nodes
def check(b, tag):
    mg,it=load(b)
    for d,P in nodes(it):
        if b'Vertexes' in P:
            V=np.frombuffer(P[b'Vertexes'],'<f4').reshape(-1,3)
            # cooked blob lives in a child node's VISBoxData
            yield V
    for d,P in nodes(it):
        if b'VISBoxData' in P:
            c=P[b'VISBoxData']
            print(tag,'cooked bytes',len(c),c[:24])
            i=c.find(V[0].tobytes()); j=c.find(V[1].tobytes())
            print('   first vertex found at',i,' second at',j)
            if i>=0:
                n=st.unpack_from('<I',c,i-8)[0], st.unpack_from('<I',c,i-4)[0]
                CV=np.frombuffer(c[i:i+len(V)*12],'<f4').reshape(-1,3)
                print('   u32 before vertices',n,' cooked==Vertexes:',np.array_equal(CV,V))
            else:
                # vertices may be reordered: compare AABB of any float run
                print('   vertices not found verbatim')
for path,tag in [('/home/claude/x/all_Physx/Models/I2/STONE/2_STONE_09/2_STONE_09_4.phx','TW2 stone')]:
    b=open(path,'rb').read(); list(check(b,tag))
