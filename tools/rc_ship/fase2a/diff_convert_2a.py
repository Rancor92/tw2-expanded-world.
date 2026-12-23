"""Fase 2b steps 1-2: consistent control report.
 A) parser round-trip on the ORIGINAL files (unpacked from staging): load -> dump must give the same bytes.
 B) node census of the 397 mesh nodes (nodes with NumVertexes + Vertexes).
 C) every difference between original and converted copy, field by field; everything else must be identical.
 D) the shader names against TW2 Startup.wd\\Shaders.
usage: diff_convert_2a.py <unpacked dir u> <converted dir> <TW2 Shaders dir>"""
import sys, os, glob, struct, collections
sys.path.insert(0, '/home/claude/twx')
from twx.tree import load, dump
src, dst, shd = sys.argv[1:4]
files = sorted(glob.glob(os.path.join(src, 'rc', '**', '*.vdf'), recursive=True))
rel = lambda f: os.path.relpath(f, os.path.join(src, 'rc', 'graphics.wd'))
def flat(items, path=()):
    """every property as (path of node ids + child index, name, type, value)"""
    out = []
    for i, x in enumerate(items):
        if x[0] == 'N': out += flat(x[2], path + ((i, x[1]),))
        else: out.append((path, i, x[2], x[1], x[3]))
    return out
def meshnodes(items, out, parent=None):
    for x in items:
        if x[0] == 'N':
            P = {p[2]: p[3] for p in x[2] if p[0] == 'P'}
            if b'NumVertexes' in P and b'Vertexes' in P:
                sh = None
                for y in x[2]:
                    if y[0] == 'N':
                        for p in y[2]:
                            if p[0] == 'P' and p[2] == b'ShaderName': sh = p[3].split(b'\0')[0].decode()
                n = struct.unpack('<i', P[b'NumVertexes'][:4])[0]
                out.append((P[b'VertexFormat'][:1].hex() if b'VertexFormat' in P else 'ingen', len(P[b'Vertexes']) // n if n else 0, sh))
            meshnodes(x[2], out)
    return out
print('A) Parser round-trip paa ORIGINALENE (u/, utpakket fra staging):')
rt = [f for f in files if dump(*load(open(f, 'rb').read())) == open(f, 'rb').read()]
print('   %d av %d vdf byte-like etter load->dump' % (len(rt), len(files)))
print('\nB) Telling av mesh-noder (originalene):')
cen = collections.Counter(); shc = collections.Counter()
for f in files:
    for vf, st, sh in meshnodes(load(open(f, 'rb').read())[1], []):
        cen[(vf, st, 'med materiale' if sh else 'uten materiale')] += 1
        if sh: shc[sh] += 1
for k, v in sorted(cen.items()): print('   fmt %-5s %3d B/punkt %-16s %4d' % (k + (v,)))
tegn = sum(v for k, v in cen.items() if k[2] == 'med materiale'); bs = sum(v for k, v in cen.items() if k[2] != 'med materiale')
print('   = %d tegnbare + %d uten materiale (blend-shape-maal) = %d mesh-noder' % (tegn, bs, tegn + bs))
print('\nC) Original -> konvertert kopi (conv/):')
changed_files = []; fieldlog = collections.Counter(); bytelog = []; other = 0; same_files = 0
for f in files:
    a = open(f, 'rb').read(); b = open(os.path.join(dst, os.path.relpath(f, src)), 'rb').read()
    if a == b: same_files += 1; continue
    changed_files.append(rel(f))
    FA, FB = flat(load(a)[1]), flat(load(b)[1])
    if [(p, i, n, t) for p, i, n, t, v in FA] != [(p, i, n, t) for p, i, n, t, v in FB]: other += 1; print('   STRUKTUR ENDRET', rel(f))
    for (p, i, n, t, va), (_, _, _, _, vb) in zip(FA, FB):
        if va == vb: continue
        nm = n.decode()
        if nm == 'ShaderName':
            key = 'ShaderName %s -> %s (verdien %d -> %d B; samme tekst etter navnet)' % (va.split(b'\0')[0].decode(), vb.split(b'\0')[0].decode(), len(va), len(vb))
        elif nm == 'VertexFormat':
            key = 'VertexFormat byte0 %d -> %d (resten %s)' % (va[0], vb[0], 'lik' if va[1:] == vb[1:] else 'ENDRET')
        elif nm == 'Vertexes':
            n_ = len(va) // 44; ok = len(va) == 44 * n_ and len(vb) == 36 * n_ and all(va[k*44:k*44+36] == vb[k*36:k*36+36] for k in range(n_))
            key = 'Vertexes 44->36 B/punkt, byte 0-35 av hvert punkt like: %s' % ok; bytelog.append((rel(f), n_, len(va) - len(vb)))
        else:
            key = 'ANNET FELT %s' % nm; other += 1
        fieldlog[key] += 1
print('   filer uendret byte for byte: %d' % same_files)
print('   filer endret: %d  %s' % (len(changed_files), changed_files))
for k, v in sorted(fieldlog.items()): print('   %3d x %s' % (v, k))
print('   punkter konvertert: %d i %d noder, %d byte fjernet totalt' % (sum(x[1] for x in bytelog), len(bytelog), sum(x[2] for x in bytelog)))
print('   andre endrede felter eller strukturendringer: %d' % other)
print('\nD) Shadernavn (originalene) mot TW2 Startup.wd\\Shaders\\*.efo (uten skille paa store/smaa):')
tw2 = {os.path.splitext(n)[0].lower() for n in os.listdir(shd) if n.lower().endswith('.efo')}
fin = [s for s in shc if s[:-4].lower() in tw2]; mis = [s for s in shc if s[:-4].lower() not in tw2]
for s, v in shc.most_common(): print('   %-18s %3d noder  %s' % (s, v, 'finnes i TW2' if s in fin else 'MANGLER'))
print('   %d navn: %d finnes, %d mangler; %d noder totalt (= tegnbare %d)' % (len(shc), len(fin), len(mis), sum(shc.values()), tegn))
