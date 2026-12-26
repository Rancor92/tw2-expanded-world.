import sys; sys.argv=['x']; exec(open('kam.py').read().replace("__name__=='__main__'","False"))
sys.path.insert(0,'/home/claude/tw2-expanded-world._/tools/rc_ship/mannskap'); import fk
B=fk.ani('/home/claude/mannrc/Models/SHIPS/CREW_WHEEL/ANI_CREW_WHEEL.chm')
P=[('Head',(1118,150),12),('RightHand',(1470,300),15),('RightForeArm',(1345,315),20),('LeftFoot',(862,745),18),('RightFoot',(1170,905),18),('RightLeg',(1165,690),22),('Hips',(1095,500),20),('LeftHand',(935,250),25),('Neck',(1115,215),20)]
P=[p for p in P if p[0] in B]; print([p[0] for p in P])
I3=np.array([b2(*p[1]) for p in P]); w3=np.array([4.5/p[2] for p in P])[:,None]
def res3(v,f):
    q=v[:8]; V=v[8:11]; S=fk.pose(B,f); X=np.array([S[p[0]] for p in P])+V; p,_=proj(q,X)
    r=res2(q); return np.r_[r,((p-I3)*w3).ravel(),(V[1]-6.4)/1.5]
q0=None; bb=None
for s in range(40):
    rng=np.random.default_rng(s)
    try: r=least_squares(res2,np.r_[best.x+rng.normal(0,1,7)*[6,6,6,.2,.15,.05,80],5.2],max_nfev=2000,loss='soft_l1')
    except Exception: continue
    if bb is None or r.cost<bb.cost: bb=r
out=[]
for f in range(0,861,20):
    r=least_squares(res3,np.r_[bb.x,-2,6.4,-4],args=(f,),max_nfev=400,loss='soft_l1'); out.append((r.cost,f,r.x))
out.sort(key=lambda t:t[0])
for c,f,x in out[:8]: print(round(c,2),f,'V',x[8:11].round(1),'fov',round(x[6]),'kam',x[:3].round(1),'rim',x[7].round(2))
c,f,x=out[0]; S=fk.pose(B,f); print((proj(x[:8],np.array([S[p[0]] for p in P])+x[8:11])[0]-I3).round(1).tolist())
Q=np.array([1.6,6.4,-23.3]); print('trengs flytting',(Q-x[8:11]).round(1))
