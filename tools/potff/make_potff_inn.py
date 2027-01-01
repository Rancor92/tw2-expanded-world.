"""potff2 (Rancor 31.12: «føre inn PotFF. På samme måte som worldmerge ... quests, npc'er, item, vendors, interior levels»).
Én verden i PotFF-kampanjen (slik WorldMerge 1.4a av youngneil1 gjør det): PotFFs CAMPAIGN_CONFIG_1.txt får hovedspillets kartgrupper 1-6 ved siden av
PotFFs 7-12 (plasseringene i verdenskartet er WorldMerges; flerspillerkartene 13-24 og WorldMerges egne quester/steder er ikke med), start i Vakhmaar
(1_F08_1), og egne quest-filer Quests\\EW_WORLD.* = hovedspillet (Update13 / Update_lan) + PotFF (TWII_DLC_SP1), slått sammen uten endringer.
Hovedkampanjens egne filer røres ikke. usage: make_potff_inn.py <ut.wd>"""
import sys, os, re, struct
H = os.path.dirname(os.path.abspath(__file__)); K = lambda *x: os.path.join(H, 'kilder', *x)
sys.path[:0] = [os.path.join(H, '..', '..'), H]
from twx import wd
import lanfmt, dlgfmt
NAVN = 'EW_WORLD'
# --- kampanjeoppsett
c = open(K('CAMPAIGN_CONFIG_1_PotFF.txt'), 'rb').read().decode('latin1')
nl = '\r\n' if '\r\n' in c else '\n'; c = c.replace('\r\n', '\n')
def bytt(a, b):
    global c; assert c.count(a) == 1, a; c = c.replace(a, b)
bytt('CampaignWorldColsCnt = 7\n', 'CampaignWorldColsCnt = 26\n'); bytt('CampaignWorldRowsCnt = 6\n', 'CampaignWorldRowsCnt = 50\n')
bytt('Horizont = Levels\\horizontDLC1.hor\n', '//Horizont = Levels\\horizontDLC1.hor\n'); bytt('StartLevel = 12_A01\n', 'StartLevel = 1_F08_1\n')
bytt('Map_Sea = Levels\\Map_SeaDLC1.lnd\n', '//Map_Sea = Levels\\Map_SeaDLC1.lnd\n'); bytt('CampaignChapter = 6 -1\n', 'CampaignChapter = 0 -1\n')
gml = re.findall(r'(?m)^Map = .*\n', c); assert len(gml) == 6, gml
KART = ['Map = 0 7 14 10', 'Map = 1 8 10 10', 'Map = 2 9 10 10', 'Map = 3 10 10 10', 'Map = 4 11 10 10', 'Map = 5 12 10 10',
        'Map = 0 1 13 14', 'Map = 0 2 20 20', 'Map = 0 3 13 21', 'Map = 0 4 15 25', 'Map = 0 5 22 12', 'Map = 0 6 17 25',
        # Saint Lucia (RC 3_B02..3_C03 som 30_A01..30_B02, tavernaen 30_A01_2), øst for Antaloor (Rancor 01.01)
        'Map = 0 30 23 19',
        # sl2-diagnose: samme bynivå også som gruppe 13, langt vest i havet (2,2). Fjernes når registreringen er forstått.
        'Map = 0 13 2 2']
i = c.index(gml[0]); j = c.index(gml[-1]) + len(gml[-1]); c = c[:i] + '\n'.join(KART) + '\n' + c[j:]
for x in ('dat', 'qtx', 'lan'): bytt('%s = Quests\\TWII_DLC_SP1.%s\n' % (x, x), '%s = Quests\\%s.%s\n' % (x, NAVN, x))
# potff4: hovedkampanjens eget oppsett, som ellers ligger fast i Scripts\Campaigns\TwoWorlds2Campaign.eco (Update13):
# kartskriptene (Vakhmaar-starten, Dar Pha, vakter, mellomsekvenser) og tutorial-øya 1_E03/1_F03 (WorldMerge brukte den gamle 1_E02/1_F02).
bytt('CampaignScriptAttrib = WorldMapMaxZoomoutLevelsWidth 3\n', 'CampaignScriptAttrib = WorldMapMaxZoomoutLevelsWidth 13\n')
bytt('CampaignScriptAttrib = WorldMapMaxZoomoutLevelsHeight 2\n', 'CampaignScriptAttrib = WorldMapMaxZoomoutLevelsHeight 12\n')
HOVED = ['missionscript = %s Scripts\\Campaigns\\Missions\\Mission%s.eco' % (n, n) for n in
         ('1_F03', '1_F08_1', '3_A03_2', '3_b03_1', '5_A01', '5_A01_1', '6_A01_2', '6_B01', '6_B01_2', '6_B02')]
