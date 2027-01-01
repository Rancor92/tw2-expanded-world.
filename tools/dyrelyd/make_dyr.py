"""dyr1: Raven's Cry's own sounds on a parrot and two crabs.

Out (in /home/claude/dyr/ut):
  SOUNDDATA\\RCDyr.idx / .idx.asncdat / .idx.database   new sound bank (TW2 format), RC's OGG files unchanged
  WDFiles\\Mods\\ZZ_RCDyr_1.wd                           Parameters\\ZZ_RCDyr.par + the crab model/animation/texture files
Classes (console: Create <name>):
  RC_PARROT    copy of TW2's PARROT_01, sound set SNDSET_RC_PARROT
  RC_CRAB_01   RC crab (as the test island's CRAB_01_1), sound set SNDSET_RC_CRAB
  RC_CRAB_02   RC crab 2
Sound set slots (read from TW2's SNDSET_WASP / WOLF / PARROT): 0 movement loop, 2 idle, 3 death, 4 hit, 5 attack, 6 flying.
Cue header: TW2's own header for the same kind of sound, last float = longest file in seconds (as TW2's FLYING = 3.85).
"""
import sys, os, re, copy, glob, struct, hashlib
sys.path.insert(0, '/home/claude/tw2-expanded-world._')
from twx import wd, sndbank
from twx.parfmt import parse_full, pstr, build
wd._TAB = open('/home/claude/wdkey.bin', 'rb').read()

SRC = '/mnt/user-data/uploads/E:--SteamLibrary--steamapps--common--Two Worlds II/RCMusket_staging/dyrelyd'
OUT = '/home/claude/dyr/ut'
BASE = '/home/claude/wm/x_ASTER_MALE_1./parameters/TwoWorlds.par'
POT = '/home/claude/wm/x_ASTER_MALE_1./parameters/TwoWorldsDLC_PotFF.par'

def dur(b):
    rate = struct.unpack_from('<I', b, b.find(b'\x01vorbis') + 12)[0]
    i = b.rfind(b'OggS'); return struct.unpack_from('<q', b, i + 6)[0] / rate

# ---- sound bank ----
tw2db = sndbank.read_db(open('/home/claude/tws/sfx.idx.database', 'rb').read())
CUES = [  # cue, RC folder, TW2 header template
    ('RC_PARROT_IDLE', 'PARROT_IDLE', 'PARROT_IDLE'),
    ('RC_PARROT_HIT', 'PARROT_HIT', 'PARROT_DEATH'),
    ('RC_PARROT_DEATH', 'PARROT_DEATH', 'PARROT_DEATH'),
    ('RC_PARROT_FLY', 'FLYING', 'FLYING'),
    ('RC_CRAB_MOVE', 'INSECT_MOVE_2_LOOP', 'WASP_LOOP'),
]
oggs, cues = {}, []
for cue, folder, tpl in CUES:
    names, longest = [], 0.0
    for f in sorted(glob.glob(os.path.join(SRC, folder + '__*.OGG'))):
        b = open(f, 'rb').read(); assert b[:4] == b'OggS', f
        rel = cue + '\\' + os.path.basename(f).split('__', 1)[1]
        oggs[rel] = b; names.append(rel); longest = max(longest, dur(b))
    assert names, cue
    hdr = tw2db[tpl][0][:24] + struct.pack('<f', round(longest, 2))
    cues.append((cue, hdr, names))
    print('%-16s %2d filer, lengste %.2f s' % (cue, len(names), longest))
assert len(oggs) == 35
bank = sndbank.write_bank('RCDyr', cues, oggs)
chk = sndbank.read_db(bank['RCDyr.idx.database'])
assert [c[0] for c in cues] == list(chk) and all(chk[c][1] == n for c, _, n in cues)

# ---- parameters ----
base = parse_full(open(BASE, 'rb').read()); pot = parse_full(open(POT, 'rb').read())
B = {o['name']: o for o in base['objs']}
def clone_base(srcname, newname, strings={}):
    o = copy.deepcopy(B[srcname]); o['name'] = newname; vals = []
    for i, (t, v) in enumerate(zip(o['types'], o['vals'])):
        if t == 5: v = ('S', strings.get(i, pstr(base['pool'], v)))
        elif t == 4: v = ('R', base['objs'][v]['name'] if v > 0 else None)
        elif t == 11 and v is not None: v = ('RA', [base['objs'][x]['name'] if x > 0 else None for x in v])
        vals.append(v)
    o['vals'] = vals; return o

