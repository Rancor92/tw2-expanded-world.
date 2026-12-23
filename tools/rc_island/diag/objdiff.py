"""Objects of a TW2 v3 sector decoded from the game's own read sequence (emulator trace: offset, size, return
address of each read). Fields are named by the return address that reads them, values decoded by size."""
import struct, sys, collections
sys.path.insert(0, '/home/claude/re'); import lndconv

def trace(path):
    return [(int(a, 16), int(n), int(r, 16)) for a, n, r in (l.split() for l in open(path))]

def types_list(d):
    r = lndconv.R(d); r.raw(20); n = r.u32(); r.p += n; r.grid(2); [r.raw(r.u32() * 2) for _ in range(2)]; r.grid(2)
    n = r.u32(); r.u32()
    for _ in range(n): r.raw(68); r.str(); r.str()
    r.raw(8); r.grid(4); lndconv.strlist(r); r.raw(1); r.grid(4); r.grid(4)
    T, _ = lndconv.strlist(r)
    return [t.decode('latin1') for t in T]

def objects(lnd, tr):
    d = open(lnd, 'rb').read(); T = types_list(d); L = trace(tr)
    start = [i for i, (p, n, ra) in enumerate(L) if ra == 0x5708a7]
    objs = []
    for k, i in enumerate(start):
        end = start[k + 1] if k + 1 < len(start) else len(L)
        fields = []
        for p, n, ra in L[i:end]:
            if ra == 0x42b06c: break
            raw = d[p:p + n]
            v = raw[0] if n == 1 else struct.unpack('<H', raw)[0] if n == 2 else struct.unpack('<I', raw)[0] if n == 4 else raw
            f = struct.unpack('<f', raw)[0] if n == 4 else None
            fields.append((ra, p, n, v, f))
        cls = T[fields[0][3]]; mesh = T[fields[1][3]]
        objs.append((cls, mesh, fields))
    return objs

if __name__ == '__main__':
    for lnd, tr in [('/home/claude/lv/x/Levels/Map_7_A01.lnd', '/tmp/tr_Map_7_A01.txt'), ('/tmp/t14.lnd', '/tmp/tr_t14.txt')]:
        O = objects(lnd, tr)
        print('==', lnd, len(O), 'objects; field count per object:', collections.Counter(len(o[2]) for o in O))
        print('  read layout of first object (ra, size):', [(hex(ra), n) for ra, p, n, v, f in O[0][2]])
