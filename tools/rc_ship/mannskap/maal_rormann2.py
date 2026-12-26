import sys; sys.argv=['x']; src=open('kam.py').read(); exec(src[:src.index("def res(q)")])
from scipy.optimize import least_squares
sys.path.insert(0,'/home/claude/tw2-expanded-world._/tools/rc_ship/mannskap'); import fk
B=fk.ani('/home/claude/mannrc/Models/SHIPS/CREW_WHEEL/ANI_CREW_WHEEL.chm'); th=np.linspace(0,2*np.pi,181)
def pj(cam,f,cen,X):
    d=(np.atleast_2d(X)-cam[:3])@R(*cam[3:6]).T; return np.c_[cen[0]+f*d[:,0]/d[:,2],cen[1]-f*d[:,1]/d[:,2]]
b1=lambda x,y:(1320+x/4.5,240+y/4.5); m1=lambda u,v:(1320+u/7.5,380+v/7.5); n2=lambda x,y:(840+x/5,200+y/5); n3=lambda u,v:(908+u/10,312+v/10)
G1=[((1.6,16.43,-20.02),b1(345,560)),((-6,7.6,-18.7),m1(1210,1035)),((-6,7.6,-16.3),m1(1340,905)),((-6,7.6,-10.9),m1(1610,610)),((-6,7.6,-8.5),m1(1725,520)),((-2.7,7.6,-18.5),m1(905,775)),((-2.7,7.8,-16.5),m1(1010,675)),((-2.7,7.6,-10.7),m1(1320,418)),((3.9,7.6,-18.5),m1(375,400))]
G2=[((1.6,16.43,-20.02),n2(903,455)),((-6,7.6,-18.7),n3(1880,632)),((-6,7.6,-16.3),n3(1840,545)),((-6.2,6.95,-19),n3(1890,705)),((9.2,7.6,-16.3),n3(68,565)),((-2.7,7.6,-18.5),n3(1490,622)),((-.7,7.6,-18.5),n3(1262,634)),((3.9,7.6,-18.5),n3(737,665)),((-.7,7.9,-16.5),n3(1205,482))]
E1=[b1(125,0)[0],b1(715,0)[0],b1(0,225)[1],b1(0,850)[1]]; E2=[n2(555,0)[0],n2(1215,0)[0],n2(0,110)[1],n2(0,718)[1]]
P1=[('Head',b1(1118,150)),('Neck',b1(1115,215)),('RightHand',b1(1470,300)),('RightForeArm',b1(1345,315)),('LeftFoot',m1(1440,215)),('RightFoot',m1(1915,430)),('RightLeg',b1(1165,690)),('Hips',b1(1095,500))]
P2=[('Head',n2(560,205)),('Neck',n2(545,310)),('LeftHand',n2(300,280)),('LeftForeArm',n2(335,400)),('Hips',n2(535,630)),('LeftLeg',n2(425,780)),('RightLeg',n2(690,770))]
S_=[((1267,339.5),G1,E1,P1),((967,285),G2,E2,P2)]
def kres(cam,f,r,s):
    cen,G,E,_=s; p=pj(cam,f,cen,np.array([g[0] for g in G])); c=np.c_[1.6+r*np.cos(th),16.43+r*np.sin(th),np.full(181,-19.2)]; e=pj(cam,f,cen,c)
    return np.r_[(p-np.array([g[1] for g in G])).ravel(),(np.array([e[:,0].min(),e[:,0].max(),e[:,1].min(),e[:,1].max()])-E)*.7]
def tot(v): return np.r_[kres(v[:6],v[12],v[13],S_[0]),kres(v[6:12],v[12],v[13],S_[1]),(v[13]-5.4)*2]
b=None
for s in range(60):
    q=np.random.default_rng(s); v0=np.r_[-16+q.normal()*4,32+q.normal()*4,-45+q.normal()*5,.95+q.normal()*.15,-.4,0,8+q.normal()*4,37+q.normal()*4,-57+q.normal()*8,-.1,-.5,0,q.uniform(350,700),5.4]
    try:r=least_squares(tot,v0,loss='soft_l1',max_nfev=1500)
    except Exception: continue
    if b is None or r.cost<b.cost:b=r
v=b.x; print('kost',b.cost.round(1),'f',v[12].round(),'rim',v[13].round(2)); 
for s,c in zip(S_,(v[:6],v[6:12])): print(c.round(2),kres(c,v[12],v[13],s).round(1).tolist())
for s,c,nm in zip(S_,(v[:6],v[6:12]),('bilde1','bilde2')):
    P=s[3]; I=np.array([p[1] for p in P]); out=[]
    for fr in range(0,861,10):
        K=fk.pose(B,fr); X=np.array([K[p[0]] for p in P]); r=least_squares(lambda V:np.r_[((pj(c,v[12],s[0],X+V)-I)/3).ravel(),(V[1]-6.4)/2],[2,6.4,-8],loss='soft_l1'); out.append((r.cost,fr,r.x))
    out.sort(key=lambda t:t[0]); print(nm,[(round(o[0],1),o[1],o[2].round(1).tolist()) for o in out[:5]])
print('--- uten hoeydeantakelse')
for s,c,nm in zip(S_,(v[:6],v[6:12]),('bilde1','bilde2')):
    P=s[3]; I=np.array([p[1] for p in P]); out=[]
    for fr in range(0,861,10):
        K=fk.pose(B,fr); X=np.array([K[p[0]] for p in P]); r=least_squares(lambda V:((pj(c,v[12],s[0],X+V)-I)/3).ravel(),[2,3,-8],loss='soft_l1'); out.append((r.cost,fr,r.x))
    out.sort(key=lambda t:t[0]); print(nm,[(round(o[0],1),o[1],o[2].round(1).tolist()) for o in out[:4]])
from skip import R as M
def dekk(x,z):
    h=[]
    for r in M:
        if r[1] or 'WHEEL' in r[0]: continue
        T=r[3][r[4].astype(int)]; a,b_,c_=T[:,0],T[:,1],T[:,2]; p=np.array([x,z]); 
        def k(p1,p2): return (p2[:,0]-p1[:,0])*(z-p1[:,2])-(p2[:,2]-p1[:,2])*(x-p1[:,0])
        k1,k2,k3=k(a,b_),k(b_,c_),k(c_,a); i=((k1>=0)&(k2>=0)&(k3>=0))|((k1<=0)&(k2<=0)&(k3<=0)); d=k1+k2+k3
        for j in np.where(i&(abs(d)>1e-6))[0]: h.append((round(float((k2[j]*a[j,1]+k3[j]*b_[j,1]+k1[j]*c_[j,1])/d[j]),1),r[0][:18]))
    return sorted(set(q for q in h if -6<q[0]<20))
for n_,(x,z) in {'rorplass':(1.6,-24),'venstre fot':(4,-24),'høyre fot':(-1,-25),'bilde1 fot':(-5,0),'bilde2':(6,-14)}.items(): print(n_,dekk(x,z))
