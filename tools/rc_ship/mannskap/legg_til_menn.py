"""mann2: ZZ_RCSkonnert_6.wd = den installerte (med ANI_KANONREKYL.chm og KANON.chv fra tegn_rekyl.py) + det som er nytt i make_mannskap.py-utdata.
usage: legg_til_menn.py <installert.wd> <make_mannskap-utdata.wd> <ut.wd>"""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(__file__), '..', '..', '..')]
from twx import wd
inst, ny, ut = sys.argv[1:4]; a = wd.Archive(inst); b = wd.Archive(ny)
alle = [(n, a.read(n)) for n in a.names()]; har = {n for n, _ in alle}
for n in b.names():
    if n in har: assert a.read(n) == b.read(n), n
    else: alle.append((n, b.read(n)))
wd.pack(alle, ut); print(ut, len(alle), os.path.getsize(ut), [n.split('\\')[-1] for n in b.names() if n not in har])
