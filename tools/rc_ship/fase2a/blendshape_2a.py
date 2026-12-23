"""Fase 2b: static comparison of the blend-shape (sail variant) format, RC data vs what TW2's code reads.
 1) field-name -> id tables in both executables (records of 0x208 B; id = index, Vertexes = 0x0c)
 2) the RC sail blend-shape structure (one example + census over the 50 vdf)
 3) disassembly of TW2's target reader (BlendShapeMesh.cpp) with the ids it asks for
usage: blendshape_2a.py <tw2.exe> <rc game.exe> <unpacked dir u>"""
import sys, re, glob, struct, collections, pefile, capstone, numpy as np
sys.path.insert(0, '/home/claude/twx'); from twx.tree import load
tw2, rc, u = sys.argv[1:4]
def table(path, anchor_name):
    pe = pefile.PE(path, fast_load=True); b = pe.OPTIONAL_HEADER.ImageBase; d = open(path, 'rb').read()
    o = d.find(b'\0' + anchor_name + b'\0') + 1
    for s in pe.sections:
        if s.PointerToRawData <= o < s.PointerToRawData + s.SizeOfRawData: va = b + s.VirtualAddress + o - s.PointerToRawData
    names = {}
    for k in range(0, 400):
        try: s = pe.get_data(va + (k - 0xc) * 0x208 - b, 0x40).split(b'\0')[0]
        except Exception: break
        if re.fullmatch(rb'[A-Za-z][A-Za-z0-9_]+', s or b''): names[k] = s.decode()
    return names
T, R = table(tw2, b'Vertexes'), table(rc, b'Vertexes')
print('1) Feltnavn-tabeller (id = indeks i 0x208-B-poster, Vertexes = 0x0c i begge)')
print('   TW2: %d navn, RC: %d navn; id 0..240 har samme navn i begge: %s' % (len(T), len(R), all(T.get(k) == R.get(k) for k in range(0, 241) if k in T or k in R)))
for n in ('Vertexes', 'NumVertexes', 'FirstFrame', 'LastFrame', 'ChildCount', 'Name', 'Type', 'BlendShape', 'BlendTangent'):
    print('   %-13s TW2 id %-6s RC id %s' % (n, next((hex(k) for k, v in T.items() if v == n), 'MANGLER'), next((hex(k) for k, v in R.items() if v == n), 'MANGLER')))
print('   bare i RC:', sorted(set(R.values()) - set(T.values())))
print('\n2) RC-seilenes blend-shape-struktur')
cnt = collections.Counter(); w4 = []; ex = None
for f in sorted(glob.glob(u + '/rc/**/*.vdf', recursive=True)):
    def walk(items, path):
        global ex
        for x in items:
            if x[0] != 'N': continue
            P = {p[2].decode(): p[3] for p in x[2] if p[0] == 'P'}
            if 'BlendTangent' in P:
                n = struct.unpack('<i', P['NumVertexes'][:4])[0]
                cnt[(f.split('/')[-1], tuple(sorted(P)), len(P['Vertexes']) // n, len(P['BlendTangent']) // n, path[-2] if len(path) > 1 else '')] += 1
                w4.append(np.frombuffer(P['Vertexes'], np.uint32).reshape(-1, 4)[:, 3])
            walk(x[2], path + ['0x%08x' % x[1]])
    walk(load(open(f, 'rb').read())[1], [])
for k, v in sorted(cnt.items()): print('   %-16s %2d maal, felt %s, Vertexes %d B/punkt, BlendTangent %d B/punkt, i beholder %s' % (k[0], v, list(k[1]), k[2], k[3], k[4]))
print('   sum maal: %d; 4. dword i maalpunktene er ikke 0 (eksempel %s)' % (sum(cnt.values()), [hex(x) for x in np.concatenate(w4)[:3]]))
print('\n3) TW2 BlendShapeMesh.cpp: leseren for ett maal (0xb81cf0), kall med felt-id')
pe = pefile.PE(tw2, fast_load=True); b = pe.OPTIONAL_HEADER.ImageBase
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32); ins = list(md.disasm(pe.get_data(0xb81cf0 - b, 0xe2), 0xb81cf0))
for k, i in enumerate(ins):
    if i.mnemonic == 'call' and i.op_str in ('0xa9f6e0', '0xa9fbc0'):
        pid = next(int(x.op_str, 16) for x in reversed(ins[max(0, k - 6):k]) if x.mnemonic == 'push' and x.op_str.startswith('0x') and int(x.op_str, 16) in T)
        print('   %08x %s felt-id %s = %s' % (i.address, 'les tall' if i.op_str == '0xa9f6e0' else 'les blokk', hex(pid), T[pid]))
print('   blokken leses som NumVertexes x 16 B (shl eax,4), og 4. dword i hvert punkt settes til 0 (0xb81db3).')
print('   Det finnes intet kall for BlendTangent (navnet finnes ikke i TW2-tabellen).')
