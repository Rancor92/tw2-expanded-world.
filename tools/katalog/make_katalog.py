"""Plasseringskatalog (Rancor 29.12: «bygninger, docks, shops, gjerder»): utviklernes redigeringskatalog (EditorDef*.txt) blir
egne par-klasser PL_<modell> (kloner av MID-klassen katalogen oppgir, felt 2 = modellen) i Parameters\\ZZ_Placement.par,
og kategorier med engelske visningsnavn til skip.ini [plassering]/[katN] («KLASSE|Navn»).
usage: make_katalog.py <TwoWorlds.par> <PotFF.par> <ut.wd> <ut_katalog.ini>"""
import sys, os, re, copy, collections, ntpath
sys.path[:0] = [os.path.join(os.path.dirname(__file__), '..', '..'), '/home/claude']
from twx import wd, parfmt
import velg
PAR, PAR2, OUT, INI = sys.argv[1:5]; assert not os.path.exists(OUT)
rd = lambda p: open(p, 'rb').read()
base = parfmt.parse_full(rd(PAR)); dlc = parfmt.parse_full(rd(PAR2))
finnes = {o['name'].upper() for o in base['objs']} | {o['name'].upper() for o in dlc['objs']}
PL = {'barierki': 'Railings', 'barierka duza': 'Big railing', 'camp pomosty i schody': 'Walkways and stairs', 'dach i barierka': 'Roof and railing', 'wejscia': 'Entrance',
      'woods': 'Wood', 'domek z wnetrzem': 'Small house with interior', 'nowe drzwi do podmiany': 'Door', 'drzwi phx': 'Door', 'drzwi': 'Door', 'piach2': 'Sand 2', 'piach': 'Sand',
      'addon do maren': 'Addon', 'brama dla konia PHX': 'Horse gate', 'domek z kominkiem': 'House with chimney', 'dozownik': 'Dispenser', 'framuga': 'Door frame',
      'kij go wie': 'Thing', 'kij': 'Stick', 'kociolek': 'Pot', 'kociol': 'Cauldron', 'komin': 'Chimney', 'kotary': 'Curtains', 'magazyn': 'Warehouse', 'molo': 'Pier',
      'namiot gnoma': 'Gnome tent', 'nowy kominek': 'Fireplace', 'nowy namiot': 'Tent', 'posagi1': 'Statue', 'posagi2': 'Statue B', 'posagi3': 'Statue C', 'rzezby': 'Sculpture',
      'skrzynia ze skarbem': 'Treasure chest', 'stol wiezienie': 'Prison table', 'Stol do gry': 'Game table', 'stol': 'Table', 'szyba': 'Window pane',
      'wnetrza bez drzwi': 'Interior without door', 'worki': 'Sacks', 'zarna': 'Millstone', 'akademik +int': 'Dormitory', 'akademik drzwi': 'Dormitory door', 'belki': 'Beams',
      'kawalek dachu ?': 'Roof piece', 'kupka spalonych desek ?': 'Burnt planks', 'rozwalone domy': 'Ruined house', 'taras1': 'Terrace B', 'taras2': 'Terrace C', 'taras': 'Terrace',
      'wnetrze': 'Interior', 'cos co trzyma zagiel': 'Sail holder', 'drabina': 'Ladder', 'graty na stol': 'Table items', 'hamak PHS': 'Hammock', 'hustakwa': 'Swing',
      'kabestan': 'Capstan', 'krzeslo': 'Chair', 'zniszczona tratwa': 'Broken raft', 'czesc sarkofagu': 'Sarcophagus part', 'gargulec': 'Gargoyle', 'woz+sarkofag': 'Wagon with sarcophagus',
      'sarkofag': 'Sarcophagus', 'Spichlerz': 'Granary', 'balia': 'Tub', 'krosno': 'Loom', 'altanka': 'Gazebo', 'chodnik': 'Path', 'drzewka': 'Small trees', 'kolumna': 'Column',
      'lampiony': 'Lanterns', 'porecze': 'Railings', 'stragany': 'Market stall', 'ul': 'Beehive', 'papuga': 'Parrot', 'pakunek': 'Package', 'baldachim': 'Canopy',
      'fance2': 'Fence 2', 'demaged': 'Damaged', 'Ritch': 'Rich', 'Jevelery': 'Jewellery', 'megeguild int': 'Mages guild interior', 'megeguild': 'Mages guild', 'Crain': 'Crane',
      'Smth to sit2': 'Seat 2', 'Smth to sit': 'Seat', 'smth to sit': 'Seat', 'Breed': 'Bakery', 'wc': 'Toilet', 'rubble2': 'Rubble 2', 'wall2': 'Wall 2', 'tents': 'Tent', 'wagons': 'Wagon'}
