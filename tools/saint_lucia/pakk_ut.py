"""Pakk ut RCMusket_staging\\saint_lucia (samlet_N.bin + samlet.tsv) til en mappe. Sjekker sha256 og størrelse.
usage: pakk_ut.py <mappe med samlet.*> <ut-mappe>"""
import sys, os, zlib, hashlib
src, ut = sys.argv[1], sys.argv[2]
bins = {}
n = 0
for line in open(os.path.join(src, 'samlet.tsv'), encoding='latin1'):
    f = line.rstrip('\r\n').split('\t')
    if len(f) < 6: continue
    d, off, cs, us, sha, name = f[0], int(f[1]), int(f[2]), int(f[3]), f[4], f[5]
    if d not in bins: bins[d] = open(os.path.join(src, 'samlet_%s.bin' % d), 'rb').read()
    raw = bins[d][off:off + cs]
    assert len(raw) == cs and hashlib.sha256(raw).hexdigest() == sha, name
    data = zlib.decompress(raw[2:], -15)
    assert len(data) == us, (name, len(data), us)
    p = os.path.join(ut, *name.split('\\')); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(data); n += 1
print(n, 'filer pakket ut til', ut)
