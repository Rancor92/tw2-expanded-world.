"""Dev tool (run on the build machine, not shipped): writes data/sources.json, the list of every file the installer
takes from the user's games, with its path inside the game's archives and its SHA-256 (only hashes, no content).
The local copies listed here are extracts of the developer's own installs."""
import json, hashlib, os, sys

H = '/home/claude/'
RCG = H + 'rcg/x/'
TW = {
    'tw2.par_base':      ('Parameters/TwoWorlds.par',                      H + 'x/all_Startup/Parameters/TwoWorlds.par'),
    'tw2.par_potff':     ('Parameters/TwoWorldsDLC_PotFF.par',             H + 'dlc/x/Parameters/TwoWorldsDLC_PotFF.par'),
    'tw2.meshparams':    ('Parameters/MeshParams-DLC1.dat',                H + 'dlc/x/Parameters/MeshParams-DLC1.dat'),
    'tw2.hero_smt':      ('Machines/hero.smt',                             H + 'src_base/hero.smt'),
    'tw2.hero_act':      ('ActionSets/HERO.act',                           H + 'src_base/HERO.act'),
    'tw2.game_data_lan': ('Language/GAME_DATA.lan',                        H + 'src_base/lan/GAME_DATA.lan'),
    'tw2.crossbow_chv':  ('Models/DLC/EQ/WEAPON/CROSSBOW/DLC_CROSSBOW_01_1.chv', H + 'mt/Models/DLC/EQ/WEAPON/CROSSBOW/DLC_CROSSBOW_01_1.chv'),
    'tw2.arrow_vdf':     ('Models/DLC/EQ/MISSILE/DLC_MI_ARROW_01.vdf',     H + 'src_base/DLC_MI_ARROW_01.vdf'),
}
for v in ('Small', 'Small_Inactive', 'Small_ActiveInactive', 'Dialog'):
    TW['tw2.skill_poison.' + v] = ('Particles/Interface/Skills/%s/Skill_PoisonArrow.prt' % v, H + 'src_base/skill_prt/%s/Skill_PoisonArrow.prt' % v)
    for k, n in (('multi', 'MultiArrows'), ('fire', 'FireArrow'), ('frozen', 'FrozenArrow')):
        TW['tw2.skill_%s.%s' % (k, v)] = ('Particles/Interface/Skills/%s/Skill_%s.prt' % (v, n), H + 'src_base/skill_prt/%s/Skill_%s.prt' % (v, n))
# Powder Keg icon: TW2's own Multi Arrow icon cell (HD hero skills sheet, Update20.wd)
TW['tw2.hero_skills_hd'] = ('Textures/Interface/DIALOGS/DLGHERO_SKILLS_HD.DDS', H + 'ab/keg/tw2_hero_hd.dds')
for c in ('Blood-Critical1', 'Blood-Critical2', 'Blood-Green-Critical', 'Bones-Critical', 'Crystal-Critical', 'HitGhost-Critical'):
    TW['tw2.crit.' + c] = ('Particles/TT/FX-Hit/%s.prt' % c, H + 'g3/x_Graphics_utdrag/Particles/TT/FX-Hit/%s.prt' % c)

