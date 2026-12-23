"""Small recipes: language files, mesh parameters, the Poison Arrow / Broadside skill icon, particles, cue sounds."""
import io, math, os, struct, wave
import numpy as np
from PIL import Image, ImageDraw
from .. import lanfmt, prt
from ..meshparams import parse as mp_parse, build as mp_build
from ..dds import save_dxt5

# ---- language -----------------------------------------------------------------------------------------------
ITEM_NAMES = [('WP_BOW_01-WP_MUSKET_01', 'Brown Bess Musket'), ('WP_BOW_01-WP_MUSKET_02', "Privateer's Musket"),
              ('WP_BOW_01-WP_MUSKET_03', 'Long Land Musket'), ('WP_BOW_01-WP_MUSKET_04', "Raven's Cry"),
              ('WP_DAGGER_36-WP_FLINTLOCK_01', 'Flintlock Pistol'), ('WP_DAGGER_36-WP_FLINTLOCK_02', "Corsair's Flintlock"),
              ('AR_QUIVER_36-AR_BULLETS_01', 'Lead Shot'), ('AR_QUIVER_36-AR_BULLETS_02', 'Lead Shot'),
              ('WP_BOW_01-WP_PISTOL_01', 'Pistol (old)'), ('WP_BOW_01-WP_PISTOL_02', 'Pistol (old) II'),
              ('WP_SABER_50-WP_DUELPISTOL_01', 'Dueling Pistol'), ('WP_SABER_50-WP_DUELPISTOL_03', 'Dueling Pistol (test)'),
              ('WP_SABER_50-WP_DUELPISTOL_04', 'Dueling Pistol (test)'), ('WP_SABER_50-WP_DUELPISTOL_05', 'Dueling Pistol (test)')]
SKILL_NAMES = {'SkillPoisonArrow': 'Poison Arrow / Broadside', 'SkillMultiArrows': 'Multi Arrow / Powder Keg',
               'SkillFireArrow': 'Fire Arrow / Fire Bomb', 'SkillFrozenArrow': 'Ice Arrow / Ice Bomb'}


def item_names():
    return lanfmt.build(3, ITEM_NAMES, b'\0\0\0\0')


def skill_names(game_data_lan):
    ver, items, tail = lanfmt.parse(game_data_lan)
    seen, out = set(), []
    for k, v in items:
        if k in SKILL_NAMES:
            v = SKILL_NAMES[k]; seen.add(k)
        out.append((k, v))
    assert seen == set(SKILL_NAMES), set(SKILL_NAMES) - seen
    return lanfmt.build(ver, out, tail)


# ---- mesh parameters: clone PotFF records under the mod's model paths --------------------------------------
def meshparams(src):
    ents, h2, recs, order, offs = mp_parse(src)
    CB = b'DLC\\EQ\\WEAPON\\CROSSBOW\\DLC_CROSSBOW_01_1.chv'
    MI = b'DLC\\EQ\\MISSILE\\DLC_MI_ARROW_01.vdf'
    DG = b'DLC\\EQ\\SPECIAL\\DLC_EQ_SPECIAL_DAGGER_01.vdf'
    pairs = ([(CB, b'MOD\\EQ\\WEAPON\\MUSKET\\MOD_MUSKET_%02d.chv' % n) for n in (1, 2, 3, 4)] +
             [(CB, b'MOD\\EQ\\WEAPON\\PISTOL\\MOD_PISTOL_%02d.chv' % n) for n in (1, 2)] +
             [(MI, b'MOD\\EQ\\MISSILE\\MOD_MI_BULLET_01.vdf')] +
             [(DG, b'MOD\\EQ\\WEAPON\\PISTOL\\MOD_FLINTLOCK_%02d.vdf' % n) for n in (1, 2)])

    def ren(rec, old, new):
        k = struct.pack('<I', len(old)) + old
        assert rec.startswith(k)
        return struct.pack('<I', len(new)) + new + rec[len(k):]
    R = {new: ren(recs[old], old, new) for old, new in pairs}
    names = [n for _, n in pairs]
    return mp_build([(n, 100, i) for i, n in enumerate(names)], (len(names), 0), R, names)


