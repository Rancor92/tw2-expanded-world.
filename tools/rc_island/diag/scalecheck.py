"""Per placed object: scale, which PHX file the game's resolver (0x5c3a00) will pick, and whether that file
holds cooked mesh nodes (which 0x9f97b0 creates unscaled)."""
import objdiff, re, os, glob, sys, collections
sys.path.insert(0,'/home/claude/twx'); from twx import wd
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
TW2={}
for p in glob.glob('/home/claude/x/all_Physx/Models/**/*.phx',recursive=True):
    TW2[('Models\\'+os.path.relpath(p,'/home/claude/x/all_Physx/Models').replace('/','\\')).lower()]=p
OURS={}
for f in glob.glob('/tmp/isl/ZZ_RCIsland_*.wd'):
    a=wd.Archive(f)
    for n in a.names():
        if n.lower().endswith('.phx'): OURS[n.lower()]=(a,n)
def data(key):
    if key in OURS: a,n=OURS[key]; return a.read(n),'ours'
    if key in TW2: return open(TW2[key],'rb').read(),'tw2'
    return None,None
def resolve(mesh,var,scale):
    m=re.sub(r'\[[^\]]*\]',str(var),mesh) if '[' in mesh else mesh
    base='models\\'+m[:-4].lower()
    if abs(scale-1)>1e-4:
        s=int(scale); fr=scale-s; i=int(round(scale*100))
        k=f'{base}@{i//100}.{i%100:02d}.phx'
        d,src=data(k)
        if d is not None: return k,src,d,True
    k=base+'.phx'; d,src=data(k)
    return (k,src,d,False) if d is not None else (None,None,None,False)
def report(name,lnd,tr):
    O=objdiff.objects(lnd,tr); C=collections.Counter(); rows=[]
    for c,m,F in O:
        if not c.startswith('MID'): continue
        sc=F[22][4]; var=F[25][3]
        k,src,d,pre=resolve(m,var,sc)
        mesh=d is not None and b'VISBoxData' in d
        eff = 1.0 if (pre or not mesh) else 1/sc   # collision size relative to render
        C[(round(sc,2)!=1, 'nofile' if d is None else ('prescaled' if pre else ('mesh-unscaled' if mesh else 'box-scaled')))]+=1
        if d is not None and not pre and mesh and abs(sc-1)>1e-4: rows.append((m.split('\\')[-1],var,round(sc,3),src,round(eff,2)))
    print(name, dict(C)); 
    for r in rows[:15]: print('   collision bigger than render:',r)
report('PotFF A01','/home/claude/lv/x/Levels/Map_7_A01.lnd','/tmp/tr_Map_7_A01.txt')
report('E07','/home/claude/lvl/tw_1_E07.lnd','/tmp/tr_tw_1_E07.txt')
report('RC t14','/tmp/t14.lnd','/tmp/tr_t14.txt')
