"""potff1: uttrekksliste for hent_potff.ps1 (PotFFs kampanjefiler fra WDFiles\\DLC_PIRATES_PC.wd).
usage: make_potff_indeks.py <DLC_PIRATES_PC.wd.toc.bin> <ut.tsv>"""
import sys, os, re, hashlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'rc_ship', 'fase2a'))
from make_manifest_2a import read_dir
toc = open(sys.argv[1], 'rb').read(); ents, _ = read_dir(toc); sha, n = hashlib.sha256(toc).hexdigest(), len(toc)
S = re.compile(r'(?i)^(quests\\.*|scripts\\.*|parameters\\(campaign_config_1.*|editorlevelconnections\.txt|autoexecgamedlc1\.con|autoexeccommondlc1\.con|music\.txt|objnum\.txt|work_config\.xml|horizonobjects\.cfg)|levels\\config\\.*|levels\\horizontdlc1\.hor)$')
L = ['ARKIV\tWDFiles\\DLC_PIRATES_PC.wd\t828674048\t%d\t%s' % (n, sha)]
for nm, fl, off, cs, us, key in sorted(ents, key=lambda e: e[0].lower()):
    if S.match(nm): assert fl == 1 and key == 0, nm; L.append('START\t%d\t%d\t%d\t%s' % (off, cs, us, nm))
open(sys.argv[2], 'w', newline='\r\n', encoding='latin1').write('\n'.join(L) + '\n'); print(len(L) - 1, 'filer', sha[:16], n)
