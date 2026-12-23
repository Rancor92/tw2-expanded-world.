"""Recipe: hero state machine + action set for the dagger-slot flintlock.
Reads TW2's Machines\\hero.smt and ActionSets\\HERO.act, writes modded copies.
- With a flintlock in the dagger slot (exe sets var 'lie'=1) the sneak key enters
  STATE_MOD_PistolArmed (RC pistol idle) instead of crouching.
- attack in that state -> STATE_MOD_PistolShoot (RC shoot+cock); the exe fires one
  shot from slot 9 when the hero enters that state.
make(hero.smt, HERO.act, RC HERO.act) -> (smt, act) bytes"""
import re
ENC='latin1'


def _txt(b):
    return b.decode(ENC).replace('\r\n', '\n').replace('\r', '\n')


def _bin(s):
    return s.replace('\n', '\r\n').encode(ENC)


def make(smt, act_src, rc_act):
    ENC='latin1'
    t=_txt(smt)
    ARM,SHOOT,RELOAD='STATE_MOD_PistolArmed','STATE_MOD_PistolShoot','STATE_MOD_PistolReload'
    WALKS=['STATE_MOD_PistolWalkFwd','STATE_MOD_PistolWalkBack','STATE_MOD_PistolWalkLeft','STATE_MOD_PistolWalkRight']
    WALK_IDS=[797,798,801,794]   # free ids below ~805: the engine ignores higher ids for these hooks
    RC_WALKS=['STATE_Pistol_Walk_Forward','STATE_Pistol_Walk_Back','STATE_Pistol_Walk_Left','STATE_Pistol_Walk_Right']
    WALK_GROUPS=['GROUP_STRIKE_MOVE','GROUP_STRIKE_MOVE','GROUP_STRIKE_STRAFE','GROUP_STRIKE_STRAFE']   # like TW2's crossbow aiming walk
    RC_ACT=rc_act   # RC ActionSets\\HERO.act: walk actions (with root-motion FRAMES) are copied from it
    ARM_GROUP='GROUP_STRIKE_MOVE'   # like the crossbow aiming stance (Fight7Tightened): movement input stays on
    # 1. states (crouch groups: the engine shows the dagger-slot item in the hand there;
    #    the shot is a crouch strike so the engine consumes the attack input)
    anchor='    <STATE id="32" textid="SM_STATE_CrouchIdle"'
    assert t.count(anchor)==1
    t=t.replace(anchor,f'    <STATE id="799" textid="{ARM}" name="Pistol Armed" group="{ARM_GROUP}" />\n'
                       f'    <STATE id="800" textid="{SHOOT}" name="Pistol Shoot" group="GROUP_CROUCH_STRIKE" />\n'
    +''.join(f'    <STATE id="{WALK_IDS[i]}" textid="{w}" name="Pistol walk {i}" group="{g}" />\n' for i,(w,g) in enumerate(zip(WALKS,WALK_GROUPS)))+anchor)
    # 2. normal sneak entries only without a flintlock
    entries=[('SM_STATE_Idle','SM_STATE_CrouchIdle'),('SM_STATE_Walk','SM_STATE_CrouchRun'),('SM_STATE_Run','SM_STATE_CrouchRun'),
             ('SM_STATE_RunStop','SM_STATE_CrouchIdle'),('STATE_FastRunStop','SM_STATE_CrouchIdle')]
    for s,d in entries:
        pat=re.compile(r'(<LINK srcTextId="%s" destTextId="%s">\s*<TRANSITION expr=")([^"]*)(")'%(s,d))
        t,n=pat.subn(lambda m:m.group(1)+m.group(2).rstrip()+' and lie&lt;0.5'+m.group(3),t); assert n==1,(s,d,n)
    # 3. new links
    def link(s,d,expr,pri): return f'    <LINK srcTextId="{s}" destTextId="{d}">\n        <TRANSITION expr="{expr}" pri="{pri}" />\n    </LINK>\n'
    new=''
    new+=link('SM_STATE_Idle',ARM,'td and sneak and lie&gt;0.5',6)
    new+=link('SM_STATE_Walk',ARM,'pf and sneak and lie&gt;0.5',9)
    new+=link('SM_STATE_Run',ARM,'pf and sneak and lie&gt;0.5',1)
    new+=link('SM_STATE_RunStop',ARM,'td and sneak and lie&gt;0.5',9)
    new+=link('STATE_FastRunStop',ARM,'td and sneak and lie&gt;0.5',9)
    new+=link(ARM,SHOOT,'td and attack',1)   # no gate here: during the cooldown the shot state is a dry fire (click, no bullet; exe) and leaves at once (lie<2)
    new+=link(ARM,'SM_STATE_Idle','td and (sneak==0 or lie&lt;0.5)',2)
    # the cooldown between shots is a timer in the exe (no reload animation: it breaks the fight)
    new+=link(SHOOT,ARM,'(pe or pf or lie&lt;2) and sneak and lie&gt;0.5',1)   # lie<2: dry fire during the cooldown -> straight back
    new+=link(SHOOT,'SM_STATE_Idle','(pe or pf) and (sneak==0 or lie&lt;0.5)',2)
    # walking while aiming: transitions like TW2's crossbow aiming walk (Fight7Tightened_Walk*)
    FWD,BACK,LEFT,RIGHT=WALKS
    cond={FWD:'vl&gt;0.3 and abs(vlx/vl)&lt;0.7 and vly&gt;0.3',BACK:'vl&gt;0.3 and abs(vlx/vl)&lt;0.7 and vly&lt;-0.3',
          LEFT:'vl&gt;0.3 and abs(vly/vl)&lt;0.71 and vlx&lt;-0.3',RIGHT:'vl&gt;0.3 and abs(vly/vl)&lt;0.71 and vlx&gt;0.3'}
    pri={FWD:2,BACK:0,LEFT:1,RIGHT:1}
    for w in WALKS: new+=link(ARM,w,'td and '+cond[w],pri[w])
    for w in WALKS:
        new+=link(w,SHOOT,'td and attack',9)
        new+=link(w,'SM_STATE_Idle','td and (sneak==0 or lie&lt;0.5)',8)
        new+=link(w,ARM,'pf and vl&lt;0.3',0)
        for w2 in WALKS:
            if w2!=w: new+=link(w,w2,'pf and '+cond[w2],pri[w2]+1)
    # --- Broadside (musket skill, replaces Poison Arrow): the exe sets var 'res2' (62, unused by hero.smt) to 1 when the
    # skill key is pressed with a musket; from any musket stance the hero plays the two-handed Radial Barrage spin, and the
    # exe fires the bullets in a ring during it. Back to the musket idle when the animation ends.
    BS='STATE_MOD_Broadside'; BS_ID=783
    F7=['SM_STATE_Fight7Idle','SM_STATE_Fight7Walk','SM_STATE_Fight7Run','SM_STATE_Fight7Tighten','SM_STATE_Fight7Tightened',
        'SM_STATE_Fight7Shoot','STATE_Fight7Tightened_Walk','STATE_Fight7Tightened_WalkBack','STATE_Fight7Tightened_WalkLeft',
        'STATE_Fight7Tightened_WalkRight','STATE_FightFastRunCrossbow']
    anchor2='    <STATE id="639" textid="STATE_Fight3Skill_WhirlWind"'
    assert t.count(anchor2)==1
    t=t.replace(anchor2,f'    <STATE id="{BS_ID}" textid="{BS}" name="Broadside" group="GROUP_SKILL" />\n'+anchor2)
    for f in F7: new+=link(f,BS,'res2&gt;0.5',20)
    new+=link(BS,'SM_STATE_Fight7Idle','pf',0)
    # --- Musket aiming with the sneak key, like the flintlock (21.12): sneak in any musket stance -> Tighten -> Tightened
    # (TW2's crossbow aiming, with its four aiming walks); attack while aiming = shot; letting go of sneak = back to the
    # idle stance without a shot. TW2's hold-attack aim (release = shot) still works as before.
    # The engine refuses sneak in the musket stance, so hero.smt's 'sneak' var stays 0 there: the exe reads the sneak
    # command itself and reports it in var 'res2' (62; Broadside's trigger is 1.0):
    #   0.25  = sneak held with a musket (sneak-aim), not loaded      0.125 = sneak let go while still in a sneak-aim (-> idle)
    #   0.375 = sneak-aim with the musket loaded (TW2's draw value is full)
    #   0.28 / 0.41 = attack clicked in a sneak-aim: load / shoot
    #   0     = no sneak-aim
    # The engine keeps only one link per state pair (a second one replaces the first), so a new condition for a pair that
    # already exists is OR-ed into the existing link.
    T7,TD7,SH7,I7='SM_STATE_Fight7Tighten','SM_STATE_Fight7Tightened','SM_STATE_Fight7Shoot','SM_STATE_Fight7Idle'
    AIMW=['STATE_Fight7Tightened_Walk','STATE_Fight7Tightened_WalkBack','STATE_Fight7Tightened_WalkLeft','STATE_Fight7Tightened_WalkRight']
    SA='res2&gt;0.2 and res2&lt;0.5'; LOADREQ='res2&gt;0.26 and res2&lt;0.3'; FIREREQ='res2&gt;0.4 and res2&lt;0.45'; SAOFF='res2&gt;0.1 and res2&lt;0.2'; NOSA='res2&lt;0.1'
    def setlink(src,dst,expr,pri):
        """one link per pair: OR into the existing link (keeping its priority), or add a new one"""
        nonlocal t,new
        pat=re.compile(r'(<LINK srcTextId="%s" destTextId="%s">\s*<TRANSITION expr=")([^"]*)(" pri=")(\d+)(")'%(src,dst))
        ms=list(pat.finditer(t)); assert len(ms)<=1,(src,dst)
        if ms:
            m=ms[0]
            t=t[:m.start()]+m.group(1)+'('+m.group(2).strip()+') or ('+expr+')'+m.group(3)+m.group(4)+m.group(5)+t[m.end():]   # the original priority stays
        else:
            assert f'srcTextId="{src}" destTextId="{dst}"' not in new,(src,dst)
            new+=link(src,dst,expr,pri)
    def edit(src,dst,old_e,new_e):
        nonlocal t
        pat=re.compile(r'(<LINK srcTextId="%s" destTextId="%s">\s*<TRANSITION expr=")%s(")'%(src,dst,re.escape(old_e)))
        t,n=pat.subn(lambda m:m.group(1)+new_e+m.group(2),t); assert n==1,(src,dst,n)
    # TW2's own aim: no release shot / no drop to idle while a sneak-aim runs
    edit(T7,I7,'rangedattack==0','rangedattack==0 and '+NOSA)
    for a in [TD7]+AIMW: edit(a,SH7,'pf and rangedattack==0','pf and rangedattack==0 and '+NOSA)
    # a sneak-aim goes straight to the aiming pose (no crossbow loading animation until the attack key is pressed)
    SA_FROM=[I7,'SM_STATE_Fight7Walk','SM_STATE_Fight7Run','STATE_FightFastRunCrossbow','STATE_Fight7_JumpBack']
    for f in SA_FROM: setlink(f,TD7,'td and '+SA,15)
    for a in [T7,TD7]+AIMW: setlink(a,I7,'td and '+SAOFF,15)
    # sneak-aim: an attack click loads (TW2's crossbow loading, Tighten), the next click on the loaded musket shoots; after the
    # shot the hero is back in the unloaded aim pose. The exe takes the attack clicks (see res2 above), not TW2's attack latch.
    for a in [TD7]+AIMW: setlink(a,T7,'td and '+LOADREQ,14)
    for a in [TD7]+AIMW: setlink(a,SH7,'td and '+FIREREQ,14)
    setlink(SH7,TD7,'pe and '+SA,3)
    i=t.rfind('</SCRIPT>'); t=t[:i]+'    <!--== RC flintlock (Expanded World) ==-->\n'+new+t[i:]
    out_smt=_bin(t)
    # 4. actions
    a=_txt(act_src)
    def fades(srcs): return ''.join(f'        <LINK srcTextId="{s}" fadeIn="{f:.2f}" />\n' for s,f in srcs)
    act=(f'    <ACTION stateNodeId="{ARM}" file="MOD\\MOCAP\\PISTOL_IDLE.chm" date="2014-01-27 15:27:48" length="150.00" from="0.00" to="150.00" start="-0.00" loop="1" changeOrient="AACO_ALWAYS_EXT">\n'
         '        <VELOCITYMUL min="1.00" threshold="0.40" max="1.00" />\n'
         '        <HOTSPOT from="0.00" to="150.00" type="HST_BREAKABLE" />\n'
         +fades([('SM_STATE_Idle',6),('SM_STATE_Walk',6),('SM_STATE_Run',6),('SM_STATE_RunStop',6),('STATE_FastRunStop',6),(SHOOT,4)]+[(w,6) for w in WALKS])+
         '    </ACTION>\n'
         f'    <ACTION stateNodeId="{SHOOT}" file="MOD\\MOCAP\\PISTOL_SHOOT_RELOAD_1.chm" date="2014-01-27 15:27:48" length="37.00" from="0.00" to="37.00" start="-0.00" changeOrient="AACO_ALWAYS_EXT">\n'
         '        <VELOCITYMUL min="1.00" threshold="0.40" max="1.00" />\n'
         '        <HOTSPOT from="25.00" to="37.00" type="HST_BREAKABLE" />\n'
         +fades([(ARM,2)]+[(w,2) for w in WALKS])+
         '    </ACTION>\n')
    # walk actions: RC's own pistol walk actions, verbatim (root motion FRAMES, MOVEINFLUENCE, footsteps), re-pointed
    rc=_txt(rc_act)
    for w,rw in zip(WALKS,RC_WALKS):
        m=re.search(r'<ACTION stateNodeId="%s".*?</ACTION>'%rw,rc,re.S); h=m.group(0)
        h=h.replace('stateNodeId="%s"'%rw,'stateNodeId="%s"'%w).replace('MOCAP\\RAVENSCRY\\PISTOL\\','MOD\\MOCAP\\')
        h=re.sub(r'\s*<LINK srcTextId="[^"]*"[^>]*/>','',h)
        h=re.sub(r' Layer3Vis="1"','',h)
        links=fades([(ARM,6)]+[(x,6) for x in WALKS if x!=w])
        h=h.replace('</ACTION>',links+'    </ACTION>')
        act+='    '+h.strip()+'\n'
    # Broadside action: the two-handed Radial Barrage spin, re-pointed; its strike hotspots and old fades removed
    m=re.search(r'<ACTION stateNodeId="STATE_Fight3Skill_WhirlWind".*?</ACTION>',a,re.S); h=m.group(0)
    h=h.replace('stateNodeId="STATE_Fight3Skill_WhirlWind"','stateNodeId="%s"'%BS)
    h=re.sub(r'\s*<HOTSPOT [^>]*type="HST_ACTION"[^>]*/>','',h)
    h=re.sub(r'\s*<LINK srcTextId="[^"]*"[^>]*/>','',h)
    h=h.replace('</ACTION>',fades([(f,4) for f in F7])+'    </ACTION>')
    act+='    '+h.strip()+'\n'
    k=a.rfind('</SCRIPT>'); assert k>0
    a=a[:k]+act+a[k:]
    # fade from our states back into idle
    m=re.search(r'(<ACTION stateNodeId="SM_STATE_Idle"[^>]*>\n)',a); assert m
    a=a[:m.end()]+fades([(ARM,6),(SHOOT,6)]+[(w,6) for w in WALKS])+a[m.end():]
    m=re.search(r'(<ACTION stateNodeId="SM_STATE_Fight7Idle"[^>]*>\n)',a); assert m
    a=a[:m.end()]+fades([(BS,6)])+a[m.end():]
    # the sneak-aim's direct way into the aiming pose: blend in from the musket idle/walk/run stances
    m=re.search(r'(<ACTION stateNodeId="SM_STATE_Fight7Tightened"[^>]*>\n)',a); assert m
    a=a[:m.end()]+fades([(f,6) for f in SA_FROM]+[(SH7,6)])+a[m.end():]
    # the sneak-aim's loading starts from the aiming pose and its walks
    m=re.search(r'(<ACTION stateNodeId="SM_STATE_Fight7Tighten"[^>]*>\n)',a); assert m
    a=a[:m.end()]+fades([(f,6) for f in [TD7]+AIMW])+a[m.end():]
    return out_smt,_bin(a)



