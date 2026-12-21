"""End-to-end test: build every mod file from the stand-in games and compare with the developer's current mod."""
import os, sys, io, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from twx import sources, build, wd
import numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
T = '/tmp/fakegames'
gf = sources.GameFiles(sources.load_manifest(D), T + '/Two Worlds II', T + "/Vendetta - curse of Raven's Cry")
t0 = time.time()
out = build.build(gf, D)
print('build %.1fs' % (time.time() - t0))
M = '/home/claude/mod2/root/'
mine = dict(out[build.WD_PATH])
ref = {}
for dp, _, fs in os.walk(M):
    for f in fs:
        ref[os.path.relpath(os.path.join(dp, f), M).replace('/', '\\')] = open(os.path.join(dp, f), 'rb').read()
lk = {k.lower(): k for k in mine}
for k in sorted(ref):
    if k.lower() not in lk:
        print('MISSING', k); continue
    a, b = mine[lk[k.lower()]], ref[k]
    if a == b: continue
    if k.lower().endswith('.dds'):
        x = np.asarray(Image.open(io.BytesIO(a)).convert('RGBA')).astype(int); y = np.asarray(Image.open(io.BytesIO(b)).convert('RGBA')).astype(int)
        print('dds differs (encoder)', k, 'mean diff %.2f' % np.abs(x - y).mean() if x.shape == y.shape else ('SHAPE', x.shape, y.shape))
    elif not k.endswith('_build.txt'):
        print('DIFF', k, len(a), len(b))
for k in sorted(set(lk) - {k.lower() for k in ref}): print('EXTRA', lk[k])
exe = out[build.EXE_NAME]; print('exe same as current:', exe == open('/mnt/user-data/outputs/TwoWorlds2_RCMusket.exe', 'rb').read())
for k in out:
    if k != build.WD_PATH: print(k, len(out[k]))
