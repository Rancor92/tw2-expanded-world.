"""Re-cook TW2's own reference meshes with our exporter and compare with TW2's cooked data."""
import sys, numpy as np, struct as st
sys.path.insert(0,'/home/claude/twx'); sys.path.insert(0,'/home/claude/island'); sys.path.insert(0,'/home/claude/diag')
import assets
from twx.tree import load
from order import mesh_nodes, cooked_verts
from scipy.spatial import cKDTree
def summary(data):
    out=[]
    for P,blob in mesh_nodes(load(data)[1]):
        CV=cooked_verts(blob); nv,nt=st.unpack_from('<II',blob,28)
        out.append(dict(flags=st.unpack_from('<I',blob,12)[0],nv=nv,nt=nt,lo=CV.min(0),hi=CV.max(0),CV=CV,
                        numfaces=st.unpack('<I',P[b'NumFaces'][:4])[0]))
    return out
def same_points(A,B):
    return max(cKDTree(B).query(A)[0].max(), cKDTree(A).query(B)[0].max())
if __name__=='__main__':
    for rel in ['I2/STONE/2_STONE_09/2_STONE_09_4.phx','I1/ROCKS/ROCK_02/1_rock_02_1.phx','I1/ROCKS/ROCK_02/1_rock_02_5.phx']:
        ref=open('/home/claude/x/all_Physx/Models/'+rel,'rb').read()
        ours=assets.scaled_tw2_phx(ref,1.0)
        R=summary(ref); O=summary(ours)
        print(rel,'nodes ref',len(R),'ours',len(O))
        for r,o in zip(R,O):
            print('   flags %#x/%#x  verts %d/%d  tris %d/%d  NumFaces %d/%d  point-set distance %.2e'%(
                r['flags'],o['flags'],r['nv'],o['nv'],r['nt'],o['nt'],r['numfaces'],o['numfaces'],same_points(r['CV'],o['CV'])))
