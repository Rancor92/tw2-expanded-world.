"""Test of hent_skonnert_2a.ps1 with stand-in archives (no game files): builds a fake TW2 and RC folder with
small WD archives that hold the same names, makes a test manifest with make_manifest_2a.py, runs the real
PowerShell script (pwsh) and checks: every manifest entry copied byte-exact, boat files found, hashes in the
result file, nothing written outside staging, refusal when staging exists / source size or TOC hash is wrong.
usage: test_2a.py <pwsh> <wdtool dir>"""
import os, sys, shutil, subprocess, hashlib, struct, zlib, random
HERE = os.path.dirname(os.path.abspath(__file__))
pwsh, wdtool_dir = sys.argv[1], sys.argv[2]
sys.path.insert(0, wdtool_dir); import wdtool
sys.path.insert(0, HERE); import make_manifest_2a as mm

T = '/tmp/test_2a'
shutil.rmtree(T, ignore_errors=True)
G = os.path.join(T, 'Two Worlds II'); R = os.path.join(T, "Vendetta - curse of Raven's Cry")
os.makedirs(os.path.join(G, 'WDFiles')); os.makedirs(os.path.join(R, 'wdfiles'))
real = [l.split('\t')[1] for l in open(os.path.join(HERE, 'manifest_2a.tsv'), encoding='latin1') if l.startswith('RC\t')]
rnd = random.Random(7)
blob = lambda n: bytes(rnd.getrandbits(8) for _ in range(n))
rc_files = [(n, blob(300 + i * 13)) for i, n in enumerate(real)] + [('Models\\SHIPS\\OTHER\\X.vdf', blob(500)), ('Textures\\A.dds', blob(900))]
wdtool.pack4(rc_files, os.path.join(R, 'wdfiles', 'graphics.wd'))
boat = [('Models\\EQ\\BOAT_01\\EQ_BOAT_01.chv', blob(1200)), ('Models\\EQ\\BOAT_01\\ANI_EQ_BOAT_01.chm', blob(800)),
        ('Models\\EQ\\BOAT_01\\EQ_BOAT_01.mtr', blob(90)), ('Models\\EQ\\BOAT_01\\EQ_BOAT_01.dds', blob(700))]
wdtool.pack(boat[:2] + [('Models\\EQ\\OTHER\\Y.vdf', blob(100))], os.path.join(G, 'WDFiles', 'Graphics.wd'))
wdtool.pack([boat[2], boat[3]], os.path.join(G, 'WDFiles', 'Update20.wd'))
wdtool.pack([('Levels\\Z.lnd', blob(50))], os.path.join(G, 'WDFiles', 'DLC_PIRATES_PC.wd'))
rc_wd = open(os.path.join(R, 'wdfiles', 'graphics.wd'), 'rb').read()
ents, toc_end = mm.read_dir(rc_wd)
head = os.path.join(T, 'rc_head.bin'); open(head, 'wb').write(rc_wd[:toc_end])
sizes = ','.join('%s=%d' % (n, os.path.getsize(os.path.join(G, 'WDFiles', n))) for n in ('Graphics.wd', 'Update20.wd', 'DLC_PIRATES_PC.wd'))
man = os.path.join(G, 'manifest_2a.tsv')
subprocess.run([sys.executable, os.path.join(HERE, 'make_manifest_2a.py'), head, '/home/claude/rc/x_update0/Parameters/Main.par',
                '/home/claude/rc/x_startup/Parameters/Ships/Ship_11_2.cfg', man, '--rc-size', str(len(rc_wd)),
                '--tw2-archives', sizes], check=True, capture_output=True)
shutil.copy(os.path.join(HERE, 'hent_skonnert_2a.ps1'), G)
before = {os.path.join(dp, f): os.path.getmtime(os.path.join(dp, f)) for dp, ds, fs in os.walk(T) for f in fs}

def run(*extra):
    return subprocess.run([pwsh, '-NoProfile', '-File', os.path.join(G, 'hent_skonnert_2a.ps1')] + list(extra), capture_output=True, text=True)

res = []
def check(name, ok): res.append(ok); print(('PASS ' if ok else 'FAIL ') + name)

