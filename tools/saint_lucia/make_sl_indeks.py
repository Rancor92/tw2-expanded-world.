"""Saint Lucia: startliste + oppslagsliste for hent_saint_lucia.ps1: alle modeller (.vdf), partikler (.prt) og
terrengteksturer de fem RC-sektorene 3_B02, 3_B02_2, 3_B03, 3_C02, 3_C03 viser til; skriptet følger selv videre
til teksturer og undermodeller. usage: make_sl_indeks.py <rc_graphics.wd.toc.bin> <ut.tsv>"""
import sys, os, re, hashlib
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'rc_ship', 'fase2a'), '/home/claude/island', '/home/claude/re']
from make_manifest_2a import read_dir
import rcsect, assets
SEKT = ['update0__map_3_b02_2.lnd', 'update0__map_3_b02.lnd', 'levels__map_3_b03.lnd', 'levels__map_3_c02.lnd', 'levels__map_3_c03.lnd']
toc = open(sys.argv[1], 'rb').read(); ents, _ = read_dir(toc); sha, n = hashlib.sha256(toc).hexdigest(), len(toc)
assert sha == '782047a921f5599c20e2a30df6b189f44c4913433a8721538b886bf0f3606344'
start = set()
for f in SEKT:
    S = rcsect.parse_rc(open('/home/claude/lvl/sl/' + f, 'rb').read())
    for m in assets.island_meshes(S['types']): start.add(('models\\' + m.split(':')[0]).lower())
    for t in S['types']:
        s = t.decode('latin1')
        if s.lower().endswith('.prt'): start |= {('particles\\' + p).lower() for p in assets.expand(s)}
    for t in S['textures']:
        s = t.decode('latin1').replace('/', '\\')
        if s.lower().endswith('.dds'): start.add(('textures\\' + s).lower())
L = ['ARKIV\twdfiles\\graphics.wd\t5555124224\t%d\t%s' % (n, sha)]; st = 0
for nm, fl, off, cs, us, key in sorted(ents, key=lambda e: e[0].lower()):
    s = nm.lower() in start
    if s or re.search(r'(?i)^(models\\.*\.(chv|vdf|mtr)|textures\\.*\.dds|particles\\.*\.prt)$', nm):
        if fl == 1 and key == 0: L.append('%s\t%d\t%d\t%d\t%s' % ('START' if s else 'I', off, cs, us, nm)); st += s
open(sys.argv[2], 'w', newline='\r\n', encoding='latin1').write('\n'.join(L) + '\n'); print(len(L), 'linjer', st, 'startfiler')
