"""Dev tool: data/exe_patch.bin = the mod's own changes to TwoWorlds2_DX10.exe (offset + new bytes per changed run,
zlib-compressed). Only the mod's bytes are stored; the installer applies them to the user's own, hash-checked exe.
usage: make_exe_patch.py <original exe> <patched exe> <out>"""
import sys, struct, zlib, hashlib
a = open(sys.argv[1], 'rb').read(); b = open(sys.argv[2], 'rb').read()
assert len(a) == len(b)
runs = []; i = 0; n = len(a)
while i < n:
    if a[i] != b[i]:
        j = i
        # merge runs separated by fewer than 8 equal bytes
        while j < n and (a[j] != b[j] or a[j:j + 8] != b[j:j + 8]):
            j += 1
        runs.append((i, b[i:j])); i = j
    else:
        i += 1
raw = bytearray(b'TWXP' + struct.pack('<I', len(runs)))
for o, d in runs:
    raw += struct.pack('<II', o, len(d)) + d
blob = b'TWXZ' + bytes.fromhex(hashlib.sha256(a).hexdigest()) + bytes.fromhex(hashlib.sha256(b).hexdigest()) + zlib.compress(bytes(raw), 9)
open(sys.argv[3], 'wb').write(blob)
print(len(runs), 'runs', sum(len(d) for _, d in runs), 'bytes changed ->', len(blob), 'bytes')
