"""RC's crew (from tools/rc_ship/mannskap/make_mannskap.py; was ZZ_RCSkonnert_6.wd). Body + head + hat/hair go into one .chv per man
(same skeleton), with RC's colour choices from CREW_nn.cmp. 2048 textures are stored at 1024 (top mip dropped). Also the crew animations
(cannons, scrubbing, sweeping, standing). Used by the ship crew (exe), the pirates and the ship vendor."""
import struct
from ..tree import load, dump

MENN = {1: [('CHARACTERS/NPC_HEADS/NPC_HEAD_1.chv', 0), ('EQ/HATS/HAT_01_1.chv', ('NPC_05_C1', 'NPC_05_C1')), ('CHARACTERS/NPC/NPC_05/NPC_05_1_NH.chv', ('NPC_05_C1', 'NPC_05_C6'))],
        2: [('CHARACTERS/NPC_HEADS/NPC_HEAD_2.chv', 0), ('EQ/HATS/HAT_01_1.chv', ('NPC_05_C1', 'NPC_05_C2')), ('CHARACTERS/NPC/NPC_06/NPC_06_1_NH.chv', 0)],
        3: [('CHARACTERS/NPC_HEADS/NPC_HEAD_5.chv', 0), ('CHARACTERS/NPC/NPC_14/NPC_14_1_NH.chv', 0)],
        4: [('CHARACTERS/NPC_HEADS/NPC_HEAD_1.chv', 0), ('EQ/HATS/HAT_01_2.chv', 0), ('CHARACTERS/NPC/NPC_02/NPC_02_1_NH.chv', 0)],
        5: [('CHARACTERS/NPC_HEADS/NPC_HEAD_5.chv', 0), ('EQ/HATS/HAT_01_1.chv', ('NPC_05_C1', 'NPC_05_C2')), ('CHARACTERS/NPC/NPC_01/NPC_01_2.chv', 0)],
        6: [('CHARACTERS/NPC_HEADS/NPC_HEAD_6.chv', 0), ('HAIR/01/HAIR_26.chv', ('HAIR_01_C1', 'HAIR_01_C18')), ('CHARACTERS/NPC/NPC_16/NPC_16_1_NH.chv', 0)]}
OKS = {'lightmap_hs.efx', 'metal_hs.efx', 'lightmap_alpha_hs.efx', 'hair_hs.efx', 'metal_alpha_hs.efx', 'diffonly_hs.efx'}
HAR_TW2 = {'hair_01_alpha.dds', 'hair_01_c18.dds', 'hair_01_c2_bump.dds'}   # already in TW2: don't override
TEX_NAMES = {'npc_01.dds': 'NPC_01.DDS', 'npc_01_bump.dds': 'NPC_01_BUMP.DDS', 'npc_01_c1.dds': 'NPC_01_C1.DDS', 'npc_02_body_bump.dds': 'NPC_02_BODY_BUMP.DDS', 'npc_02_body_nc.dds': 'NPC_02_BODY_NC.DDS', 'npc_02_c1.dds': 'NPC_02_C1.dds', 'npc_02_head.dds': 'NPC_02_HEAD.DDS', 'npc_02_head_bump.dds': 'NPC_02_HEAD_BUMP.DDS', 'npc_02_head_nc.dds': 'NPC_02_HEAD_NC.DDS', 'npc_05_body.dds': 'NPC_05_BODY.DDS', 'npc_05_body_bump.dds': 'NPC_05_BODY_BUMP.DDS', 'npc_05_c1.dds': 'NPC_05_C1.DDS', 'npc_05_c2.dds': 'NPC_05_C2.DDS', 'npc_05_c6.dds': 'NPC_05_C6.dds', 'npc_14.dds': 'NPC_14.DDS', 'npc_14_bump.dds': 'NPC_14_BUMP.DDS', 'npc_14_head.dds': 'NPC_14_HEAD.DDS', 'npc_14_head_bump.dds': 'NPC_14_HEAD_BUMP.DDS', 'npc_16.dds': 'NPC_16.DDS', 'npc_16_bump.dds': 'NPC_16_BUMP.DDS', 'npc_16_head.dds': 'NPC_16_HEAD.DDS', 'npc_16_head_bump.dds': 'NPC_16_HEAD_BUMP.DDS', 'npc_head_01.dds': 'NPC_HEAD_01.DDS', 'npc_head_01_bump.dds': 'NPC_HEAD_01_BUMP.DDS', 'npc_head_02.dds': 'NPC_HEAD_02.dds', 'npc_head_05.dds': 'NPC_HEAD_05.dds', 'npc_head_06.dds': 'NPC_HEAD_06.dds'}   # names as in RC's archive (case kept in the pack)
ANIMS = (('KANON1', 'SHIPS/CREW_CANNON/ANI_CREW_CANNON.chm'), ('KANON2', 'SHIPS/CREW_CANNON_02/ANI_CREW_CANNON_02.chm'), ('KANON3', 'SHIPS/CREW_CANNON_03/ANI_CREW_CANNON_03.chm'), ('SKRUBB', 'MOCAP/WORK/DECK_CLEAN_cut.chm'), ('KOST', 'MOCAP/WORK_MAIN/SWEEP.chm'), ('STA', 'MOCAP/RAVENSCRY/SHIP_IDLE.chm'))


def _smaller(b):
    h = bytearray(b[:128]); H, W, L = struct.unpack_from('<3I', h, 12); mips = struct.unpack_from('<I', h, 28)[0]; blk = {b'DXT1': 8, b'DXT5': 16}[bytes(h[84:88])]
    if W < 2048: return b
    n = (W // 4) * (H // 4) * blk; assert mips > 1; struct.pack_into('<3I', h, 12, H // 2, W // 2, n // 4); struct.pack_into('<I', h, 28, mips - 1); return bytes(h) + b[128 + n:]

def make(get):
    """get(key) -> bytes; keys rc.crew.<path under Models> and rc.crew.tex.<texture name, lower case>. Returns [(path, bytes)]."""
    files, tex = [], set()
    for nr, deler in MENN.items():
        rot = None; nid = 0; P = lambda it: {p[2]: p for p in it[2] if p[0] == 'P'}
        for rel, bytt in deler:
            mg, r = load(get('rc.crew.' + rel)); n0 = [x for x in r if x[0] == 'N'][0]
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
    for t in sorted(x for x in tex if x not in HAR_TW2):
        files.append(('Textures\\' + TEX_NAMES[t], _smaller(get('rc.crew.tex.' + t))))
    for ut, rel in ANIMS:
        files.append(('Models\\MOD\\RC\\ANI_%s.chm' % ut, get('rc.crew.' + rel)))
    return files