HOVED += ['DisableUseDynamicTeleports = 1_E03', 'DisableUseDynamicTeleports = 1_F03', 'LocationMask = 1_E03 0x00000004', 'LocationMask = 1_F03 0x00000004']
bytt('DisableUseDynamicTeleports = 12_A01\n', 'DisableUseDynamicTeleports = 12_A01\n// --- hovedspillet (Expanded World)\n' + '\n'.join(HOVED) + '\n')
cfg = c.replace('\n', nl).encode('latin1')
# --- quest-liste (.qtx): GUILD-linjene samlet øverst, så hovedspillet, så PotFF
def linjer(f): b = open(f, 'rb').read(); return b.decode('latin1').replace('\r\n', '\n').rstrip('\n').split('\n')
qm, qp = linjer(K('TwoWorldsII_Update13.qtx')), linjer(K('TWII_DLC_SP1.qtx'))
gm = [l for l in qm if l.startswith('GUILD ')]; gp = [l for l in qp if l.startswith('GUILD ')]
assert not set(l.split()[1] for l in gm) & set(l.split()[1] for l in gp)
def ider(q): return {tuple(l.split()[:2]) for l in q if l.split()[:1] and l.split()[0] in ('QUEST', 'NPC', 'LOCATION')}
# Q_586 finnes i begge (hovedspillet Update13: snakk med NPC_1303; PotFF: teleport til 8_A1_1, ingen viser til den i .qtx/.dat). PotFFs får nytt
# nummer Q_5861, som WorldMerge gjør.
assert sum(1 for l in qm if l.split()[:1] == ['QUEST'] and l.split()[1] in ('Q_5861',)) == 0
qp = [('QUEST Q_5861' + l[len('QUEST Q_586'):]) if l.startswith('QUEST Q_586 ') else l for l in qp]
assert not ider(qm) & ider(qp), 'id-kollisjon: %s' % sorted(ider(qm) & ider(qp))
# potff5: spillet leser fila i bolker: GUILD, så alle NPC/LOCATION, så alle QUEST (slik hovedspillet, PotFF og WorldMerge har den).
# En NPC-linje etter questene (potff2-4: PotFFs NPC-er etter hovedspillets quester) krasjet spillet rett etter .qtx.
def deler(q):
    q = [l for l in q if not l.startswith('GUILD ')]
    i = next(k for k, l in enumerate(q) if l.startswith('QUEST '))
    assert not any(l.startswith(('NPC ', 'LOCATION ')) for l in q[i:]), 'NPC/LOCATION etter questene'
    return q[:i], q[i:]
nm_q, qq_m = deler(qm); np_q, qq_p = deler(qp)
# potff6: veien til PotFF (Rancor 31.12): teleporteren ved Kanger Bay (7_C01, MARKER_TELEPORT_GLOBAL_START 2, der PotFF slipper helten
# etter innledningen) er åpen og synlig på kartet fra start. Første gang helten kommer dit (FC GO 1 7_C1 = landingsmerket fra Q_6504),
# tas PotFFs egen Q_617 (HERO_TELEPORT til 12_A1), og der starter PotFF av seg selv (Q_6505 FIND_PLACE 12_A1). Skjult quest (som Q_1).
EW_Q = ['QUEST Q_99001 0 10 (null) 0 False False',
        '  FC GO 1 7_C1 0 0 False',
        '  ACTION TELEPORT_SHOW TAKE 0 MARKER_TELEPORT_GLOBAL_START 7_C1 2',
        '  ACTION ENABLE_TELEPORT TAKE 0 MARKER_TELEPORT_GLOBAL_START 7_C1 2',
        '  AOQ TAKE SOLVE Q_617 0',
        'END']
assert not any(l.startswith('QUEST Q_99001 ') for l in qm + qp)
qtx = ('\r\n'.join(gm + gp + nm_q + np_q + qq_m + qq_p + EW_Q) + '\r\n').encode('latin1')
# --- dialoger (.dat), se dlgfmt.py: hovedspillets dialoger, så PotFFs. PotFFs gestetabell (slutten av fila) viser til dialogene med
# indeks; den flyttes med hovedspillets antall (potff3: i potff2 pekte den på hovedspillets dialoger).
dm, dp = dlgfmt.parse(open(K('TwoWorldsII_Update13.dat'), 'rb').read()), dlgfmt.parse(open(K('TWII_DLC_SP1.dat'), 'rb').read())
assert dm['gest'] is None
nm_, np_ = len(dm['dlgs']), len(dp['dlgs'])
dat = dlgfmt.build(dlgfmt.merge(dm, dp)); chk = dlgfmt.parse(dat)
assert len(chk['gest']) == len(dp['gest']) and all(x[0] == y[0] + nm_ and x[1:] == y[1:] for x, y in zip(chk['gest'], dp['gest']))
assert all(chk['dlgs'][nm_ + i] == g for i, g in enumerate(dp['dlgs']))
# --- tekst (.lan)
vm, im, hm = lanfmt.parse(open(K('TwoWorldsII_Update_lan.lan'), 'rb').read()); vp, ip, hp = lanfmt.parse(open(K('TWII_DLC_SP1.lan'), 'rb').read())
km = dict(im); assert vm == vp; ekstra = [(k, v) for k, v in ip if k not in km]; assert all(km[k] == v for k, v in ip if k in km)
lan = lanfmt.build(vm, im + ekstra, hm)
wd.pack([('Parameters\\CAMPAIGN_CONFIG_1.txt', cfg), ('Quests\\%s.qtx' % NAVN, qtx), ('Quests\\%s.dat' % NAVN, dat), ('Quests\\%s.lan' % NAVN, lan)], sys.argv[1])
print(sys.argv[1], os.path.getsize(sys.argv[1]), 'dialoger', nm_, '+', np_, 'tekster', len(im), '+', len(ekstra), 'qtx-linjer', qtx.count(b'\r\n'))
