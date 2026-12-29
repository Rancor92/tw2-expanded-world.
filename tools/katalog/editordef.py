"""Leser utviklernes redigeringskatalog (Parameters\\EditorDef*.txt): grupper, MID-klasse og modell (eller par-klasse) med visningsnavn."""
import re, os
BASE = '/home/claude/x/all_Startup/Parameters'; DLC = '/home/claude/lv/x/Parameters'
FILER = ['EditorDef%02d.txt' % i for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 30)] + ['EditorDef00.txt']
def kilde(f):
    return os.path.join(DLC, f) if os.path.exists(os.path.join(DLC, f)) else os.path.join(BASE, f)
def utvid(p):
    m = re.search(r'\[(\d+)-(\d+)\]', p)
    if not m: return [p]
    a, b = m.group(1), m.group(2); w = len(a) if a.startswith('0') else 0
    return [x for i in range(int(a), int(b) + 1) for x in utvid(p[:m.start()] + (str(i).zfill(w) if w else str(i)) + p[m.end():])]
def les():
    ut = []
    for f in FILER:
        p = kilde(f)
        if not os.path.exists(p): continue
        stakk = []; mid = 'MID_S'; venter = None
        for lin in open(p, encoding='latin1').read().splitlines():
            s = lin.split('//')[0].strip()
            if not s: continue
            g = re.match(r'group\s+(.+?)(\s+icon=\d+)?$', s)
            if g: venter = g.group(1).strip(); continue
            if s.startswith('{'): stakk.append((venter or '?', mid)); venter = None; continue
            if s.startswith('}'):
                if stakk: _, mid = stakk.pop()
                continue
            m = re.match(r'MID\s*=\s*(\S+)', s)
            if m: mid = m.group(1); continue
            m = re.match(r'(\S+?\.vdf)(:\S+)?\s+"([^"]*)"', s, re.I)
            if m:
                for i, v in enumerate(utvid(m.group(1))):
                    n = m.group(3).strip(); n = re.sub(r'\s*\d+x\s*$', '', n) + (' %d' % (i + 1) if '[' in m.group(1) else '')
                    ut.append(dict(fil=f, gruppe=[x for x, _ in stakk], mid=mid, modell=v, tekstur=(m.group(2) or '')[1:], navn=n.strip()))
                continue
            m = re.match(r'([A-Za-z0-9_\-]+)\s+"([^"]*)"', s)
            if m: ut.append(dict(fil=f, gruppe=[x for x, _ in stakk], mid=None, klasse=m.group(1), navn=m.group(2).strip()))
    return ut
if __name__ == '__main__':
    import collections
    u = les(); print(len(u))
    c = collections.Counter((e['fil'], ' / '.join(e['gruppe'])) for e in u)
    for (f, g), n in sorted(c.items()): print('%4d %s %s' % (n, f, g))
