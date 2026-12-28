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


def kanon(anims, cannon_vdf, ship_chv):
    """KANON.chv (RC's CANNON_01 as its own two-bone model: barrel and carriage roll, ropes stretch, the rest stands) and
    ANI_KANONREKYL.chm (417 frames, the recoil curve read from the crew's hands in ANI_KANON1-3). anims = {'KANON1': chm bytes, ...};
    cannon_vdf = RC CANNON_01.vdf converted; ship_chv = the schooner .chv with its cannons. Returns [(path, bytes)]."""
    import copy
    import numpy as np
    from . import fk
    M = 'Models\\MOD\\RC\\'
    props = lambda x: {p[2]: p for p in x[2] if p[0] == 'P'}
    # kurven
    def hender(n):
        B = fk.ani(anims['KANON%d' % n])
        return np.array([fk.pose(B, i)['LeftHand'][2] for i in range(417)])
    H = np.array([hender(n) for n in (1, 2, 3)])
    h = H.mean(0); d = np.zeros(417); D = h[375] - h[396]
    for i in range(417):
        if 150 < i < 166: u = (i - 150) / 16; d[i] = D * (1 - (1 - u) ** 2)
        elif 166 <= i < 375: d[i] = D
        elif 375 <= i < 396: d[i] = min(0.0, h[i] - h[396])
    assert (np.diff(d[375:397]) >= 0).all() and d[130] == d[416] == 0
    # animasjonen: to bein (Hips står, Spine ruller), laget av mannskapets egen fil
    mg, r = load(anims['KANON1']); top = r[0]; hips = [x for x in top[2] if x[0] == 'N'][0]; spine = [x for x in hips[2] if x[0] == 'N' and x[1] == 0 and props(x)[b'Name'][3].startswith(b'Spine')][0]
    def spor(nd, tr):
        q = props([x for x in nd[2] if x[0] == 'N' and x[1] == 0xffffff01][0])
        q[b'FramedataTNM'][3] = struct.pack('<I', len(tr)); q[b'FramedataTRN'][3] = b''.join(struct.pack('<I4f', i, 0, 0, float(v), 1) for i, v in enumerate(tr))
        q[b'FramedataSNM'][3] = struct.pack('<I', 1); q[b'FramedataSCL'][3] = struct.pack('<I4f', 0, 1, 1, 1, 1)
        q[b'FramedataRNM'][3] = struct.pack('<I', 1); q[b'FramedataROT'][3] = struct.pack('<I4f', 0, 0, 0, 0, 1)
    # alle underbeina MÅ bli stående: spillet (0xb14e48) åpner bein 0..ChildCount-1 og leser søppel hvis ett mangler (krasj 0xb964d0, 26.12 kl. 17:11)
    spor(hips, [0.0]); spor(spine, d)
    def beinfeil(it):
        r = []
        for x in it:
            if x[0] != 'N': continue
            c = [struct.unpack('<I', q[3])[0] for q in x[2] if q[0] == 'P' and q[2] == b'ChildCount']; n = sorted(q[1] for q in x[2] if q[0] == 'N' and q[1] < 0x1000)
            if x[1] < 0x1000 and n != list(range(c[0] if c else 0)): r.append((c, n))
            r += beinfeil(x[2])
        return r
    assert not beinfeil([top]), beinfeil([top])
    chm = dump(mg, [top])
    # modellen: skipets egen kanonnode (samme shader og format som i dag), regnet tilbake til kanonens eget akserom via RC-meshen
    smg, sr = load(ship_chv); root = [x for x in sr if x[0] == 'N'][0]
    node = copy.deepcopy([x for x in root[2] if x[0] == 'N' and props(x)[b'Name'][3].startswith(b'CANNON')][0]); P = props(node)
    n = struct.unpack('<i', P[b'NumVertexes'][3][:4])[0]; V = np.frombuffer(P[b'Vertexes'][3], np.uint8).reshape(n, 52).copy()
    baked = V[:, :12].copy().view('<f4').reshape(n, 3).astype(float); loc = None
    def walk(it):
        nonlocal loc
        for x in it:
            if x[0] != 'N': continue
            p = props(x)
            if b'Vertexes' in p and struct.unpack('<i', p[b'NumVertexes'][3][:4])[0] == n and struct.unpack('<i', p.get(b'LODLevel', [0, 0, 0, b'\0' * 4])[3][:4])[0] == 0:
                v = np.frombuffer(p[b'Vertexes'][3], np.uint8).reshape(n, -1)[:, :12].copy().view('<f4').reshape(n, 3).astype(float); m = lambda k: np.frombuffer(p[k][3][:64], '<f4').reshape(4, 4).astype(float) if k in p else np.eye(4)
                N = m(b'SelfMatrix') @ np.linalg.inv(m(b'ParentMatrix')); loc = v @ N[:3, :3] + N[3, :3]
            walk(x[2])
    walk(load(cannon_vdf)[1])
    X = np.c_[loc, np.ones(n)]; T = np.linalg.lstsq(X, baked, rcond=None)[0]; R = T[:3]
    assert abs(np.linalg.det(R) - 1) < 1e-3
    V[:, :12] = loc.astype('<f4').view(np.uint8).reshape(n, 12)
    def snu(k):                                             # normal/tangent: samme pakking som build_var
        b = V[:, k:k + 4]; v = (b[:, [2, 1, 0]].astype(float) - 127.5) / 127.5 @ R.T; v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-12
        V[:, [k + 2, k + 1, k]] = np.clip(np.round(v * 127.5 + 127.5), 0, 255).astype(np.uint8)
    snu(28); snu(32)
    # hvilke deler ruller
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components, dijkstra
    F = np.frombuffer(P[b'Faces'][3], '<u2').reshape(-1, 3); u, ix = np.unique(np.round(loc, 2), axis=0, return_inverse=True); g = ix.ravel()[F]
    ka, kb = np.r_[g[:, 0], g[:, 1], g[:, 2]], np.r_[g[:, 1], g[:, 2], g[:, 0]]; G = coo_matrix((np.linalg.norm(u[ka] - u[kb], axis=1) + 1e-6, (ka, kb)), (len(u),) * 2).tocsr(); G = G.maximum(G.T)
    k, lab = connected_components(G, directed=False); w = np.zeros(len(u)); tau = 0; still = 0
    for c in range(k):
        m = np.where(lab == c)[0]; q = np.abs(u[m, 0])
        if q.max() < 5.4: w[m] = 1                                        # løp og lavett
        elif q.min() < 5 and q.max() > 12: s = dijkstra(G, indices=m[q.argmin()], directed=False)[m]; ende = s[(q < 8.3) & (u[m, 2] > 4)].max(); w[m] = np.clip(1 - s / ende, 0, 1); tau += 1      # tau
        else: still += 1
    assert tau == 2
    w = w[ix.ravel()].astype('<f4'); V[:, 12:16] = (1 - w).astype('<f4').view(np.uint8).reshape(n, 4); V[:, 16:20] = w.view(np.uint8).reshape(n, 4); V[:, 20:24] = 0; V[:, 24:28] = (0, 1, 0, 0)
    ident = struct.pack('<16f', *np.eye(4).ravel()); P[b'NumBones'][3] = struct.pack('<I', 2); P[b'BindMatrix'][3] = ident * 2
    P[b'Vertexes'][3] = V.tobytes(); node[1] = 0; P[b'SelfID'][3] = struct.pack('<I', 0); P[b'Name'][3] = b'CANNON_01'; P[b'BoneIDS'][3] = b'Hips'.ljust(512, b'\0') + b'Spine'.ljust(512, b'\0')
    lods = [x for x in root[2] if x[0] == 'P' and x[2] == b'LODScaler']
    chv = dump(smg, [['N', root[1], copy.deepcopy(lods) + [node]]]); assert dump(*load(chv)) == chv
    return [(M + 'KANON.chv', chv), (M + 'ANI_KANONREKYL.chm', chm)]
