"""Props candidate: the working island sector (same as ZZ_RCIsland_test3, = make_island defaults) with only RC's
floating wreck pieces (PHX_SHIPWRECK_1..5) mapped to TW2's own physics props on the water."""
import sys; sys.path.insert(0,'/home/claude/island'); sys.path.insert(0,'/home/claude/re')
import lndconv, make_island
MAP={'PHX_SHIPWRECK_1':'PHX_CRATE_01','PHX_SHIPWRECK_2':'PHX_BARREL_02','PHX_SHIPWRECK_3':'PHX_CRATE_03',
     'PHX_SHIPWRECK_4':'PHX_BARREL_02','PHX_SHIPWRECK_5':'PHX_CRATE_03'}
base=make_island.build(True,True,True)
lndconv.PHX_TO_TW2=MAP
cand=make_island.build(True,True,True)
open('/home/claude/ab/props/base.lnd','wb').write(base); open('/home/claude/ab/props/Map_RC_37_B02_props.lnd','wb').write(cand)
print(len(base),len(cand))
