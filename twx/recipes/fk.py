"""Small forward-kinematics helpers for .chm animations (from tools/rc_ship/mannskap/fk.py; ani() takes bytes here)."""
import struct, numpy as np
from ..tree import load
def rot(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w)],[2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w)],[2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y)]])
def ani(b):
    _,r=load(b); B={}
    def w(it,par):
        P={x[2].decode('latin1'):x[3] for x in it[2] if x[0]=='P'}; me=par
        if 'Name' in P:
            me=P['Name'].split(b'\0')[0].decode('latin1'); d=dict(par=par)
            for c in it[2]:
                if c[0]=='N':
                    Q={x[2].decode('latin1'):x[3] for x in c[2] if x[0]=='P'}
                    if 'SelfMatrix' in Q: d['SM']=np.frombuffer(Q['SelfMatrix'][:64],'<f4').reshape(4,4).astype(float)      # bein uten spor: fast matrise
                    if 'FramedataROT' in Q:
                        for k in ('TRN','ROT','SCL'):
                            b=Q.get('Framedata'+k,b''); a=np.frombuffer(b[:len(b)//20*20],np.uint8).reshape(-1,20); d[k]=(a[:,:4].copy().view('<u4').ravel(),a[:,4:].copy().view('<f4').reshape(-1,4)) if k!='x' else 0
            B[me]=d
        for c in it[2]:
            if c[0]=='N' and c[1]!=0xffffff01: w(c,me)
    for x in r: 
        if x[0]=='N': w(x,None)
    return B
def samp(tv,f):
    t,v=tv
    if len(t)==0: return None
    i=np.searchsorted(t,f,'right')-1; i=max(i,0)
    if i+1>=len(t): return v[-1]
    a=(f-t[i])/max(1,(t[i+1]-t[i])); q=v[i+1]*(1 if v[i]@v[i+1]>=0 else -1); return v[i]*(1-a)+q*a
def pose(B,f):
    W={}
    def g(n):
        if n in W: return W[n]
        d=B[n]; M=d['SM'].copy() if 'SM' in d else np.eye(4)
        if 'ROT' in d:
            q=samp(d['ROT'],f); 
            if q is not None: M[:3,:3]=rot(q/np.linalg.norm(q))
            t=samp(d['TRN'],f)
            if t is not None: M[3,:3]=t[:3]
        if d['par'] in B: M=M@g(d['par'])
        W[n]=M; return M
    return {n:g(n)[3,:3] for n in B}
def mats(B,f):
    W={}
    def g(n):
        if n in W: return W[n]
        d=B[n]; M=d['SM'].copy() if 'SM' in d else np.eye(4)
        if 'ROT' in d:
            q=samp(d['ROT'],f)
            if q is not None: M[:3,:3]=rot(q/np.linalg.norm(q))
            t=samp(d['TRN'],f)
            if t is not None: M[3,:3]=t[:3]
        if d['par'] in B: M=M@g(d['par'])
        W[n]=M; return M
    for n in B: g(n)
    return W
