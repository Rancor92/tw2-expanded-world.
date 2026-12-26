"""ZZ_RCSkonnert_5.wd: RCs rormann-animasjon på helten, bare på RC-skip (exe-en setter variabelen res1 = 1 der, se fiende.c c_tick).
Fem nye tilstander SM_STATE_MOD_RCShip*: rett fram, snu/holde babord, snu/holde styrbord. res1: 1 rett fram, 2 babord, 3 styrbord. TW2-båter bruker TW2s egne tilstander som før.
usage: make_ror.py <installert ZZ_RCMusket.wd> <RCs HERO.act> <ANI_CREW_WHEEL.chm> <ut.wd>   (uten chm: '-' = bare kontroll)"""
import sys, os, re
sys.path.insert(0, '/home/claude/twx'); from twx import wd
IN, RC, CHM, OUT = sys.argv[1:5]; a = wd.Archive(IN); N = {n.lower(): n for n in a.names()}
smt = a.read(N['machines\\hero.smt']).decode('latin1'); act = a.read(N['actionsets\\hero.act']).decode('latin1'); nl = '\r\n' if '\r\n' in smt else '\n'
assert 'res1' not in smt and 'RCShip' not in smt, 'opptatt'
def en(t, g, ny):
    assert t.count(g) == 1, (t.count(g), g); return t.replace(g, ny)
L = lambda s, d, e, p: '    <LINK srcTextId="%s" destTextId="%s">%s        <TRANSITION expr="%s" pri="%d" />%s    </LINK>%s' % (s, d, nl, e, p, nl, nl)
# deler av ANI_CREW_WHEEL (målt med skjelettet): 0-198 rett fram (løkke, avvik 0,04), 246-328 snur til babord, 328-492 holder, 574-656 snur til styrbord, 672-861 holder
R0, VB, HB, VS, HS = ['SM_STATE_MOD_RCShip' + x for x in ('Helm', 'TurnPort', 'HoldPort', 'TurnStarboard', 'HoldStarboard')]
D = [(R0, 'RC Ship Helm', 0, 198, 1), (VB, 'RC Ship Helm Turn Port', 246, 328, 0), (HB, 'RC Ship Helm Hold Port', 328, 492, 1), (VS, 'RC Ship Helm Turn Starboard', 574, 656, 0), (HS, 'RC Ship Helm Hold Starboard', 672, 861, 1)]
ids = {int(x) for x in re.findall(r'<STATE id="(\d+)"', smt)}; ledig = [i for i in range(max(ids) - 1, 0, -1) if i not in ids][:5]; print('tilstander', ledig, 'høyeste i bruk', max(ids))
st = re.search(r'    <STATE id="71" textid="SM_STATE_BoatIdle"[^\r\n]*\r?\n', smt).group()
smt = en(smt, st, st + ''.join('    <STATE id="%d" textid="%s" name="%s" group="GROUP_BOAT" />%s' % (i, d[0], d[1], nl) for i, d in zip(ledig, D)))
RETT, BAB, STY = 'res1&gt;0.5 and res1&lt;1.5', 'res1&gt;1.5 and res1&lt;2.5', 'res1&gt;2.5'
nye = ''.join(L(x, R0, 'td and onboat and res1&gt;0.5', 12) for x in ('SM_STATE_Idle', 'SM_STATE_SwimmingWalk', 'SM_STATE_SwimmingRun', 'SM_STATE_SwimmingIdle', 'SM_STATE_BoatIdle')) + L('SM_STATE_BoatSit', R0, 'res1&gt;0.5', 12)
for x in (R0, VB, HB, VS, HS):
    nye += L(x, 'SM_STATE_Idle', 'td and not(onboat)', 19) + L(x, 'SM_STATE_BoatIdle', 'td and onboat and res1&lt;0.5', 15)
    if x != R0: nye += L(x, R0, 'td and onboat and ' + RETT, 12)
    if x not in (VB, HB): nye += L(x, VB, 'td and onboat and ' + BAB, 13)
    if x not in (VS, HS): nye += L(x, VS, 'td and onboat and ' + STY, 13)
