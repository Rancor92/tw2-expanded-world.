"""Fase 2b step 1-2 (static): make the RC schooner's 50 level-1 models drawable by TW2.

Rules (see docs/rc-skonnert-fase2b.md section 14):
  shaders:  lightmap_sss -> lightmap, Chrome_glass -> chrome, Chrome_window -> chrome (island rule);
            all other shaders of the schooner exist in TW2 Startup.wd\\Shaders under the same name.
  vertices: format 2 (44 B = format 1 + a third UV) -> format 1 (36 B) by dropping the third UV
            (bytes 36..44). Only the 12 lightmap_sss sail nodes have format 2.
Nothing else changes. Output goes to a new folder; existing files are never overwritten.
usage: convert_2a.py <unpacked dir u> <out dir>"""
import sys, os, glob, struct, hashlib
sys.path.insert(0, '/home/claude/twx')
from twx.tree import load, dump
SHADERS = {b'lightmap_sss.efx': b'lightmap.efx', b'chrome_glass.efx': b'chrome.efx', b'chrome_window.efx': b'chrome.efx'}

def convert(data):
    mg, items = load(data); log = []
    def walk(lst):
        for x in lst:
            if x[0] != 'N': continue
            for p in x[2]:
                if p[0] == 'P' and p[2] == b'ShaderName':
                    cur = p[3].split(b'\0')[0]; new = SHADERS.get(cur.lower())
                    if new:
                        p[3] = new + p[3][len(cur):]; log.append('shader %s->%s' % (cur.decode(), new.decode()))
            P = {p[2]: p for p in x[2] if p[0] == 'P'}
            if b'VertexFormat' in P and P[b'VertexFormat'][3][:1] == b'\x02':
                n = struct.unpack('<i', P[b'NumVertexes'][3][:4])[0]; V = P[b'Vertexes'][3]
                assert len(V) == n * 44, 'format 2 node is not 44 B/point'
                P[b'Vertexes'][3] = b''.join(V[i * 44:i * 44 + 36] for i in range(n))
                P[b'VertexFormat'][3] = b'\x01' + P[b'VertexFormat'][3][1:]
                log.append('vf2->vf1 %d points' % n)
            walk(x[2])
    walk(items)
    return dump(mg, items), log

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    files = sorted(glob.glob(os.path.join(src, 'rc', '**', '*.vdf'), recursive=True))
    for f in files:
        out = os.path.join(dst, os.path.relpath(f, src))
        if os.path.exists(out): sys.exit('STOPP: finnes fra foer: ' + out)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        data, log = convert(open(f, 'rb').read())
        with open(out, 'xb') as fh: fh.write(data)
        if log: print(os.path.relpath(f, src), '; '.join(sorted(set(log))), sep='\t')
