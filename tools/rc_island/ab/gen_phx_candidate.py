"""Offline candidate: every collision file of the island archives rebuilt with the fixed exporter, plus
pre-scaled copies of TW2's own files for TW2 meshes placed at a scale other than 1. Writes loose files under
phx_candidate/<archive path>; touches nothing else."""
import sys, os, re, glob, hashlib
sys.path.insert(0,'/home/claude/twx'); sys.path.insert(0,'/home/claude/island'); sys.path.insert(0,'/home/claude/diag')
from twx import wd
import assets, objdiff
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
OUT='/home/claude/ab/phx_candidate'
src={}
for p in ['/home/claude/rcis/graphics_utdrag.wd','/home/claude/rcis2/graphics_utdrag.wd']:
    a=wd.Archive(p)
    for n in a.names(): src.setdefault(n.lower(),(a,n))
old=[]
for f in sorted(glob.glob('/tmp/isl/ZZ_RCIsland_*.wd')):
    a=wd.Archive(f)
    for n in a.names():
        if n.lower().endswith('.phx'): old.append((f,n))
def write(name,data):
    p=os.path.join(OUT,*name.split('\\')); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(data); return p
made=[]
for f,n in old:
    m=re.match(r'Models\\(.*?)(?:@(\d+)\.(\d\d))?\.phx$',n); mesh=m.group(1)+'.vdf'
    sc=1.0 if m.group(2) is None else int(m.group(2))+int(m.group(3))/100
    a,real=src['models\\'+mesh.lower()]
    data=assets.make_phx(mesh,sc,None,render_vdf=a.read(real))
    assert assets.phx_name(mesh,sc)==n, (n,assets.phx_name(mesh,sc))
    made.append((n,write(n,data),'rc mesh, scale %.2f'%sc,os.path.basename(f)))
    print('ok',n,flush=True)
# TW2 meshes placed at scale != 1 on the island (the game cannot scale their cooked meshes at run time)
tw2={}
for p in glob.glob('/home/claude/x/all_Physx/Models/**/*.phx',recursive=True):
    tw2['models\\'+os.path.relpath(p,'/home/claude/x/all_Physx/Models').replace('/','\\').lower()]=p
want=set()
for c,m,F in objdiff.objects('/tmp/t14.lnd','/tmp/tr_t14.txt'):
    sc=F[22][4]
    if c.startswith('MID') and abs(sc-1)>1e-4 and ('models\\'+m[:-4]+'.phx').lower() in tw2: want.add((m,round(sc,2)))
for m,sc in sorted(want):
    ref=open(tw2[('models\\'+m[:-4]+'.phx').lower()],'rb').read()
    n=assets.phx_name(m,sc); data=assets.scaled_tw2_phx(ref,sc)
    made.append((n,write(n,data),'TW2 mesh pre-scaled %.2f'%sc,'(new)')); print('ok',n,flush=True)
with open(os.path.join(OUT,'MANIFEST.txt'),'w') as fh:
    for n,p,what,arch in made:
        fh.write('%s\t%s\t%s\t%s\t%s\n'%(hashlib.sha256(open(p,'rb').read()).hexdigest(),os.path.getsize(p),n,what,arch))
print(len(made),'files')