p = run()
print(p.stdout[-900:], p.stderr[-600:])
S = os.path.join(G, 'RCMusket_staging', 'skonnert_2a')
check('exit 0 and staging created', p.returncode == 0 and os.path.isdir(S))
by = {e[0]: e for e in ents}
ok = all(open(os.path.join(S, 'rc', *n.split('\\')) + '.raw', 'rb').read() == rc_wd[by[n][2]:by[n][2] + by[n][3]] for n in real)
check('all %d RC entries copied byte-exact (stored bytes)' % len(real), ok)
check('RC raw entries decode to the stand-in contents', all(zlib.decompress(open(os.path.join(S, 'rc', *n.split('\\')) + '.raw', 'rb').read()) == dict(rc_files)[n] for n in real))
check('no RC file outside the manifest copied', sum(len(fs) for dp, ds, fs in os.walk(os.path.join(S, 'rc'))) == len(real))
tw = [os.path.relpath(os.path.join(dp, f), os.path.join(S, 'tw2')) for dp, ds, fs in os.walk(os.path.join(S, 'tw2')) for f in fs]
check('TW2 boat chv/chm from Graphics.wd, mtr from Update20.wd, no .dds', sorted(tw) == sorted([
    'Graphics.wd/Models/EQ/BOAT_01/EQ_BOAT_01.chv.raw', 'Graphics.wd/Models/EQ/BOAT_01/ANI_EQ_BOAT_01.chm.raw', 'Update20.wd/Models/EQ/BOAT_01/EQ_BOAT_01.mtr.raw']))
gwd = open(os.path.join(G, 'WDFiles', 'Graphics.wd'), 'rb').read(); ge, gend = mm.read_dir(gwd)
check('TOC copies equal the archive heads', open(os.path.join(S, 'toc', 'Graphics.wd.toc.bin'), 'rb').read() == gwd[:gend]
      and open(os.path.join(S, 'toc', 'rc_graphics.wd.toc.bin'), 'rb').read() == rc_wd[:toc_end])
rows = [l.rstrip('\r\n').split('\t') for l in open(os.path.join(S, 'resultat_2a.tsv'), encoding='utf-8-sig')][1:]
check('result file: one row per copied file (67 RC + 3 boat + 4 TOC) with correct SHA-256', len(rows) == len(real) + 3 + 4 and all(
    hashlib.sha256(open(os.path.join(S, *r[9].split('\\')), 'rb').read()).hexdigest() == r[8] for r in rows))
after = {os.path.join(dp, f): os.path.getmtime(os.path.join(dp, f)) for dp, ds, fs in os.walk(T) for f in fs}
check('nothing outside staging written or changed', all(after[k] == v for k, v in before.items())
      and all(k.startswith(S + os.sep) for k in after if k not in before))
p2 = run()
check('second run refuses: staging exists (exit 1, nothing changed)', p2.returncode == 1 and 'finnes allerede' in p2.stdout
      and {os.path.join(dp, f) for dp, ds, fs in os.walk(T) for f in fs} == set(after))
shutil.rmtree(os.path.join(G, 'RCMusket_staging'))
with open(os.path.join(R, 'wdfiles', 'graphics.wd'), 'ab') as f: f.write(b'\0' * 2048)
p3 = run()
check('wrong RC archive size: refuses before creating staging', p3.returncode == 1 and 'størrelse' in p3.stdout and not os.path.exists(os.path.join(G, 'RCMusket_staging')))
open(os.path.join(R, 'wdfiles', 'graphics.wd'), 'wb').write(rc_wd[:100] + bytes([rc_wd[100] ^ 1]) + rc_wd[101:])
p4 = run()
check('changed RC table of contents: refuses (SHA-256)', p4.returncode == 1 and 'SHA-256' in p4.stdout and not os.path.exists(os.path.join(G, 'RCMusket_staging')))
open(os.path.join(R, 'wdfiles', 'graphics.wd'), 'wb').write(rc_wd)
os.rename(os.path.join(G, 'WDFiles', 'Update20.wd'), os.path.join(G, 'WDFiles', 'Update20.bak'))
p5 = run()
check('missing TW2 archive: refuses', p5.returncode == 1 and 'fant ikke TW2-arkivet' in p5.stdout and not os.path.exists(os.path.join(G, 'RCMusket_staging')))
print('ALL PASS (%d/%d)' % (sum(res), len(res)) if all(res) else 'SOME FAILED (%d/%d)' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
