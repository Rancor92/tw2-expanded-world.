"""Checks convert_2a.py output against the originals, node by node, for every mesh node (397).
usage: check_convert_2a.py <unpacked dir u> <converted dir> <TW2 Shaders dir>"""
import sys, os, glob, struct, collections
sys.path.insert(0, '/home/claude/twx')
from twx.tree import load, dump
src, dst, shd = sys.argv[1:4]
tw2 = {os.path.splitext(n)[0].lower() for n in os.listdir(shd) if n.lower().endswith('.efo')}
def nodes(items, out):
    for x in items:
        if x[0] == 'N':
            out.append(x); nodes(x[2], out)
    return out
def props(x): return {p[2]: p[3] for p in x[2] if p[0] == 'P'}
def shader(x):
    for y in x[2]:
        if y[0] == 'N':
            for p in y[2]:
                if p[0] == 'P' and p[2] == b'ShaderName': return p[3].split(b'\0')[0].decode().lower()
stat = collections.Counter(); bad = []
files = sorted(glob.glob(os.path.join(src, 'rc', '**', '*.vdf'), recursive=True))
for f in files:
    a = open(f, 'rb').read(); b = open(os.path.join(dst, os.path.relpath(f, src)), 'rb').read()
    ma, ia = load(a); mb, ib = load(b)
    if dump(mb, ib) != b: bad.append('round-trip ' + f)
    NA, NB = nodes(ia, []), nodes(ib, [])
    if [x[1] for x in NA] != [x[1] for x in NB]: bad.append('node tree ' + f)
    for xa, xb in zip(NA, NB):
        pa, pb = props(xa), props(xb)
        if b'NumVertexes' not in pa or b'Vertexes' not in pa: continue
        stat['mesh'] += 1
        n = struct.unpack('<i', pb[b'NumVertexes'][:4])[0]
        vf = pb[b'VertexFormat'][0] if b'VertexFormat' in pb else None
        sh = shader(xb); stride = len(pb[b'Vertexes']) // n if n else 0
        if vf is None:
            stat['uten materiale (blend-shape-maal, 16 B/punkt, ikke tegnet)'] += 1
            if pa != pb: bad.append('helper changed ' + f)
            continue
        want = 36 + (16 if sh.endswith('_hs.efx') else 0)
        ok = vf == 1 and stride == want and len(pb[b'Vertexes']) == n * stride and sh[:-4] in tw2
        F = pb.get(b'Faces', b''); nf = struct.unpack('<i', pb[b'NumFaces'][:4])[0] if b'NumFaces' in pb else 0
        idx = struct.unpack('<%dH' % (len(F) // 2), F) if len(F) == 2 * nf else None
        ok = ok and idx is not None and max(idx) < n
        # everything except shader name / third UV / format byte must be identical
        if vf == 1 and pa.get(b'VertexFormat', b'')[:1] == b'\x02':
            va = pa[b'Vertexes']; same = all(va[i*44:i*44+36] == pb[b'Vertexes'][i*36:i*36+36] for i in range(n))
            stat['  hvorav konvertert fmt2->fmt1 (inngaar i 36 B-tallet over)'] += 1; ok = ok and same
        else:
            ok = ok and pa[b'Vertexes'] == pb[b'Vertexes']
        rest = lambda p: {k: v for k, v in p.items() if k not in (b'Vertexes', b'VertexFormat')}
        ok = ok and rest(pa) == rest(pb)
        stat['tegnbar, fmt 1, %d B, shader finnes i TW2' % want] += ok
        if not ok: bad.append('mesh %s %s fmt%s stride%d' % (f, sh, vf, stride))
print('filer: %d (konverterte kopier leses og skrives tilbake byte-likt av parseren: %d; dette sier IKKE at de er like originalene, se diff_convert_2a_result.txt)' % (len(files), len(files) - sum(1 for x in bad if x.startswith('round'))))
order = ['mesh', 'tegnbar, fmt 1, 36 B, shader finnes i TW2', '  hvorav konvertert fmt2->fmt1 (inngaar i 36 B-tallet over)',
         'tegnbar, fmt 1, 52 B, shader finnes i TW2', 'uten materiale (blend-shape-maal, 16 B/punkt, ikke tegnet)']
for k in order + [k for k in stat if k not in order]: print('%-62s %d' % (k, stat[k]))
print('kontrollsum: %d + %d + %d = %d (skal vaere mesh = %d)' % (stat[order[1]], stat[order[3]], stat[order[4]], stat[order[1]] + stat[order[3]] + stat[order[4]], stat['mesh']))
print('shadere etter konvertering:', sorted({shader(x) for f in files for x in nodes(load(open(os.path.join(dst, os.path.relpath(f, src)), 'rb').read())[1], []) if shader(x)}))
print('AVVIK:', len(bad)); [print('  ', x) for x in bad[:20]]
