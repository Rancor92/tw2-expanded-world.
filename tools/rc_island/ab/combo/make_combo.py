"""Combined candidate: installed island + props (12 RC wreck pieces -> TW2 PHX_* props) + 23 crabs, with the crab
class/asset files taken unchanged from the crab candidate archive."""
import sys, os, hashlib
sys.path.insert(0,'/home/claude/twx'); sys.path.insert(0,'/home/claude/island'); sys.path.insert(0,'/home/claude/re')
from twx import wd
import lndconv, make_island
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
sys.path.insert(0,'/home/claude/ab/props'); 
MAP={'PHX_SHIPWRECK_1':'PHX_CRATE_01','PHX_SHIPWRECK_2':'PHX_BARREL_02','PHX_SHIPWRECK_3':'PHX_CRATE_03',
     'PHX_SHIPWRECK_4':'PHX_BARREL_02','PHX_SHIPWRECK_5':'PHX_CRATE_03'}
lndconv.PHX_TO_TW2=MAP
lndconv.CLASS_MAP['CRAB_01_1']='CRAB_01_1'; lndconv.CLASS_MAP['CRAB_02_1']='CRAB_02_1'; lndconv.CREATURES|={'CRAB_01_1','CRAB_02_1'}
lnd=make_island.build(True,True,True)
open('/home/claude/ab/combo/Map_RC_37_B02_combo.lnd','wb').write(lnd)
crab=wd.Archive('/home/claude/ab/crab/ZZ_RCIsland_test5_crabs.wd')
files=[(n,crab.read(n)) for n in crab.names() if n!=r'Levels\MOD\Map_RC_37_B02.lnd']+[(r'Levels\MOD\Map_RC_37_B02.lnd',lnd)]
p='/home/claude/ab/combo/ZZ_RCIsland_test6_combo.wd'; wd.pack(files,p)
a=wd.Archive(p); assert sorted(a.names())==sorted(n for n,_ in files) and all(a.read(n)==b for n,b in files)
print(p, os.path.getsize(p), hashlib.sha256(open(p,'rb').read()).hexdigest(), 'lnd', hashlib.sha256(lnd).hexdigest())
