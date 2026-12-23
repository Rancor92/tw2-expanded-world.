"""Crab candidate (separate from the collision fix): the working island sector (= installed ZZ_RCIsland_test3) with
RC's 23 crabs placed, plus the crab unit classes cloned from TW2's RAT_01 and RC's crab files. One archive."""
import sys, os, re, copy, hashlib, struct
sys.path.insert(0,'/home/claude/twx'); sys.path.insert(0,'/home/claude/island'); sys.path.insert(0,'/home/claude/re')
from twx import wd
from twx.parfmt import parse_full, pstr, build, parse
import lndconv, make_island
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
OUT='/home/claude/ab/crab'
src=wd.Archive('/home/claude/crab_src/x/graphics_utdrag.wd')
files=[]
# 1) unit classes: clone TW2's HEN_01 (a passive SM_ANIMAL unit, field 3 = 0 like the parrot; RAT_01 has 8), point it at
#    the crab files; no sound set (the hen's would cluck)
base=parse_full(open('/home/claude/wm/x_ASTER_MALE_1./parameters/TwoWorlds.par','rb').read())
pot=parse_full(open('/home/claude/wm/x_ASTER_MALE_1./parameters/TwoWorldsDLC_PotFF.par','rb').read())
B={o['name']:o for o in base['objs']}; N=len(base['objs'])
def clone_base(srcname,newname,strings):
    o=copy.deepcopy(B[srcname]); o['name']=newname; vals=[]
    for i,(t,v) in enumerate(zip(o['types'],o['vals'])):
        if t==5: v=('S',strings.get(i,pstr(base['pool'],v)))
        elif t==4: v=('R',base['objs'][v]['name'] if v>0 else None)
        elif t==11 and v is not None: v=('RA',[base['objs'][x]['name'] if x>0 else None for x in v])
        vals.append(v)
    o['vals']=vals; return o
nul=copy.deepcopy({o['name']:o for o in pot['objs']}['--NULL--extDLC_PotFF']); nul['name']='--NULL--extRC_Crab'
objs=[nul,
      clone_base('HEN_01','CRAB_01_1',{2:'ANIMALS\\CRAB_01\\CRAB_01_1.chv',45:'CRAB.act',51:'models\\ANIMALS\\CRAB_01\\ANI_CRAB_01.phs'}),
      clone_base('HEN_01','CRAB_02_1',{2:'ANIMALS\\CRAB_02\\CRAB_02_1.chv',45:'CRAB2.act',51:'models\\ANIMALS\\CRAB_01\\ANI_CRAB_01.phs'})]
local={o['name']:i for i,o in enumerate(objs)}; tail=[]; pool=bytearray(b'\0')
def sidx(s):
    global pool
    if s is None: return -1
    b=s.encode('latin1')+b'\0'; k=pool.find(b)
    if k>=0 and (k==0 or pool[k-1]==0): return k
    k=len(pool); pool+=b; return k
def ridx(nm):
    if nm is None: return 0
    if nm in local: return local[nm]
    if nm not in tail: tail.append(nm)
    return len(objs)+tail.index(nm)
for o in objs[1:]:
    o['vals'][4]=('R',None)
    o['vals']=[(sidx(v[1]) if v[0]=='S' else ridx(v[1]) if v[0]=='R' else [ridx(x) for x in v[1]]) if isinstance(v,tuple) else v for v in o['vals']]
for o in objs: o['reuse']=0
r=dict(h=(0,8),guid=b'RCCRAB\x00\x01tw2mod1\x00',pool=bytes(pool),counts=(len(objs),len(objs),0),objs=objs,tail=tail,tailz=0)
par=build(r); chk=parse_full(par); assert build(chk)==par
files.append(('Parameters\\ZZ_RCCrab.par',par))
# 2) action sets: RC's, with the header put in TW2's form (TW2's .act files are version 3.0.0.0, without these 3 attributes)
for n in ('CRAB.act','CRAB2.act'):
    t=open('/home/claude/rc/x_startup/ActionSets/'+n,'rb').read()
    t=re.sub(rb' (capHOffset|hotspotsCueName|minAppVersion)="[^"]*"',b'',t,count=3)
    t=t.replace(b'version="4.0.0.0"',b'version="3.0.0.0"',1)
    files.append(('ActionSets\\'+n,t))
# 3) models, animations, textures (exact spelling the .chv uses), physics shape
for n in [r'Models\ANIMALS\CRAB_01\CRAB_01_1.chv',r'Models\ANIMALS\CRAB_01\ANI_CRAB_01.chm',
          r'Models\ANIMALS\CRAB_02\CRAB_02_1.chv',r'Models\ANIMALS\CRAB_02\ANI_CRAB_02.chm']:
    files.append((n,src.read(n)))
for n,as_ in [(r'Textures\CRAB_01.DDS',r'Textures\Crab_01.dds'),(r'Textures\CRAB_02.DDS',r'Textures\Crab_02.dds'),(r'Textures\CRAB_01_BUMP.DDS',r'Textures\Crab_01_bump.dds')]:
    files.append((as_,src.read(n)))
files.append((r'Models\ANIMALS\CRAB_01\ANI_CRAB_01.phs',open('/home/claude/rc/x_physic/Physic/ANIMALS/CRAB_01/ANI_CRAB_01.phs','rb').read()))
# 4) sector: installed island + RC's crabs (units, flag 0, no saved state, as RC writes them)
lndconv.CLASS_MAP['CRAB_01_1']='CRAB_01_1'; lndconv.CLASS_MAP['CRAB_02_1']='CRAB_02_1'
lndconv.CREATURES|={'CRAB_01_1','CRAB_02_1'}
lnd=make_island.build(True,True,True)
open(OUT+'/Map_RC_37_B02_crabs.lnd','wb').write(lnd)
files.append((r'Levels\MOD\Map_RC_37_B02.lnd',lnd))
wdp=OUT+'/ZZ_RCIsland_test5_crabs.wd'; wd.pack(files,wdp)
a=wd.Archive(wdp)
assert sorted(a.names())==sorted(n for n,_ in files) and all(a.read(n)==b for n,b in files)
print(wdp, os.path.getsize(wdp), hashlib.sha256(open(wdp,'rb').read()).hexdigest())
for n,b in files: print('  %-46s %8d  %s'%(n,len(b),hashlib.sha256(b).hexdigest()))