# ---- skill icon ---------------------------------------------------------------------------------------------
def broadside_icon(rc_dialogs_dds):
    """Raven's Cry's Watery Grave blast (cell (560,0)-(630,70) of RC DIALOGS.dds) with a small arrow and poison
    drop, in TW2's gold skill-icon look. Returns a 128x128 RGBA image."""
    from scipy import ndimage as ndi
    S = 512
    im = Image.open(io.BytesIO(rc_dialogs_dds)).convert('RGBA')
    c = np.asarray(im.crop((560, 0, 630, 70)).resize((400, 400), Image.BICUBIC)).astype(np.float32) / 255
    blast = np.clip(c[..., 3] * np.clip((c[..., :3].mean(-1) - 0.15) / 0.6, 0, 1), 0, 1)
    A = np.zeros((S, S), np.float32)
    A[10:410, 20:420] = ndi.gaussian_filter(blast, 1.2)
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = 300, 488, 486, 302
    ang = math.atan2(y1 - y0, x1 - x0); ux, uy = math.cos(ang), math.sin(ang); px, py = -uy, ux
    d.line([(x0, y0), (x1 - ux * 30, y1 - uy * 30)], fill=255, width=22)
    hb = (x1 - ux * 72, y1 - uy * 72)
    d.polygon([(x1, y1), (hb[0] + px * 38, hb[1] + py * 38), (hb[0] + px * 0, hb[1] + py * 0), (hb[0] - px * 38, hb[1] - py * 38)], fill=255)
    for k in (0, 22):
        b = (x0 + ux * (18 + k), y0 + uy * (18 + k))
        d.polygon([b, (b[0] - ux * 26 + px * 20, b[1] - uy * 26 + py * 20), (b[0] - ux * 10, b[1] - uy * 10)], fill=255)
        d.polygon([b, (b[0] - ux * 26 - px * 20, b[1] - uy * 26 - py * 20), (b[0] - ux * 10, b[1] - uy * 10)], fill=255)
    Ar = np.asarray(m).astype(np.float32) / 255
    dm = Image.new('L', (S, S), 0); dd = ImageDraw.Draw(dm); cx, cy = 462, 392
    dd.ellipse([cx - 28, cy - 12, cx + 28, cy + 42], fill=255)
    dd.polygon([(cx - 24, cy + 6), (cx + 24, cy + 6), (cx, cy - 44)], fill=255)
    D = np.asarray(dm).astype(np.float32) / 255
    gap = ndi.gaussian_filter(ndi.binary_dilation(np.maximum(Ar, D) > 0.5, iterations=10).astype(np.float32), 2)
    A = A * (1 - gap)
    alpha = np.clip(np.maximum.reduce([A, Ar, D]), 0, 1)
    h = ndi.gaussian_filter(ndi.distance_transform_edt(alpha > 0.5).clip(0, 12), 2.5)
    gy, gx = np.gradient(h); nz = 0.9; nl = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
    shade = np.clip(((0.55 * gx) + (0.55 * gy) + nz * 0.63) / nl, 0, 1)
    shade = np.clip((shade - 0.2) / 0.8, 0, 1)[..., None]

    def ramp(dark, mid, light):
        dark, mid, light = map(np.array, (dark, mid, light))
        return np.where(shade < 0.5, dark + (mid - dark) * (shade * 2), mid + (light - mid) * ((shade - 0.5) * 2))
    gold = ramp([92, 62, 18], [206, 166, 62], [255, 240, 170])
    green = ramp([20, 70, 15], [80, 170, 50], [190, 250, 150])
    w = (D / np.maximum(alpha, 1e-3)).clip(0, 1)[..., None]
    col = gold * (1 - w) + green * w
    edge = alpha - ndi.binary_erosion(alpha > 0.5, iterations=3)
    col = col * (1 - 0.35 * np.clip(edge, 0, 1)[..., None])
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA').resize((128, 128), Image.LANCZOS)


