import sys,struct as st,numpy as np, glob
sys.path.insert(0,'/home/claude/twx'); from twx.tree import load; from twx import wd
from colvsrender import nodes
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
def info(b,tag):
    mg,it=load(b); V=None; out=[]
    for d,P in nodes(it):
        if b'Vertexes' in P: V=np.frombuffer(P[b'Vertexes'],'<f4').reshape(-1,3)
        if b'VISBoxData' in P:
            c=P[b'VISBoxData']; ver,flags=st.unpack_from('<II',c,8); nv,nt=st.unpack_from('<II',c,28)
            CV=np.frombuffer(c[36:36+nv*12],'<f4').reshape(-1,3)
            out.append((flags,nv,nt,CV.min(0).round(3),CV.max(0).round(3),None if V is None else (V.min(0).round(3),V.max(0).round(3))))
    print(tag)
    for o in out[:4]: print('   flags %#x verts %d tris %d cooked AABB %s %s | Vertexes AABB %s'%o)
info(open('/home/claude/x/all_Physx/Models/I2/STONE/2_STONE_09/2_STONE_09_4.phx','rb').read(),'TW2 2_STONE_09_4')
a=wd.Archive('/tmp/isl/ZZ_RCIsland_5.wd')
for n in ['Models\\OUTSOURCING\\ROCK_02\\WORK1\\OS_WORK1_7.phx','Models\\ROCKS_AND_STONES\\STONES\\STONE_01_1.phx']:
    info(a.read(n),'ours '+n)
