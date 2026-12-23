"""Checks the phase 2b texture extraction (staged copy) against manifest_tex_2b.tsv: file set, sizes, SHA-256 in
resultat_2b.tsv, manifest fields, zlib unpack size, and a DDS header read for every texture.
usage: verify_tex_2b.py <staging dir> <manifest_tex_2b.tsv>"""
import sys, os, hashlib, zlib, struct
S, M = sys.argv[1:3]
man = {l.split('\t')[1]: l.rstrip('\r\n').split('\t') for l in open(M, encoding='ascii') if l.startswith('RC\t')}
res = [l.rstrip('\r\n').split('\t') for l in open(os.path.join(S, 'resultat_2b.tsv'), encoding='utf-8-sig')][1:]
files = {os.path.relpath(os.path.join(d, f), S).replace('/', '\\') for d, _, fs in os.walk(S) for f in fs}
bad = []; out = []
def chk(ok, msg): out.append(('OK    ' if ok else 'AVVIK ') + msg); bad.append(not ok)
chk(files == {r[9] for r in res} | {'resultat_2b.tsv', 'logg_2b.txt'}, 'filer i staging = %d rader i resultatet + 2' % len(res))
chk({r[2] for r in res} == set(man) and len(res) == 37, 'resultatet har nøyaktig de 37 manifestradene')
fmts = {}; errs = []
for r in res:
    b = open(os.path.join(S, *r[9].split('\\')), 'rb').read(); m = man[r[2]]
    if hashlib.sha256(b).hexdigest() != r[8] or len(b) != int(r[4]) or r[3:8] != m[2:7] : errs.append('felt/hash ' + r[2]); continue
    u = zlib.decompress(b) if r[6] == '1' else b
    if len(u) != int(r[5]): errs.append('utpakket ' + r[2]); continue
    if u[:4] != b'DDS ' or struct.unpack_from('<I', u, 4)[0] != 124: errs.append('ikke DDS ' + r[2]); continue
    h, w, mips = struct.unpack_from('<III', u, 12)[0], struct.unpack_from('<I', u, 16)[0], struct.unpack_from('<I', u, 28)[0]
    fl, cc, bits = struct.unpack_from('<I', u, 80)[0], u[84:88], struct.unpack_from('<I', u, 88)[0]
    f = cc.decode('latin1') if fl & 4 else ('RGB%d%s' % (bits, 'A' if fl & 1 else ''))
    fmts[r[2]] = (w, h, mips, f)
chk(not errs, 'alle 37: storrelse og SHA-256 som i resultatet, felt som i manifestet, pakkes ut til riktig storrelse, gyldig DDS-hode %s' % (errs[:3] or ''))
print('\n'.join(out))
print('\nDDS-format:')
for n, (w, h, mips, f) in sorted(fmts.items()): print('   %-58s %5dx%-5d mip %2d  %s' % (n, w, h, mips, f))
import collections; print('   formater:', dict(collections.Counter(v[3] for v in fmts.values())))
print('\nAVVIK: %d' % sum(bad))