def engelsk(n):
    n = re.sub(r'\s*\(x\d+\)|\s+x\d+\b|\s*\d+[xX]\b', '', n); n = n.replace('_sw', '').replace('_SW', '')
    for k in sorted(PL, key=len, reverse=True):
        n = re.sub(r'(?i)(?<![A-Za-z])' + re.escape(k) + r'(?![A-Za-z])', PL[k], n)
    n = re.sub(r'\s+', ' ', n).strip().replace('|', '/')
    n = n[:1].upper() + n[1:]
    return n[:40] or 'Object'
REKKE = ['Empty chests', 'Desert town houses rich', 'Desert town houses poor', 'Desert village houses', 'Swamp village houses', 'Swamp village houses 2', 'Oswaroth houses', 'Ashos houses',
         'New Ashos houses', 'Fishermans village', 'Pirate island addons', 'Ship and harbour', 'Old ship', 'Pirate camp', 'Pirate Ashos addons', 'Pirate desert addons',
         'Desert town walls', 'Oswaroth walls', 'Swamp walls', 'Farm ruins and walls', 'Desert addons', 'Swamp village addons', 'Oswaroth addons', 'Ashos addons', 'New Ashos addons',
         'Desert workshop', 'Swamp workshop', 'Desert tents', 'Desert camp', 'Bandit camp', 'Vidon camps', 'Tainted camp', 'Mine', 'Wells', 'Road signs', 'Desert temple', 'Mages guild',
         'Structures', 'Tainted castle', 'Castle blocks', 'Castle addons', 'Ruins', 'Oswaroth destroyed', 'Desert furniture', 'Swamp village furniture', 'Oswaroth furniture',
         'Ashos furniture', 'New Ashos furniture', 'Village furniture']
v = velg.valg(); assert set(v) <= set(REKKE), set(v) - set(REKKE)
TOM = 0x410412   # 30.12 (Rancor: «tom kiste vi kan fylle»): beholdere (felt 0 har typebitene 0x410412) får også en tom variant <KLASSE>_E med felt 26 (tilfeldig innhold) tomt, som spillets DROPPED_EQUIPMENT_CHEST
mal = {o['name']: o for o in base['objs']}
def hent(n, ny, over):
    p = base; o = copy.deepcopy(mal[n]); o['name'] = ny; nav = lambda x: None if x is None or x <= 0 else p['objs'][x]['name']
    o['vals'] = [over[i] if i in over else ('S', parfmt.pstr(p['pool'], x)) if t == 5 else ('R', nav(x)) if t == 4 else ('RA', [nav(y) for y in x]) if t == 11 and x is not None else x for i, (t, x) in enumerate(zip(o['types'], o['vals']))]
    o['reuse'] = 0; return o
nul = copy.deepcopy(mal['--NULL--']); nul['name'] = '--NULL--extPlacement'
objs = [nul]; brukt = {}; kat = collections.OrderedDict(); hoppet = collections.Counter(); tomme = []
# 30.12 (Rancor 00.48: «npc's og physic based objekts må være statiske inntil man har trykket 5»): forhåndsvisningen bruker en statisk
# klasse uten kollisjon (klon av MID_S_NOCLIP). Fysikk-props: samme modell. Personer: rustningsstativet fra borgen (Armour 1) som stedfortreder.
# Posten blir «KLASSE|Navn|FORHÅNDSVISNING»; exe-en lager den ekte klassen først når du trykker 5.
alle = {o['name'].upper(): (o, base) for o in base['objs']}; alle.update({o['name'].upper(): (o, dlc) for o in dlc['objs']})
PERSON_MODELL = 'I4\\ADDONS_06\\4_ADDONS_06_1.vdf'; pvs = {}
def forh(kl, mid=None, modell=None):
    k = kl.upper(); o, p = alle.get(k, (None, None))
    person = k in ('RC_SHIP_VENDOR', 'RC_GUN_DEALER') or (o is not None and o['nf'] == 53)
    fys = (mid or '').upper().startswith('MID_PHX') or k.startswith('PHX_') or (o is not None and o['vals'][0] == 0x10412)
    if not (person or fys): return None
    m = PERSON_MODELL if person else (modell or (parfmt.pstr(p['pool'], o['vals'][2]) if o is not None and o['types'][2] == 5 and o['vals'][2] not in (None, -1) else None))
    if not m: return None
    m = m.split(':')[0].split('&')[0]
    if not person and not m.lower().endswith('.vdf'): return None   # animerte modeller (.chv) kan ikke vises statisk
    if '[' in m: m = re.sub(r'\[(\d+)-\d+\]', r'\1', m)
    if m.upper() not in pvs:
        n = 'PV_%d' % (len(pvs) + 1); pvs[m.upper()] = n; objs.append(hent('MID_S_NOCLIP', n, {2: ('S', m)}))
    return pvs[m.upper()]
