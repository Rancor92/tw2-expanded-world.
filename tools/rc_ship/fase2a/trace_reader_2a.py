"""Fase 2b: static evidence for how TW2's binary tree reader (read_binary_parser.cpp) treats a field name it does
not know (BlendTangent), and how BlendShapeMesh.cpp walks the blend-shape nodes. Prints the instructions that
carry each conclusion. usage: trace_reader_2a.py <tw2.exe>"""
import sys, struct, pefile, capstone
pe = pefile.PE(sys.argv[1], fast_load=True); b = pe.OPTIONAL_HEADER.ImageBase
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
def s(va):
    try: x = pe.get_data(va - b, 70).split(b'\0')[0]; return x.decode() if len(x) > 2 and all(32 <= c < 127 for c in x) else None
    except Exception: return None
def show(title, start, end, keep):
    print('\n' + title)
    for i in md.disasm(pe.get_data(start - b, end - start), start):
        if i.address in keep:
            ann = ''.join('  "%s"' % s(int(t, 16)) for t in i.op_str.replace(',', ' ').split() if t.startswith('0x') and len(t) >= 8 and s(int(t, 16)))
            print('   %08x %-6s %-34s %s%s' % (i.address, i.mnemonic, i.op_str, keep[i.address], ann))
vt = struct.unpack('<19I', pe.get_data(0xcc8a24 - b, 76))
print('Leserklassen: vtabell 0xcc8a24 (feilstreng ".\\Parser\\read_binary_parser.cpp"): vt+0x08 = %08x (les tall), vt+0x20 = %08x (les blokk), vt+0x44 = %08x (gaa inn i barn), vt+0x48 = %08x (gaa ut)' % (vt[2], vt[8], vt[17], vt[18]))
show('A) 0xa9f6e0 felt-id -> navn: id 1..0x102, post = 0xd985f0 + id*0x208, navnet ligger paa post+8; kaller vt+0x08 med NAVNET', 0xa9f6e0, 0xa9f745,
     {0xa9f6ec: 'id < 0x103', 0xa9f6f4: 'id * 0x208', 0xa9f6fa: '+ tabellstart', 0xa9f73a: 'navn = post + 8', 0xa9f740: 'vt+0x08(navn, ...)'})
show('B) 0xaa4380 (vt+0x08, les tall): sok etter felt med type 0x12; ikke funnet + paakrevd -> loggmelding', 0xaa4380, 0xaa43d6,
     {0xaa4393: 'type 0x12 (heltall)', 0xaa4398: 'finn felt etter navn', 0xaa43c3: ''})
show('C) 0xaa3ff0 finn felt etter navn: start fra nodens begynnelse, les post for post, hopp over alt som ikke matcher med postens egen storrelse', 0xaa3ff0, 0xaa42a8,
     {0xaa40b8: 'soek til nodens start (absolutt)', 0xaa40d0: 'stopp ved nodens slutt', 0xaa40ec: 'les 1 B merke',
      0xaa4122: 'merke 1 = felt', 0xaa4127: 'merke 2 = barnenode', 0xaa4129: 'annet merke -> feil, avbryt',
      0xaa4168: 'barnenode: les storrelse+id (8 B)', 0xaa4196: '... hopp storrelse-8',
      0xaa41b0: 'felt: les storrelse+type+navnelengde (9 B)', 0xaa41da: 'navnelengde lik?', 0xaa41e7: 'type lik?',
      0xaa4210: 'les navnet', 0xaa4222: 'sammenlign navn byte for byte', 0xaa4247: 'treff -> ferdig',
      0xaa4257: 'ikke treff: tilbake til etter hodet', 0xaa425d: '... hopp storrelse-9', 0xaa426e: 'relativt hopp (fortsett)'})
show('D) 0xaa4d10 gaa inn i barn med id: samme skanning; felt hoppes over med storrelse-9 uten aa lese navnet; ikke funnet -> 0, ingen feil', 0xaa4e8d, 0xaa5010,
     {0xaa4e9c: 'soek til nodens start', 0xaa4f0d: 'merke 1 = felt', 0xaa4f16: 'merke 2 = barnenode', 0xaa4f81: 'id lik?',
      0xaa4fd4: 'felt: hopp storrelse-9', 0xaa4f8f: 'feil id: hopp storrelse-8', 0xaa5004: 'neste post', 0xaa500c: 'ikke funnet -> 0'})
show('E) 0xb84d57.. BlendShapeMesh: inn i 0xFFFF0010, deretter maal i = 0,1,2,... til et barn mangler', 0xb84d57, 0xb84dd0,
     {0xb84d57: 'barn 0xFFFF0010', 0xb84d89: 'i (starter paa 0)', 0xb84d90: 'vt+0x44(i)', 0xb84d94: 'mangler -> slutt paa listen',
      0xb84da1: 'vt+0x48 ut igjen', 0xb84dcb: 'les maal i (0xb836d0)'})
show('F) 0xb836d0 ett maal: inn i barn i, les Name (id 1) og ChildCount (id 4), deretter ChildCount noder via 0xb81cf0', 0xb836d0, 0xb837aa,
     {0xb8372b: 'vt+0x44(i)', 0xb83751: 'id 1 = Name', 0xb83758: 'les tekst', 0xb83764: 'id 4 = ChildCount', 0xb8376c: 'les tall', 0xb837a5: 'les node k (0xb81cf0)'})
show('G) 0xb81cf0 node k: NumVertexes (0x0e), Vertexes (0x0c, NumVertexes*16 B), FirstFrame (0x1e), LastFrame (0x1f)', 0xb81cf0, 0xb81dd0,
     {0xb81d07: 'vt+0x44(k)', 0xb81d2e: 'id 0x0e', 0xb81d49: '*16 B', 0xb81d73: 'id 0x0c', 0xb81d82: 'id 0x1e (valgfri)', 0xb81d8e: 'id 0x1f (valgfri)', 0xb81db3: '4. dword = 0'})
