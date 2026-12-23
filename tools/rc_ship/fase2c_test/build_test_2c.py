"""Fase 2c: one isolated visual test package for the RC schooner (rig level 1) on the RC island.
Inputs (all read-only): conv/ (converted RC models), cand_seil/ (4 sails, TexS1 -> Eq_boat_sail_bump.dds),
u/ (unpacked 2a extraction, for the 17 .mtr), the 2b texture staging (37 .raw), the active island sector
Map_RC_37_B02.lnd (from ZZ_RCIsland_test5_crabs.wd), kandidat_skonnert_2a.tsv. Output: a NEW folder with
ZZ_RCIsland_test9_skonnert_N.wd (sorted after every installed island wd) + manifest. Nothing else is written.

Placement: each part is a MID_W object; record matrix rows = R^T (rotation), row 3 = world position,
scale field = s (as the island's own objects). World point = A(p)*s*M with A(x,y,z) = (-x,z,y): the same rule
the assembly (assemble_2a.py) and the island's collision use. Ship origin (cfg 0,0,0) at SHIP_POS, cfg z = 0
on the sea surface (7.5), bow towards world +y.
usage: build_test_2c.py <rc_ship_2a dir> <texture staging dir> <base lnd> <out dir>"""
import sys, os, struct, zlib, hashlib, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'fase2a')); sys.path.insert(0, '/home/claude/twx')
import tw2lnd, assemble_2a as asm, make_manifest_2a as mm
from twx import wd
from twx.tree import load
W, TEXST, BASE, OUT = sys.argv[1:5]
SHIP_POS = np.array([3820.0, 2160.0, 7.5]); SEA_Z = 7.5
LIMIT = 22 * 1024 * 1024
if os.path.exists(OUT): sys.exit('STOPP: finnes fra foer: ' + OUT)
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, '..', 'fase2a', 'kandidat_skonnert_2a.tsv'))][1:]
models = sorted({(r[3], r[4], r[5]) for r in rows})
files = []
for m, kilde, sha in models:
    rel = m.split('\\', 1)[1].replace('\\', '/')
    p = os.path.join(W, 'cand_seil', 'Models', 'SHIPS', rel) if kilde == 'cand' else os.path.join(W, 'conv', 'rc', 'graphics.wd', 'Models', 'SHIPS', rel)
    b = open(p, 'rb').read(); assert hashlib.sha256(b).hexdigest() == sha, m
    files.append(('Models\\' + m, b))
mtr = [l.split('\t')[1] for l in open(os.path.join(HERE, '..', 'fase2a', 'manifest_2a.tsv'), encoding='ascii') if l.startswith('RC\t') and l.split('\t')[1].lower().endswith('.mtr')]
for n in mtr: files.append((n, open(os.path.join(W, 'u', 'rc', 'graphics.wd', *n.split('\\')), 'rb').read()))
tex = [l.split('\t')[1] for l in open(os.path.join(HERE, '..', 'fase2b_tex', 'manifest_tex_2b.tsv'), encoding='ascii') if l.startswith('RC\t')]
for n in tex: files.append((n, zlib.decompress(open(os.path.join(TEXST, 'rc', *n.split('\\')) + '.raw', 'rb').read())))
# --- sector: active island sector + one MID_W object per part ---
base = open(BASE, 'rb').read(); P = tw2lnd.parse(base); n0 = len(P['recs'])
types = [t.decode('latin1') for t in P['types']]
def ti(s):
    if s not in types: types.append(s)
    return types.index(s)
oid = max(struct.unpack_from('<I', r, 96)[0] for r in P['recs'])
base_lines = [r for r in rows if r[1] != '-']; lines = {r[1]: r for r in base_lines}
def frame(r):
    tr = np.array(list(map(float, r[6:9]))); a = list(map(float, r[9:12])); s = float(r[12])
    F = np.eye(4); F[:3, :3] = asm.Rz(-a[0]) @ asm.Rx(a[1]) @ asm.Ry(-a[2]) * s; F[:3, 3] = tr
    return F if r[2] in ('0', '-') else frame(lines[r[2]]) @ F
placed = []
for r in rows:
    F = np.eye(4) if r[1] == '-' else frame(r)
    s = float(np.cbrt(np.linalg.det(F[:3, :3]))); Rw = F[:3, :3] / s
    assert np.allclose(Rw @ Rw.T, np.eye(3), atol=1e-5), r[0]
    M = np.eye(4); M[:3, :3] = Rw.T; M[3, :3] = F[:3, 3] + SHIP_POS
    mesh = r[3].split('\\', 1)[1] if False else r[3]
    oid += 1
    rec = struct.pack('<IIBh', ti('MID_W'), ti(mesh), 1, -1) + struct.pack('<16f', *M.ravel()) + struct.pack('<2f', 0.0, float(M[3, 2]))
    rec += struct.pack('<3f', s, s, s) + struct.pack('<BI', 255, oid) + struct.pack('<iii', -1, -1, -1) + struct.pack('<IIII', 255, 0, 0, 0)
    assert len(rec) == 128; P['recs'].append(rec); placed.append((r[0], mesh, s, M))
P['types'] = [t.encode('latin1') for t in types]
lnd = tw2lnd.build(P)
files.append(('Levels\\MOD\\Map_RC_37_B02.lnd', lnd))
# --- pack into wds under the size limit ---
os.makedirs(OUT)
groups = [[]]; size = 0
for f in sorted(files, key=lambda f: (f[0].lower().endswith('.lnd'), f[0].lower())):
    c = len(zlib.compress(f[1], 6))
    if groups[-1] and size + c > LIMIT: groups.append([]); size = 0
    groups[-1].append(f); size += c
man = []
for i, g in enumerate(groups, 1):
    p = os.path.join(OUT, 'ZZ_RCIsland_test9_skonnert_%d.wd' % i)
    wd.pack(g, p)
    man.append({'wd': os.path.basename(p), 'bytes': os.path.getsize(p), 'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest(), 'files': [n for n, _ in g]})
json.dump({'ship_pos': SHIP_POS.tolist(), 'objects_before': n0, 'objects_added': len(placed), 'wds': man,
           'placed': [(n, m, round(s, 5), np.round(M, 4).tolist()) for n, m, s, M in placed]}, open(os.path.join(OUT, 'pakke_2c.json'), 'w'), indent=1)
print('filer: %d (%d modeller, %d mtr, %d teksturer, 1 sektor); objekter %d + %d' % (len(files), len(models), len(mtr), len(tex), n0, len(placed)))
for m in man: print('  %s  %d B  sha256 %s  %d filer' % (m['wd'], m['bytes'], m['sha256'][:16], len(m['files'])))
