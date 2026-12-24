"""Teksturpakkene til den endelige skonnerten: ZZ_RCSkonnert_2.wd og _3.wd = nøyaktig de samme teksturfilene som lå i
ZZ_RCIsland_test9z_kjorbar_2/_3.wd (byte-like), med nye navn så de gamle testpakkene kan fjernes. _1 lages av build_var.py ... skonnert.
Kontrollerer også at alle teksturnavn modellen bruker finnes i _1/_2/_3 eller i TW2 (Eq_boat_sail_bump.dds).
usage: lag_skonnertpakke.py <mappe med kjorbar_2/_3> <ut-mappe med ZZ_RCSkonnert_1.wd>"""
import sys, os, hashlib, struct
sys.path.insert(0, '/home/claude/twx')
from twx import wd
from twx.tree import load
SRC, OUT = sys.argv[1:3]
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('PASS' if ok else 'FAIL', n, info)
have = {}
for k in (2, 3):
    a = wd.Archive(os.path.join(SRC, 'ZZ_RCIsland_test9z_kjorbar_%d.wd' % k)); files = [(n, a.read(n)) for n in a.names()]
    p = os.path.join(OUT, 'ZZ_RCSkonnert_%d.wd' % k); wd.pack(files, p)
    b = wd.Archive(p); same = sorted(b.names()) == sorted(n for n, _ in files) and all(b.read(n) == d for n, d in files)
    check('ZZ_RCSkonnert_%d.wd = innholdet i kjorbar_%d, byte-likt' % (k, k), same, '%d filer, %s' % (len(files), hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]))
    for n in b.names(): have[n.split('\\')[-1].lower()] = p
a1 = wd.Archive(os.path.join(OUT, 'ZZ_RCSkonnert_1.wd'))
for n in a1.names():
    if n.lower().endswith('.dds'): have[n.split('\\')[-1].lower()] = '1'
k1 = wd.Archive(os.path.join(SRC, 'ZZ_RCIsland_test9z_kjorbar_1.wd'))
check('alle 5 teksturer fra kjorbar_1 ligger i _1, byte-likt', all(n in a1.names() and a1.read(n) == k1.read(n) for n in k1.names() if n.lower().endswith('.dds')))
chv = [a1.read(n) for n in a1.names() if n.endswith('.chv')][0]
tex = set()
def walk(items):
    for x in items:
        if x[0] != 'N': continue
        for p in x[2]:
            if p[0] == 'P' and p[2].startswith(b'TexS'):
                t = p[3].split(b'\0')[0].decode('latin1').split('\\')[-1].lower()
                if t: tex.add(t)
        walk(x[2])
walk(load(chv)[1])
missing = sorted(t for t in tex if t not in have and t != 'eq_boat_sail_bump.dds')
check('alle teksturer modellen bruker finnes i _1/_2/_3 (eller TW2: Eq_boat_sail_bump.dds)', not missing, '%d navn, mangler %s' % (len(tex), missing))
dup = [n for n in a1.names() if n.lower().endswith('.dds') and n.split('\\')[-1].lower() in [m.split('\\')[-1].lower() for k in (2, 3) for m in wd.Archive(os.path.join(OUT, 'ZZ_RCSkonnert_%d.wd' % k)).names()]]
check('ingen tekstur i to pakker', not dup, str(dup))
print('resultat: %d/%d PASS' % (sum(res), len(res)))
if not all(res): sys.exit('STOPP')
