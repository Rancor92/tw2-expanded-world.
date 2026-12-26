"""ZZ_RCSkonnert_5.wd: RCs rormann-animasjon på helten, bare på RC-skip (exe-en setter variabelen res1 = 1 der, se fiende.c c_tick).
Ny tilstand SM_STATE_MOD_RCShipHelm (tilsvarer RCs SM_STATE_ShipIdle; ledig id innenfor området som er i bruk). TW2-båter bruker TW2s egne tilstander som før.
usage: make_ror.py <installert ZZ_RCMusket.wd> <RCs HERO.act> <ANI_CREW_WHEEL.chm> <ut.wd>   (uten chm: '-' = bare kontroll)"""
import sys, os, re
sys.path.insert(0, '/home/claude/twx'); from twx import wd
IN, RC, CHM, OUT = sys.argv[1:5]; a = wd.Archive(IN); N = {n.lower(): n for n in a.names()}
smt = a.read(N['machines\\hero.smt']).decode('latin1'); act = a.read(N['actionsets\\hero.act']).decode('latin1'); nl = '\r\n' if '\r\n' in smt else '\n'
S = 'SM_STATE_MOD_RCShipHelm'; assert 'res1' not in smt and S not in smt, 'opptatt'
ids = {int(x) for x in re.findall(r'<STATE id="(\d+)"', smt)}; ID = max(i for i in range(1, max(ids)) if i not in ids); print('tilstand', ID, '(ledig, under høyeste i bruk', max(ids), ')')
def en(t, g, ny):
    assert t.count(g) == 1, (t.count(g), g); return t.replace(g, ny)
L = lambda s, d, e, p: '    <LINK srcTextId="%s" destTextId="%s">%s        <TRANSITION expr="%s" pri="%d" />%s    </LINK>%s' % (s, d, nl, e, p, nl, nl)
st = re.search(r'    <STATE id="71" textid="SM_STATE_BoatIdle"[^\r\n]*\r?\n', smt).group()
smt = en(smt, st, st + '    <STATE id="%d" textid="%s" name="Idle At RC Ship Helm" group="GROUP_BOAT" />%s' % (ID, S, nl))
ank = '    <LINK srcTextId="SM_STATE_Idle" destTextId="SM_STATE_BoatSit">'
nye = ''.join(L(s, S, 'td and onboat and res1&gt;0.5', 12) for s in ('SM_STATE_Idle', 'SM_STATE_SwimmingWalk', 'SM_STATE_SwimmingRun', 'SM_STATE_SwimmingIdle')) + L('SM_STATE_BoatSit', S, 'res1&gt;0.5', 12) + L('SM_STATE_BoatIdle', S, 'td and res1&gt;0.5', 12) \
    + L(S, 'SM_STATE_Idle', 'td and not(onboat)', 9) + L(S, 'SM_STATE_BoatIdle', 'td and onboat and res1&lt;0.5', 5)
smt = en(smt, ank, nye + ank)
rc = open(RC, 'rb').read().decode('latin1'); m = re.search(r'<ACTION stateNodeId="SM_STATE_ShipIdle"([^>]*)>', rc).group(1); ln = re.search(r'length="([\d.]+)"', m).group(1)
ny = nl.join(['    <ACTION stateNodeId="%s" file="MOD\\RC\\ANI_CREW_WHEEL.chm" date="2013-08-08 16:46:56" length="%s" from="0.00" to="%s" start="-0.00" loop="1" changeOrient="AACO_NEVER" linkedVelOrient="1" Layer3Vis="1">' % (S, ln, ln),
    '        <VELOCITYMUL min="1.00" threshold="0.40" max="1.00" />', '        <HOTSPOT from="0.00" to="%s" type="HST_BREAKABLE" />' % ln]
    + ['        <LINK srcTextId="%s" fadeIn="%s" />' % x for x in (('SM_STATE_Idle', '6.00'), ('SM_STATE_BoatSit', '6.00'), ('SM_STATE_BoatIdle', '6.00'), ('SM_STATE_SwimmingIdle', '6.00'), ('SM_STATE_SwimmingWalk', '6.00'), ('SM_STATE_SwimmingRun', '6.00'))] + ['    </ACTION>', ''])
ga = '    <ACTION stateNodeId="SM_STATE_BoatIdle"'; act = en(act, ga, ny + ga)
# overtoningen TILBAKE til Idle/BoatIdle hører hjemme i målets ACTION
for maal in ('SM_STATE_Idle', 'SM_STATE_BoatIdle'):
    k = re.search(r'    <ACTION stateNodeId="%s"[^>]*>\r?\n(?:(?!    </ACTION>).*\r?\n)*?(?=        <LINK )' % maal, act).group(); act = en(act, k, k + '        <LINK srcTextId="%s" fadeIn="6.00" />%s' % (S, nl))
import xml.dom.minidom as x; x.parseString(smt.encode('latin1')); x.parseString(act.encode('latin1')); print('XML gyldig')
if CHM == '-': sys.exit()
wd.pack([('Machines\\hero.smt', smt.encode('latin1')), ('ActionSets\\HERO.act', act.encode('latin1')), ('Models\\MOD\\RC\\ANI_CREW_WHEEL.chm', open(CHM, 'rb').read())], OUT); print(OUT, os.path.getsize(OUT))