def powderkeg_icon(rc_dialogs_dds, tw2_hero_skills_hd):
    """Raven's Cry's barrel icon (cell (140,0)-(210,70) of RC DIALOGS.dds) with TW2's own Multi Arrow icon (three
    arrows, cell (400,0)-(448,48)/512 of DLGHERO_SKILLS_HD.DDS) small above it, in TW2's gold skill-icon look, as the
    Broadside icon. Returns a 128x128 RGBA image."""
    from scipy import ndimage as ndi
    S = 512

    def sil(img, box, size, lum0):
        c = np.asarray(img.crop(box).resize((size, size), Image.BICUBIC)).astype(np.float32) / 255
        return np.clip(c[..., 3] * np.clip((c[..., :3].mean(-1) - lum0) / 0.35, 0, 1), 0, 1)
    rc = Image.open(io.BytesIO(rc_dialogs_dds)).convert('RGBA')
    tw = Image.open(io.BytesIO(tw2_hero_skills_hd)).convert('RGBA'); k = tw.size[0] / 512
    B = np.zeros((S, S), np.float32); B[132:502, 6:376] = ndi.gaussian_filter(sil(rc, (140, 0, 210, 70), 370, 0.15), 1.0)
    A = np.zeros((S, S), np.float32)
    A[4:244, 268:508] = ndi.gaussian_filter(ndi.grey_dilation(sil(tw, tuple(int(v * k) for v in (400, 0, 448, 48)), 240, 0.18), size=(9, 9)), 1.2)   # thickened: thin shafts vanish at skill-bar size
    gap = ndi.gaussian_filter(ndi.binary_dilation(A > 0.5, iterations=12).astype(np.float32), 2)
    alpha = np.clip(np.maximum(B * (1 - gap), A), 0, 1)
    h = ndi.gaussian_filter(ndi.distance_transform_edt(alpha > 0.5).clip(0, 12), 2.5)
    gy, gx = np.gradient(h); nz = 0.9; nl = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
    shade = np.clip(((0.55 * gx) + (0.55 * gy) + nz * 0.63) / nl, 0, 1)
    shade = np.clip((shade - 0.2) / 0.8, 0, 1)[..., None]
    dark, mid, light = map(np.array, ([92, 62, 18], [206, 166, 62], [255, 240, 170]))
    col = np.where(shade < 0.5, dark + (mid - dark) * (shade * 2), mid + (light - mid) * ((shade - 0.5) * 2))
    edge = alpha - ndi.binary_erosion(alpha > 0.5, iterations=3)
    col = col * (1 - 0.35 * np.clip(edge, 0, 1)[..., None])
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA').resize((128, 128), Image.LANCZOS)


def _gold(alpha):
    """TW2's gold skill-icon look for a 512x512 alpha mask (as Broadside / Powder Keg). Returns 128x128 RGBA."""
    from scipy import ndimage as ndi
    h = ndi.gaussian_filter(ndi.distance_transform_edt(alpha > 0.5).clip(0, 12), 2.5)
    gy, gx = np.gradient(h); nz = 0.9; nl = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
    shade = np.clip(((0.55 * gx) + (0.55 * gy) + nz * 0.63) / nl, 0, 1)
    shade = np.clip((shade - 0.2) / 0.8, 0, 1)[..., None]
    dark, mid, light = map(np.array, ([92, 62, 18], [206, 166, 62], [255, 240, 170]))
    col = np.where(shade < 0.5, dark + (mid - dark) * (shade * 2), mid + (light - mid) * ((shade - 0.5) * 2))
    edge = alpha - ndi.binary_erosion(alpha > 0.5, iterations=3)
    col = col * (1 - 0.35 * np.clip(edge, 0, 1)[..., None])
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA').resize((128, 128), Image.LANCZOS)


def bomb_icons(rc_dialogs_dds):
    """Fire / Ice Bomb (musket skills in Fire / Frozen Arrow's place): Raven's Cry's flask with a flame (cell
    (770,0)-(840,70) of RC DIALOGS.dds) in TW2's gold look; the ice bomb is the same flask with the flame filled in
    and an ice crystal cut into the middle. Returns (fire, ice) 128x128 RGBA images."""
    from scipy import ndimage as ndi
    S, K = 512, 440 / 70
    im = Image.open(io.BytesIO(rc_dialogs_dds)).convert('RGBA').crop((770, 0, 840, 70))
    a = np.asarray(im.resize((440, 440), Image.BICUBIC)).astype(np.float32)[..., 3] / 255
    m = np.clip((a - 0.12) / 0.45, 0, 1)
    fire = np.zeros((S, S), np.float32); fire[36:476, 36:476] = ndi.gaussian_filter(m, 1.0)
    # ice: flame lines filled (holes inside the flame's box), then a six-armed crystal cut out at the body's centre
    body = m > 0.5
    filled = ndi.binary_fill_holes(body)
    fb = np.zeros_like(body); y0, y1, x0, x1 = (int(v * K) for v in (33, 57, 22, 50)); fb[y0:y1, x0:x1] = True
    ice_m = np.where(fb, ndi.binary_fill_holes(ndi.binary_closing(np.pad(body, 40), iterations=22))[40:-40, 40:-40] | filled, body).astype(np.float32)
    cm = Image.new('L', (440, 440), 0); d = ImageDraw.Draw(cm); cx, cy, R = 36 * K, 45 * K, 13 * K
    for k in range(6):
        t = math.radians(90 + 60 * k); ux, uy = math.cos(t), -math.sin(t)
        d.line([(cx, cy), (cx + ux * R, cy + uy * R)], fill=255, width=int(1.9 * K))
        for f, L in ((0.5, 0.36), (0.78, 0.24)):          # two side twigs per arm
            bx, by = cx + ux * R * f, cy + uy * R * f
            for s_ in (1, -1):
                t2 = t + s_ * math.radians(45); d.line([(bx, by), (bx + math.cos(t2) * R * L, by - math.sin(t2) * R * L)], fill=255, width=int(1.3 * K))
    d.ellipse([cx - 1.6 * K, cy - 1.6 * K, cx + 1.6 * K, cy + 1.6 * K], fill=255)
    C = np.asarray(cm).astype(np.float32) / 255
    ice = np.zeros((S, S), np.float32); ice[36:476, 36:476] = ndi.gaussian_filter(ice_m * (1 - C), 1.0)
    return _gold(fire), _gold(ice)


