"""Builds every mod file from the user's own Two Worlds II and Raven's Cry installs.

build(gamefiles, data_dir) -> {path relative to the TW2 folder: bytes}
Everything taken from the games is listed with its SHA-256 in data/sources.json; the mod's own data (exe code
changes, a few changed values) is in data/. No game content is part of the installer.
"""
import json, os, time
from .recipes import models, icon, par, hero_sm, small, sounds
from . import exepatch, wd
from .recipes import skiplyd, ror, pirat, vendor, skade, skonnert, crew

WD_PATH = 'WDFiles\\Mods\\ZZ_RCMusket.wd'
PIRAT_WD = 'WDFiles\\Mods\\ZZ_RCPirat_1.wd'
VENDOR_WD = 'WDFiles\\Mods\\ZZ_RCVendor_1.wd'
SKADE_WD = 'WDFiles\\Mods\\ZZ_RCSkonnert_4.wd'
SHIP_WD = 'WDFiles\\Mods\\ZZ_RCSkonnert_1.wd'
CREW_WD = 'WDFiles\\Mods\\ZZ_RCSkonnert_6.wd'
SHIP_TEX_WDS = ('WDFiles\\Mods\\ZZ_RCSkonnert_2.wd', 'WDFiles\\Mods\\ZZ_RCSkonnert_3.wd')
OWN_WDS = {WD_PATH, PIRAT_WD, VENDOR_WD, SKADE_WD, SHIP_WD, CREW_WD} | set(SHIP_TEX_WDS)   # archives the installer packs (values in the output are file lists)
EXE_NAME = 'TwoWorlds2_ExpandedWorld.exe'   # 29.12: was TwoWorlds2_RCMusket.exe (an older install's copy is removed on update)

# files copied unchanged from the games: archive path in the mod wd <- sources.json key
VERBATIM = {
    'Models/MOD/EQ/WEAPON/PISTOL/MOD_FLINTLOCK_01.vdf': 'rc.pistol_01_vdf',
    'Models/MOD/EQ/WEAPON/PISTOL/MOD_FLINTLOCK_02.vdf': 'rc.pistol_05_vdf',
    'Particles/MOD/RC/CRIT/Bones-Critical.prt': 'tw2.crit.Bones-Critical',
    'Textures/INV/MODELS/MOD/EQ/AMMO/MOD_AR_BULLETS_01.dds': 'rc.bullet_inv_dds',
}
for _m in ('PISTOL_IDLE', 'PISTOL_SHOOT_RELOAD_1', 'PISTOL_WALK', 'PISTOL_WALK_RIGHT'):
    VERBATIM['Models/MOD/MOCAP/%s.chm' % _m] = 'rc.mocap.' + _m
for _t in ('WP_PISTOL_01.DDS', 'WP_PISTOL_05.dds', 'WP_SET_01_musket_004.dds', 'WP_SET_01_002.dds', 'WP_SET_01_003.dds', 'WP_SET_02_001.DDS'):
    VERBATIM['Textures/' + _t] = 'rc.tex.' + _t
for _t in ('RC/EX4.DDS', 'RC/ZNISZCZENIA.DDS', 'RC/heavy_smoke_new2.dds', 'RC/parts.dds', 'RC/smoke_01.dds', 'SL_FIRE_01.DDS'):
    VERBATIM['Textures/PARTICLES/' + _t] = 'rc.ptex.' + _t

# models made from RC meshes: (mod path, RC mesh key, shorten?, texture name, inventory icon path, texture key)
MODELS = [
    ('MUSKET/MOD_MUSKET_01.chv', 'rc.musket_04_vdf', False, 'WP_SET_01_musket_004.dds', 'rc.tex.WP_SET_01_musket_004.dds'),
    ('MUSKET/MOD_MUSKET_02.chv', 'rc.musket_01_vdf', True, 'WP_SET_02_001.DDS', 'rc.tex.WP_SET_02_001.DDS'),
    ('MUSKET/MOD_MUSKET_03.chv', 'rc.musket_02_vdf', True, 'WP_SET_01_002.dds', 'rc.tex.WP_SET_01_002.dds'),
    ('MUSKET/MOD_MUSKET_04.chv', 'rc.musket_02_vdf', True, 'WP_SET_01_003.dds', 'rc.tex.WP_SET_01_003.dds'),
    ('PISTOL/MOD_PISTOL_01.chv', 'rc.pistol_01_vdf', False, 'WP_PISTOL_01.DDS', 'rc.tex.WP_PISTOL_01.DDS'),
    ('PISTOL/MOD_PISTOL_02.chv', 'rc.pistol_05_vdf', False, 'WP_PISTOL_05.dds', 'rc.tex.WP_PISTOL_05.dds'),
]
# inventory icons: (icon path under Textures/INV/MODELS/MOD/EQ/WEAPON/, model path, texture key)
ICONS = [
    ('MUSKET/MOD_MUSKET_01.dds', 'MUSKET/MOD_MUSKET_01.chv', 'rc.tex.WP_SET_01_musket_004.dds'),
    ('MUSKET/MOD_MUSKET_02.dds', 'MUSKET/MOD_MUSKET_02.chv', 'rc.tex.WP_SET_02_001.DDS'),
    ('MUSKET/MOD_MUSKET_03.dds', 'MUSKET/MOD_MUSKET_03.chv', 'rc.tex.WP_SET_01_002.dds'),
    ('MUSKET/MOD_MUSKET_04.dds', 'MUSKET/MOD_MUSKET_04.chv', 'rc.tex.WP_SET_01_003.dds'),
    ('PISTOL/MOD_PISTOL_01.dds', 'PISTOL/MOD_PISTOL_01.chv', 'rc.tex.WP_PISTOL_01.DDS'),
    ('PISTOL/MOD_PISTOL_02.dds', 'PISTOL/MOD_PISTOL_02.chv', 'rc.tex.WP_PISTOL_05.dds'),
    ('PISTOL/MOD_FLINTLOCK_01.dds', 'PISTOL/MOD_FLINTLOCK_01.vdf', 'rc.tex.WP_PISTOL_01.DDS'),
    ('PISTOL/MOD_FLINTLOCK_02.dds', 'PISTOL/MOD_FLINTLOCK_02.vdf', 'rc.tex.WP_PISTOL_05.dds'),
]


