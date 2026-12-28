"""prisjuster.py <inn ZZ_RCVendor_1.wd> <ut.wd> <kulepris> <kontraktpris>: bytter bare grunnprisen (felt 30) for RC_CANNONBALL og RC_CREW
i ZZ_RCVendor.par; alle andre filer i pakka kopieres uendret. (Runde 29b, Rancor 21:03/21:06: «prisene er helt sinnsyke», «crew x5 kan godt koste 1000».)"""
import sys, os
sys.path[:0] = ['/home/claude/twx', '/home/claude']
from twx import wd, parfmt
INN, UT, PK, PM = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); assert not os.path.exists(UT)
a = wd.Archive(INN); navn = a.names() if hasattr(a, 'names') else list(a.files)
files = [(n, a.read(n)) for n in navn]
pi = [i for i, (n, _) in enumerate(files) if n.lower().endswith('.par')]; assert len(pi) == 1
p = parfmt.parse_full(files[pi[0]][1])
for o in p['objs']:
    if o['name'] == 'RC_CANNONBALL': print(o['name'], o['vals'][30], '->', PK); o['vals'][30] = PK
    if o['name'] == 'RC_CREW': print(o['name'], o['vals'][30], '->', PM); o['vals'][30] = PM
ny = parfmt.build(p); assert parfmt.parse_full(ny)['objs'][1:] and len(ny) > 0
files[pi[0]] = (files[pi[0]][0], ny)
wd.pack(files, UT); b = wd.Archive(UT); assert all(b.read(n) == d for n, d in files)
print(UT, os.path.getsize(UT), [n for n, _ in files])
