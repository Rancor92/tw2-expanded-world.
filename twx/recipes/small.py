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
SKILL_NAMES = {'SkillPoisonArrow': 'Poison Arrow / Broadside'}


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


_D = b'Textures\\Interface\\Dialogs\\'
_SMALL_UV = (204 / 512, 153 / 512, 254 / 512, 203 / 512)
SKILL_JOBS = {'Small': (_D + b'DLGSKILLS_BKG.DDS', _D + b'RC_BROADSIDE1.DDS', _SMALL_UV),
              'Small_Inactive': (_D + b'DLGSKILLS_BKG.DDS', _D + b'RC_BROADSIDE1.DDS', _SMALL_UV),
              'Small_ActiveInactive': (_D + b'DLGSKILLS_BKG.DDS', _D + b'RC_BROADSIDE1.DDS', _SMALL_UV),
              'Dialog': (_D + b'DLGSKILLS_BKG2.DDS', _D + b'RC_BROADSIDE_2.DDS', (0.25, 0.5, 0.5, 0.75))}
_HERO = (_D + b'DLGHERO_SKILLS.DDS', _D + b'RC_BROADSIDE_3.DDS', (0, 50 / 512, 48 / 512, 98 / 512))


def skill_prt(variant, poison_prt):
    """TW2's own Skill_PoisonArrow.prt with the icon emitter pointed at the mod's texture (whole texture as UV)."""
    d = bytearray(poison_prt)

    def swap(old, new, uv):
        assert len(old) == len(new) and d.count(old) == 1, variant
        i = d.find(old); d[i:i + len(old)] = new
        u = struct.pack('<4f', *uv)
        assert d.count(u) == 1 and d.find(u) > i, variant
        j = d.find(u); d[j:j + 16] = struct.pack('<4f', 0, 0, 1, 1)
    swap(*SKILL_JOBS[variant])
    if variant.startswith('Small'):
        swap(*_HERO)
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
