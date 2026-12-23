"""Powder Keg data pack: skill icon files (Multi Arrow's prt re-pointed), the icon texture (RC barrels, gold look)
and GAME_DATA.lan with 'Multi Arrow / Powder Keg' (+ the existing 'Poison Arrow / Broadside')."""
import sys, hashlib
sys.path.insert(0, '/home/claude/tw2-expanded-world._')
from twx import wd
from twx.recipes import small
wd._TAB = open('/home/claude/wdkey.bin', 'rb').read()
sha = lambda b: hashlib.sha256(b).hexdigest()
res = []
def check(n, ok): res.append(ok); print('PASS' if ok else 'FAIL', n)
DLG = open('/home/claude/icons/rc2/x/Textures/PARTICLES/INTERFACE/DIALOGS.dds', 'rb').read()
LAN = open('/home/claude/src_base/lan/GAME_DATA.lan', 'rb').read()
check('RC DIALOGS.dds = installer source (3b2ac649...)', sha(DLG).startswith('3b2ac649d21e9613'))
check('GAME_DATA.lan = installer source (72218f42...)', sha(LAN).startswith('72218f4207cf7778'))
inst = wd.Archive('/mnt/user-data/uploads/E:--SteamLibrary--steamapps--common--Two Worlds II/WDFiles/Mods/ZZ_RCMusket.wd')
_new = {k: small.SKILL_NAMES.pop(k) for k in ('SkillMultiArrows', 'SkillFireArrow', 'SkillFrozenArrow')}; old = small.skill_names(LAN); small.SKILL_NAMES.update(_new)
check('recipe without the new names = installed GAME_DATA.lan (only the new name changes)', inst.read('Language\\GAME_DATA.lan') == old)
lan = small.skill_names(LAN)
from twx import lanfmt
names = dict(lanfmt.parse(lan)[1])
check('names: %r' % ([names[k] for k in ('SkillPoisonArrow', 'SkillMultiArrows', 'SkillFireArrow', 'SkillFrozenArrow')],), [names[k] for k in ('SkillPoisonArrow', 'SkillMultiArrows', 'SkillFireArrow', 'SkillFrozenArrow')] == ['Poison Arrow / Broadside', 'Multi Arrow / Powder Keg', 'Fire Arrow / Fire Bomb', 'Ice Arrow / Ice Bomb'])
files = [('Language\\GAME_DATA.lan', lan)]
for v in small.PK_JOBS:
    files.append(('Particles\\MOD\\Skills\\%s\\Skill_PowderKeg.prt' % v, small.powderkeg_prt(v, open('/home/claude/src_base/skill_prt/%s/Skill_MultiArrows.prt' % v, 'rb').read())))
HS = open('/home/claude/ab/keg/tw2_hero_hd.dds', 'rb').read()   # Update20.wd Textures\\Interface\\DIALOGS\\DLGHERO_SKILLS_HD.DDS
print('DLGHERO_SKILLS_HD.DDS', sha(HS)[:16])
icon = small.powderkeg_icon(DLG, HS); icon.save('/home/claude/ab/bomb/out/powderkeg_icon.png')
for k, b in small.powderkeg_textures(icon).items(): files.append((k.replace('/', '\\'), b))
fire, ice = small.bomb_icons(DLG); fire.save('/home/claude/ab/bomb/out/firebomb_icon.png'); ice.save('/home/claude/ab/bomb/out/icebomb_icon.png')
for name, arrow in (('FireBomb', 'FireArrow'), ('IceBomb', 'FrozenArrow')):
    for v in ('Small', 'Small_Inactive', 'Small_ActiveInactive', 'Dialog'):
        files.append(('Particles\\MOD\\Skills\\%s\\Skill_%s.prt' % (v, name), small.bomb_prt(name, v, open('/home/claude/src_base/skill_prt/%s/Skill_%s.prt' % (v, arrow), 'rb').read())))
    for k, b in small.bomb_textures(name, fire if name == 'FireBomb' else ice).items(): files.append((k.replace('/', '\\'), b))
OUT = '/home/claude/ab/bomb/out/ZZ_RCMusket_skills.wd'; wd.pack(files, OUT)
r = wd.Archive(OUT)
check('%d files read back identical' % len(files), sorted(r.names()) == sorted(n for n, _ in files) and all(r.read(n) == b for n, b in files))
print('wd', sha(open(OUT, 'rb').read()), OUT)
for n, b in files: print('  ', n, len(b))
print('ALL PASS (%d/%d)' % (sum(res), len(res)) if all(res) else 'SOME FAILED')
