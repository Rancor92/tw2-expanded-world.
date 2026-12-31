"""bombe1: HUMAN_RC_BOMBE.act for bombepiraten. Tar muskettpiratens HUMAN_RC_MUSKET.act og beholder bare hvile/lade/sikte/kaste/blokk for Fight5/Fight7
med RCs bombekast (HUMAN_BOMB.act: Tighten = ENEMY_BOMB_1 0-18, Tightened = ENEMY_BOMB_1_TIGHTENED, Shoot = ENEMY_BOMB_1 18-95 med HSA_SHOOT ved 51).
TW2 slipper prosjektilet når Shoot starter (ingen HSA_SHOOT i TW2s HUMAN.act), så Shoot = 44-95. Gange, løp, sidesteg og bevæpning tas bort og arves
fra spillets HUMAN.act (baseFilename)."""
import re
M = 'MOD\\RC\\BOMBE\\'
def lag(musk):
    def sett(h, **kw):
        for k, v in kw.items(): h = re.sub(r' %s="[^"]*"' % k, lambda _m, k=k, v=v: ' %s="%s"' % (k, v), h) if (' %s="' % k) in h else h.replace('>', ' %s="%s">' % (k, v), 1)
        return h
    def hot(body, rader):
        body = re.sub(r'\s*<HOTSPOT [^>]*/>', '', body); i = body.index('        <LINK') if '<LINK' in body else body.index('    </ACTION>')
        return body[:i] + ''.join('        %s\n' % r for r in rader) + body[i:]
    BR = '<HOTSPOT from="%.2f" to="%.2f" type="HST_BREAKABLE" />'
    def bytt(m):
        a = m.group(0); st = m.group(1); h = re.match(r'    <ACTION [^>]*>', a).group(0); body = a[len(h):]
        f = lambda s: '    <ACTION stateNodeId="%s"' % st in a and st.endswith(s)
        if re.fullmatch(r'SM_STATE_Fight[57]Idle|STATE_Block[57]', st):
            return sett(h, file=M + 'THROW_IDLE.chm', length='150.00', **{'from': '0.00', 'to': '150.00'}) + hot(body, [BR % (0, 150)])
        if re.fullmatch(r'SM_STATE_Fight[57]Tighten', st):
            return sett(h, file=M + 'ENEMY_BOMB_1.chm', length='95.00', **{'from': '0.00', 'to': '18.00'}) + hot(body, [BR % (8, 18), '<HOTSPOT from="3.00" to="5.00" type="HST_ACTION" bone="RightHand2" />'])
        if re.fullmatch(r'SM_STATE_Fight[57]Tightened', st):
            return sett(h, file=M + 'ENEMY_BOMB_1_TIGHTENED.chm', length='60.00', **{'from': '0.00', 'to': '60.00'}) + hot(body, [BR % (0, 60)])
        if re.fullmatch(r'SM_STATE_Fight[57]Shoot', st):
            # bombe3 (Rancor 01.45: «skikkelig delay på kaste animasjon og at bomben kommer»): prosjektilet kom ved slutten av Shoot (brytbar-punktet),
            # ikke ved starten. Shoot = 28-55 med brytbar 51-55, så slippet faller på RCs HSA_SHOOT (bilde 51).
            # rek1: våpenet var i exe-ens «skyt med en gang»-modus (felt 65 bit 8), som ga forsinkelsen. Som vanlig bue slippes prosjektilet når Shoot starter:
            # Shoot = 48-95 (rett før RCs slipp ved 51), brytbar 82,5-95.
            return sett(h, file=M + 'ENEMY_BOMB_1.chm', length='95.00', **{'from': '48.00', 'to': '95.00'}) + hot(body, [BR % (82.5, 95)])
        return ''
    ut = re.sub(r'    <ACTION stateNodeId="([^"]*)".*?    </ACTION>\n', bytt, musk, flags=re.S)
    n = len(re.findall(r'<ACTION ', ut)); assert n == 10, n
    assert 'MUSKET' not in ut and 'FIGHT7' not in ut and re.search(r'<SCRIPT [^>]*?textid="ACT_SET_HUMAN_GUARD"', ut)
    import xml.dom.minidom as X; X.parseString(ut.encode('latin1'))
    return ut
