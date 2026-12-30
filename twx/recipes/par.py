"""ZZ_RCMusket.par: the mod's items, missiles, sounds and shop rows, cloned from the PotFF par
(TwoWorldsDLC_PotFF.par) and the base par (TwoWorlds.par) of the user's TW2."""
import copy, struct
from ..parfmt import *


def make(base_par, potff_par):
    base=parse_full(base_par)
    pot=parse_full(potff_par)
    BN={o['name'] for o in base['objs']}
    P={o['name']:o for o in pot['objs']}; NP=len(pot['objs'])
    def refname(v):
        if v<=0: return None
        return pot['objs'][v]['name'] if v<NP else pot['tail'][v-NP]
    REFT=(4,11)
    def clone(src,newname,strings={},refs={}):
        o=copy.deepcopy(P[src]); o['name']=newname
        # resolve refs to names, strings to text
        vals=[]
        for i,(t,v) in enumerate(zip(o['types'],o['vals'])):
            if t==5: v=('S',strings.get(i,pstr(pot['pool'],v)))
            elif t==4: v=('R',refs.get(i,refname(v)))
            elif t==11 and v is not None: v=('RA',[refname(x) for x in v])
            vals.append(v)
        o['vals']=vals; return o
    objs=[]
    nul=copy.deepcopy(P['--NULL--extDLC_PotFF']); nul['name']='--NULL--extRC_Musket'; objs.append(nul)
    mis=clone('MIS_ARROW_35-MIS_BOLT_45','MIS_ARROW_35-MIS_BULLET_01',strings={2:'MOD\\EQ\\MISSILE\\MOD_MI_BULLET_01.vdf'})
    amm=clone('AR_QUIVER_36-AR_BOLTS_45','AR_QUIVER_36-AR_BULLETS_01',
              strings={2:'DLC\\EQ\\WEAPON\\BELT_QUIVER\\DLC_BELT_QUIVER_01_1.VDF*MOD\\EQ\\AMMO\\MOD_AR_BULLETS_01.dds'},
              refs={39:'MIS_ARROW_35-MIS_BULLET_01'})
    wpn=clone('WP_BOW_01-WP_CROSSBOW_01','WP_BOW_01-WP_MUSKET_01',
              strings={2:'MOD\\EQ\\WEAPON\\MUSKET\\MOD_MUSKET_01.chv?DLC\\EQ\\WEAPON\\CROSSBOW\\DLC_ANI_CROSSBOW_01.chm'},
              refs={32:'EQPART_WW',40:'ART_BOW'})
    B={o['name']:o for o in base['objs']}
    def clone_base(src,newname,strings={}):
        o=copy.deepcopy(B[src]); o['name']=newname; vals=[]
        for i,(t,v) in enumerate(zip(o['types'],o['vals'])):
            if t==5: v=('S',strings.get(i,pstr(base['pool'],v)))
            elif t==4: v=('R',base['objs'][v]['name'] if v>0 else None)
            elif t==11 and v is not None: v=('RA',[base['objs'][x]['name'] if x>0 else None for x in v])
            vals.append(v)
        o['vals']=vals; return o
    fxA=clone_base('MIS_SMOKE_COMMON','MIS_SMOKE_RC_SHOT',strings={2:'MOD\\RC\\musket_shot.prt'})
    fxB=clone_base('MIS_SMOKE_COMMON','MIS_SMOKE_RC_BALL',strings={2:'MOD\\RC\\musket_shot.prt'})
    def with_trail(o,fx):
        t,(k,arr)=None,o['vals'][33]; o['vals'][33]=('RA',[fx]+arr[1:]); return o
    mis=with_trail(mis,'MIS_SMOKE_RC_SHOT')
    misB=with_trail(clone('MIS_ARROW_35-MIS_BOLT_45','MIS_ARROW_35-MIS_BULLET_02',strings={2:'MOD\\EQ\\MISSILE\\MOD_MI_BULLET_01.vdf'}),'MIS_SMOKE_RC_BALL')
    ammB=clone('AR_QUIVER_36-AR_BOLTS_45','AR_QUIVER_36-AR_BULLETS_02',
              strings={2:'DLC\\EQ\\WEAPON\\BELT_QUIVER\\DLC_BELT_QUIVER_01_1.VDF*MOD\\EQ\\AMMO\\MOD_AR_BULLETS_01.dds'},
              refs={39:'MIS_ARROW_35-MIS_BULLET_02'})
    for m in (mis,misB): m['vals'][22]=3500; m['vals'][27]=5   # fast, flat bullets (musket + flintlock)
    sShot=clone_base('BOW _SHOOT_01','SND_MUSKET_SHOT',strings={0:'MUSKET_SHOT'})
    sShot['vals'][2]=300; sShot['vals'][3]=800
    # pistols (flintlock, Dueling Pistols) get their own cue PISTOL_SHOT (RC pistol shots); MUSKET_SHOT = RC musket shots
    # (21.12, recipes/sound_bank.py)
    sShotP=clone_base('BOW _SHOOT_01','SND_PISTOL_SHOT',strings={0:'PISTOL_SHOT'})
    sShotP['vals'][2]=300; sShotP['vals'][3]=800
    sLoad=clone_base('BOW_STRETCHING_01','SND_MUSKET_LOAD',strings={0:'MUSKET_LOAD'})
    sSet=clone_base('SNDSET_WP_BOW','SNDSET_WP_MUSKET')
    sSet['vals'][0]=('RA',['SND_BOW_OUT','SND_BOW_IN','SND_MUSKET_LOAD','SND_MUSKET_SHOT'])
    wpn['vals'][4]=('R','SNDSET_WP_MUSKET')
    sSetF=clone_base('SNDSET_WP_BOW','SNDSET_WP_FLINTLOCK')
    sSetF['vals'][0]=('RA',['SND_BOW_OUT','SND_BOW_IN','SND_MUSKET_LOAD','SND_PISTOL_SHOT'])
    # burst/recoil block (struct +0x94..0x97): flags(bit 8 = on), ticks between shots, shots per trigger, camera recoil
    #wpn['vals'][65]=8 | (1<<8) | (1<<16) | (25<<24)  # auto-fire mode: skips draw/aim, kept for a future instant-fire weapon
    wpn['vals'][65]=(10<<24)  # recoil strength, read by the exe add-on hook (flag bit 8 stays off)
    sCrit=clone_base('BOW _SHOOT_01','SND_MUSKET_CRIT',strings={0:'MUSKET_CRIT'})
    sCrit['vals'][2]=300; sCrit['vals'][3]=900
    critfx=[]
    for mat,prt in [('FLESH','Blood-Critical[1-2]'),('ARMOUR','Blood-Critical[1-2]'),('GHOST','HitGhost-Critical'),('BONES','Bones-Critical'),('ZOMBIE','Blood-Green-Critical'),('CRYSTAL','Crystal-Critical')]:
        fx=clone_base('HITCRITICAL_'+mat,'HITCRITICAL_MUSKET_'+mat,strings={2:'MOD\\RC\\CRIT\\'+prt+'.prt'})
        fx['vals'][4]=('R','SND_MUSKET_CRIT'); critfx.append(fx)
    for m in (mis,misB):
        k,arr=m['vals'][34]
        m['vals'][34]=('RA',[('HITCRITICAL_MUSKET_'+x[len('HITCRITICAL_'):]) if x and x.startswith('HITCRITICAL_') else x for x in arr])
    extra=[]
    for n,src,dmg,req,rng in [('02','WP_BOW_01-WP_CROSSBOW_02',2350,50,400),('03','WP_BOW_01-WP_CROSSBOW_03',2410,52,400),('04','WP_BOW_01-CROSSBOW_7253',2500,52,400)]:
        w=clone(src,'WP_BOW_01-WP_MUSKET_'+n,
                strings={2:'MOD\\EQ\\WEAPON\\MUSKET\\MOD_MUSKET_'+n+'.chv?DLC\\EQ\\WEAPON\\CROSSBOW\\DLC_ANI_CROSSBOW_01.chm'},
                refs={32:'EQPART_WW',40:'ART_BOW'})
        w['vals'][4]=('R','SNDSET_WP_MUSKET'); w['vals'][65]=(10<<24)
        w['vals'][56]=w['vals'][57]=dmg; w['vals'][29]=req; w['vals'][68]=rng; w['vals'][71]=45
        w['vals'][60]=0; w['vals'][61]=0   # drop the special-crossbow extra values
        extra.append(w)
    # shop stock: let the PotFF pirate traders (shop 24) and quartermaster (25) also stock the
    # PotFF crossbow/bolt price types (76-90, today only the zombie trader, shop 23) - our muskets
    # and bullets are clones of those items, so they come along.
    shoprows=[]
    for shop in (24,25):
        for pt in range(76,91):
            sp=clone('SP_1405','SP_RCM_%d_%d'%(shop,pt)); sp['vals'][1]=shop; sp['vals'][2]=pt
            shoprows.append(sp)
    # flintlock pistols: bow-class weapons in the engine's instant-fire mode
    # (struct +0x94: flag 8 on, 1 tick between shots, 1 shot per trigger, recoil 12)
    for n,dmg,req in [('01',1900,40),('02',2050,45)]:
        w=clone('WP_BOW_01-WP_CROSSBOW_01','WP_BOW_01-WP_PISTOL_'+n,
                strings={2:'MOD\\EQ\\WEAPON\\PISTOL\\MOD_PISTOL_'+n+'.chv?DLC\\EQ\\WEAPON\\CROSSBOW\\DLC_ANI_CROSSBOW_01.chm'},
                refs={32:'EQPART_WW',40:'ART_BOW'})
        w['vals'][4]=('R','SNDSET_WP_MUSKET')
        w['vals'][65]=8 | (1<<8) | (1<<16) | (12<<24)
        w['vals'][56]=w['vals'][57]=dmg; w['vals'][29]=req; w['vals'][68]=200; w['vals'][71]=25
        extra.append(w)
    # flintlocks in the dagger slot: clones of the PotFF dagger with RC pistol models
    for n,dmg,req in [('01',100,40),('02',110,45)]:   # 1200 one-shot everything; damage scales ~25x (Dueling 40 -> ~1000 per hit)
        w=clone('WP_DAGGER_36-DAGGER_6658','WP_DAGGER_36-WP_FLINTLOCK_'+n,
                strings={2:'MOD\\EQ\\WEAPON\\PISTOL\\MOD_FLINTLOCK_'+n+'.vdf'})
        w['vals'][56]=w['vals'][57]=dmg; w['vals'][29]=req
        # recoil byte marks it as a flintlock for the exe add-on; range/reload for the shot
        w['vals'][65]=(w['vals'][65]&0xffffff) | (12<<24); w['vals'][68]=200; w['vals'][71]=25
        # shoot like the musket: its sound set; no own missile field - the exe hands it its bullet while it fires
        mus=P['WP_BOW_01-WP_CROSSBOW_01']
        w['vals'][4]=('R','SNDSET_WP_FLINTLOCK'); w['vals'][69]=('R',None)   # no own missile; the exe supplies the bullet (no ammo needed)
        w['vals'][70]=mus['vals'][70]; w['vals'][74]=copy.deepcopy(mus['vals'][74])
        extra.append(w)
    # Dueling Pistols: one-handed sword-slot pistols (clone of a PotFF saber). Every sword swing sends the weapon's
    # own missile (field 69, normally the invisible MIS_MEELE) - here a short-range bullet. Swing sound = gunshot.
    misD=with_trail(clone('MIS_ARROW_35-MIS_BOLT_45','MIS_ARROW_35-MIS_BULLET_DUEL',strings={2:'MOD\\EQ\\MISSILE\\MOD_MI_BULLET_01.vdf'}),'MIS_SMOKE_RC_BALL')
    misD['vals'][22]=3500; misD['vals'][27]=5
    k_,arr_=misD['vals'][34]
    misD['vals'][34]=('RA',[('HITCRITICAL_MUSKET_'+x[len('HITCRITICAL_'):]) if x and x.startswith('HITCRITICAL_') else x for x in arr_])
    sSetD=clone_base('SNDSET_WP_SWORD','SNDSET_WP_DUELPISTOL')
    k_,arr_=sSetD['vals'][0]; arr_=list(arr_); arr_[2]='SND_PISTOL_SHOT'; arr_[3]=None; sSetD['vals'][0]=('RA',arr_)   # 2 = swing: gunshot; 3 = played by the shot code (parry clang for swords): silent
    duel=[]
    # The exe fires the bullet: when the hero starts a sword strike with a Dueling Pistol in the right hand, it calls the
    # shot code with the weapon briefly marked as a bow; the shot takes the weapon's own missile (field 69). Marker for the
    # exe: recoil byte (field 65, top byte) = 3 on a sword-type weapon. Swing sound (sound set slot 2) = gunshot.
    # 03-05 were test items; they stay defined (same weapon) so saves that hold them keep loading.
    for nm in ['WP_SABER_50-WP_DUELPISTOL_01','WP_SABER_50-WP_DUELPISTOL_03','WP_SABER_50-WP_DUELPISTOL_04','WP_SABER_50-WP_DUELPISTOL_05']:
        w=clone('WP_SABER_50-WP_SABER_55',nm,strings={2:'MOD\\EQ\\WEAPON\\PISTOL\\MOD_FLINTLOCK_01.vdf'})
        w['vals'][56]=40; w['vals'][57]=40; w['vals'][29]=40   # 56/57 = damage min/max (the bullet's damage is looked up from these par values by the weapon's name, so 57 must not be 0); melee pistol-whip
        w['vals'][4]=('R','SNDSET_WP_DUELPISTOL')   # own missile stays MIS_MEELE (melee); the exe hands the shot the bullet
        w['vals'][65]=(w['vals'][65]&0xffffff)|(3<<24); w['vals'][68]=80
        # ranged setup copied from the crossbow, as on the flintlock (fields 70/71/74)
        mus=P['WP_BOW_01-WP_CROSSBOW_01']; w['vals'][70]=mus['vals'][70]; w['vals'][71]=25; w['vals'][74]=copy.deepcopy(mus['vals'][74])
        duel.append(w)
    objs+= shoprows
    objs+= duel+[sCrit]+critfx+[sShot,sShotP,sLoad,sSet,sSetF,fxA,fxB,mis,misB,amm,ammB,wpn]+extra+[misD,sSetD]   # pistol early: if a later object fails to load, it still exists
    # 30.12 (Rancor: «firearm dealer»): egne pristyper (felt 6) så skytevåpen og kuler kan selges i butikktype 51 (SP_RC_GUN_* i ZZ_Placement_1.wd):
    # 93 = skytevåpen, 94 = kuler. Ingen av spillets butikktyper har 93/94, så de dukker ikke opp hos andre handlere.
    for o in objs:
        if o['name'].startswith(('WP_BOW_01-WP_MUSKET_','WP_BOW_01-WP_PISTOL_','WP_DAGGER_36-WP_FLINTLOCK_','WP_SABER_50-WP_DUELPISTOL_')): o['vals'][6]=93
        elif o['name'].startswith('AR_QUIVER_36-AR_BULLETS_'): o['vals'][6]=94
    local={o['name']:i for i,o in enumerate(objs)}
    # collect external names and string pool
    tail=[]; pool=bytearray(b'\0')
    def sidx(s):
        nonlocal pool
        if s is None: return -1
        b=s.encode('latin1')+b'\0'
        k=pool.find(b)
        if k>=0 and (k==0 or pool[k-1]==0): return k
        k=len(pool); pool+=b; return k
    def ridx(nm):
        if nm is None: return 0
        if nm in local: return local[nm]
        pass  # names outside the base par (PotFF-only) are resolved by the game at load
        if nm not in tail: tail.append(nm)
        return len(objs)+tail.index(nm)
    for o in objs[1:]:
        nv=[]
        for t,v in zip(o['types'],o['vals']):
            if isinstance(v,tuple):
                if v[0]=='S': v=sidx(v[1])
                elif v[0]=='R': v=ridx(v[1])
                elif v[0]=='RA': v=[ridx(x) for x in v[1]]
            nv.append(v)
        o['vals']=nv
    # reuse flags: first object after NULL must carry its own types
    for o in objs: o['reuse']=0
    pool=bytes(pool)
    r=dict(h=(0,8),guid=bytes.fromhex('5243'+'4d55534b4554'+'0001'+'7477326d6f6431'[:12]),pool=pool,counts=(len(objs),len(objs),0),objs=objs,tail=tail,tailz=0)
    data=build(r)
    chk=parse_full(data); assert build(chk)==data and len(chk['objs'])==len(objs)
    return data

