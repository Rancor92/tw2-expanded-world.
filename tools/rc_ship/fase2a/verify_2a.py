"""Fase 2a: checks the staging output against manifest_2a.tsv (run on the copy staged from the PC).
Usage: python3 verify_2a.py <staging dir> <manifest_2a.tsv> <rc_graphics.head.bin>"""
import sys, os, hashlib, zlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_manifest_2a as mm
S, M, HEAD = sys.argv[1:4]
sha = lambda b: hashlib.sha256(b).hexdigest()
P = lambda rel: os.path.join(S, rel.replace('\\', '/'))
res = [l.rstrip('\r\n').split('\t') for l in open(os.path.join(S, 'resultat_2a.tsv'), encoding='utf-8')][1:]
man = [l.rstrip('\r\n').split('\t') for l in open(M, encoding='ascii') if not l.startswith('#')]
mrc = {r[1]: r for r in man if r[0] == 'RC'}
marc = [r for r in man if r[0] == 'RCARCHIVE'][0]
out, bad = [], 0
def chk(ok, msg):
    global bad
    out.append(('OK   ' if ok else 'AVVIK ') + msg); bad += (not ok)
# 1 every row: file exists, size == stored, sha == sha256_raw
for r in res:
    b = open(P(r[9]), 'rb').read()
    if sha(b) != r[8] or len(b) != int(r[4]): chk(False, 'hash/storrelse: ' + r[9])
chk(True, 'alle %d rader i resultat_2a.tsv: fil finnes, storrelse og SHA-256 stemmer' % len(res)) if bad == 0 else None
# 2 every file in staging is listed (and nothing else)
listed = {r[9].replace('\\', '/') for r in res} | {'resultat_2a.tsv', 'logg_2a.txt'}
found = {os.path.relpath(os.path.join(d, f), S) for d, _, fs in os.walk(S) for f in fs}
chk(found == listed, 'filer i staging = rader i resultatet + 2 (%d filer); ekstra: %s, mangler: %s' % (len(found), sorted(found - listed), sorted(listed - found)))
chk(not any(f.lower().endswith(('.dds', '.dds.raw', '.tga.raw')) for f in found), 'ingen teksturer')
# 3 RC rows == manifest rows (name, offset, stored, unpacked, flag, key) and unpack to the right size
rcr = {r[2]: r for r in res if r[0] == 'rc'}
chk(set(rcr) == set(mrc), 'RC: %d rader, samme navn som manifestets %d' % (len(rcr), len(mrc)))
diff = [n for n in mrc if n in rcr and rcr[n][3:8] != mrc[n][2:7]]
chk(not diff, 'RC: offset/stored/unpacked/flag/key lik manifestet (avvik: %s)' % diff)
unp = []
for n, r in rcr.items():
    b = open(P(r[9]), 'rb').read()
    u = zlib.decompress(b) if r[6] == '1' else b
    if len(u) != int(r[5]): unp.append(n)
chk(not unp, 'RC: alle 67 pakkes ut med zlib til riktig unpacked-storrelse (avvik: %s)' % unp)
# 4 RC TOC == earlier head, sha == manifest
t = open(P('toc/rc_graphics.wd.toc.bin'), 'rb').read(); h = open(HEAD, 'rb').read()
chk(sha(t) == marc[4] and h[:len(t)] == t, 'RC-innholdsfortegnelse: SHA-256 = manifest og lik hodet hentet tidligere')
# 5 TW2 boat rows: offsets/sizes agree with the copied TOC of that archive; raw unpacks to unpacked size
for r in [r for r in res if r[0] == 'tw2']:
    arc = r[1].split('\\')[-1]
    ents, _ = mm.read_dir(open(P('toc/%s.toc.bin' % arc), 'rb').read())
    e = [x for x in ents if x[0] == r[2]]
    b = open(P(r[9]), 'rb').read()
    u = zlib.decompress(b) if r[6] == '1' else b
    ok = len(e) == 1 and (e[0][2], e[0][3], e[0][4], e[0][1], e[0][5]) == (int(r[3]), int(r[4]), int(r[5]), int(r[6]), int(r[7])) and len(u) == int(r[5])
    chk(ok, 'TW2 %s %s: i TOC, offset %s, %s -> %s byte' % (arc, r[2], r[3], r[4], len(u)))
# 6 the TW2 boat names across all six TOCs (what exists where)
for r in [r for r in res if r[0] == 'toc' and 'graphics.wd' != r[1].split('\\')[-1].lower() or (r[0] == 'toc' and r[1].startswith('WDFiles'))]:
    pass
out.append('')
out.append('Baatfiler (Models\\EQ\\BOAT_01\\) i hver TW2-innholdsfortegnelse:')
for arc in ['Graphics.wd', 'Update11.wd', 'Update12.wd', 'Update13.wd', 'Update20.wd', 'DLC_PIRATES_PC.wd']:
    ents, _ = mm.read_dir(open(P('toc/%s.toc.bin' % arc), 'rb').read())
    for e in ents:
        if 'BOAT_01' in e[0].upper(): out.append('  %-18s %-48s stored %8d unpacked %8d' % (arc, e[0], e[3], e[4]))
out.append(''); out.append('AVVIK: %d' % bad)
print('\n'.join(out))
