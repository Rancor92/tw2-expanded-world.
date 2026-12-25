"""Manifest for uttrekk av RCs kanoneffekter (Rancor 25.12: «sett i gang med RC-effektene»), lest av hent_skonnert_2a.ps1
(samme kontrollerte uttrekk som fase 2a: sjekker arkivstørrelse og SHA-256 for innholdsfortegnelsen, kopierer lagrede byte uendret,
skriver bare i en ny staging-mappe). Velger:
 - Particles\\CANNON\\ shoot, smoke, expl_ground, expl1, expld1, explw, explw1, BALL, BALL_TRAJECTORY, debris1, debris2 (.prt)
 - Models\\SHIPS\\PARTS\\CANNONBALL.vdf + alle .mtr i den mappa
 - alle .dds rett i Textures\\PARTICLES\\ og Textures\\PARTICLES\\RC\\ (partiklene viser til dem; de som faktisk brukes velges senere)
usage: make_manifest_kanon.py <rc_graphics.head.bin> <ut.tsv>"""
import sys, os, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fase2a'))
from make_manifest_2a import read_dir
head = open(sys.argv[1], 'rb').read(); ents, toc_end = read_dir(head)
PRT = ['shoot', 'smoke', 'expl_ground', 'expl1', 'expld1', 'explw', 'explw1', 'BALL', 'BALL_TRAJECTORY', 'debris1', 'debris2']
want = {('particles\\cannon\\%s.prt' % p).lower() for p in PRT} | {'models\\ships\\parts\\cannonball.vdf'}
rows = []
for e in ents:
    n = e[0].lower(); d = n.rsplit('\\', 1)[0]
    if n in want or (d == 'models\\ships\\parts' and n.endswith('.mtr')) or (d in ('textures\\particles', 'textures\\particles\\rc') and n.endswith('.dds')):
        rows.append(e)
rows.sort(key=lambda e: e[0].lower())
got = {e[0].lower() for e in rows}
print('rader', len(rows), 'mangler', sorted(want - got), 'byte', sum(e[3] for e in rows), 'krypterte', sum(1 for e in rows if e[5]), 'flagg', sorted({e[1] for e in rows}))
L = ['# kanon_rc manifest - RC kanoneffekter, kanonkule, partikkelteksturer', '# laget av tools/rc_ship/kanon_rc/make_manifest_kanon.py; lest av hent_skonnert_2a.ps1',
     'RCARCHIVE\twdfiles\\graphics.wd\t5555124224\t%d\t%s' % (toc_end, hashlib.sha256(head[:toc_end]).hexdigest())]
for name, fl, off, cs, us, h in rows:
    L.append('RC\t%s\t%d\t%d\t%d\t%d\t%d\t%s' % (name, off, cs, us, fl, h, 'kanon'))
open(sys.argv[2], 'w', newline='\r\n', encoding='ascii').write('\n'.join(L) + '\n')
