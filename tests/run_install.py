"""End-to-end: build from the stand-in games, install into a copy of the stand-in TW2 folder, check, uninstall."""
import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from twx import sources, build, install, wd, VERSION
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
T = '/tmp/fakegames'; tw2 = T + '/Two Worlds II'
before = sorted(os.path.relpath(os.path.join(dp, f), tw2) for dp, _, fs in os.walk(tw2) for f in fs)
gf = sources.GameFiles(sources.load_manifest(D), tw2, T + "/Vendetta - curse of Raven's Cry", print)
rec = install.install(tw2, build.build(gf, D, lambda m: None), VERSION, print)
a = wd.Archive(tw2 + '/WDFiles/Mods/ZZ_RCMusket.wd'); print('archive entries', len(a.entries))
assert a.read('Parameters\\ZZ_RCMusket.par') == open('/home/claude/mod2/root/Parameters/ZZ_RCMusket.par', 'rb').read()
print('record', len(rec['files']), install.read_record(tw2)['version'], 'others', install.other_mods(tw2))
install.uninstall(tw2, print)
after = sorted(os.path.relpath(os.path.join(dp, f), tw2) for dp, _, fs in os.walk(tw2) for f in fs)
print('folder restored:', before == after, set(after) ^ set(before))
