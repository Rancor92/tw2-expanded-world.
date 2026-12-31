"""bombe1: startliste + oppslagsliste for hent_bombe_rc.ps1: RCs bombekast (ENEMY_BOMB_1, THROW_STONE), granaten GRENADE_01, eksplosjonen expl_grenade.prt
og alt de viser til (teksturer). usage: make_bombe_indeks.py <rc_graphics.wd.toc.bin> <ut.tsv>"""
import sys, os, re, hashlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'rc_ship', 'fase2a'))
from make_manifest_2a import read_dir
toc = open(sys.argv[1], 'rb').read(); ents, _ = read_dir(toc); sha, n = hashlib.sha256(toc).hexdigest(), len(toc)
assert sha == '782047a921f5599c20e2a30df6b189f44c4913433a8721538b886bf0f3606344'
S = re.compile(r'(?i)^(models\\mocap\\ravenscry\\throw\\(enemy_bomb_1|enemy_bomb_1_tightened|throw_stone|throw_idle)\.chm|models\\eq\\weapons\\grenade_01\\.*|particles\\weapons\\expl_grenade\.prt)$')
L = ['ARKIV\twdfiles\\graphics.wd\t5555124224\t%d\t%s' % (n, sha)]; st = 0
for nm, fl, off, cs, us, key in sorted(ents, key=lambda e: e[0].lower()):
    s = bool(S.match(nm))
    if s or re.search(r'(?i)^(models\\.*\.(chv|vdf|mtr)|textures\\.*\.dds|particles\\.*\.prt)$', nm):
        assert fl == 1 and key == 0 or not s, nm
        if fl == 1 and key == 0: L.append('%s\t%d\t%d\t%d\t%s' % ('START' if s else 'I', off, cs, us, nm)); st += s
open(sys.argv[2], 'w', newline='\r\n', encoding='latin1').write('\n'.join(L) + '\n'); print(len(L), 'linjer', st, 'startfiler', [l.split('\t')[4] for l in L if l.startswith('START')])