RC = {
    'rc.musket_01_vdf': ('Models/EQ/WEAPONS/MUSKET/WP_MUSKET_01.vdf', RCG + 'Models/EQ/WEAPONS/MUSKET/WP_MUSKET_01.vdf'),
    'rc.musket_04_vdf': ('Models/EQ/WEAPONS/MUSKET/WP_MUSKET_04.vdf', RCG + 'Models/EQ/WEAPONS/MUSKET/WP_MUSKET_04.vdf'),
    'rc.musket_02_vdf': ('Models/EQ/WEAPONS/MUSKET/WP_MUSKET_02.vdf', RCG + 'Models/EQ/WEAPONS/MUSKET/WP_MUSKET_02.vdf'),
    'rc.pistol_01_vdf': ('Models/EQ/WEAPONS/PISTOL/WP_PISTOL_01_1.vdf', RCG + 'Models/EQ/WEAPONS/PISTOL/WP_PISTOL_01_1.vdf'),
    'rc.pistol_05_vdf': ('Models/EQ/WEAPONS/PISTOL_05/WP_PISTOL_05_1.vdf', RCG + 'Models/EQ/WEAPONS/PISTOL_05/WP_PISTOL_05_1.vdf'),
    'rc.pistol_shoot_prt': ('Particles/Weapons/pistol_shoot.prt', RCG + 'Particles/Weapons/pistol_shoot.prt'),
    'rc.musket_ball_prt':  ('Particles/Weapons/musket_ball.prt', RCG + 'Particles/Weapons/musket_ball.prt'),
    'rc.bullet_inv_dds':   ('Textures/Inv/MODELS/EQ/WEAPONS/PISTOL/WP_BULLET_01.dds', RCG + 'Textures/Inv/MODELS/EQ/WEAPONS/PISTOL/WP_BULLET_01.dds'),
    'rc.dialogs_dds':      ('Textures/PARTICLES/INTERFACE/DIALOGS.dds', H + 'src_base/rc_DIALOGS.dds'),
    'rc.hero_act':         ('ActionSets/HERO.act', H + 'rc/x_update0/ActionSets/HERO.act'),
}
for m in ('PISTOL_IDLE', 'PISTOL_SHOOT_RELOAD_1', 'PISTOL_WALK', 'PISTOL_WALK_RIGHT'):
    RC['rc.mocap.' + m] = ('Models/MOCAP/RAVENSCRY/PISTOL/%s.chm' % m, RCG + 'Models/MOCAP/RAVENSCRY/PISTOL/%s.chm' % m)
for t, loc in (('WP_PISTOL_01.DDS', RCG), ('WP_PISTOL_05.dds', RCG), ('WP_SET_01_musket_004.dds', RCG),
               ('WP_SET_01_002.dds', H + 'g5/x/'), ('WP_SET_01_003.dds', H + 'g5/x/'), ('WP_SET_02_001.DDS', H + 'g5/x/')):
    RC['rc.tex.' + t] = ('Textures/' + t, loc + 'Textures/' + t)
for t in ('RC/EX4.DDS', 'RC/ZNISZCZENIA.DDS', 'RC/heavy_smoke_new2.dds', 'RC/parts.dds', 'RC/smoke_01.dds', 'SL_FIRE_01.DDS'):
    RC['rc.ptex.' + t] = ('Textures/PARTICLES/' + t, H + 'g4/x/Textures/PARTICLES/' + t)

SND = {}
for cue, n in (('SHOT_PISTOL', 6), ('KNOK_LOAD_MUSKET', 7), ('SHOT_CANNONS', 12), ('TRIGGER_MUSKET', 1), ('DRY_SHOT_PISTOL', 1)):
    base = H + ('rcsnd2/' if cue in ('SHOT_PISTOL', 'SHOT_CANNONS', 'DRY_SHOT_PISTOL') else 'rcsnd/')
    for k in range(1, n + 1):
        SND['rcsnd.%s_%d' % (cue, k)] = ('\\%s\\%s_%d.OGG' % (cue, cue, k), base + '%s/%s_%d.OGG' % (cue, cue, k))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


out = {'key': {'exe': 'TwoWorlds2_DX10.exe', 'offset': 9195400,
               'sha256': hashlib.sha256(open(H + 'wdkey.bin', 'rb').read()).hexdigest()},
       'tw2_exe': {'name': 'TwoWorlds2_DX10.exe', 'sha256': sha(H + 'exe/tw2.exe')},
       'files': {}}
for game, table in (('tw2', TW), ('rc', RC), ('rcsnd', SND)):
    for k, (path, local) in table.items():
        if not os.path.exists(local):
            sys.exit('missing local copy for %s: %s' % (k, local))
        out['files'][k] = {'game': game, 'path': path, 'sha256': sha(local), 'size': os.path.getsize(local)}
# The PotFF crossbow is only used as a skeleton/template (its mesh is replaced), and no copy straight from the
# user's DLC_PIRATES_PC.wd has been checked yet: any version found in that archive is accepted.
out['files']['tw2.crossbow_chv'].update(sha256=None, archive='DLC_PIRATES_PC.wd')
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'sources.json'), 'w'), indent=1, sort_keys=True)
print(len(out['files']), 'sources')
