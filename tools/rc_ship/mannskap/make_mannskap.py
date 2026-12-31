"""ZZ_RCSkonnert_6.wd: RCs mannskap. Kropp + hode + hatt/hår samles i én .chv per mann (samme skjelett), med RCs fargevalg fra CREW_nn.cmp.
Teksturer på 2048 legges inn i 1024 (øverste mip fjernes). usage: make_mannskap.py <mannrc> <ut.wd>"""
import sys, os, struct, copy
sys.path.insert(0, '/home/claude/twx'); from twx import wd; from twx.tree import load, dump
SRC, OUT = sys.argv[1:3]; M = os.path.join(SRC, 'Models')
def ci(rot, rel):                                            # RC blander store og små bokstaver
    p = rot
    for d in rel.replace('\\', '/').split('/'): p = os.path.join(p, [x for x in os.listdir(p) if x.lower() == d.lower()][0])
    return p
MENN = {1: [('CHARACTERS/NPC_HEADS/NPC_HEAD_1.chv', 0), ('EQ/HATS/HAT_01_1.chv', ('NPC_05_C1', 'NPC_05_C1')), ('CHARACTERS/NPC/NPC_05/NPC_05_1_NH.chv', ('NPC_05_C1', 'NPC_05_C6'))],
        2: [('CHARACTERS/NPC_HEADS/NPC_HEAD_2.chv', 0), ('EQ/HATS/HAT_01_1.chv', ('NPC_05_C1', 'NPC_05_C2')), ('CHARACTERS/NPC/NPC_06/NPC_06_1_NH.chv', 0)],
        3: [('CHARACTERS/NPC_HEADS/NPC_HEAD_5.chv', 0), ('CHARACTERS/NPC/NPC_14/NPC_14_1_NH.chv', 0)],
        4: [('CHARACTERS/NPC_HEADS/NPC_HEAD_1.chv', 0), ('EQ/HATS/HAT_01_2.chv', 0), ('CHARACTERS/NPC/NPC_02/NPC_02_1_NH.chv', 0)],
        5: [('CHARACTERS/NPC_HEADS/NPC_HEAD_5.chv', 0), ('EQ/HATS/HAT_01_1.chv', ('NPC_05_C1', 'NPC_05_C2')), ('CHARACTERS/NPC/NPC_01/NPC_01_2.chv', 0)],
        6: [('CHARACTERS/NPC_HEADS/NPC_HEAD_6.chv', 0), ('HAIR/01/HAIR_26.chv', ('HAIR_01_C1', 'HAIR_01_C18')), ('CHARACTERS/NPC/NPC_16/NPC_16_1_NH.chv', 0)],
        # mann2 (Rancor 31.12 01.07: «trenger ikke voldsom variasjon, men mer enn nå»): 6 nye av delene som allerede finnes (ingen nye kropper).
        # Hår bruker HAIR_01_C18 (finnes i TW2, sendes ikke med): C1/C11/C16 kan finnes i TW2 og ville da byttet hårfarge på spillets egne folk.
        7: [('CHARACTERS/NPC_HEADS/NPC_HEAD_3.chv', 0), ('EQ/HATS/HAT_01_3.chv', 0), ('CHARACTERS/NPC/NPC_02/NPC_02_1_NH.chv', 0)],
        8: [('CHARACTERS/NPC_HEADS/NPC_HEAD_4.chv', 0), ('HAIR/01/HAIR_16.chv', ('HAIR_01_C1', 'HAIR_01_C18')), ('CHARACTERS/NPC/NPC_05/NPC_05_1_NH.chv', ('NPC_05_C1', 'NPC_05_C3'))],
        9: [('CHARACTERS/NPC_HEADS/NPC_HEAD_2.chv', 0), ('HAIR/01/HAIR_23.chv', ('HAIR_01_C1', 'HAIR_01_C18')), ('CHARACTERS/NPC/NPC_01/NPC_01_1.chv', 0)],
        10: [('CHARACTERS/NPC_HEADS/NPC_HEAD_6.chv', 0), ('EQ/HATS/HAT_01_2.chv', 0), ('CHARACTERS/NPC/NPC_14/NPC_14_1_NH.chv', 0)],
        11: [('CHARACTERS/NPC_HEADS/NPC_HEAD_3.chv', 0), ('DLC/HAIR/03/DLC_HAIR_03_01.chv', ('HAIR_01_C1', 'HAIR_01_C18')), ('CHARACTERS/NPC/NPC_01/NPC_01_3.chv', 0)],
        12: [('CHARACTERS/NPC_HEADS/NPC_HEAD_4.chv', 0), ('EQ/HATS/HAT_01_1.chv', ('NPC_05_C1', 'NPC_05_C2')), ('CHARACTERS/NPC/NPC_16/NPC_16_1_NH.chv', 0)]}