nye += L(VB, HB, 'pf', 0) + L(VS, HS, 'pf', 0)
# runde 11: på RC-skip skal han ikke innom TW2s sittestilling (exe-en melder res1 = 1 når han er nær skipet)
n_ = smt.count('expr="td and onboat" pri="9"'); assert n_ == 4, n_; smt = smt.replace('expr="td and onboat" pri="9"', 'expr="td and onboat and res1&lt;0.5" pri="9"')
ank = '    <LINK srcTextId="SM_STATE_Idle" destTextId="SM_STATE_BoatSit">'; smt = en(smt, ank, nye + ank)
rc = open(RC, 'rb').read().decode('latin1'); m = re.search(r'<ACTION stateNodeId="SM_STATE_ShipIdle"([^>]*)>', rc).group(1); ln = re.search(r'length="([\d.]+)"', m).group(1); assert ln == '861.00'
FRA = {R0: ['SM_STATE_Idle', 'SM_STATE_BoatSit', 'SM_STATE_BoatIdle', 'SM_STATE_SwimmingIdle', 'SM_STATE_SwimmingWalk', 'SM_STATE_SwimmingRun', VB, HB, VS, HS], VB: [R0, VS, HS], VS: [R0, VB, HB], HB: [VB], HS: [VS]}
ny = ''
for n_, _, a0, a1, lk in D:
    ny += nl.join(['    <ACTION stateNodeId="%s" file="MOD\\RC\\ANI_CREW_WHEEL.chm" date="2013-08-08 16:46:56" length="%.2f" from="%.2f" to="%.2f" start="%.2f"%s changeOrient="AACO_NEVER" linkedVelOrient="1" Layer3Vis="1">' % (n_, 861, a0, a1, -a0 * 100 / 7, ' loop="1"' if lk else ''),
        '        <VELOCITYMUL min="1.00" threshold="0.40" max="1.00" />', '        <HOTSPOT from="%.2f" to="%.2f" type="HST_BREAKABLE" />' % (a0, a1)]
        + ['        <LINK srcTextId="%s"%s fadeIn="%.2f" />' % (x, ' startFrame="%.2f"' % a0 if a0 else '', 2 if x in (VB, VS) and n_ in (HB, HS) else 6 if n_ == R0 and x not in (VB, HB, VS, HS) else 14) for x in FRA[n_]] + ['    </ACTION>', ''])
ga = '    <ACTION stateNodeId="SM_STATE_BoatIdle"'; act = en(act, ga, ny + ga)
for maal in ('SM_STATE_Idle', 'SM_STATE_BoatIdle'):          # overtoning tilbake hører hjemme i målets ACTION
    k = re.search(r'    <ACTION stateNodeId="%s"[^>]*>\r?\n(?:(?!    </ACTION>).*\r?\n)*?(?=        <LINK )' % maal, act).group(); act = en(act, k, k + ''.join('        <LINK srcTextId="%s" fadeIn="8.00" />%s' % (x[0], nl) for x in D))
import xml.dom.minidom as x; x.parseString(smt.encode('latin1')); x.parseString(act.encode('latin1')); print('XML gyldig')
if CHM == '-': sys.exit()
def flytt(b, dx=5.7, dy=1.4, dz=-14.5):       # runde 11: (-1,4; 1,4; 2,7) + (7,1; 0; -17,2), målt på skjermbilde 26.12 (skjelettet tilpasset skipets mål). TW2s egen båtanimasjon har avstanden bak til roret i seg, RCs har den ikke
                                                     # RCs rormann står i rattets origo (0; -175,3; 34,9), TW2s helt i (-1,4; -178; 33,5): hoftene flyttes (chm: +x venstre, +y opp, +z fram)
    import struct
    from twx.tree import load, dump
    mg, r = load(b); n = [0]
    def w(x):
        for i in x:
            if i[0] != 'N': continue
            nm = [p[3] for p in i[2] if p[0] == 'P' and p[2] == b'Name']
            if nm and nm[0].split(b'\0')[0] == b'Hips':
                for c in i[2]:
                    for p in (c[2] if c[0] == 'N' and c[1] == 0xffffff01 else []):
                        if p[2] == b'FramedataTRN':
                            q = bytearray(p[3])
                            for o in range(0, len(q), 20): x_, y_, z_ = struct.unpack_from('<3f', q, o + 4); struct.pack_into('<3f', q, o + 4, x_ + dx, y_ + dy, z_ + dz)
                            p[3] = bytes(q); n[0] += 1
            w(i[2])
    w(r); assert n[0] == 1; return dump(mg, r)
wd.pack([('Machines\\hero.smt', smt.encode('latin1')), ('ActionSets\\HERO.act', act.encode('latin1')), ('Models\\MOD\\RC\\ANI_CREW_WHEEL.chm', flytt(open(CHM, 'rb').read()))], OUT); print(OUT, os.path.getsize(OUT))
