"""Fase 2b candidate (non-destructive): one schooner, rig level 1, sails = RC sail meshes with TW2's `lightmap`
shader (already in conv/) and slot 1 (bump in TW2's lightmap) pointed at TW2's own cloth bump
`Eq_boat_sail_bump.dds` instead of RC's damage mask `SHIP_SAIL_DEST.dds`.
Writes only to a NEW folder; reads conv/ (never changes it). Also writes the full part list with source file,
sha256 and transform values. usage: cand_sails_2a.py <conv dir> <new cand dir> <Main.par> <cfg> <out manifest.tsv>"""
import sys, os, glob, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make_manifest_2a as mm
sys.path.insert(0, '/home/claude/twx'); from twx.tree import load, dump
OLD, NEW = b'SHIP_SAIL_DEST.dds', b'Eq_boat_sail_bump.dds'
conv, cand, par, cfg, out = sys.argv[1:6]
if os.path.exists(cand): sys.exit('STOPP: finnes fra foer: ' + cand)
sails = ['SAIL_01/SAIL_01_A.vdf', 'SQSAIL_01/SQSAIL_01.vdf', 'SQSAIL_02/SQSAIL_02.vdf', 'STAYSAIL_01/STAYSAIL_01.vdf']
root = os.path.join(conv, 'rc', 'graphics.wd', 'Models', 'SHIPS')
changed = 0
for rel in sails:
    mg, items = load(open(os.path.join(root, rel), 'rb').read())
    def walk(lst):
        global changed
        for x in lst:
            if x[0] != 'N': continue
            P = {p[2]: p for p in x[2] if p[0] == 'P'}
            if P.get(b'ShaderName', [0, 0, 0, b''])[3].split(b'\0')[0] == b'lightmap.efx' and b'TexS1' in P and P[b'TexS1'][3].split(b'\0')[0] == OLD:
                v = P[b'TexS1'][3]; P[b'TexS1'][3] = NEW + v[len(OLD):]; changed += 1
            walk(x[2])
    walk(items)
    dst = os.path.join(cand, 'Models', 'SHIPS', rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'xb') as fh: fh.write(dump(mg, items))
print('kandidat: %d seilfiler, TexS1 %s -> %s i %d materialnoder' % (len(sails), OLD.decode(), NEW.decode(), changed))
base, refs = mm.level1_refs(par, cfg); model_of = {n: m for m, ns in refs.items() for n in ns}
rows = ['part\tid\tforelder\tmodell\tkilde\tsha256\ttx\tty\ttz\trx_yaw\try_pitch\trz_roll\tskala']
def src(m):
    rel = m.split('\\', 1)[1].replace('\\', '/')
    c = os.path.join(cand, 'Models', 'SHIPS', rel)
    p = c if os.path.exists(c) else os.path.join(root, rel)
    return ('cand' if p == c else 'conv'), hashlib.sha256(open(p, 'rb').read()).hexdigest()
k, h = src('SHIPS\\SHIP_01\\SHIP_01.vdf'); rows.append('SHIP_01 (skrog)\t-\t-\tSHIPS\\SHIP_01\\SHIP_01.vdf\t%s\t%s\t0\t0\t0\t0\t0\t0\t1' % (k, h))
for t in base:
    m = model_of[t[1]]; k, h = src(m)
    rows.append('\t'.join([t[1], t[2], t[3], m, k, h] + t[9:16]))
open(out, 'w', newline='\n').write('\n'.join(rows) + '\n')
print('delliste: %d rader (skrog + %d parter) -> %s' % (len(rows) - 1, len(base), out))
