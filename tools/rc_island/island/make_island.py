"""Build the TW2 sector for RC Dead Man's Treasure (RC 37_B02).
   python3 make_island.py OUT.lnd [--objects] [--rc-textures] [--grass]"""
import sys, struct
sys.path.insert(0, '/home/claude/re')
import lndconv

RC = '/home/claude/lvl/rc_37_B02.lnd'
TPL = '/home/claude/lvl/tw_1_E07.lnd'


def fill(grid, v):
    w, h = struct.unpack_from('<II', grid, 0)
    return grid[:8] + bytes([v]) * (w * h)


def rc_texture_list(S, tpl_tex):
    """RC's 16 terrain + 8 grass textures, TW2's liquids, the first 16 RC grass meshes, the 16 fish."""
    t = S['textures']
    meshes = [x for x in t[28:] if not x.upper().startswith(b'SPECIAL/') and b'FISHES' not in x.upper()][:16]
    meshes += [b'SPECIAL/DEFAULTMESH.vdf'] * (16 - len(meshes))
    fish = [x for x in t if b'FISHES' in x.upper()][:16]
    return t[:24] + tpl_tex[24:28] + meshes + fish


EXTRACTS = ['/home/claude/rcis/graphics_utdrag.wd', '/home/claude/rcis2/graphics_utdrag.wd']


def available_meshes():
    sys.path.insert(0, '/home/claude/twx')
    from twx import wd
    wd._TAB = open('/home/claude/wdkey.bin', 'rb').read()
    out = set()
    for p in EXTRACTS:
        for n in wd.Archive(p).names():
            if n.lower().startswith('models\\') and n.lower().endswith('.vdf'):
                out.add(n[7:].lower())
    return out


def build(objects=False, rc_textures=False, grass=True, grid21_clear=True, g512_remap=True, water_fill=True,
          water_dry_above=None):
    d = open(RC, 'rb').read(); tpl = open(TPL, 'rb').read()
    if lndconv.AVAILABLE is None:
        lndconv.AVAILABLE = available_meshes()
    S = lndconv.parse_rc(d)
    tpl_tex = lndconv.parse_tw2_lists(tpl)
    S['g32'] = fill(S['g32'], 12)        # weather: PotFF's DLC_Rain2 (RC's index 37 is a red "mine" sky in TW2)
    S['g128a'] = fill(S['g128a'], 122)
    S['g128b'] = fill(S['g128b'], 25)    # music: PotFF
    # 128x128 x 21-byte cell grid: RC fills every cell (99 / 2 / 2 / 128 / 63 ...), TW2 sectors leave most cells
    # zero. Test: clear it, as in an empty TW2 sector
    if grid21_clear:
      G = S['grid21']; w0, h0 = struct.unpack_from('<II', G, 0); off = 8 + w0 * h0 + 8
      w, h = struct.unpack_from('<II', G, off)
      S['grid21'] = G[:off + 8] + bytes(w * h * 21) + G[off + 8 + w * h * 21:]
    # 512x512 ground-type map (4 bits a cell): TW2 sectors use 0-2, RC uses 1, 5 and 6. Map RC's extra types to
    # TW2's ordinary ground (1) so no cell carries a type TW2 does not know (suspected invisible walls)
    import numpy as np
    if g512_remap:
     gg = S['g512']; A = np.frombuffer(gg[12:], np.uint8)
     lo, hi = A & 15, A >> 4
     lo = np.where(lo > 2, 1, lo); hi = np.where(hi > 2, 1, hi)
     S['g512'] = gg[:12] + (lo | (hi << 4)).astype(np.uint8).tobytes()
    # water map: RC leaves a few hilltop cells without water (65535); TW2 draws the walls of the water volume
    # around such a hole as a tall column. The rest of the island is water 0 already (the terrain hides it).
    g = S['grid128_u16']
    import numpy as np
    if water_fill:
     wm = np.frombuffer(g[8:], '<u2').copy(); wm[wm == 0xffff] = 0
     S['grid128_u16'] = g[:8] + wm.tobytes()
    if water_dry_above is not None:
        # A/B: cells whose highest terrain sample is above this z get no water surface (65535), as TW2 sectors mark land
        hg = S["heights"]; assert struct.unpack_from("<II", hg, 0) == (512, 512)
        z = (np.frombuffer(hg[8:8 + 512 * 512 * 2], '<u2').reshape(512, 512).astype(float) - 4096) * 0.15625
        wm = np.frombuffer(S['grid128_u16'][8:], '<u2').copy().reshape(128, 128)
        wm[z.reshape(128, 4, 128, 4).max((1, 3)) > water_dry_above] = 0xffff
        S['grid128_u16'] = S['grid128_u16'][:8] + wm.tobytes()
    # S['grass'] is the terrain blend map (32x32 blocks x 4 texture indexes + 544x544 x 4 weights), not grass:
    # keep RC's own; replacing it made every 16x16 block one hard-edged texture
    if not grass:
        S['grass'] = lndconv.no_grass(S['grass'])
    tex = rc_texture_list(S, tpl_tex) if rc_textures else tpl_tex
    types = tail = None
    if objects:
        types, tail, rep = lndconv.convert_objects(d, S)
    return lndconv.build_tw2(S, tpl, types=types, objtail=tail, textures=tex)


if __name__ == '__main__':
    a = sys.argv[1:]
    base = '--baseline' in a   # RC's own grid21 / ground types / water map, as converted
    out = build('--objects' in a, '--rc-textures' in a, '--flat' not in a, not base, not base, not base,
                water_dry_above=float(a[a.index('--dry-above') + 1]) if '--dry-above' in a else None)
    open(a[0], 'wb').write(out)
    print(a[0], len(out))
