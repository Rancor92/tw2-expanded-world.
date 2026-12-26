"""Manifest for RCs skipslyder, skipsbrann, plask og skadde skrogdeler (Rancor 26.12). Leses av hent_skip_rc.ps1, som bare leser RC
og bare skriver i en ny staging-mappe.  usage: make_manifest_skip.py <rc_graphics.head.bin> <rc sfx.idx> <ut.tsv>"""
import sys, os, re, hashlib, struct
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'fase2a'))
from make_manifest_2a import read_dir
CUES = '''SHIP_KEEL_WATER SHIP_KEEL_WATER_2_LOOP SHIP_CREAK SAILS_FLAP SAILS_FLAP_LOOP SAILS_MOUNT SAILS_UNMOUNT STERRIN_WHEEL SMALL_SIDE_SPLASH
MEDIUM_SIDE_SPLASH LARGE_SIDE_SPLASH BOOM_MOVEMENT BOOM_MOVEMENT_STOP SHIP_FLAMES_LOOP FIRE_SHIP_L_START FIRE_SHIP_L_LOOP FIRE_SHIP_L_END
SHIP_COLLISION_SHIP MISSILE_WOOD_HIT MAST_BRAKE_FALL WIND_MOD_SOFT WIND_MOD_STRONG OCEAN SHIP_MOORED_1 SEAGULL'''.split()
head = open(sys.argv[1], 'rb').read(); ents, toc = read_dir(head); L = ['# laget av make_manifest_skip.py']
L.append('ARKIV\tG\twdfiles\\graphics.wd\t5555124224\t%d\t%s' % (toc, hashlib.sha256(head[:toc]).hexdigest()))
rx = re.compile(r'(?i)^(particles\\shipburn\\(?!.*old).*\.prt|particles\\ship\\(splash|mast_|burned_ship|ship_crash)[^\\]*\.prt|particles\\cannon\\ship_[^\\]*\.prt|models\\ships\\ship_01\\ship_01_[1-6]_d[1-3]\.vdf|models\\ships\\ship_01\\ship_01\.mtr|textures\\ship_damage[^\\]*\.dds)$')
n = tot = 0; stor = 0
for nm, fl, off, cs, us, key in sorted(ents, key=lambda e: e[0].lower()):
    if rx.match(nm) or (re.match(r'(?i)textures\\particles\\', nm) and re.search(r'(?i)fire|flame|smoke|burn|ember|spark|splash|foam|water', nm)): L.append('FIL\tG\t%d\t%d\t%d\t%d\t%d\trc\\%s.raw' % (off, cs, us, fl, key, nm)); n += 1; tot += cs
d = open(sys.argv[2], 'rb').read(); nl = struct.unpack_from('<I', d, 4)[0]; p = 9 + nl; c = struct.unpack_from('<I', d, p)[0]; p += 4; got = {}
L.append('ARKIV\tL\tsounddata\\sfx.idx.asncdat\t947388416\t0\t-'); mx = 0
for _ in range(c):
    ln = struct.unpack_from('<I', d, p + 4)[0]; nm = d[p + 8:p + 8 + ln].decode('latin1'); p += 9 + ln; sz, off = struct.unpack_from('<II', d, p); p += 16; mx = max(mx, off + sz)
    q = nm.split('\\')
    if q[1] in CUES: L.append('FIL\tL\t%d\t%d\t%d\t0\t0\tlyd%s' % (off, sz, sz, nm)); got[q[1]] = got.get(q[1], 0) + 1; n += 1; tot += sz
print('filer', n, 'MB %.1f' % (tot / 1e6), 'mangler cue', [x for x in CUES if x not in got], got, 'lydarkiv slutt', mx)
open(sys.argv[3], 'w', newline='\r\n', encoding='ascii').write('\n'.join(L) + '\n')
