"""flint1: HUMAN_RC_PISTOL.act for flintlåspiraten. Tar muskettpiratens HUMAN_RC_MUSKET.act (tools/pirat/make_pirat.py, installert ZZ_RCPirat_1.wd)
og bytter muskettbevegelsene med spillerens flintlåsbevegelser (MOD\\MOCAP\\PISTOL_*.chm i ZZ_RCMusket.wd; samme lengder, fart og FRAMES som
STATE_MOD_Pistol* i HERO.act). Sidesteg (FIGHT7) og løp (N_MUSKET_RUN) beholdes."""
import re
def lag(musk, hero):
    HA = {m.group(1): m.group(0) for m in re.finditer(r'<ACTION stateNodeId="(STATE_MOD_Pistol\w+)".*?</ACTION>', hero, re.S)}
    fw = HA['STATE_MOD_PistolWalkFwd']; fhode = re.match(r'<ACTION [^>]*>', fw).group(0)
    fat = dict(re.findall(r'(\w+)="([^"]*)"', fhode)); frames = ''.join(re.findall(r'\s*<FRAMES? [^>]*/>', fw))
    fhot = re.findall(r'<HOTSPOT [^>]*/>', fw)
    def sett(h, **kw):
        for k, v in kw.items(): h = re.sub(r' %s="[^"]*"' % k, lambda _m, k=k, v=v: ' %s="%s"' % (k, v), h) if (' %s="' % k) in h else h.replace('>', ' %s="%s">' % (k, v), 1)
        return h
    def bytt(m):
        a = m.group(0); h = re.match(r'    <ACTION [^>]*>', a).group(0); fil = re.search(r'file="([^"]*)"', h).group(1).split('\\')[-1].upper(); body = a[len(h):]
        def brekk(b, f, t): return re.sub(r'<HOTSPOT from="[^"]*" to="[^"]*" type="HST_BREAKABLE"', '<HOTSPOT from="%.2f" to="%.2f" type="HST_BREAKABLE"' % (f, t), b, count=1)
        if fil in ('MUSKET_KLAR.CHM', 'MUSKET_TIGHTENED_1.CHM'):
            h = sett(h, file='MOD\\MOCAP\\PISTOL_IDLE.chm', length='150.00', **{'from': '0.00', 'to': '150.00'}); body = brekk(body, 0, 150)
        elif fil == 'MUSKET_SHOOT.CHM':      # flint2 (Rancor 31.12 01.29: «RC sin flintlock lade animasjon ... som en cooldown»): ladingen (Tighten) = RCs omlading, 105 bilder
            h = sett(h, file='MOD\\MOCAP\\PISTOL_RELOAD_1.chm', length='105.00', **{'from': '0.00', 'to': '105.00'}); body = brekk(body, 95, 105)
        elif fil == 'MUSKET_SHOOT_1_R.CHM':
            h = sett(h, file='MOD\\MOCAP\\PISTOL_SHOOT_RELOAD_1.chm', length='37.00', **{'from': '0.00', 'to': '37.00'}); body = brekk(body, 25, 37)
        elif fil == 'N_MUSKET_WALK.CHM':
            h = sett(h, file='MOD\\MOCAP\\PISTOL_WALK.chm', length=fat['length'], linearSpeedZ=fat['linearSpeedZ'], mask=fat['mask'], **{'from': '0.00', 'to': fat['length']})
            hot = fhot + ['<HOTSPOT from="0.00" to="%s" type="HST_BREAKABLE" />' % fat['length']] * max(0, 7 - len(fhot))
            body = re.sub(r'\s*<HOTSPOT [^>]*/>', '', body); body = re.sub(r'\s*<FRAMES? [^>]*/>', '', body)
            i = body.index('        <LINK') if '<LINK' in body else body.index('    </ACTION>')
            body = body[:i] + ''.join('        ' + x + '\n' for x in hot) + body[i:]
            j = body.index('    </ACTION>'); body = body[:j] + ''.join('        ' + x.strip() + '\n' for x in re.findall(r'<FRAMES? [^>]*/>', frames)) + body[j:]
        return h + body
    ut = re.sub(r'    <ACTION stateNodeId="[^"]*" file="MOD\\RC\\PIRAT\\(?!N_MUSKET_RUN)[^"]*".*?    </ACTION>\n', bytt, musk, flags=re.S)
    assert 'MUSKET_KLAR' not in ut and 'MUSKET_SHOOT' not in ut and 'TIGHTENED_1' not in ut and 'N_MUSKET_WALK' not in ut
    assert re.search(r'<SCRIPT [^>]*?textid="ACT_SET_HUMAN_GUARD"', ut)
    import xml.dom.minidom as X; X.parseString(ut.encode('latin1'))
    return ut
