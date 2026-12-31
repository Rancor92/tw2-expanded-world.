"""Quest dialog files (Quests\\*.dat), as read back from TW2 2.0 / PotFF / Call of the Tenebrae:

  "DLG\\0", u32 version (1), u32 number of dialogs, then the dialogs one after another:
    str name (D_<quest>, DQ_<quest>, CUTSCENE_<n> ...), u32 lines, u32 1, then per line:
      u32 speaker (NPC id, 1 = hero), str text key (lan), str sound cue, u32 A, u32 B, A x u32 (next lines),
      u32 line kind, u16, u16, 44 bytes
  then, only in PotFF and Call of the Tenebrae, the gesture table up to the end of the file:
    u32 entries, per entry: u32 dialog INDEX (0-based position in the file), u32 line index, 4 x str (animations)
  str = u32 length + latin1 bytes (no terminator).
parse() keeps every line's bytes after the cue untouched, so build(parse(x)) == x (checked by selftest)."""
import struct

def _rs(d, p):
    L, = struct.unpack_from('<I', d, p); return d[p + 4:p + 4 + L].decode('latin1'), p + 4 + L

def _ws(s):
    b = s.encode('latin1'); return struct.pack('<I', len(b)) + b

def parse(d):
    assert d[:4] == b'DLG\0', 'ikke en DLG-fil'
    ver, n = struct.unpack_from('<II', d, 4); p = 12; dlgs = []
    for _ in range(n):
        name, p = _rs(d, p); nl, k = struct.unpack_from('<II', d, p); p += 8; lines = []
        for _ in range(nl):
            spk, = struct.unpack_from('<I', d, p); p += 4
            key, p = _rs(d, p); cue, p = _rs(d, p)
            A, = struct.unpack_from('<I', d, p); q = p + 8 + 4 * A + 8 + 44
            lines.append({'spk': spk, 'key': key, 'cue': cue, 'rest': d[p:q]}); p = q
        dlgs.append({'name': name, 'k': k, 'lines': lines})
    gest = None
    if p < len(d):
        m, = struct.unpack_from('<I', d, p); p += 4; gest = []
        for _ in range(m):
            a, b = struct.unpack_from('<II', d, p); p += 8; st = []
            for _ in range(4):
                s, p = _rs(d, p); st.append(s)
            gest.append([a, b, st])
    assert p == len(d), 'uventet slutt: %d av %d' % (p, len(d))
    for a, b, st in gest or []:
        assert a < len(dlgs) and b < len(dlgs[a]['lines']), (a, b)
    return {'ver': ver, 'dlgs': dlgs, 'gest': gest}

def build(f):
    o = [b'DLG\0', struct.pack('<II', f['ver'], len(f['dlgs']))]
    for g in f['dlgs']:
        o += [_ws(g['name']), struct.pack('<II', len(g['lines']), g['k'])]
        for l in g['lines']:
            o += [struct.pack('<I', l['spk']), _ws(l['key']), _ws(l['cue']), l['rest']]
    if f['gest'] is not None:
        o.append(struct.pack('<I', len(f['gest'])))
        for a, b, st in f['gest']:
            o.append(struct.pack('<II', a, b) + b''.join(_ws(s) for s in st))
    return b''.join(o)

def merge(*files):
    """Dialogs one after another; gesture entries get their dialog index moved by the dialogs before them."""
    out = {'ver': files[0]['ver'], 'dlgs': [], 'gest': None}
    for f in files:
        assert f['ver'] == out['ver']
        if f['gest'] is not None:
            out['gest'] = (out['gest'] or []) + [[a + len(out['dlgs']), b, list(st)] for a, b, st in f['gest']]
        out['dlgs'] += f['dlgs']
    return out

if __name__ == '__main__':
    import sys
    for fn in sys.argv[1:]:
        d = open(fn, 'rb').read(); f = parse(d)
        assert build(f) == d, fn
        print(fn, 'dialoger', len(f['dlgs']), 'linjer', sum(len(g['lines']) for g in f['dlgs']), 'gester', len(f['gest'] or []), 'bygd likt: ja')
