"""Fase 2b: replays TW2's lookup rules (trace_reader_2a_result.txt C-G) on the raw bytes of the RC vdf files:
scan from node start, tag 1 = field (9 B head: size, type, name length; skip size-9), tag 2 = node (8 B head:
size, id; skip size-8). Walks every blend-shape container like BlendShapeMesh.cpp and reads what it reads.
usage: sim_reader_2a.py <unpacked dir u>"""
import sys, glob, struct
def fields_and_nodes(d, start, end):
    p = start
    while p < end:
        tag = d[p]
        if tag == 1:
            size, typ, nl = struct.unpack_from('<IBI', d, p + 1)
            yield ('F', d[p + 10:p + 10 + nl], typ, p + 10 + nl, p + 1 + size)
        elif tag == 2:
            size, nid = struct.unpack_from('<II', d, p + 1)
            yield ('N', nid, None, p + 9, p + 1 + size)
        else:
            raise ValueError('merke %d ved %d: TW2 ville logget "Error inside" her' % (tag, p))
        p += 1 + size
    if p != end: raise ValueError('posten gaar forbi nodens slutt')
def child(d, node, nid):
    for k, a, _, s, e in fields_and_nodes(d, *node):
        if k == 'N' and a == nid: return (s, e)
def field(d, node, name, typ):
    for k, a, t, s, e in fields_and_nodes(d, *node):
        if k == 'F' and a == name and t == typ: return d[s:e]
tot = dict(beholdere=0, maal=0, noder=0, tomme_0_punkter=0, funnet_alle=0, ukjente_hoppet=0)
for f in sorted(glob.glob(sys.argv[1] + '/rc/**/*.vdf', recursive=True)):
    d = open(f, 'rb').read()
    def walk(node):
        for k, a, _, s, e in list(fields_and_nodes(d, *node)):
            if k != 'N': continue
            if a == 0xFFFF0010:
                tot['beholdere'] += 1; cont = (s, e); i = 0
                while (t := child(d, cont, i)) is not None:              # E: i = 0,1,2,... until missing
                    tot['maal'] += 1
                    name = field(d, t, b'Name', 22); cc = struct.unpack('<i', field(d, t, b'ChildCount', 18)[:4])[0]   # F
                    for j in range(cc):
                        nd = child(d, t, j); tot['noder'] += 1               # G
                        nv = struct.unpack('<i', field(d, nd, b'NumVertexes', 18)[:4])[0]
                        if nv <= 0:                                          # 0xb81d3d: jle 0xb81dd2 -> no more reads
                            tot['tomme_0_punkter'] += 1; continue
                        vx = field(d, nd, b'Vertexes', 23); ff = field(d, nd, b'FirstFrame', 18); lf = field(d, nd, b'LastFrame', 18)
                        ok = name is not None and vx is not None and len(vx) == nv * 16 and ff is not None and lf is not None
                        tot['funnet_alle'] += ok
                        tot['ukjente_hoppet'] += sum(1 for kk, aa, *_ in fields_and_nodes(d, *nd) if kk == 'F' and aa == b'BlendTangent')
                    i += 1
            else:
                walk((s, e))
    walk((4, len(d)))
print('Simulert TW2-lesing av de 50 vdf-ene (alle poster gaar opp i nodenes storrelse, ingen ukjente merker):')
for k, v in tot.items(): print('   %-16s %d' % (k, v))
print('   => hver maalnode med punkter (%d):' % tot['funnet_alle'] + ' NumVertexes, Vertexes (= NumVertexes*16 B), FirstFrame og LastFrame funnet; BlendTangent ligger i noden og hoppes over med sin egen storrelse; tomme maal (NumVertexes 0) stoppes tidlig av TW2 (0xb81d3d)' if tot['funnet_alle'] + tot['tomme_0_punkter'] == tot['noder'] and tot['funnet_alle'] == tot['ukjente_hoppet'] else '   => AVVIK')
