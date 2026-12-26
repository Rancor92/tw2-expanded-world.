import numpy as np
from scipy.optimize import least_squares
C=np.array([1267,339.5])
L=[((1.6,16.43,-20),(1396.7,364.4),1),((-6.25,5.5,-8.2),(1549,449),1.5),((-6.25,5.5,-19),(1494,520),2),((-30.7,-15,95),(1845,327),4),((33.9,-15,95),(1590,252),4),((-33.5,-17,175),(1870,257),4)]
def R(y,p,r):
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    f=np.array([sy*cp,sp,cy*cp]); h=np.array([-cy,0,sy]); u=np.cross(h,f); 
    return np.array([cr*h+sr*u,-sr*h+cr*u,f])
def proj(q,X):
    d=(np.atleast_2d(X)-q[:3])@R(*q[3:6]).T; return np.c_[C[0]+q[6]*d[:,0]/d[:,2],C[1]-q[6]*d[:,1]/d[:,2]],d[:,2]
A=np.array([l[0] for l in L],float); I=np.array([l[1] for l in L]); w=np.array([1/l[2] for l in L])[:,None]
def res(q): 
    p,z=proj(q,A); return np.r_[((p-I)*w).ravel(),(q[6]-550)/150,q[5]*20,np.minimum(z,1)*0]
best=None
for y0 in (-.6,-.3,0,.3,.6):
  for d in (30,60,90):
    for h in (30,50):
      q0=[-np.sin(y0)*d,h,-20-np.cos(y0)*d,y0,-.5,0,550]; r=least_squares(res,q0,max_nfev=4000)
      if (proj(r.x,A)[1]>0).all() and (best is None or r.cost<best.cost): best=r
if __name__=='__main__':
    print(best.cost,best.x.round(3)); print((proj(best.x,A)[0]-I).round(1))
    from PIL import Image,ImageDraw; from skip import R as M
    im=Image.open('/mnt/user-data/uploads/1afc1d16-image.png').convert('RGB').resize((2576,int(1440*2576/5120))); d=ImageDraw.Draw(im)
    for r in M:
        if r[1]: continue
        P,z=proj(best.x,r[3]); c=(0,255,0) if 'WHEEL' in r[0] else (255,255,0)
        for (x,y),t in zip(P[::(1 if 'WHEEL' in r[0] else 25)],z[::(1 if 'WHEEL' in r[0] else 25)]):
            if t>1 and 301<x<2233 and 68<y<611: d.point((x,y),c)
    for X,c in (((3,5,-26),'red'),((0,0,0),'cyan')):
        (x,y),=proj(best.x,X)[0]; d.ellipse((x-5,y-5,x+5,y+5),outline=c,width=2)
    im.crop((880,120,2240,611)).resize((1972,712)).save('k.png')
b2=lambda x,y:(1320+x/4.5,240+y/4.5)
th=np.linspace(0,2*np.pi,181)
G=[((1.6,16.43,-20),b2(345,560),.7),((-6.25,5.0,-8.2),b2(1030,940),2),((-6.25,5.0,-19),b2(820,1165),3),((-30.7,-15,95),(1845,327),12),((33.9,-15,95),(1590,252),12),((-33.5,-17,175),(1870,257),12)]
A2=np.array([l[0] for l in G],float); I2=np.array([l[1] for l in G]); w2=np.array([1/l[2] for l in G])[:,None]
ex=np.array([b2(125,0)[0],b2(715,0)[0],b2(0,225)[1],b2(0,850)[1]])
def res2(q):
    p,z=proj(q,A2); c=np.c_[1.6+q[7]*np.cos(th),16.43+q[7]*np.sin(th),np.full(181,-19.2)]; e,_=proj(q,c)
    return np.r_[((p-I2)*w2).ravel(),(np.array([e[:,0].min(),e[:,0].max(),e[:,1].min(),e[:,1].max()])-ex)/1.0,(q[7]-5.2)*4,q[5]*6]
if __name__=='__main__':
    bb=None
    for s in range(60):
        rng=np.random.default_rng(s); q0=np.r_[best.x+rng.normal(0,1,7)*[6,6,6,.2,.15,.05,80],5.2]
        try: r=least_squares(res2,q0,max_nfev=3000,loss='soft_l1')
        except Exception: continue
        if bb is None or r.cost<bb.cost: bb=r
    q=bb.x; print('kost',bb.cost,q.round(3)); print((proj(q,A2)[0]-I2).round(1),res2(q)[12:].round(2))
    def gulv(u,v,h):
        a=(u-C[0])/q[6]; b=-(v-C[1])/q[6]; d=np.array([a,b,1])@R(*q[3:6]); t=(h-q[1])/d[1]; return (q[:3]+t*d).round(1)
    for h in (4.5,5.5):
        print('dekk',h,'h.fot',gulv(*b2(1190,930),h),'v.fot',gulv(*b2(868,775),h))
    def paa(u,v,z): 
        a=(u-C[0])/q[6]; b=-(v-C[1])/q[6]; d=np.array([a,b,1])@R(*q[3:6]); t=(z-q[2])/d[2]; return (q[:3]+t*d).round(1)
    print('hode hvis z=',[(z,paa(*b2(1120,150),z)) for z in (-10,-5,0,5)])
    print('ventet helt',proj(q,(3,5,-26))[0],'origo',proj(q,(0,0,0))[0])