_D = b'Textures\\Interface\\Dialogs\\'
_SMALL_UV = (204 / 512, 153 / 512, 254 / 512, 203 / 512)
SKILL_JOBS = {'Small': (_D + b'DLGSKILLS_BKG.DDS', _D + b'RC_BROADSIDE1.DDS', _SMALL_UV),
              'Small_Inactive': (_D + b'DLGSKILLS_BKG.DDS', _D + b'RC_BROADSIDE1.DDS', _SMALL_UV),
              'Small_ActiveInactive': (_D + b'DLGSKILLS_BKG.DDS', _D + b'RC_BROADSIDE1.DDS', _SMALL_UV),
              'Dialog': (_D + b'DLGSKILLS_BKG2.DDS', _D + b'RC_BROADSIDE_2.DDS', (0.25, 0.5, 0.5, 0.75))}
_HERO = (_D + b'DLGHERO_SKILLS.DDS', _D + b'RC_BROADSIDE_3.DDS', (0, 50 / 512, 48 / 512, 98 / 512))


# Powder Keg (musket skill in Multi Arrow's place): same texture swap, Multi Arrow's own icon cells
_PK = b'RC_POWDERKEG'
PK_JOBS = {'Small': (_D + b'DLGSKILLS_BKG.DDS', _D + _PK + b'1.DDS', (102 / 512, 153 / 512, 152 / 512, 203 / 512)),
           'Small_Inactive': (_D + b'DLGSKILLS_BKG.DDS', _D + _PK + b'1.DDS', (102 / 512, 153 / 512, 152 / 512, 203 / 512)),
           'Small_ActiveInactive': (_D + b'DLGSKILLS_BKG.DDS', _D + _PK + b'1.DDS', (102 / 512, 153 / 512, 152 / 512, 203 / 512)),
           'Dialog': (_D + b'DLGSKILLS_BKG2.DDS', _D + _PK + b'_2.DDS', (0.0, 0.0, 0.25, 0.25))}
_PK_HERO = (_D + b'DLGHERO_SKILLS.DDS', _D + _PK + b'_3.DDS', (400 / 512, 0, 448 / 512, 48 / 512))


def powderkeg_prt(variant, multi_prt):
    """TW2's own Skill_MultiArrows.prt with the icon emitter pointed at the Powder Keg texture."""
    return skill_prt(variant, multi_prt, PK_JOBS, _PK_HERO)


def powderkeg_textures(icon_rgba):
    dds = save_dxt5(icon_rgba)
    return {'Textures/Interface/Dialogs/' + n: dds for n in ('RC_POWDERKEG1.DDS', 'RC_POWDERKEG_2.DDS', 'RC_POWDERKEG_3.DDS')}


# Fire / Ice Bomb (musket skills in Fire / Frozen Arrow's place): texture names keep the original names' lengths
def _bomb_jobs(t1, t2, t3, hero_uv, dialog_uv):
    small = (_D + b'DLGSKILLS_BKG.DDS', _D + t1, (204 / 512, 153 / 512, 254 / 512, 203 / 512))
    return ({'Small': small, 'Small_Inactive': small, 'Small_ActiveInactive': small,
             'Dialog': (_D + b'DLGSKILLS_BKG2.DDS', _D + t2, tuple(v / 512 for v in dialog_uv))},
            (_D + b'DLGHERO_SKILLS.DDS', _D + t3, tuple(v / 512 for v in hero_uv)))
BOMB_SKILLS = {'FireBomb': ('FireArrow', (b'RC_FIREBOMB01.DDS', b'RC_FIREBOMB_02.DDS', b'RC_FIREBOMB_03.DDS'), (150, 0, 198, 48), (384, 128, 512, 256)),
               'IceBomb': ('FrozenArrow', (b'RC_ICE_BOMB01.DDS', b'RC_ICE_BOMB_02.DDS', b'RC_ICE_BOMB_03.DDS'), (250, 0, 298, 48), (0, 256, 128, 384))}


