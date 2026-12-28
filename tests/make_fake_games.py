"""Test helper: builds small stand-in game folders (/tmp/fakegames) from the developer's local extracts, with the
same archive paths as the real games, so the whole installer can be run end to end here."""
import os, shutil, struct, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from twx import wd
src = open(os.path.join(os.path.dirname(__file__), '..', 'tools', 'make_sources.py')).read()
ns = {}
exec(src.split('def sha(p):')[0], ns)
T = '/tmp/fakegames'
shutil.rmtree(T, ignore_errors=True)
tw2 = T + '/Two Worlds II'; rc = T + "/Vendetta - curse of Raven's Cry"
os.makedirs(tw2 + '/WDFiles/Mods'); os.makedirs(rc + '/wdfiles'); os.makedirs(rc + '/sounddata')
shutil.copyfile('/home/claude/exe/tw2.exe', tw2 + '/TwoWorlds2_DX10.exe')
wd.pack([(p.replace('/', '\\'), open(l, 'rb').read()) for k, (p, l) in ns['TW'].items() if k != 'tw2.crossbow_chv'], tw2 + '/WDFiles/Graphics.wd')
p, l = ns['TW']['tw2.crossbow_chv']   # sources.json names its archive
wd.pack([(p.replace('/', '\\'), open(l, 'rb').read())], tw2 + '/WDFiles/DLC_PIRATES_PC.wd')
wd.pack([(p.replace('/', '\\'), open(l, 'rb').read()) for p, l in ns['RC'].values()], rc + '/wdfiles/graphics.wd')
# sources make_sources.py does not list (ship, crew, pirates, vendor, helm, ship sounds): tools/local_sources.py
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import local_sources
X = T + '/_extra_src'; os.makedirs(X)
groups = {'tw2': [], 'rc': []}
for k, v in sorted(local_sources.extras().items()):
    lp = os.path.join(X, k.replace('/', '_')); open(lp, 'wb').write(local_sources.local(k, v['path']))
    if v['game'] == 'rcsnd': ns['SND'][k] = (v['path'], lp); continue
    g = groups[v['game']]; name = v['path'].replace('/', '\\')
    for grp in g:
        if name.lower() not in grp: grp[name.lower()] = (name, lp); break
    else: g.append({name.lower(): (name, lp)})
for game, g in groups.items():
    for i, grp in enumerate(g):
        out = (tw2 + '/WDFiles/Extra_%d.wd' % i) if game == 'tw2' else (rc + '/wdfiles/extra_%d.wd' % i)
        wd.pack([(n, open(l, 'rb').read()) for n, l in grp.values()], out)
dat = bytearray(); idx = bytearray(b'DW2F' + struct.pack('<I', 15) + b'SFX.idx.asncdat\0' + struct.pack('<I', len(ns['SND'])))
for p, l in ns['SND'].values():
    b = open(l, 'rb').read(); off = len(dat); dat += b + bytes((-len(b)) % 4096)
    pb = p.encode(); idx += b'RTNE' + struct.pack('<I', len(pb)) + pb + b'\0' + struct.pack('<IIII', len(b), off, 0, 0)
open(rc + '/sounddata/sfx.idx', 'wb').write(idx); open(rc + '/sounddata/SFX.idx.asncdat', 'wb').write(dat)
print('ok', tw2, rc)
