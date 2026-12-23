"""Build from the stand-in games and compare with what is installed now (ZZ_RCMusket.wd + _aim7.wd + _skills.wd,
later archives win) and with the release exe."""
import os, sys, io, time, hashlib
sys.path.insert(0, '/home/claude/tw2-expanded-world._')
from twx import sources, build, wd
D = '/home/claude/tw2-expanded-world._/data'; T = '/tmp/fakegames'
gf = sources.GameFiles(sources.load_manifest(D), T + '/Two Worlds II', T + "/Vendetta - curse of Raven's Cry")
t0 = time.time(); out = build.build(gf, D, log=lambda m: None); print('build %.1fs' % (time.time() - t0))
U = '/mnt/user-data/uploads/E:--SteamLibrary--steamapps--common--Two Worlds II/'
ref = {}
for n in ('ZZ_RCMusket.wd', 'ZZ_RCMusket_aim7.wd', 'ZZ_RCMusket_skills.wd'):
    a = wd.Archive(U + 'WDFiles/Mods/' + n)
    for k in a.names(): ref[k.lower()] = (k, a.read(k))
mine = {k.lower(): (k, b) for k, b in out[build.WD_PATH]}
bad = 0
for k in sorted(ref):
    if k not in mine: print('MISSING', ref[k][0]); bad += 1; continue
    if mine[k][1] != ref[k][1] and not k.endswith('_build.txt'): print('DIFF', ref[k][0]); bad += 1
for k in sorted(set(mine) - set(ref)): print('EXTRA', mine[k][0]); bad += 1
print('wd files: %d built, %d installed, %d problems' % (len(mine), len(ref), bad))
exe = out[build.EXE_NAME]
print('exe = release exe (RF14 without log/level test):', exe == open('/home/claude/ab/release/out/TwoWorlds2_RCMusket.exe', 'rb').read(), hashlib.sha256(exe).hexdigest()[:16])
for k in out:
    if k not in (build.WD_PATH, build.EXE_NAME):
        p = U + k.replace('\\', '/')
        same = os.path.exists(p) and open(p, 'rb').read() == out[k]
        print('  %-40s %s' % (k, 'same as installed' if same else 'NOT SAME / not staged'))