# kat2 (Rancor 30.12 22.54: «egne kategorier for lights og physic objects, traps»): alle fysikk-props (PHX_, uten opplærings-, effekt-,
# skred- og svømmevarianter) i én kategori; feller (TRAP_*, spillets egne) i én.
FYS = sorted({o['name'] for o in base['objs'] + dlc['objs'] if o['name'].startswith('PHX_') and o['nf'] in (9, 26, 33, 36)
              and not re.search(r'_TUT|_FX|AVALANCHE|SWIMITEMS|WATERPLANTS|_DLC$', o['name'])}, key=lambda n: (n.replace('PHX_', ''), n))
FELLER = [n for n in ['TRAP_%02d' % i for i in range(1, 11)] + ['TRAP_HOLD_%02d' % i for i in range(1, 11)] + ['TRAP_BOMB_%02d' % i for i in range(1, 11)] + ['TRAP_SPELL'] if n in finnes]
EKSTRA = [('Physics objects', FYS[:90]), ('Traps', FELLER),
          ('People and traders', ['RC_SHIP_VENDOR', 'RC_GUN_DEALER', 'SHOPKEEPER_01', 'SHOPKEEPER_02', 'SHOPKEEPER_03', 'SHOPKEEPER_04', 'SHOPKEEPER_05', 'SHOPKEEPER_06', 'SHOPKEEPER_07', 'CITIZEN_10_1', 'CITIZEN_F_10'])]
# 30.12 (Rancor: «vanlige butikktypene ... og en ny type som er firearm dealer»): butikkeierne får spillets butikktyper (navn ut fra pristypene i
# SP_-postene), og RC_GUN_DEALER (klon av NPC_TRADER_01 med RC-sjømannen) får ny butikktype 51 med skytevåpen (pristype 93) og kuler (94).
BUTIKK = [('SHOPKEEPER_01', 11, 'General trader'), ('SHOPKEEPER_02', 0, 'Blacksmith'), ('SHOPKEEPER_03', 9, 'Bowyer'), ('SHOPKEEPER_04', 6, 'Mage shop'),
          ('SHOPKEEPER_05', 12, 'Thief'), ('SHOPKEEPER_06', 14, 'Tailor'), ('SHOPKEEPER_07', 19, 'Music shop')]
GUNS = ['WP_BOW_01-WP_MUSKET_01:2', 'WP_BOW_01-WP_MUSKET_02:2', 'WP_BOW_01-WP_MUSKET_03:1', 'WP_BOW_01-WP_MUSKET_04:1', 'WP_DAGGER_36-WP_FLINTLOCK_01:2',
        'WP_DAGGER_36-WP_FLINTLOCK_02:1', 'WP_SABER_50-WP_DUELPISTOL_01:1', 'WP_SABER_50-WP_DUELPISTOL_03:1', 'WP_SABER_50-WP_DUELPISTOL_04:1',
        'WP_SABER_50-WP_DUELPISTOL_05:1', 'AR_QUIVER_36-AR_BULLETS_01:20']
objs.append(hent('NPC_TRADER_01', 'RC_GUN_DEALER', {1: ('R', 'RC_GUN_DEALER'), 2: ('S', 'MOD\\RC\\MANN_[1-12].chv')}))
for _n, _pt, _lo, _hi in (('SP_RC_GUN_01', 0, 0, 0), ('SP_RC_GUN_02', 93, 1, 3), ('SP_RC_GUN_03', 94, 10, 20)):
    objs.append(hent('SP_101', _n, {1: 51, 2: _pt, 3: 100, 4: 15 if _pt else 10, 5: _lo, 6: _hi}))
sptyper = collections.defaultdict(set)
for o in base['objs'] + dlc['objs']:
    if o['name'].startswith('SP_') and o['nf'] == 7 and o['vals'][2]: sptyper[o['vals'][1]].add(o['vals'][2])
varer_pt = collections.defaultdict(list)
for o in base['objs']:
    f = {77: 6, 51: 6, 50: 6, 52: 27}.get(o['nf'])
    if f is None or re.search(r'NPC|TUT|TEST|QUEST|QITEM|PLACEHOLDER|GOBLIN|ZOMBIE|SKELETON', o['name']): continue
    varer_pt[o['vals'][f]].append(o['name'])
def varer(typ):
    ut = []
    for pt in sorted(sptyper[typ]):
        for n in sorted(varer_pt.get(pt, []), key=lambda x: (len(x), x))[:2]: ut.append('%s:%d' % (n, 3 if pt in (24, 61) else 1))
    return ut[:60]
