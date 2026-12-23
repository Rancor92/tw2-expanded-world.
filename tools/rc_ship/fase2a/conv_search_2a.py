# Fase 2b step 3 helper: fits rotation signs/order so shroud ends land on the shroud shelves (Ship_11_2.cfg).
# Run from the folder that holds conv/ and modelpts.py (see assemble_2a.py for the same point reader).
import sys,itertools,numpy as np; sys.path.insert(0,'.'); from modelpts_2a import points
cfg=[l.split() for l in open('/home/claude/rc/x_startup/Parameters/Ships/Ship_11_2.cfg',encoding='latin1') if l.startswith('part')]
base=[t for t in cfg if t[6:9]==['0','0','0'] and not t[1].startswith('CREW')]
def T(t): return np.array(list(map(float,t[9:12]))),np.array(list(map(float,t[12:15]))),float(t[15])
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
B='conv/rc/graphics.wd/Models/SHIPS/'
sh={'SHROUD_03':points(B+'SHROUDS/SHROUD_03.vdf'),'SHROUD_01':points(B+'SHROUDS/SHROUD_01.vdf')}
bottom={k:v[np.argmin(v[:,1])] for k,v in sh.items()}
shelves={('SHROUD_03',1):None}
S2=[T(t) for t in base if t[1]=='SHROUD_SHELF_02']; S3=[T(t) for t in base if t[1]=='SHROUD_SHELF_03']
tests=[(T(t),bottom[t[1]],(S2 if t[1]=='SHROUD_03' else S3)) for t in base if t[1] in ('SHROUD_03','SHROUD_01')]
res=[]
for mx in (1,-1):
  for order in itertools.permutations('YPR'):
    for sg in itertools.product((1,-1),repeat=3):
      def R(r):
        M={'Y':Rz(sg[0]*r[0]),'P':Rx(sg[1]*r[1]),'R':Ry(sg[2]*r[2])}
        return M[order[0]]@M[order[1]]@M[order[2]]
      err=0
      for (t,r,s),b,shel in tests:
        w=t+R(r)@(s*np.array([mx*b[0],b[2],b[1]]))
        err+=min(np.linalg.norm(w-st[0]) for st in shel)
      res.append((err/len(tests),mx,''.join(order),sg))
res.sort()
for r in res[:8]: print('%.2f'%r[0],r[1:])
print('...worst',res[-1][0])