OKS = {'lightmap_hs.efx', 'metal_hs.efx', 'lightmap_alpha_hs.efx', 'hair_hs.efx', 'metal_alpha_hs.efx', 'diffonly_hs.efx'}
files, tex = [], set()
for nr, deler in MENN.items():
    rot = None; nid = 0; P = lambda it: {p[2]: p for p in it[2] if p[0] == 'P'}
    for rel, bytt in deler:
        mg, r = load(open(ci(M, rel), 'rb').read()); n0 = [x for x in r if x[0] == 'N'][0]
        if rot is None: rot = ['N', n0[1], [x for x in n0[2] if x[0] == 'P' and x[2] != b'AniFileName']]; magi = mg
        for x in n0[2]:
            if x[0] != 'N': continue
            q = P(x); assert b'Vertexes' in q and q[b'VertexFormat'][3][:1] == b'\1' and len(q[b'Vertexes'][3]) == 52 * struct.unpack('<i', q[b'NumVertexes'][3][:4])[0], rel
            for m in x[2]:
                if m[0] == 'N' and m[1] == 0xffffff03:
                    for p in m[2]:
                        if p[0] == 'P' and p[2] == b'ShaderName': assert p[3].split(b'\0')[0].decode().lower() in OKS, p[3]
                        if p[0] == 'P' and p[2].startswith(b'TexS'):
                            t = p[3].split(b'\0')[0].decode()
                            if bytt and t.lower() == bytt[0].lower() + '.dds': t2 = bytt[1] + '.dds'; p[3] = t2.encode() + p[3][len(t):]; t = t2
                            if t: tex.add(t.lower())
            x[1] = nid; q[b'SelfID'][3] = struct.pack('<I', nid); nid += 1; rot[2].append(x)
    files.append(('Models\\MOD\\RC\\MANN_%d.chv' % nr, dump(magi, [rot])))
def mindre(b):
    h = bytearray(b[:128]); H, W, L = struct.unpack_from('<3I', h, 12); mips = struct.unpack_from('<I', h, 28)[0]; blk = {b'DXT1': 8, b'DXT5': 16}[bytes(h[84:88])]
    if W < 2048: return b
    n = (W // 4) * (H // 4) * blk; assert mips > 1; struct.pack_into('<3I', h, 12, H // 2, W // 2, n // 4); struct.pack_into('<I', h, 28, mips - 1); return bytes(h) + b[128 + n:]
D = {f.lower(): f for f in os.listdir(os.path.join(SRC, 'Textures'))}
HAR_TW2 = {'hair_01_alpha.dds', 'hair_01_c18.dds', 'hair_01_c2_bump.dds'}   # finnes i TW2 fra før: ikke overstyr
for t in sorted(x for x in tex if x not in HAR_TW2): files.append(('Textures\\' + D[t], mindre(open(os.path.join(SRC, 'Textures', D[t]), 'rb').read())))
for ut, rel in (('KANON1', 'SHIPS/CREW_CANNON/ANI_CREW_CANNON.chm'), ('KANON2', 'SHIPS/CREW_CANNON_02/ANI_CREW_CANNON_02.chm'), ('KANON3', 'SHIPS/CREW_CANNON_03/ANI_CREW_CANNON_03.chm'), ('SKRUBB', 'MOCAP/WORK/DECK_CLEAN_cut.chm'), ('KOST', 'MOCAP/WORK_MAIN/SWEEP.chm'), ('STA', 'MOCAP/RAVENSCRY/SHIP_IDLE.chm')):
    files.append(('Models\\MOD\\RC\\ANI_%s.chm' % ut, open(ci(M, rel), 'rb').read()))
wd.pack(files, OUT); print([(n.split('\\')[-1], len(b) // 1024) for n, b in files]); print(OUT, os.path.getsize(OUT))
