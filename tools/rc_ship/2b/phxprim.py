"""Read primitive shapes (Type 2 box / capsule) from a .phx tree (same container in TW2 and RC)."""
import struct, sys
sys.path.insert(0, '/home/claude/tw2-expanded-world._')
from twx.tree import load
def props(node):
    return {q[2].decode('latin1'): (q[1], q[3]) for q in node[2] if q[0] == 'P'}
def f3(b): return struct.unpack('<3f', b[:12])
def mat(b): return [list(struct.unpack_from('<4f', b, 16 * r)) for r in range(4)]
def prims(d):
    mg, items = load(d)
    out = []
    def walk(lst, dep):
        for x in lst:
            if x[0] != 'N': continue
            p = props(x)
            if 'Name' in p and 'Type' in p:
                ch = [c for c in x[2] if c[0] == 'N']
                cp = props(ch[0]) if ch else {}
                out.append(dict(name=p['Name'][1].split(b'\0')[0].decode('latin1'), type=struct.unpack('<I', p['Type'][1][:4])[0],
                                tmin=f3(p['TMin'][1]) if 'TMin' in p else None, tmax=f3(p['TMax'][1]) if 'TMax' in p else None,
                                ctmin=f3(cp['TMin'][1]) if 'TMin' in cp else None, ctmax=f3(cp['TMax'][1]) if 'TMax' in cp else None,
                                self=mat(cp['SelfMatrix'][1]) if 'SelfMatrix' in cp else None,
                                parent=mat(cp['ParentMatrix'][1]) if 'ParentMatrix' in cp else None,
                                keys=sorted(p), ckeys=sorted(cp), types={k: v[0] for k, v in p.items()}, ctypes={k: v[0] for k, v in cp.items()}))
            walk(x[2], dep + 1)
    walk(items, 0)
    return out