# Flintlock upper-body aim (approved 22.12, "AIM7"/"AIM10" data): scaler set 2 = TW2's own 5 head/spine bones with the
# spine bending with the camera (RC's side-stance axis mix, 30 degrees per spine bone), used by the 6 flintlock actions.
# The exe code picks set 2 up/down from the camera pitch.
AIM_BONES_AXIS = {'Spine': (-18.0, -24.0), 'Spine1': (-18.0, -24.0), 'Spine2': (-18.0, -24.0)}
PISTOL_ACTIONS = ['STATE_MOD_PistolArmed', 'STATE_MOD_PistolShoot', 'STATE_MOD_PistolWalkFwd', 'STATE_MOD_PistolWalkBack',
                  'STATE_MOD_PistolWalkLeft', 'STATE_MOD_PistolWalkRight']


def flintlock_aim(act):
    a = act.decode('latin1')
    bones = [m.group(1) for m in re.finditer(r'<SCALLER def="1" name="([^"]+)"', a)]
    assert bones == ['Neck', 'Head', 'Spine1', 'Spine2', 'Spine'], bones
    old2 = re.findall(r'[ \t]*<SCALLER def="2" [^>]*/>\r\n', a)
    assert len(old2) == 1 and 'head="2"' not in a

    def line(b):
        x, z = AIM_BONES_AXIS.get(b, (0.0, 0.0))
        return f'        <SCALLER def="2" name="{b}" axisX="{x:.2f}" axisY="0.00" axisZ="{z:.2f}" />\r\n'
    a = a.replace(old2[0], ''.join(line(b) for b in bones), 1)
    for st in PISTOL_ACTIONS:
        m = re.search(r'<ACTION stateNodeId="%s"[^>]*>.*?</ACTION>' % st, a, re.S)
        blk = m.group(0)
        if '<SCALLERS headUp="5" headDown="10" />' in blk:
            nb = blk.replace('<SCALLERS headUp="5" headDown="10" />', '<SCALLERS head="2" />')
        else:
            assert '<SCALLERS' not in blk
            nb = blk.replace('\r\n    </ACTION>', '\r\n        <SCALLERS head="2" />\r\n    </ACTION>')
        a = a[:m.start()] + nb + a[m.end():]
    return a.encode('latin1')
