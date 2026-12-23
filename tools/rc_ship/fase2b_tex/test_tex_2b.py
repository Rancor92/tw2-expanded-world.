"""Test of hent_teksturer_2b.ps1 with a stand-in RC archive (no game files): builds fake TW2/RC folders, a small
v4 WD that holds the 37 texture names plus decoys, a test manifest with make_manifest_tex_2b.py, runs the real
PowerShell script and checks copy, hashes, scope and every refusal path.
usage: test_tex_2b.py <pwsh> <wdtool dir>"""
import os, sys, shutil, subprocess, hashlib, zlib, random
HERE = os.path.dirname(os.path.abspath(__file__))
pwsh, wdtool_dir = sys.argv[1], sys.argv[2]
sys.path.insert(0, wdtool_dir); import wdtool
sys.path.insert(0, os.path.join(HERE, '..', 'fase2a')); import make_manifest_2a as mm
T = '/tmp/test_tex_2b'; shutil.rmtree(T, ignore_errors=True)
G = os.path.join(T, 'Two Worlds II'); R = os.path.join(T, "Vendetta - curse of Raven's Cry")
os.makedirs(os.path.join(G, 'WDFiles')); os.makedirs(os.path.join(R, 'wdfiles'))
open(os.path.join(G, 'WDFiles', 'Graphics.wd'), 'wb').write(b'WD stand-in')
os.makedirs(os.path.join(G, 'RCMusket_staging', 'skonnert_2a'))          # phase 2a folder exists, must stay untouched
open(os.path.join(G, 'RCMusket_staging', 'skonnert_2a', 'logg_2a.txt'), 'w').write('2a')
real = [l.split('\t')[1] for l in open(os.path.join(HERE, 'manifest_tex_2b.tsv'), encoding='ascii') if l.startswith('RC\t')]
rnd = random.Random(11); blob = lambda n: bytes(rnd.getrandbits(8) for _ in range(n))
files = [(n, blob(400 + 17 * i)) for i, n in enumerate(real)] + [('Textures\\SHIP_SAIL_DEST.dds', blob(300)), ('Models\\SHIPS\\X.vdf', blob(200))]
wdtool.pack4(files, os.path.join(R, 'wdfiles', 'graphics.wd'))
rc = open(os.path.join(R, 'wdfiles', 'graphics.wd'), 'rb').read(); ents, toc_end = mm.read_dir(rc)
head = os.path.join(T, 'head.bin'); open(head, 'wb').write(rc[:toc_end])
man = os.path.join(G, 'manifest_tex_2b.tsv')
subprocess.run([sys.executable, os.path.join(HERE, 'make_manifest_tex_2b.py'), head, os.path.join(HERE, 'tex_scope_2b.tsv'), man, '--rc-size', str(len(rc))], check=True, capture_output=True)
shutil.copy(os.path.join(HERE, 'hent_teksturer_2b.ps1'), G)
snap = lambda: {os.path.join(dp, f): (os.path.getmtime(os.path.join(dp, f)), os.path.getsize(os.path.join(dp, f))) for dp, ds, fs in os.walk(T) for f in fs}
before = snap()
run = lambda *x: subprocess.run([pwsh, '-NoProfile', '-File', os.path.join(G, 'hent_teksturer_2b.ps1')] + list(x), capture_output=True, text=True)
res = []
def check(name, ok): res.append(ok); print(('PASS ' if ok else 'FAIL ') + name)
p = run(); print(p.stdout[-700:], p.stderr[-400:])
S = os.path.join(G, 'RCMusket_staging', 'skonnert_2b_teksturer')
check('exit 0 og staging laget', p.returncode == 0 and os.path.isdir(S))
by = {e[0]: e for e in ents}
check('alle %d teksturer kopiert byte-likt (lagrede byte)' % len(real), all(open(os.path.join(S, 'rc', *n.split('\\')) + '.raw', 'rb').read() == rc[by[n][2]:by[n][2] + by[n][3]] for n in real))
check('pakkes ut til stand-in-innholdet', all(zlib.decompress(open(os.path.join(S, 'rc', *n.split('\\')) + '.raw', 'rb').read()) == dict(files)[n] for n in real))
check('ingen fil utenfor manifestet (ikke SHIP_SAIL_DEST, ikke modeller)', sum(len(fs) for dp, ds, fs in os.walk(os.path.join(S, 'rc'))) == len(real))
rows = [l.rstrip('\r\n').split('\t') for l in open(os.path.join(S, 'resultat_2b.tsv'), encoding='utf-8-sig')][1:]
check('resultatfil: 37 rader med riktig SHA-256', len(rows) == len(real) and all(hashlib.sha256(open(os.path.join(S, *r[9].split('\\')), 'rb').read()).hexdigest() == r[8] for r in rows))
after = snap()
check('ingenting utenfor staging skrevet eller endret (2a-mappa urørt)', all(after[k] == v for k, v in before.items()) and all(k.startswith(S + os.sep) for k in after if k not in before))
p2 = run(); check('ny kjøring nekter: staging finnes', p2.returncode == 1 and 'finnes allerede' in p2.stdout and snap() == after)
shutil.rmtree(S)
p3 = run('-ExpectedCount', '36'); check('feil antall i manifestet: nekter før staging', p3.returncode == 1 and 'forventet 36' in p3.stdout and not os.path.exists(S))
m = open(man).read(); open(man, 'w', newline='').write(m.replace('Textures\\' + real[0].split('\\')[1], 'Models\\' + real[0].split('\\')[1], 1))
p4 = run(); check('rad som ikke er tekstur: nekter', p4.returncode == 1 and 'ikke en tekstur' in p4.stdout and not os.path.exists(S))
open(man, 'w', newline='').write(m)
with open(os.path.join(R, 'wdfiles', 'graphics.wd'), 'ab') as f: f.write(b'\0' * 64)
p5 = run(); check('feil RC-størrelse: nekter', p5.returncode == 1 and 'størrelse' in p5.stdout and not os.path.exists(S))
open(os.path.join(R, 'wdfiles', 'graphics.wd'), 'wb').write(rc[:60] + bytes([rc[60] ^ 1]) + rc[61:])
p6 = run(); check('endret RC-innholdsfortegnelse: nekter (SHA-256)', p6.returncode == 1 and 'SHA-256' in p6.stdout and not os.path.exists(S))
print('ALL PASS (%d/%d)' % (sum(res), len(res)) if all(res) else 'SOME FAILED (%d/%d)' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