for k in REKKE:
    for e in v.get(k, []):
        if e.get('klasse'):
            kl = e['klasse'].upper()
            if kl not in finnes: hoppet['ukjent klasse'] += 1; continue
        else:
            mid = {x.upper(): x for x in mal}.get(e['mid'].upper())
            if mid is None: hoppet['ukjent MID ' + e['mid']] += 1; continue
            m = e['modell'].replace('/', '\\'); key = m.upper()
            if key in brukt: kl = brukt[key]
            else:
                kl = 'PL_' + re.sub(r'[^A-Z0-9_]', '_', ntpath.splitext(ntpath.basename(key))[0])[:28]
                while kl in finnes or kl in brukt.values(): kl += '_B'
                brukt[key] = kl; objs.append(hent(mid, kl, {2: ('S', m)}))
                if mal[mid]['vals'][0] & TOM == TOM:   # tom2: felt 6 = 0 og 27 = 20 (som DROPPED_EQUIPMENT_CHEST) gjorde kisten til en «pose» som ikke kan åpnes; tom3 beholder 6 (MARKER_CHEST) og 27, tømmer 26 og setter 30 = 0
                    objs.append(hent(mid, kl + '_E', {2: ('S', m), 26: None, 30: 0})); tomme.append([kl + '_E', engelsk(re.sub(r' \d+$', '', e['navn'])) + ' (empty)', None])
        kat.setdefault(k, []).append([kl, engelsk(re.sub(r' \d+$', '', e['navn'])), forh(kl, e.get('mid') and mid, e.get('modell'))])
kat = collections.OrderedDict([('Empty chests', tomme)] + list(kat.items()))
NAVN = {'RC_SHIP_VENDOR': 'Shipwright', 'RC_GUN_DEALER': 'Firearm dealer', 'CITIZEN_10_1': 'Citizen', 'CITIZEN_F_10': 'Citizen woman'}
NAVN.update({k: 'Shopkeeper (%s)' % n for k, _, n in BUTIKK})
# kat2: lys og ild = partikkelobjekter (.prt) som utviklerkatalogen legger under MID=MID_FIRE / MID_TORCH (bål, fakler, lamper); klon av MID-klassen
# med felt 2 = partikkelen. Pluss fysikklampen fra gruvene.
import editordef
lys = []; mid_ = 'MID_S'
for f in editordef.FILER:
    pth = editordef.kilde(f)
    if not os.path.exists(pth): continue
    for lin in open(pth, encoding='latin1').read().splitlines():
        t_ = lin.split('//')[0].strip(); m_ = re.match(r'MID\s*=\s*(\S+)', t_)
        if m_: mid_ = m_.group(1).upper(); continue
        if t_.startswith('group'): mid_ = 'MID_S'; continue
        m_ = re.match(r'(\S+?\.prt)(\s+"([^"]*)")?\s*$', t_, re.I)
        if m_ and mid_ in ('MID_FIRE', 'MID_TORCH'):
            for v_ in editordef.utvid(m_.group(1)):
                pr_ = v_.replace('/', '\\'); key = pr_.upper()
                if key in brukt or re.search(r'TELE|GOD_RAYS|PENTAGRAM|SMOKE|FOG|DUST|DICE|TEST|FORTRESS|MAP_EFFECT|WALL2|ZJAWA|MOTHS', key) or re.search(r'(?i)test|forteca', m_.group(3) or ''): continue
                kl = 'PL_' + re.sub(r'[^A-Z0-9_]', '_', ntpath.splitext(ntpath.basename(key))[0])[:28]
                while kl in finnes or kl in brukt.values(): kl += '_B'
                brukt[key] = kl; objs.append(hent(mid_, kl, {2: ('S', pr_)}))
                nv_ = (m_.group(3) or ntpath.splitext(ntpath.basename(pr_))[0]).replace('_', ' ').strip(); nv_ = re.sub(r'(?i)^fire n(\d)', r'Small fire \1', nv_); nv_ = re.sub(r'(?i)^mm fire n(\d)', r'Small fire bowl \1', nv_)
                nv_ = re.sub(r'([A-Za-z])(\d)', r'\1 \2', nv_).replace('Dun Lamp', 'Dungeon lamp').replace('blacksmith', 'Forge fire').replace('Blacksmith', 'Forge fire').replace('Fire mms', 'Fire bowl').replace('MM Fire', 'Fire bowl').replace('varn', '').title().strip()
                lys.append([kl, nv_[:40], None])