nul = copy.deepcopy({o['name']: o for o in pot['objs']}['--NULL--extDLC_PotFF']); nul['name'] = '--NULL--extRC_Dyr'
voice = lambda name, cue: clone_base('VOICE_PARROT_IDLE', name, {0: cue})
loop = clone_base('SND_WASP_FLY', 'SND_RC_CRAB_MOVE', {0: 'RC_CRAB_MOVE'}); loop['vals'][2] = 10   # parrot's range value, not the wasp's 100
ss_p = clone_base('SNDSET_PARROT', 'SNDSET_RC_PARROT')
ss_p['vals'][0] = ('RA', [None, None, 'VOICE_RC_PARROT_IDLE', 'VOICE_RC_PARROT_DEATH', 'VOICE_RC_PARROT_HIT', None, 'VOICE_RC_PARROT_FLY'])
ss_c = clone_base('SNDSET_PARROT', 'SNDSET_RC_CRAB')
ss_c['vals'][0] = ('RA', ['SND_RC_CRAB_MOVE', None, None, None, None, None, None])
par_p = clone_base('PARROT_01', 'RC_PARROT'); par_p['vals'][4] = ('R', 'SNDSET_RC_PARROT')
cr1 = clone_base('HEN_01', 'RC_CRAB_01', {2: 'ANIMALS\\CRAB_01\\CRAB_01_1.chv', 45: 'CRAB.act', 51: 'models\\ANIMALS\\CRAB_01\\ANI_CRAB_01.phs'})
cr2 = clone_base('HEN_01', 'RC_CRAB_02', {2: 'ANIMALS\\CRAB_02\\CRAB_02_1.chv', 45: 'CRAB2.act', 51: 'models\\ANIMALS\\CRAB_01\\ANI_CRAB_01.phs'})
for c in (cr1, cr2): c['vals'][4] = ('R', 'SNDSET_RC_CRAB')
objs = [nul, voice('VOICE_RC_PARROT_IDLE', 'RC_PARROT_IDLE'), voice('VOICE_RC_PARROT_HIT', 'RC_PARROT_HIT'),
        voice('VOICE_RC_PARROT_DEATH', 'RC_PARROT_DEATH'), voice('VOICE_RC_PARROT_FLY', 'RC_PARROT_FLY'),
        loop, ss_p, ss_c, par_p, cr1, cr2]
local = {o['name']: i for i, o in enumerate(objs)}; tail = []; pool = bytearray(b'\0')
def sidx(s):
    global pool
    if s is None: return -1
    b = s.encode('latin1') + b'\0'; k = pool.find(b)
    if k >= 0 and (k == 0 or pool[k - 1] == 0): return k
    k = len(pool); pool += b; return k
def ridx(nm):
    if nm is None: return 0
    if nm in local: return local[nm]
    if nm not in tail: tail.append(nm)
    return len(objs) + tail.index(nm)
for o in objs[1:]:
    o['vals'] = [(sidx(v[1]) if v[0] == 'S' else ridx(v[1]) if v[0] == 'R' else [ridx(x) for x in v[1]]) if isinstance(v, tuple) else v for v in o['vals']]
for o in objs: o['reuse'] = 0
r = dict(h=(0, 8), guid=b'RCDYR\x00\x00\x01tw2mod1\x00', pool=bytes(pool), counts=(len(objs), len(objs), 0), objs=objs, tail=tail, tailz=0)
assert len(r['guid']) == 16
par = build(r); p2 = parse_full(par); assert build(p2) == par
P = {o['name']: o for o in p2['objs']}
def name(i): return p2['objs'][i]['name'] if i < len(p2['objs']) else p2['tail'][i - len(p2['objs'])]
assert name(P['RC_PARROT']['vals'][4]) == 'SNDSET_RC_PARROT' and name(P['RC_CRAB_01']['vals'][4]) == 'SNDSET_RC_CRAB'
assert [name(x) if x else None for x in P['SNDSET_RC_PARROT']['vals'][0]][2:4] == ['VOICE_RC_PARROT_IDLE', 'VOICE_RC_PARROT_DEATH']
assert pstr(p2['pool'], P['VOICE_RC_PARROT_FLY']['vals'][0]) == 'RC_PARROT_FLY'
print('tail:', tail)

# ---- archive: par + crab files (same as the test island's crab round) ----
files = [('Parameters\\ZZ_RCDyr.par', par)]
for n in ('CRAB.act', 'CRAB2.act'):
    t = open('/home/claude/rc/x_startup/ActionSets/' + n, 'rb').read()
    t = re.sub(rb' (capHOffset|hotspotsCueName|minAppVersion)="[^"]*"', b'', t, count=3)
    t = t.replace(b'version="4.0.0.0"', b'version="3.0.0.0"', 1)
    files.append(('ActionSets\\' + n, t))
src = wd.Archive('/home/claude/crab_src/x/graphics_utdrag.wd')
for n in [r'Models\ANIMALS\CRAB_01\CRAB_01_1.chv', r'Models\ANIMALS\CRAB_01\ANI_CRAB_01.chm',
          r'Models\ANIMALS\CRAB_02\CRAB_02_1.chv', r'Models\ANIMALS\CRAB_02\ANI_CRAB_02.chm']:
    files.append((n, src.read(n)))
for n, as_ in [(r'Textures\CRAB_01.DDS', r'Textures\Crab_01.dds'), (r'Textures\CRAB_02.DDS', r'Textures\Crab_02.dds'), (r'Textures\CRAB_01_BUMP.DDS', r'Textures\Crab_01_bump.dds')]:
    files.append((as_, src.read(n)))
files.append((r'Models\ANIMALS\CRAB_01\ANI_CRAB_01.phs', open('/home/claude/rc/x_physic/Physic/ANIMALS/CRAB_01/ANI_CRAB_01.phs', 'rb').read()))

os.makedirs(OUT, exist_ok=True)
wdp = os.path.join(OUT, 'ZZ_RCDyr_1.wd'); wd.pack(files, wdp)
a = wd.Archive(wdp); assert sorted(a.names()) == sorted(n for n, _ in files) and all(a.read(n) == b for n, b in files)
for fn, blob in bank.items(): open(os.path.join(OUT, fn), 'wb').write(blob)
for fn in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, fn); print('%-24s %9d %s' % (fn, os.path.getsize(p), hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]))
