"""Developer helper: where the sources that tools/make_sources.py does not list (ship, crew, pirates, vendor, helm, ship sounds)
lie in this workspace. local(key) -> bytes. Used by tests/make_fake_games.py to put them into the stand-in games.
Run directly to check every such source against the sha256 in data/sources.json."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from twx import wd

H = '/home/claude/'
U = '/mnt/user-data/uploads/E:--SteamLibrary--steamapps--common--Two Worlds II/WDFiles/Mods/'
_arch = {}


def _wd(p, name):
    if p not in _arch: _arch[p] = wd.Archive(p)
    return _arch[p].read(name)


def _ci(rot, rel):
    p = rot
    for d in rel.split('/'):
        p = os.path.join(p, [x for x in os.listdir(p) if x.lower() == d.lower()][0])
    return p


def local(k, path):
    rd = lambda p: open(p, 'rb').read()
    if k.startswith('rcsnd.skip.'):
        _, cue, f = path.split('\\'); return rd(H + 'skiprc/lyd/%s/%s' % (cue, f))
    if k.startswith('rc.ship.phx.'): return rd(H + 'rc/x_physic/' + path)
    if k.startswith('rc.ship.tex.'): return _wd(H + 'rc_ship_2a/tex_kjorbar_1.wd', path.replace('/', '\\'))
    if k.startswith('rc.ship.'): return rd(H + 'rc_ship_2a/u/rc/graphics.wd/' + path)
    if k.startswith('rc.shiptex.'):
        for n in (2, 3):
            a = U + 'ZZ_RCSkonnert_%d.wd' % n
            if wd.Archive(a).has(path): return _wd(a, path.replace('/', '\\'))
    if k.startswith('rc.skade.'): return rd(H + 'skiprc/' + path)
    if k.startswith('rc.crew.'): return rd(_ci(H + 'mannrc', path))
    if k.startswith('rc.prt.'):
        n = path.split('/', 1)[1]
        p = H + 'kanonrc/Particles/' + n
        return rd(p if os.path.exists(p) else H + 'skiprc/Particles/' + n)
    if k.startswith('rc.ptex.'):
        n = path.split('/', 2)[2]
        for b in ('skiprc', 'kanonrc'):
            p = H + b + '/Textures/PARTICLES/' + n
            if os.path.exists(p): return rd(p)
    if k.startswith('rc.musket_mocap.'): return rd(H + 'rcg/x/' + path)
    fixed = {'rc.crew_wheel_chm': H + 'mannrc/Models/SHIPS/CREW_WHEEL/ANI_CREW_WHEEL.chm',
             'tw2.par_u20': '/tmp/w_Update20/Parameters/TwoWorlds.par', 'tw2.human_act': '/tmp/w_Update20/ActionSets/HUMAN.act',
             'tw2.sm_human_new': '/tmp/w_Update13/Machines/SM_HUMAN_NEW.smt', 'rc.human_act': H + 'rc/x_update0/ActionSets/HUMAN.act',
             'rc.cannonball_vdf': H + 'kanonrc/Models/SHIPS/PARTS/CANNONBALL.vdf', 'rc.cannon_02_dds': '/tmp/CANNON_02.DDS',
             'rc.cannon_02_bump_dds': '/tmp/CANNON_02_BUMP.DDS', 'rc.ship_icon_dds': H + 'icons/rc2/x/Textures/PARTICLES/INTERFACE/ship_icon.dds',
             'rc.boarding_dds': H + 'icons/rc2/x/Textures/PARTICLES/INTERFACE/BOARDING.dds',
             'tw2.boat_chv': H + 'rc_ship_2a/u/tw2/DLC_PIRATES_PC.wd/Models/EQ/BOAT_01/EQ_BOAT_01.chv',
             'tw2.boat_phs': H + 'x/all_Physx/Models/EQ/Boat_01/EQ_BOAT_01.phs'}
    return rd(fixed[k])


def extras():
    ns = {}
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_sources.py')).read().split('def sha(p):')[0], ns)
    known = set(ns['TW']) | set(ns['RC']) | set(ns['SND'])
    F = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'sources.json')))['files']
    return {k: v for k, v in F.items() if k not in known}


if __name__ == '__main__':
    bad = 0; E = extras()
    for k, v in sorted(E.items()):
        try:
            b = local(k, v['path'])
        except Exception as e:
            print('MISSING', k, e); bad += 1; continue
        if hashlib.sha256(b).hexdigest() != v['sha256']: print('SHA', k); bad += 1
    print('%d extra sources, %d problems' % (len(E), bad))