lys.append(['PHX_UG_LAMP', 'Mine lamp (physics)', forh('PHX_UG_LAMP')])
kat['Lights and fire'] = lys[:90]
# musk4 (31.12 01.00): Pirate archer bygger på BANDIT_05_V (spillets bueskytende banditt), ikke BANDIT_BOW (sivil, part 25).
# fiender1 (Rancor 30.12 22.54: «plassere fiender ... pirater, necris og scapulari ... justere level»): nivået ligger i felt 25 (nivå), 26 (HP),
# 27 og 28, som i spillets egne klasser følger 26 = 15·L² + 140, 27 = 26 // 30, 28 = 270 + 30·L. Hver fiende får varianter <EN_X>_L01 … _L60;
# posten «EN_X|Navn|PV|L» sier til exe-en at Numpad 9/3 velger nivå og at klassen er EN_X_Lnn. Pirater = spillets banditter med RC-sjømannen.
NIVAA = [1, 3, 5, 8, 10, 13, 15, 18, 20, 25, 30, 35, 40, 45, 50, 55, 60]
FIENDER = [('Enemies: Pirates', [('EN_PIRATE', 'BANDIT_01_V', 'Pirate', 'MOD\\RC\\MANN_[1-12].chv'), ('EN_PIRATE_SABER', 'BANDIT_01_V', 'Pirate (saber)', 'MOD\\RC\\MANN_[1-12].chv'),
                                 ('EN_PIRATE_ARCHER', 'BANDIT_05_V', 'Pirate archer', 'MOD\\RC\\MANN_[1-12].chv'),
                                 ('EN_PIRATE_MUSKET', 'BANDIT_05_V', 'Pirate (musket)', 'MOD\\RC\\MANN_[1-12].chv'),
                                 ('EN_PIRATE_FLINTLOCK', 'BANDIT_05_V', 'Pirate (flintlock)', 'MOD\\RC\\MANN_[1-12].chv'),
                                 ('EN_PIRATE_BOMBER', 'BANDIT_05_V', 'Pirate (bomber)', 'MOD\\RC\\MANN_[1-12].chv')]),
           ('Enemies: Necris', [('EN_NECRIS', 'SKELETON_02_01_V', 'Necris', None), ('EN_NECRIS_ARCHER', 'SKELETON_ARCHER_01_A', 'Necris archer', None),
                                ('EN_NECRIS_GRAND', 'SKELETON_04_01_A', 'Grand Necris', None), ('EN_NECRIS_DARK', 'SKELETON_06_A', 'Dark Necris', None),
                                ('EN_NECRIS_ARMOURED', 'SKELETON_02E', 'Armoured Necris', None)]),
           ('Enemies: Scapulari', [('EN_SCAPULARI_1', 'SEAGUY_05', 'Scapulari', None), ('EN_SCAPULARI_2', 'SEAGUY_02', 'Scapulari 2', None),
                                   ('EN_SCAPULARI_3', 'SEAGUY_03', 'Scapulari 3', None), ('EN_SCAPULARI_4', 'SEAGUY_04', 'Scapulari 4', None),
                                   ('EN_SCAPULARI_SHAMAN', 'SEAGUY_SH_02', 'Scapulari shaman', None)]),
           # vill1 (Rancor 31.12 01.15: «villagers ... folk som går rundt og er ikke fiender. vil ha pirater. ... angripe hvis de blir angripet»):
           # GUARDIAN_10 er i borgernes part 25, men har kampoppførsel (TM_GUARDIAN.smt, HUMAN_GUARD.act) og slår tilbake; CITIZEN_13 har ingen og flykter.
           ('People: Pirates', [('VP_PIRATE', 'GUARDIAN_10', 'Pirate villager', 'MOD\\RC\\MANN_[1-12].chv')])]
