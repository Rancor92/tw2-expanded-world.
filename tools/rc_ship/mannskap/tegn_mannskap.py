import sys,struct,io,numpy as np
sys.path.insert(0,'/tmp'); from fk import *; from twx import wd; from PIL import Image
a=wd.Archive('/mnt/user-data/outputs/runde6/ZZ_RCSkonnert_6b.wd'); N={n.lower().split('\\')[-1]:n for n in a.names()}
def mesh(b):
    for x in load(b)[1][0][2]:
        if x[0]=='N':
            P={p[2]:p[3] for p in x[2] if p[0]=='P'}
            if P[b'LODLevel'][0]==0:
                m=[c for c in x[2] if c[0]=='N' and c[1]==0xffffff03][0]; Q={p[2]:p[3].split(b'\0')[0] for p in m[2] if p[0]=='P'}; yield P,Q
if len(sys.argv)<2:
    P,Q=next(mesh(a.read('Models\\MOD\\RC\\MANN_1.chv')))
    for k in (b'PAffected',b'NumBones',b'BoneIDS',b'BonesByName',b'BindMatrix',b'SelfMatrix'): print(k,len(P[k]),P[k][:90])
    V=np.frombuffer(P[b'Vertexes'],np.uint8).reshape(-1,52); print(V[0],V[0,:28].tobytes()[:12],np.frombuffer(V[0,12:28].tobytes(),'<f4')); p=V[:,:12].copy().view('<f4'); print(p.min(0),p.max(0))
def skinn(b,anim,f):
    B=ani_m(anim,f); 
    for P,Q in mesh(b):
        n=struct.unpack('<i',P[b'NumVertexes'][:4])[0]; V=np.frombuffer(P[b'Vertexes'],np.uint8).reshape(n,52); v=np.c_[V[:,:12].copy().view('<f4').reshape(n,3),np.ones(n)]
        W=V[:,12:24].copy().view('<f4').reshape(n,3); I=V[:,24:28]; nb=struct.unpack('<i',P[b'NumBones'][:4])[0]; nm=[P[b'BoneIDS'][i*(1024//16 if 0 else 0):] for i in range(0)]
        S=P[b'BoneIDS']; k=len(S)//nb; nm=[S[i*k:(i+1)*k].split(b'\0')[0].decode('latin1') for i in range(nb)]; BM=np.frombuffer(P[b'BindMatrix'],'<f4').reshape(-1,4,4)
        M=np.array([np.linalg.inv(BM[i])@B[nm[i]] for i in range(nb)]); w4=np.c_[W,np.clip(1-W.sum(1),0,1)]
        p=sum(w4[:,j:j+1]*np.einsum('ni,nij->nj',v,M[np.clip(I[:,j],0,nb-1)]) for j in range(4))[:,:3]
        F=np.frombuffer(P[b'Faces'],'<u2')[:struct.unpack('<i',P[b'NumFaces'][:4])[0]].reshape(-1,3); yield p,V[:,36:44].copy().view('<f4').reshape(n,2),F,Q.get(b'TexS0',b'').decode('latin1')
def ani_m(B,f):
    W={}
    def g(n):
        if n in W: return W[n]
        d=B[n]; M=np.eye(4)
        if 'ROT' in d:
            q=samp(d['ROT'],f); M[:3,:3]=rot(q/np.linalg.norm(q)); M[3,:3]=samp(d['TRN'],f)[:3]
        if d['par'] in B: M=M@g(d['par'])
        W[n]=M; return M
    for n in B: g(n)
    return W
class Bilde:
    def __init__(s,W,H): s.i=np.zeros((H,W,3))+np.array((140,170,205)); s.z=np.full((H,W),-1e9)
    def tri(s,p,uv,F,T,skala,cx,cy,az):
        c,n=np.cos(az),np.sin(az); x=(p[:,0]*c+p[:,2]*n)*skala+cx; y=cy-(p[:,1]+.25*(-p[:,0]*n+p[:,2]*c)*-1)*skala; z=-p[:,0]*n+p[:,2]*c; H,W=s.z.shape
        for f in F:
            X,Y,Z=x[f],y[f],z[f]; a0,a1,b0,b1=int(max(0,X.min())),int(min(W-1,X.max()+1)),int(max(0,Y.min())),int(min(H-1,Y.max()+1))
            if a1<=a0 or b1<=b0: continue
            d=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
            if abs(d)<1e-6: continue
            gx,gy=np.meshgrid(np.arange(a0,a1+1),np.arange(b0,b1+1)); a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/d; b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/d; e=1-a-b
            k=(a>=-.01)&(b>=-.01)&(e>=-.01); zz=a*Z[0]+b*Z[1]+e*Z[2]; k&=zz>s.z[b0:b1+1,a0:a1+1]
            if T is not None:
                h,w=T.shape[:2]; u=(a*uv[f[0],0]+b*uv[f[1],0]+e*uv[f[2],0])%1; v=(a*uv[f[0],1]+b*uv[f[1],1]+e*uv[f[2],1])%1; px=T[(v*(h-1)).astype(int),(u*(w-1)).astype(int)]; k&=px[...,3]>100; col=px[...,:3]
            else: col=np.full(a.shape+(3,),70.)
            s.i[b0:b1+1,a0:a1+1][k]=col[k]; s.z[b0:b1+1,a0:a1+1][k]=zz[k]
if len(sys.argv)>1:
    C={}
    def T(n):
        k=n.lower()
        if k not in C:
            try: C[k]=np.asarray(Image.open(io.BytesIO(a.read(N[k]))).convert('RGBA').resize((512,512)))
            except Exception: C[k]=None
        return C[k]
    import glob; can=glob.glob('/home/claude/rc_ship_2a/conv/rc/graphics.wd/Models/SHIPS/CANNONS/CANNON_01.vdf'); cm=[]
    def nod(x):
        for i in x:
            if i[0]=='N':
                P={p[2]:p[3] for p in i[2] if p[0]=='P'}
                if b'Vertexes' in P and P.get(b'LODLevel',b'\0')[0]==0:
                    n=struct.unpack('<i',P[b'NumVertexes'][:4])[0]; V=np.frombuffer(P[b'Vertexes'],np.uint8).reshape(n,-1); p=np.c_[V[:,:12].copy().view('<f4').reshape(n,3),np.ones(n)]; M=np.eye(4)
                    if b'SelfMatrix' in P: M=M@np.frombuffer(P[b'SelfMatrix'][:64],'<f4').reshape(4,4)
                    if b'ParentMatrix' in P: M=M@np.linalg.inv(np.frombuffer(P[b'ParentMatrix'][:64],'<f4').reshape(4,4))
                    cm.append(((p@M)[:,:3],np.frombuffer(P[b'Faces'],'<u2')[:struct.unpack('<i',P[b'NumFaces'][:4])[0]].reshape(-1,3)))
                nod(i[2])
    nod(load(open(can[0],'rb').read())[1])
    G=Bilde(1560,900)
    for i,(m,f) in enumerate(((1,0),(2,300),(3,364),(4,200),(5,0),(6,310))):
        A=ani_of=ani('/home/claude/mannrc/Models/SHIPS/CREW_CANNON/ANI_CREW_CANNON.chm'); cx,cy=260+520*(i%3),390+430*(i//3)
        for p,F in cm: G.tri(p,None,F,None,13,cx,cy,.6)
        for p,uv,F,t in skinn(a.read('Models\\MOD\\RC\\MANN_%d.chv'%m),A,f): G.tri(p,uv,F,T(t),13,cx,cy,.6)
    Image.fromarray(G.i.astype(np.uint8)).save('/tmp/mann.png')
