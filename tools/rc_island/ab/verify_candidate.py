"""Read back every candidate .phx and check it against (a) its own Vertexes under TW2's rule, (b) the visible
geometry (RC meshes) or TW2's reference x scale (pre-scaled TW2 meshes), (c) the original file it replaces."""
import sys, os, struct as st, numpy as np, hashlib, glob
sys.path.insert(0,'/home/claude/twx'); sys.path.insert(0,'/home/claude/island'); sys.path.insert(0,'/home/claude/diag')
from twx.tree import load; from twx import wd
import assets
from order import mesh_nodes, cooked_verts
from scipy.spatial import cKDTree
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
AX=np.array(assets.AXES,float)
def nodes(data):
    out=[]
    for P,blob in mesh_nodes(load(data)[1]):
        V=np.frombuffer(P[b'Vertexes'],'<f4').reshape(-1,3).astype(float)
        S=np.frombuffer(P[b'SelfMatrix'],'<f4').reshape(4,4); PM=np.frombuffer(P[b'ParentMatrix'],'<f4').reshape(4,4)
        out.append(dict(V=V,CV=cooked_verts(blob),flags=st.unpack_from('<I',blob,12)[0],nv=st.unpack_from('<I',blob,28)[0],
                        nt=st.unpack_from('<I',blob,32)[0],numfaces=st.unpack('<I',P[b'NumFaces'][:4])[0],nfidx=len(P[b'Faces'])//2,
                        ident=bool(np.allclose(S,np.eye(4)) and np.allclose(PM,np.eye(4)))))
    return out
def d2(A,B):
    if len(A)==0 or len(B)==0: return float('nan')
    return max(cKDTree(B).query(A)[0].max(), cKDTree(A).query(B)[0].max())
src={}
for p in ['/home/claude/rcis/graphics_utdrag.wd','/home/claude/rcis2/graphics_utdrag.wd']:
    a=wd.Archive(p)
    for n in a.names(): src.setdefault(n.lower(),(a,n))
orig={}
for f in glob.glob('/tmp/isl/ZZ_RCIsland_*.wd'):
    a=wd.Archive(f)
    for n in a.names():
        if n.lower().endswith('.phx'): orig[n]=a.read(n)
fails=0
for line in open('/home/claude/ab/phx_candidate/MANIFEST.txt'):
    sha,size,name,what,arch=line.rstrip('\n').split('\t')
    path=os.path.join('/home/claude/ab/phx_candidate',*name.split('\\')); data=open(path,'rb').read()
    assert hashlib.sha256(data).hexdigest()==sha
    N=nodes(data); allV=np.vstack([n['V'] for n in N]); allC=np.vstack([n['CV'] for n in N])
    rule=max(d2(n['V']@AX,n['CV']) for n in N)
    fmt=all(n['ident'] and n['numfaces']==n['nfidx'] for n in N)
    sc=1.0
    import re; m=re.match(r'Models\\(.*?)(?:@(\d+)\.(\d\d))?\.phx$',name); mesh=m.group(1)+'.vdf'
    if m.group(2): sc=int(m.group(2))+int(m.group(3))/100
    if what.startswith('rc'):
        a,real=src['models\\'+mesh.lower()]
        R=np.vstack([v for v,f in assets._render_parts(a.read(real),sc)]) if assets._render_parts(a.read(real),sc) else np.zeros((0,3))
        vis=d2(allC, R.astype(float)@AX)            # cooked points vs visible points in world axes
        o=nodes(orig[name]); oC=np.vstack([x['CV'] for x in o])
        cmp='orig nodes %d verts %d -> %d / %d; orig cooked == visible (unmapped) %.1e; new bounds == mapped orig bounds %s'%(
            len(o),len(oC),len(N),len(allC), d2(oC,R.astype(float)), np.allclose(np.sort(allC.min(0)),np.sort(np.minimum((oC@AX).min(0),(oC@AX).min(0))),atol=1e-3) and np.allclose((oC@AX).min(0),allC.min(0),atol=1e-3) and np.allclose((oC@AX).max(0),allC.max(0),atol=1e-3))
        ok = rule<1e-4*max(1,np.abs(allC).max()) and vis<1e-4*max(1,np.abs(allC).max()) and fmt
    else:
        ref=open('/home/claude/x/all_Physx/Models/'+'/'.join(mesh[:-4].split('\\')).replace('1_ROCK_02_','1_rock_02_')+'.phx','rb').read()
        RC=np.vstack([x['CV'] for x in nodes(ref)])
        vis=d2(allC, RC*sc)
        ratio=(allC.max(0)-allC.min(0))/(RC.max(0)-RC.min(0))
        cmp='TW2 reference cooked verts %d, ours %d; extent ratio vs reference %s'%(len(RC),len(allC),np.round(ratio,4))
        ok = rule<1e-4*max(1,np.abs(allC).max()) and vis<1e-4*max(1,np.abs(allC).max()) and fmt and np.allclose(ratio,sc,atol=1e-4)
    fails+= not ok
    print(('OK  ' if ok else 'FAIL'),name,'| nodes %d verts %d tris %d flags %s | rule %.1e | vs %s %.1e | %s'%(
        len(N),len(allC),sum(n['nt'] for n in N),sorted({hex(n['flags']) for n in N}),rule,'visible' if what.startswith('rc') else 'TW2ref*s',vis,cmp))
print('failures',fails)