for kn, liste in FIENDER:
    poster = []
    for ny_, mal_, navn_, modell_ in liste:
        assert mal_ in mal, mal_
        for L in NIVAA:
            hp = 15 * L * L + 140; over = {25: L, 26: hp, 27: hp // 30, 28: 270 + 30 * L}
            if modell_: over[2] = ('S', modell_)
            if ny_ in ('EN_PIRATE_SABER', 'VP_PIRATE'):   # sabel1 (Rancor 23.20 «pirat med sabel»): felt 18 = våpen (høyre hånd), 20 = skjold; sabel etter nivå, uten skjold
                over[18] = ('R', 'WP_SABER_%d' % next(t for t in (15, 25, 35, 45, 50) if L <= t or t == 50)); over[20] = ('R', None)
            if ny_ == 'EN_PIRATE_FLINTLOCK':   # flint1 (Rancor 31.12 01.15: «flintlock fiendepirat ... samme flintlock animasjon som spiller ... samme struktur som archer og musket»)
                over.update({18: ('R', 'WP_EN_PIRATPISTOL'), 21: ('R', 'AR_QUIVER_36-AR_BULLETS_01'), 45: ('S', 'HUMAN_RC_PISTOL.act')})
            if ny_ == 'EN_PIRATE_BOMBER':   # bombe1 (Rancor 31.12 01.29: «kaste bomber ... kaste animasjon fra RC og BOMBE fra RC»)
                over.update({18: ('R', 'WP_EN_BOMBE'), 21: ('R', 'AR_EN_BOMBER'), 45: ('S', 'HUMAN_RC_BOMBE.act')})
            if ny_ == 'EN_PIRATE_MUSKET':   # musk1 (Rancor 31.12 00.32 «samme logikk som archer»): som RC_PIRAT_MUSKETT_01 (tools/pirat/make_pirat.py), men nivå etter formelen
                over.update({18: ('R', 'WP_EN_PIRATMUSKETT'), 21: ('R', 'AR_QUIVER_36-AR_BULLETS_01'), 45: ('S', 'HUMAN_RC_MUSKET.act')})   # musk4: felt 1 (BANDIT) og part 20 beholdes fra BANDIT_05_V; BANDIT_BOW (part 25, CITIZEN_13) er sivil og roper HELP
            objs.append(hent(mal_, '%s_L%02d' % (ny_, L), over))
        poster.append([ny_, navn_, forh(mal_), 'L'])
    kat[kn] = poster
for k, l in EKSTRA:
    kat[k] = [[c, NAVN.get(c, c.replace('PHX_', '').replace('TRAP_HOLD_', 'Hold trap ').replace('TRAP_BOMB_', 'Bomb trap ').replace('TRAP_', 'Trap ').replace('_', ' ').capitalize()), forh(c)] for c in l]
def bygg_par(objs, guid):
    lok = {q['name']: i for i, q in enumerate(objs)}; hale = []; pool = bytearray(b'\0')
    def s_(x):
        if x is None: return -1
        b = x.encode('latin1') + b'\0'; i = pool.find(b)
        if i >= 0 and (i == 0 or pool[i - 1] == 0): return i
        i = len(pool); pool.extend(b); return i
    def r_(n):
        if n is None: return 0
        if n in lok: return lok[n]
        if n not in hale: hale.append(n)
        return len(objs) + hale.index(n)
    for o in objs[1:]: o['vals'] = [(s_(x[1]) if x[0] == 'S' else r_(x[1]) if x[0] == 'R' else [r_(y) for y in x[1]]) if isinstance(x, tuple) else x for x in o['vals']]
    par = parfmt.build(dict(h=(0, 1), guid=guid, pool=bytes(pool), counts=(len(objs), len(objs), 0), objs=objs, tail=hale, tailz=0))
    chk = parfmt.parse_full(par); assert parfmt.build(chk) == par
    return par, hale
# musk2 (Rancor 31.12 00.51: «pirat med muskett hadde ikke noe våpen»): muskettpiratene viser til klasser i ZZ_RCMusket.wd og ZZ_RCPirat_1.wd, som lastes
# etter ZZ_Placement_1.wd; da ble våpenet borte. De legges derfor i ZZ_RCPirat_2.wd ved siden av OUT, som lastes etter begge.
RCP = ('EN_PIRATE_MUSKET_', 'EN_PIRATE_FLINTLOCK_', 'EN_PIRATE_BOMBER_')   # flint1: flintlåspiraten viser også til mod-klasser og hører hjemme her
mobj = [o for o in objs if o['name'].startswith(RCP)]; objs = [o for o in objs if not o['name'].startswith(RCP)]
par, hale = bygg_par(objs, b"PLACEMT\x08tw2mod1\x00")
print('klasser', len(objs) - 1, 'referanser utenfor', hale, 'hoppet', dict(hoppet))
wd.pack([('Parameters\\ZZ_Placement.par', par)], OUT)
# musk3 (Rancor 31.12 00.56: «han oppfører seg som en villager og har ikke våpen»): filelog.txt viste at spillet ikke leser par-filene alfabetisk;
# ZZ_PlacementMusket.par kom før ZZ_RCPirat.par, så WP_RC_PIRATMUSKETT fantes ikke ennå. Musketten kopieres derfor inn i samme par som WP_EN_PIRATMUSKETT
# (fra den installerte ZZ_RCPirat_1.wd, kilder/). Den viser bare til SNDSET_WP_MUSKET (ZZ_RCMusket.par, lest først) og spillets egne klasser.
import lanfmt
kp = wd.Archive(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kilder', 'ZZ_RCPirat_1_installert.wd'))
rcp = parfmt.parse_full(kp.read('Parameters\\ZZ_RCPirat.par'))
def hent_fra(p, n, ny):
    o = copy.deepcopy([x for x in p['objs'] if x['name'] == n][0]); o['name'] = ny; no_ = len(p['objs'])
    nav = lambda x: None if x is None or x <= 0 else p['objs'][x]['name'] if x < no_ else p['tail'][x - no_]
    o['vals'] = [('S', parfmt.pstr(p['pool'], x)) if t == 5 else ('R', nav(x)) if t == 4 else ('RA', [nav(y) for y in x]) if t == 11 and x is not None else x for t, x in zip(o['types'], o['vals'])]
    o['reuse'] = 0; return o
mvaapen = hent_fra(rcp, 'WP_RC_PIRATMUSKETT', 'WP_EN_PIRATMUSKETT')
# flint1: pistolen er spillets bue-pistol fra ZZ_RCMusket.par (lest først), med skaden musketten fikk i make_pirat.py (56/57 = 100, 29 = 8)
km = wd.Archive(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kilder', 'ZZ_RCMusket_installert.wd'))
rcm = parfmt.parse_full(km.read('Parameters\\ZZ_RCMusket.par'))
pvaapen = hent_fra(rcm, 'WP_BOW_01-WP_PISTOL_01', 'WP_EN_PIRATPISTOL')
for i_, v_ in ((56, 100), (57, 100), (29, 8)): pvaapen['vals'][i_] = v_
pvaapen['vals'][4] = ('R', 'SNDSET_WP_FLINTLOCK')   # flintlåslyden (ZZ_RCMusket.par) i stedet for muskettlyden
# bombe1: usynlig bue-våpen (pistolmodellen klemt til ett punkt, tools/bombe/kilder/TOM_VAAPEN.chv) med bueskytterlyd; «pilene» er RCs granat (GRENADE_01)
# som flyr som MIS_STONE og eksploderer som bombefella MIS_TRAP_BOMB_01 (felt 20 = 40, 28 = 50, 34 = EXP_TRAP_BOMB_01; 10/11 = 75/55 som fella).
BK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bombe', 'kilder')
bvaapen = copy.deepcopy(pvaapen); bvaapen['name'] = 'WP_EN_BOMBE'
bvaapen['vals'][2] = ('S', 'MOD\\RC\\BOMBE\\TOM_VAAPEN.chv?DLC\\EQ\\WEAPON\\CROSSBOW\\DLC_ANI_CROSSBOW_01.chm'); bvaapen['vals'][4] = hent('WP_BOW_04', 'x', {})['vals'][4]
bpil = hent_fra(rcm, 'AR_QUIVER_36-AR_BULLETS_01', 'AR_EN_BOMBER'); bpil['vals'][39] = ('R', 'MIS_EN_BOMBE')
# bombe3 (Rancor 31.12 01.43: «han sprenger med engang han spawner inn»): felt 20 (bombefellene 40-100 etter nivå) er trolig utløsningsradiusen,
# og kasteren står inni den. Bygger nå på MIS_ENT_02 (PotFF-entens kastede stein: 18 = 1088, 27 = 5000, 28 = 30, ingen 20), med granaten og bombeeksplosjonen.
# MIS_ENT_02 ligger i PotFF-parameterne, som leses ETTER ZZ_PlacementMusket.par: verdiene kopieres, og referansene til PotFF-klasser (lyd, treffeffekt) byttes.
bmis = hent_fra(parfmt.parse_full(open(PAR2, 'rb').read()), 'MIS_ENT_02', 'MIS_EN_BOMBE')
for i_, v_ in ((2, ('S', 'EQ\\WEAPONS\\GRENADE_01\\WP_GRENADE_01_1.vdf')), (4, ('R', 'SNDSET_MIS_STONE')), (10, 75), (11, 55), (34, ('RA', ['EXP_TRAP_BOMB_01']))): bmis['vals'][i_] = v_
import bombeact
bact = bombeact.lag(kp.read('ActionSets\\HUMAN_RC_MUSKET.act').decode('latin1').replace('\r\n', '\n'))
rdb = lambda *x: open(os.path.join(BK, *x), 'rb').read()
BFILER = [('ActionSets\\HUMAN_RC_BOMBE.act', bact.replace('\n', '\r\n').encode('latin1')), ('Models\\MOD\\RC\\BOMBE\\TOM_VAAPEN.chv', rdb('TOM_VAAPEN.chv'))] + \
    [('Models\\MOD\\RC\\BOMBE\\' + n, rdb('Models', 'MOCAP', 'RAVENSCRY', 'THROW', n)) for n in ('THROW_IDLE.chm', 'ENEMY_BOMB_1.chm', 'ENEMY_BOMB_1_TIGHTENED.chm')] + \
    [('Models\\EQ\\WEAPONS\\GRENADE_01\\' + n, rdb('Models', 'EQ', 'WEAPONS', 'GRENADE_01', n)) for n in ('WP_GRENADE_01.mtr', 'WP_GRENADE_01_1.vdf')] + \
    [('Textures\\' + n, rdb('Textures', n)) for n in ('WP_GRENADE_01.dds', 'WP_GRENADE_01_bump.dds')]
import pistolact
pact = pistolact.lag(kp.read('ActionSets\\HUMAN_RC_MUSKET.act').decode('latin1').replace('\r\n', '\n'), km.read('ActionSets\\HERO.act').decode('latin1').replace('\r\n', '\n'))
mnul = copy.deepcopy(nul); mnul['name'] = '--NULL--extPlacementMusket'
# rek1 (Rancor 31.12 01.47-01.49: kameraet hopper når kuler/bomber treffer, ikke ved sabel): felt 65 (struct +0x94..0x97) er exe-ens merke for spillerens
# musket/flintlås (rekylbyte +0x97 = kamerarekyl via 0x468f20, bit 8 = skyt med en gang). Fiendevåpnene arvet det; nullstilles, så de blir vanlige buer.
for w_ in (mvaapen, pvaapen, bvaapen): w_['vals'][65] = 0
mpar, mhale = bygg_par([mnul, mvaapen, pvaapen, bvaapen, bpil, bmis] + mobj, b"PLMUSKT\x08tw2mod1\x00")
assert 'WP_RC_PIRATMUSKETT' not in mhale, mhale
lver, _, lhal = lanfmt.parse(kp.read('Language\\GAME_DATA_RCPIRAT.lan'))
mlan = lanfmt.build(lver, [('WP_EN_PIRATMUSKETT', 'Pirate Musket'), ('WP_EN_PIRATPISTOL', 'Pirate Flintlock'), ('WP_EN_BOMBE', 'Pirate Bombs')] + [(o['name'], 'Pirate Gunman' if 'FLINTLOCK' in o['name'] else 'Pirate Bomber' if 'BOMBER' in o['name'] else 'Pirate Musketeer') for o in mobj], lhal)
MOUT = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'ZZ_RCPirat_2.wd')
print('muskett', len(mobj), 'referanser utenfor', mhale, '->', MOUT)
wd.pack([('Parameters\\ZZ_PlacementMusket.par', mpar), ('Language\\GAME_DATA_EWPIRAT.lan', mlan), ('ActionSets\\HUMAN_RC_PISTOL.act', pact.replace('\n', '\r\n').encode('latin1')),
         *BFILER,
         ('Models\\MOD\\MOCAP\\PISTOL_RELOAD_1.chm', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kilder', 'PISTOL_RELOAD_1.chm'), 'rb').read())], MOUT)   # flint2: RCs omlading
for k, l in kat.items():   # like navn i en kategori nummereres 1, 2, 3 ...
    c = collections.Counter(x[1] for x in l); i = collections.Counter()
    for x in l:
        if c[x[1]] > 1 and len(x) < 4:
            i[x[1]] += 1; b_ = x[1][:-8] if x[1].endswith(' (empty)') else x[1]; x[1] = '%s %d' % (b_, i[x[1]]) + (' (empty)' if b_ != x[1] else '')
    kat[k] = ['|'.join([x[0], x[1]] + ([x[2] or x[0]] + list(x[3:]) if len(x) > 3 else ([x[2]] if x[2] else []))) for x in l]   # fiender1: 4. felt L (nivå)
# kategorier: høyst 99 per kategori (exe-en), deles i 1/2 ...
L = []; n = 0
for k, l in kat.items():
    deler = [l[i:i + 90] for i in range(0, len(l), 90)]
    for j, d in enumerate(deler):
        n += 1; nm = k if len(deler) == 1 else '%s %d' % (k, j + 1)
        L += ['[kat%d]' % n, 'navn=' + nm, 'antall=%d' % len(d)] + ['%d=%s' % (i, x) for i, x in enumerate(d, 1)] + ['']
B = [('RC_GUN_DEALER', 51, GUNS)] + [(k, t, varer(t)) for k, t, _ in BUTIKK]
L += ['[butikker]', '; Handlere (30.12): klasse, butikktype (spillets; 51 = våpenhandler) og varer KLASSE:antall. Lages av make_katalog.py.', 'antall=%d' % len(B), '']
for j, (k, t, vl) in enumerate(B, 1):
    L += ['[butikk%d]' % j, 'klasse=' + k, 'type=%d' % t, 'antall=%d' % len(vl)] + ['%d=%s' % (i, x) for i, x in enumerate(vl, 1)] + ['']
    print('butikk', k, t, len(vl))
open(INI, 'w', encoding='utf-8', newline='\r\n').write('\n'.join(L))
print('kategorier', n, 'poster', sum(len(l) for l in kat.values()))
