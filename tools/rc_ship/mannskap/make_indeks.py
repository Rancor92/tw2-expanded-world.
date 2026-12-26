"""Startliste + oppslagsliste for hent_mannskap_rc.ps1: RCs rormann-/mannskapsanimasjoner, mannskapsfigurer (.cmp) og alt de viser til.
usage: make_indeks.py <rc_graphics toc.bin> <sha256 av toc> <toc-lengde> <ut.tsv>"""
import sys, os, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'fase2a'))
from make_manifest_2a import read_dir
ents, _ = read_dir(open(sys.argv[1], 'rb').read()); sha, n = sys.argv[2], int(sys.argv[3])
S = re.compile(r'(?i)^models\\(ships\\(crew_wheel|crew_cannon(_0\d)?|crew_lines(_0\d)?|crew_spotter)\\.*\.chm|presets\\crew_(0\d|1[0-4])\.cmp|mocap\\ravenscry\\ship_idle\.chm|mocap\\work\\(deck_clean_cut|stay_watching_wall(_02)?|staying_smoking_wall)\.chm|mocap\\work_main\\sweep\.chm|ships\\steering_wheel\\.*)$')
L = ['ARKIV\twdfiles\\graphics.wd\t5555124224\t%d\t%s' % (n, sha)]; st = 0
for nm, fl, off, cs, us, key in sorted(ents, key=lambda e: e[0].lower()):
    s = bool(S.match(nm))
    if s or re.search(r'(?i)^(models\\.*\.(chv|vdf|mtr)|textures\\.*\.dds)$', nm):
        assert fl == 1 and key == 0 or not s, nm
        if fl == 1 and key == 0: L.append('%s\t%d\t%d\t%d\t%s' % ('START' if s else 'I', off, cs, us, nm)); st += s
open(sys.argv[4], 'w', newline='\r\n', encoding='latin1').write('\n'.join(L) + '\n'); print(len(L), 'linjer', st, 'startfiler')