def bomb_prt(name, variant, arrow_prt):
    """TW2's own Skill_FireArrow / Skill_FrozenArrow.prt with the icon emitter pointed at the bomb's texture."""
    _, tex, hero_uv, dialog_uv = BOMB_SKILLS[name]
    jobs, hero = _bomb_jobs(*tex, hero_uv, dialog_uv)
    return skill_prt(variant, arrow_prt, jobs, hero)


def bomb_textures(name, icon_rgba):
    dds = save_dxt5(icon_rgba)
    return {'Textures/Interface/Dialogs/' + t.decode(): dds for t in BOMB_SKILLS[name][1]}


def skill_prt(variant, poison_prt, jobs=None, hero=None):
    """TW2's own Skill_PoisonArrow.prt with the icon emitter pointed at the mod's texture (whole texture as UV)."""
    jobs = jobs or SKILL_JOBS; hero = hero or _HERO
    d = bytearray(poison_prt)

    def swap(old, new, uv):
        assert len(old) == len(new) and d.count(old) == 1, variant
        i = d.find(old); d[i:i + len(old)] = new
        u = struct.pack('<4f', *uv)
        assert d.count(u) == 1 and d.find(u) > i, variant
        j = d.find(u); d[j:j + 16] = struct.pack('<4f', 0, 0, 1, 1)
    swap(*jobs[variant])
    if variant.startswith('Small'):
        swap(*hero)
    return bytes(d)


def skill_textures(icon_rgba):
    dds = save_dxt5(icon_rgba)
    return {'Textures/Interface/Dialogs/' + n: dds for n in ('RC_BROADSIDE1.DDS', 'RC_BROADSIDE_2.DDS', 'RC_BROADSIDE_3.DDS')}


# ---- particles ----------------------------------------------------------------------------------------------
def musket_shot_prt(rc_pistol_shoot, rc_musket_ball):
    """RC pistol muzzle flash + RC musket ball trail merged into one TW2 particle, minus the light / after-smoke
    groups; the 8 bytes at 1121..1128 (emit start values) set to zero."""
    prt.V2A = prt.V2B = prt.V3 = prt.strlist
    m = prt.merge(prt.rc_to_tw2(rc_pistol_shoot), prt.rc_to_tw2(rc_musket_ball))
    d = bytearray(prt.drop_groups(m, {b'light', b'smokeForFire?after', b'smokeForFire?after1', b'M_G'}))
    d[1121:1129] = bytes(8)
    return bytes(d)


def patched(src, patches):
    """TW2 file with a few of its values changed by the mod: patches = [(offset, hex bytes)]."""
    d = bytearray(src)
    for off, hx in patches:
        b = bytes.fromhex(hx)
        d[off:off + len(b)] = b
    return bytes(d)


# ---- sounds -------------------------------------------------------------------------------------------------
def _decode(ogg):
    import soundfile as sf
    x, sr = sf.read(io.BytesIO(ogg), dtype='float32', always_2d=True)
    return x, sr


def ogg_to_wav(ogg, rate=44100):
    """Mono 16-bit PCM wav at 44.1 kHz (the exe plays these with PlaySoundA)."""
    x, sr = _decode(ogg)
    x = x.mean(1)
    if sr != rate:
        x = resample(x, sr, rate)
    pcm = (np.clip(x, -1, 1) * 32767).round().astype('<i2')
    b = io.BytesIO()
    with wave.open(b, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm.tobytes())
    return b.getvalue()


def resample(x, sr_in, sr_out):
    from scipy.signal import resample_poly
    g = math.gcd(int(sr_in), int(sr_out))
    return resample_poly(x, int(sr_out) // g, int(sr_in) // g).astype(np.float32)


def pitched_ogg(ogg, rate):
    """Plays the sound `rate` times faster and higher (like a tape sped up), mono Vorbis at 44.1 kHz."""
    import soundfile as sf
    x, sr = _decode(ogg)
    x = x.mean(1)
    # treat it as recorded at sr*rate, then bring it back to 44.1 kHz
    src_rate = int(round(44100 * rate)) if sr == 44100 else int(round(sr * rate))
    y = resample(x, src_rate, 44100)
    b = io.BytesIO()
    sf.write(b, np.clip(y, -1, 1), 44100, format='OGG', subtype='VORBIS')
    return b.getvalue()
