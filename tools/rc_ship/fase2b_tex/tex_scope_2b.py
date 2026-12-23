"""Fase 2b texture scope: every texture name the candidate schooner (kandidat_skonnert_2a.tsv) refers to, and where
each one comes from. RC graphics.wd (TOC from staging), RC update0.wd (local copy, checks RC overrides), and all
six TW2 archives (name collisions). usage: tex_scope_2b.py <cand dir> <conv dir> <staging toc dir> <rc update0.wd> <out tsv>"""
import sys, os, struct, collections, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'fase2a'))
import make_manifest_2a as mm
sys.path.insert(0, '/home/claude/twx'); from twx.tree import load
cand, conv, tocdir, upd0, out = sys.argv[1:6]
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, '..', 'fase2a', 'kandidat_skonnert_2a.tsv'))][1:]
models = sorted({(r[3], r[4]) for r in rows})
use = collections.defaultdict(set)
for m, kilde in models:
    rel = m.split('\\', 1)[1].replace('\\', '/')
    p = os.path.join(cand, 'Models', 'SHIPS', rel) if kilde == 'cand' else os.path.join(conv, 'rc', 'graphics.wd', 'Models', 'SHIPS', rel)
    def walk(items):
        for x in items:
            if x[0] == 'N': walk(x[2])
            elif x[2].startswith(b'TexS'):
                n = x[3].split(b'\0')[0].decode('latin1')
                if n: use[n.lower()].add((n, m.split('\\')[-1]))
    walk(load(open(p, 'rb').read())[1])
def toc(path_bin): return {e[0].lower(): e for e in mm.read_dir(open(path_bin, 'rb').read())[0]}
RC = toc(os.path.join(tocdir, 'rc_graphics.wd.toc.bin'))
U0 = {e[0].lower(): e for e in mm.read_dir(open(upd0, 'rb').read())[0]}
TW = {a: toc(os.path.join(tocdir, a + '.toc.bin')) for a in ['Graphics.wd', 'Update11.wd', 'Update12.wd', 'Update13.wd', 'Update20.wd', 'DLC_PIRATES_PC.wd']}
res = []
for key in sorted(use):
    names = sorted({n for n, _ in use[key]}); users = sorted({u for _, u in use[key]})
    path = 'textures\\' + key
    rc = RC.get(path); u0 = U0.get(path)
    tw = [(a, T[path]) for a, T in TW.items() if path in T]
    if key == 'eq_boat_sail_bump.dds': kind = 'TW2 (gjenbruk, valgt)'
    elif tw: kind = 'KOLLISJON: finnes i TW2 med samme navn'
    elif rc: kind = 'RC'
    else: kind = 'MANGLER'
    res.append((key, names, users, kind, rc, u0, tw))
lines = ['navn\tskrevet_som\tbrukes_i\tkilde\trc_graphics(off,stored,unpacked,flag,key)\trc_update0\ttw2_arkiver(stored)']
for key, names, users, kind, rc, u0, tw in res:
    lines.append('\t'.join([key, ','.join(names), ','.join(users), kind,
        ('%d,%d,%d,%d,%d' % (rc[2], rc[3], rc[4], rc[1], rc[5])) if rc else '-',
        ('%d,%d' % (u0[3], u0[4])) if u0 else '-',
        ';'.join('%s:%d' % (a, e[3]) for a, e in tw) or '-']))
open(out, 'w', newline='\n').write('\n'.join(lines) + '\n')
c = collections.Counter(r[3] for r in res)
print('teksturnavn i kandidaten: %d (uten skille paa store/smaa)' % len(res))
for k, v in c.items(): print('   %-42s %d' % (k, v))
print('   i RC update0.wd (RC-overstyring): %d' % sum(1 for r in res if r[5]))
print('   krypterte RC-oppfoeringer: %d; flagg: %s' % (sum(1 for r in res if r[4] and r[4][5]), sorted({r[4][1] for r in res if r[4]})))
print('   sum lagret/utpakket for RC-uttrekk: %d / %d B' % (sum(r[4][3] for r in res if r[4] and r[3] == 'RC'), sum(r[4][4] for r in res if r[4] and r[3] == 'RC')))
for r in res:
    if r[3] != 'RC': print('   %-40s %-42s brukt i %s  RC:%s  TW2:%s' % (r[0], r[3], ','.join(r[2])[:60], 'ja' if r[4] else 'nei', ';'.join('%s %dB' % (a, e[3]) for a, e in r[6]) or '-'))