def _data(data_dir, name):
    return open(os.path.join(data_dir, name), 'rb').read()


def build(gf, data_dir, log=print, progress=lambda f: None):
    get = gf.get
    root = {}
    steps = 15
    step = [0]

    def done(msg):
        step[0] += 1
        log(msg)
        progress(step[0] / steps)

    log('Copying files from the games...')
    for path, key in VERBATIM.items():
        root[path] = get(key)
    done('  %d files copied' % len(VERBATIM))

    tmpl = get('tw2.crossbow_chv')
    W = 'Models/MOD/EQ/WEAPON/'
    for path, key, short, tex, _ in MODELS:
        mesh = get(key)
        if short:
            mesh = models.shorten_musket(mesh)
        root[W + path] = models.to_crossbow_chv(mesh, tmpl, tex)
    root['Models/MOD/EQ/MISSILE/MOD_MI_BULLET_01.vdf'] = models.bullet(get('tw2.arrow_vdf'), _data(data_dir, 'bullet_mesh.bin'))
    done('  weapon models made')

    for ip, mp, tk in ICONS:
        root['Textures/INV/MODELS/MOD/EQ/WEAPON/' + ip] = icon.render(root[W + mp], get(tk))
    done('  inventory icons drawn')

    root['Parameters/ZZ_RCMusket.par'] = par.make(get('tw2.par_base'), get('tw2.par_potff'))
    root['Parameters/MeshParams-RCMusket.dat'] = small.meshparams(get('tw2.meshparams'))
    root['Parameters/autoexecGameZZ_RCMusket.con'] = _data(data_dir, 'static/autoexecGameZZ_RCMusket.con')
    root['Language/GAME_DATA_RCMUSKET.lan'] = small.item_names()
    root['Language/GAME_DATA.lan'] = small.skill_names(get('tw2.game_data_lan'))
    done('  parameters and names')

    smt, act = hero_sm.make(get('tw2.hero_smt'), get('tw2.hero_act'), get('rc.hero_act'))
    root['Machines/hero.smt'] = smt
    root['ActionSets/HERO.act'] = hero_sm.flintlock_aim(act)
    musket_hero_act = root['ActionSets/HERO.act']
    # RC ship helm (was ZZ_RCSkonnert_5.wd): helm states on the hero, RC's wheel animation
    root['Machines/hero.smt'], root['ActionSets/HERO.act'] = ror.apply(root['Machines/hero.smt'], root['ActionSets/HERO.act'], get('rc.hero_act'))
    root['Models/MOD/RC/ANI_CREW_WHEEL.chm'] = ror.chm(get('rc.crew_wheel_chm'))
    done('  hero animations')

    # pirate musketeers (was ZZ_RCPirat_1.wd): RC_PIRAT_MUSKETT_01/_02, their musket and action set
    moc = {n: get('rc.musket_mocap.' + n) for n in ('MUSKET_SHOOT', 'MUSKET_TIGHTENED_1', 'MUSKET_SHOOT_1_R', 'N_MUSKET_WALK', 'N_MUSKET_RUN')}
    pir = pirat.make(root['Parameters/ZZ_RCMusket.par'], root['Language/GAME_DATA_RCMUSKET.lan'], get('tw2.par_u20'), get('tw2.human_act'),
                     musket_hero_act, get('rc.human_act'), get('tw2.sm_human_new'), moc)
    done('  pirates')

    # ship vendor, cannonballs and crew contracts (was ZZ_RCVendor_1.wd). NB: the hand-installed pack cloned the vendor NPC from
    # World Merge's TwoWorlds.par; here it comes from the game's own (same objects, NPC stats as the game's NPC_TRADER_01)
    vend = vendor.make(get('tw2.par_base'), pir['Language\\GAME_DATA_RCPIRAT.lan'], get('rc.cannonball_vdf'), get('rc.cannon_02_dds'),
                       get('rc.cannon_02_bump_dds'), get('rc.ship_icon_dds'), get('rc.boarding_dds'), data_dir)
    done('  ship vendor')

    # the schooner: RC textures copied as they are (was ZZ_RCSkonnert_2/_3.wd) and RC's hull damage layers (was _4)
    ship_tex = json.loads(_data(data_dir, 'ship_textures.json'))
    assert set(ship_tex) == set(SHIP_TEX_WDS)
    ship_tex = {w: [(n, get(k)) for n, k in lst] for w, lst in ship_tex.items()}
    skade_files = skade.make(get)
    done('  ship textures and damage layers')

    # the schooner itself (was ZZ_RCSkonnert_1.wd): model, physics, classes, lanterns, RC particles
    ship_files = skonnert.make(get, data_dir)
    done('  the schooner')
    # its crew (was ZZ_RCSkonnert_6.wd): 6 sailors, their animations, the rolling cannon model and its recoil
    crew_files = crew.make(get)
    anims = {n.split('ANI_')[-1][:-4]: b for n, b in crew_files if '\\ANI_KANON' in n}
    crew_files += crew.kanon(anims, skonnert.convert(get('rc.ship.CANNONS/CANNON_01.vdf')), skonnert.make.cannon_chv)
    done('  the crew')

    root['Particles/MOD/RC/musket_shot.prt'] = small.musket_shot_prt(get('rc.pistol_shoot_prt'), get('rc.musket_ball_prt'))
    patches = json.loads(_data(data_dir, 'crit_patches.json'))
    for name, runs in patches.items():
        if runs:
            root['Particles/MOD/RC/CRIT/%s.prt' % name] = small.patched(get('tw2.crit.' + name), runs)
    ic = small.broadside_icon(get('rc.dialogs_dds'))
    for v in small.SKILL_JOBS:
        root['Particles/MOD/Skills/%s/Skill_Broadside.prt' % v] = small.skill_prt(v, get('tw2.skill_poison.' + v))
    root.update(small.skill_textures(ic))
    # musket skills: Multi Arrow -> Powder Keg, Fire/Frozen Arrow -> Fire/Ice Bomb (icons; the exe redirects to them)
    dlg = get('rc.dialogs_dds')
    pk = small.powderkeg_icon(dlg, get('tw2.hero_skills_hd'))
    fire, ice = small.bomb_icons(dlg)
    for v in small.PK_JOBS:
        root['Particles/MOD/Skills/%s/Skill_PowderKeg.prt' % v] = small.powderkeg_prt(v, get('tw2.skill_multi.' + v))
        root['Particles/MOD/Skills/%s/Skill_FireBomb.prt' % v] = small.bomb_prt('FireBomb', v, get('tw2.skill_fire.' + v))
        root['Particles/MOD/Skills/%s/Skill_IceBomb.prt' % v] = small.bomb_prt('IceBomb', v, get('tw2.skill_frozen.' + v))
    root.update(small.powderkeg_textures(pk))
    root.update(small.bomb_textures('FireBomb', fire))
    root.update(small.bomb_textures('IceBomb', ice))
    done('  effects and skill icons')

    out = {}
    out['SOUNDDATA\\'] = None  # folder marker (not written)
    for fn, blob in sounds.make(get, log).items():
        out['SOUNDDATA\\' + fn] = blob
    out['RCMusket\\ready.wav'] = small.ogg_to_wav(get('rcsnd.TRIGGER_MUSKET_1'))
    out['RCMusket\\dry.wav'] = small.ogg_to_wav(get('rcsnd.DRY_SHOT_PISTOL_1'))
    out['RCMusket\\skip.ini'] = _data(data_dir, 'static/skip.ini')   # skip, kanoner, mannskap, handel, fiendeskip (runde 29f)
    out['RCMusket\\kanon.wav'] = small.ogg_to_wav(get('rcsnd.SHOT_CANNONS_1'))
    out['RCMusket\\skiplyd.bin'] = skiplyd.make(get)   # the exe's ship sound mixer (78 RC sounds)
    done('  ship sounds')
    del out['SOUNDDATA\\']
    done('  sounds')

    orig_exe = open(os.path.join(gf.tw2, 'TwoWorlds2_DX10.exe'), 'rb').read()
    out[EXE_NAME] = exepatch.apply(orig_exe, _data(data_dir, 'exe_patch.bin'))
    done('  game exe')

    stamp = time.strftime('build %Y-%m-%d %H:%M:%S\n').encode()
    root['RCMusket_build.txt'] = stamp + os.urandom(1500)
    files = sorted((p.replace('/', '\\'), b) for p, b in root.items())
    out[WD_PATH] = files   # packed by the installer straight to disk
    out[PIRAT_WD] = list(pir.items())   # own archive, as when installed by hand (own .par)
    out[VENDOR_WD] = vend
    out[SKADE_WD] = skade_files
    out[SHIP_WD] = ship_files
    out[CREW_WD] = crew_files
    out.update(ship_tex)
    done('  %d files for the mod archive' % len(files))
    return out
