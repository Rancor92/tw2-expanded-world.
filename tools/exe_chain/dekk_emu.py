"""Emulering av DEKK-patchen (make_dekk.py) i unicorn, med hele den patchede exe-en lastet og falske PhysX-objekter.
Ekte TW2-kode som kjøres: SetDriver 0x7aa9c0, 0x7079c0, gammel PARK 0xf10000, 0x414050, 0x5c7a80 og patchstedene.
Stubbet: PhysX (aktør/form/scene/SDK via falske vtabeller), 0x9f5650 (fetch), 0x429140/0x9fb3d0, 0x4291e0, 0x9fe330/0x9fe460,
0x5c4b90, teleport 0x70bbe0. Frigjorte PhysX-objekter får vtabellen 0xdead0000: bruker patchen en død peker, stopper
emuleringen med feil."""
import struct, pefile, keystone
from unicorn import Uc, UcError, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE, UC_PROT_ALL
from unicorn.x86_const import *

R = {n: globals()['UC_X86_REG_' + n.upper()] for n in ('eax', 'ebx', 'ecx', 'edx', 'esi', 'edi', 'ebp', 'esp', 'eflags')}
XMM = [globals()['UC_X86_REG_XMM%d' % i] for i in range(8)]
STOP = 0x0f000000; STUBS = 0x0e000000; HEAP = 0x0c000000; STACK = 0x0b000000; DEAD = 0xdead0000
SIMFLAG = 0xdd4928

ACT = {0x04: ('getScene', 0), 0x0c: ('setName', 4), 0x10: ('getName', 0), 0x14: ('setGlobalPose', 4), 0x24: ('getGlobalPose', 4),
       0x4c: ('getNbShapes', 0), 0x50: ('getShapes', 0), 0x54: ('setGroup', 4), 0x58: ('getGroup', 0), 0x64: ('raiseActorFlag', 4),
       0x68: ('clearActorFlag', 4), 0x74: ('isDynamic', 0), 0x15c: ('wakeUp', 4), 0x164: ('raiseBodyFlag', 4),
       0x168: ('clearBodyFlag', 4), 0x16c: ('readBodyFlag', 4)}
SHP = {0x08: ('setGroup', 4), 0x0c: ('getGroup', 0), 0x50: ('getMaterial', 0)}
SCN = {0x1c: ('createActor', 4), 0x20: ('releaseActor', 4), 0xfc: ('getNbActors', 0), 0x100: ('getActors', 0)}
SDK = {0x20: ('createTriangleMesh', 4)}
TW2STUB = {0x9f5650: ('fetch', 0), 0x429140: ('t429140', 0), 0x9fb3d0: ('t9fb3d0', 4), 0x4291e0: ('t4291e0', 0),
           0x9fe330: ('tw2_slipp_aktører', 8), 0x9fe460: ('tw2_slipp_aktører', 8), 0x5c4b90: ('t5c4b90', 0), 0x70bbe0: ('teleport', 12)}


class World:
    def __init__(self, img, L, C, mesh_ok=True, create_ok=True):
        self.L, self.C = L, C; self.log = []; self.errors = []
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_32)
        pe = pefile.PE(data=img); ib = pe.OPTIONAL_HEADER.ImageBase
        mu.mem_map(ib, (pe.OPTIONAL_HEADER.SizeOfImage + 0xfff) & ~0xfff)
        mu.mem_write(ib, img[:pe.OPTIONAL_HEADER.SizeOfHeaders])
        for s in pe.sections:
            mu.mem_write(ib + s.VirtualAddress, s.get_data()[:max(s.Misc_VirtualSize, 0)][:s.SizeOfRawData])
        for base, size in ((STOP, 0x1000), (STUBS, 0x100000), (HEAP, 0x800000), (STACK, 0x100000), (DEAD, 0x1000)):
            mu.mem_map(base, size, UC_PROT_ALL)
        mu.mem_write(STOP, b'\xf4')
        self.heap = HEAP; self.stub = STUBS; self.handlers = {}
        self.mesh_ok, self.create_ok = mesh_ok, create_ok
        # vtabeller
        self.vt = {}
        for kind, table in (('actor', ACT), ('shape', SHP), ('scene', SCN), ('sdk', SDK)):
            vt = self.alloc(0x200)
            for o in range(0, 0x200, 4):
                nm, n = table.get(o, ('UKJENT+%#x' % o, 0))
                mu.mem_write(vt + o, struct.pack('<I', self.mkstub(kind, nm, n)))
            self.vt[kind] = vt
        for a, (nm, n) in TW2STUB.items():
            mu.mem_write(a, b'\xc2' + struct.pack('<H', n) if n else b'\xc3'); self.handlers[a] = ('tw2', nm, n)
        self.filelog = []
        for iat, (nm, n) in {0xc7c230: ('CreateFileA', 28), 0xc7c178: ('WriteFile', 20), 0xc7c204: ('CloseHandle', 4), 0xc7c234: ('GetTickCount', 0)}.items():
            mu.mem_write(iat, struct.pack('<I', self.mkstub('k32', nm, n)))
        mu.hook_add(UC_HOOK_CODE, self.hook)
        self.objs = {}                          # adresse -> dict
        self.scene = self.new_scene(); self.sdk = self.new_obj('sdk', {})
        mu.mem_write(0xe25440, struct.pack('<I', self.sdk))
        mu.mem_write(SIMFLAG, struct.pack('<I', 0))

    # ---- minne / objekter
    def alloc(self, n):
        a = self.heap; self.heap += (n + 15) & ~15; return a
    def mkstub(self, kind, nm, n):
        a = self.stub; self.stub += 16
        self.mu.mem_write(a, b'\xc2' + struct.pack('<H', n) if n else b'\xc3'); self.handlers[a] = (kind, nm, n); return a
    def new_obj(self, kind, st, size=0x40):
        a = self.alloc(size); self.mu.mem_write(a, struct.pack('<I', self.vt[kind])); st['kind'] = kind; st['alive'] = True
        self.objs[a] = st; return a
    def new_scene(self): return self.new_obj('scene', dict(actors=[]))
    def new_actor(self, nshapes, userdata=0x5000aaaa, group=7, pose=None, dynamic=True, scene=None):
        shapes = [self.new_obj('shape', dict(group=0, material=3)) for _ in range(nshapes)]
        for i, s in enumerate(shapes): self.mu.mem_write(s + 4, struct.pack('<I', 0x6000bbbb + i))
        arr = self.alloc(4 * max(1, nshapes)); self.mu.mem_write(arr, struct.pack('<%dI' % nshapes, *shapes))
        a = self.new_obj('actor', dict(shapes=shapes, arr=arr, aflags=0, bflags=0, group=group, dynamic=dynamic,
                                       pose=list(pose or [1, 0, 0, 0, 1, 0, 0, 0, 1, 10.0, 20.0, 3.0]), scene=scene or self.scene,
                                       name=0, kin=False, wake=0))
        self.mu.mem_write(a + 4, struct.pack('<I', userdata))
        self.objs[scene or self.scene]['actors'].append(a)
        return a
    def kill(self, a):
        self.objs[a]['alive'] = False; self.mu.mem_write(a, struct.pack('<I', DEAD))
    def new_boat(self, hull, driver=0):
        boat = self.alloc(0x400); phys = self.alloc(0x100); lst = self.alloc(8); rec = self.alloc(8)
        self.mu.mem_write(boat + 0x9c, struct.pack('<I', phys)); self.mu.mem_write(boat + 0x17c, struct.pack('<I', driver))
        self.mu.mem_write(boat + 0x178, struct.pack('<I', 1))
        self.mu.mem_write(phys + 0x78, bytes([0x0c])); self.mu.mem_write(rec, struct.pack('<I', hull))
        self.mu.mem_write(lst, struct.pack('<I', rec)); self.mu.mem_write(phys + 0x4c, struct.pack('<II', lst, lst + 4))
        return boat, phys
    def u32(self, a): return struct.unpack('<I', self.mu.mem_read(a, 4))[0]
    def f32n(self, a, n): return list(struct.unpack('<%df' % n, self.mu.mem_read(a, 4 * n)))

    # ---- stub-håndtering
    def hook(self, mu, addr, size, _):
        h = self.handlers.get(addr)
        if not h: return
        kind, nm, n = h
        if kind == 'dump': return
        esp = mu.reg_read(R['esp']); arg = lambda i: self.u32(esp + 4 + 4 * i)
        this = mu.reg_read(R['ecx']); ret = None
        if kind == 'k32':
            if nm == 'CreateFileA':
                name = bytes(mu.mem_read(arg(0), 32)).split(b'\0')[0]
                ok = (name == b'dekk_logg.txt' and arg(1) == 4 and arg(4) == 4) or (name in (b'skip_dump.bin', b'helt_logg.bin') and arg(1) == 0x40000000 and arg(4) == 2)
                if not ok: self.errors.append('CreateFileA feil argumenter %r' % name)
                ret = 0x44
            elif nm == 'WriteFile':
                if arg(0) != 0x44: self.errors.append('WriteFile feil handle')
                self.filelog.append(bytes(mu.mem_read(arg(1), arg(2)))); mu.mem_write(arg(3), struct.pack('<I', arg(2))); ret = 1
            elif nm == 'CloseHandle': ret = 1
            elif nm == 'GetTickCount': ret = 0x1234
            mu.reg_write(R['eax'], ret); return
        if kind == 'tw2':
            self.log.append(('tw2', nm))
            if nm == 'teleport':
                hull = self.tele_hull; self.objs[hull]['pose'] = list(self.tele_pose)
            if nm == 'tw2_slipp_aktører':
                for a in self.release_on_tw2: self.objs[self.objs[a]['scene']]['actors'].remove(a); self.kill(a)
            ret = 0x0a0a0a0
        else:
            st = self.objs.get(this)
            if st is None or not st['alive'] or st['kind'] != kind:
                self.errors.append('kall på dødt/ukjent objekt %#x %s.%s' % (this, kind, nm)); mu.emu_stop(); return
            self.log.append((kind, this, nm) + ((arg(0),) if n else ()))
            if nm.startswith('UKJENT'): self.errors.append('ukjent vtabell-kall %s.%s' % (kind, nm)); mu.emu_stop(); return
            if kind == 'actor':
                if nm == 'getScene': ret = st['scene']
                elif nm == 'setName': st['name'] = arg(0)
                elif nm == 'getName': ret = st['name']
                elif nm == 'setGlobalPose': st['pose'] = self.f32n(arg(0), 12)
                elif nm == 'getGlobalPose': mu.mem_write(arg(0), struct.pack('<12f', *st['pose'])); ret = arg(0)
                elif nm == 'getNbShapes': ret = len(st['shapes'])
                elif nm == 'getShapes': ret = st['arr']
                elif nm == 'getGroup': ret = st['group']
                elif nm == 'raiseActorFlag': st['aflags'] |= arg(0)
                elif nm == 'clearActorFlag': st['aflags'] &= ~arg(0)
                elif nm == 'isDynamic': ret = 1 if st['dynamic'] else 0
                elif nm == 'wakeUp': st['wake'] += 1
                elif nm == 'raiseBodyFlag': st['bflags'] |= arg(0)
                elif nm == 'clearBodyFlag': st['bflags'] &= ~arg(0)
                elif nm == 'readBodyFlag': ret = 1 if st['bflags'] & arg(0) else 0
                elif nm == 'setGroup': st['group'] = arg(0) & 0xffff
            elif kind == 'shape':
                if nm == 'setGroup': st['group'] = arg(0) & 0xffff
                elif nm == 'getGroup': ret = st['group']
                elif nm == 'getMaterial': ret = st['material']
            elif kind == 'scene':
                if nm == 'getNbActors': ret = len(st['actors'])
                elif nm == 'getActors':
                    arr = self.alloc(4 * len(st['actors']) + 4); mu.mem_write(arr, struct.pack('<%dI' % len(st['actors']), *st['actors'])); ret = arr
                elif nm == 'releaseActor':
                    a = arg(0)
                    if a not in st['actors']: self.errors.append('releaseActor på aktør som ikke er i scenen %#x' % a)
                    else: st['actors'].remove(a); self.kill(a)
                elif nm == 'createActor': ret = self.create_actor(this, arg(0))
            elif kind == 'sdk':
                if nm == 'createTriangleMesh':
                    self.stream_arg = arg(0); ret = 0x4d455348 if self.mesh_ok else 0
        if ret is not None: mu.reg_write(R['eax'], ret & 0xffffffff)

    def create_actor(self, scene, d):
        C = self.C; u = self.u32; f = lambda a: struct.unpack('<f', self.mu.mem_read(a, 4))[0]
        body = u(d + 48); first, last, mend = u(d + 88), u(d + 92), u(d + 96)
        sd = u(first) if last - first == 4 else 0
        chk = dict(
            body=body == C['BODYDESC'], density0=f(d + 52) == 0.0, flags_av=u(d + 56) == 1, type_default=u(d + 84) == 1,
            ett_shape=(last - first) == 4 and mend >= last,
            kinematisk=bool(u(body + 108) & 0x80), masse=f(body + 60) == 1.0, treghet=f(body + 48) > 0 and f(body + 52) > 0 and f(body + 56) > 0,
            solver=u(body + 120) == 4, wake=abs(f(body + 88) - 0.4) < 1e-6,
            shape_vt=u(sd) == C['SHAPE_VT'], shape_mesh=u(sd + 4) == 6, shape_flags=u(sd + 56) == 0x120008,
            shape_group0=(u(sd + 60) & 0xffff) == 0, meshdata=u(sd + 108) == 0x4d455348,
            isValid_stub=bytes(self.mu.mem_read(u(C['SHAPE_VT'] + 8), 3)) == b'\xb0\x01\xc3')
        self.last_desc = dict(chk=chk, pose=self.f32n(d, 12), group=self.u32(d + 60) & 0xffff, userdata=u(d + 72),
                              shape_ud=u(sd + 80), material=u(sd + 60) >> 16, name=u(d + 76))
        if not all(chk.values()): self.errors.append('ugyldig desc: ' + str({k: v for k, v in chk.items() if not v})); return 0
        if not self.create_ok: return 0
        a = self.new_obj('actor', dict(shapes=[], arr=self.alloc(4), aflags=u(d + 56), bflags=u(body + 108), group=self.last_desc['group'],
                                       dynamic=True, pose=self.last_desc['pose'], scene=scene, name=0, kin=True, wake=0))
        self.mu.mem_write(a + 4, struct.pack('<I', self.last_desc['userdata']))
        self.objs[scene]['actors'].append(a)
        return a

    # ---- kjøring
    def run(self, start, stop, regs=None, stack=(), limit=2_000_000):
        mu = self.mu; esp = STACK + 0xf0000
        for v in reversed(list(stack)): esp -= 4; mu.mem_write(esp, struct.pack('<I', v))
        if stop == STOP: esp -= 4; mu.mem_write(esp, struct.pack('<I', STOP))
        mu.reg_write(R['esp'], esp)
        for k, v in (regs or {}).items(): mu.reg_write(R[k], v)
        try: mu.emu_start(start, stop, count=limit)
        except UcError as e: self.errors.append('UcError %s ved %#x' % (e, mu.reg_read(UC_X86_REG_EIP)))
        if mu.reg_read(UC_X86_REG_EIP) != stop and not self.errors: self.errors.append('stoppet ikke ved %#x men %#x' % (stop, mu.reg_read(UC_X86_REG_EIP)))
        return esp
    def call(self, fn, this=None, args=(), limit=2_000_000):
        regs = {'ecx': this} if this is not None else {}
        regs.update(ebx=0x11111111, esi=0x22222222, edi=0x33333333, ebp=0x44444444)
        esp = self.run(fn, STOP, regs, args, limit=limit)
        return esp
    def entries(self):
        C = self.C; out = []
        for k in range(C['NENT']):
            e = C['TABLE'] + k * C['ESZ']; v = struct.unpack('<6i', self.mu.mem_read(e, 24))
            if v[0]: out.append(dict(adr=e, phys=v[0] & 0xffffffff, hull=v[1] & 0xffffffff, deck=v[2] & 0xffffffff, state=v[3], pending=v[4], fail=v[5]))
        return out


def run(img, L, C):
    res = []
    def check(n, ok, info=''): res.append(bool(ok)); print('  %s emu: %s %s' % ('PASS' if ok else 'FAIL', n, info))
    HERO = 0x0d000000

    def site_h2(w, boat):        # kjører tick-stedet 0x7abd38 -> 0x7abd41 (teller nådde 0)
        regs = dict(esi=boat, ebx=0x11, edi=0x22, ebp=0x33)
        w.run(0x7abd38, 0x7abd41, regs)
        return all(w.mu.reg_read(R[k]) == v for k, v in regs.items())
    def setdriver(w, boat, drv):
        w.call(0x7aa9c0, boat, [drv])
    def v_site(w, boat):
        regs = dict(esi=boat, ebx=0x11, ecx=0x55, edx=0x66, edi=0x22, ebp=0x33)
        w.mu.mem_write(boat + 0x168, struct.pack('<I', 0x77777777))
        x = [bytes(range(i * 16, i * 16 + 16)) for i in range(8)]
        for i in range(8): w.mu.reg_write(XMM[i], int.from_bytes(x[i], 'little'))
        w.mu.reg_write(R['eflags'], 0x202)
        w.run(0x7abd4d, 0x7abd53, regs)
        ok = all(w.mu.reg_read(R[k]) == v for k, v in regs.items()) and w.mu.reg_read(R['eax']) == 0x77777777
        ok = ok and all(w.mu.reg_read(XMM[i]) == int.from_bytes(x[i], 'little') for i in range(8))
        return ok
    def calls(w, since, kind=None):
        return [c for c in w.log[since:] if kind is None or c[0] == kind]
    def deck_of(w):
        e = w.entries(); return e[0]['deck'] if e else 0

    # ---- 1: exit -> parkering -> ombordstigning --------------------------------------------------------------
    w = World(img, L, C)
    hull = w.new_actor(148); boat, phys = w.new_boat(hull, driver=HERO)
    w.mu.mem_map(HERO, 0x1000); w.mu.mem_write(HERO + 4, struct.pack('<I', 100))
    n0 = len(w.log); setdriver(w, boat, 0)
    st = w.objs[hull]
    check('exit: SetDriver(0) fryser skroget (0x7e) og slår av kollisjonen, ingen dekk ennå',
          st['bflags'] & 0x7e == 0x7e and st['aflags'] & 1 and not w.entries() and not w.errors, str(w.errors))
    check('exit: teller satt til 5', w.u32(boat + 0x3e4) == 5)
    w.mu.mem_write(SIMFLAG, struct.pack('<I', 1))                  # simulering pågår -> 0x414050 må hente først
    n0 = len(w.log); regs_ok = site_h2(w, boat)
    lg = calls(w, n0); deck = deck_of(w)
    i_fetch = lg.index(('tw2', 'fetch')) if ('tw2', 'fetch') in lg else 99
    i_pose = next((i for i, c in enumerate(lg) if c[0] == 'actor' and c[1] == hull and c[2] == 'getGlobalPose'), -1)
    i_on = max((i for i, c in enumerate(lg) if c[0] == 'actor' and c[1] == deck and c[2] == 'clearActorFlag'), default=-1)
    i_dpose = max((i for i, c in enumerate(lg) if c[0] == 'actor' and c[1] == deck and c[2] == 'setGlobalPose'), default=-1)
    check('parkering: dekk opprettet med gyldig kinematisk mesh-desc', deck and all(w.last_desc['chk'].values()) and not w.errors, str(w.errors))
    check('parkering: fetch (0x414050) før første poselesing', 0 <= i_fetch < i_pose, '%d < %d' % (i_fetch, i_pose))
    check('parkering: dekkets pose settes før kollisjon PÅ, og PÅ er siste PhysX-kall', 0 <= i_dpose < i_on and i_on == max(i for i, c in enumerate(lg) if c[0] != 'tw2'))
    check('parkering: dekkpose == skrogpose', w.objs[deck]['pose'] == st['pose'])
    check('parkering: dekk kollisjon PÅ, skrog frosset og kollisjon PÅ', w.objs[deck]['aflags'] & 1 == 0 and st['bflags'] & 0x7e == 0x7e and st['aflags'] & 1 == 0)
    check('parkering: skroget aldri tint på veien (ingen clearBodyFlag)', not any(c[2] == 'clearBodyFlag' for c in lg if c[0] == 'actor'))
    check('parkering: alle 148 skrogformer i gruppe 14, gamle grupper lagret', all(w.objs[s]['group'] == 14 for s in st['shapes']))
    check('parkering: dekket arver skrogets userData, aktørgruppe, form-userData og materiale',
          w.last_desc['userdata'] == 0x5000aaaa and w.last_desc['group'] == 7 and w.last_desc['shape_ud'] == 0x6000bbbb and w.last_desc['material'] == 3)
    check('parkering: dekket har navnemerket', w.objs[deck]['name'] == C['TAG'])
    check('parkering: H2 bevarer ebx/esi/edi/ebp', regs_ok)
    check('parkering: minnestrømmen gitt til createTriangleMesh, posisjon nullstilt', w.stream_arg == C['STREAM_OBJ'] and w.u32(C['STREAM_POS']) == 0)
    w.mu.mem_write(SIMFLAG, struct.pack('<I', 0))
    # V: ingen endring -> ingenting skjer; registre/xmm bevares
    n0 = len(w.log); ok = v_site(w, boat)
    check('V: uendret pose -> dekket blir stående; alle registre, xmm0-7 og eax-resultat riktig', ok and w.objs[deck]['aflags'] & 1 == 0
          and not any(c[2] in ('raiseActorFlag', 'setGroup') for c in calls(w, n0) if c[0] != 'tw2'))
    # andre tick-kall for samme skip (ny parkering uten fører) -> ingen dobbel aktør
    nact = len(w.objs[w.scene]['actors']); site_h2(w, boat)
    check('parkering x2: fortsatt ett dekk (ingen dobbel aktør)', len(w.objs[w.scene]['actors']) == nact and deck_of(w) == deck)
    # G-vakter mens parkert
    n0 = len(w.log); w.run(0x70977b, 0x70978f, dict(esi=hull, eax=w.vt['actor']))
    check('G2: clearBodyFlag hoppes over for parkert skrog', not any(c[2] == 'clearBodyFlag' for c in calls(w, n0) if c[0] == 'actor') and st['bflags'] & 0x7e == 0x7e and not w.errors, str(w.errors))
    n0 = len(w.log); w.run(0x707a46, 0x707a54, dict(esi=hull))
    check('G1: clearBodyFlag hoppes over for parkert skrog', st['bflags'] & 0x7e == 0x7e and not w.errors)
    n0 = len(w.log); w.run(0x4fde47, 0x4fde69, dict(esi=hull))
    check('G3: clearBodyFlag hoppes over for parkert skrog', st['bflags'] & 0x7e == 0x7e and not w.errors)
    shp = st['shapes'][5]; w.run(0x7097d8, 0x7097e6, dict(esi=hull, eax=st['arr'], edi=5))
    e = w.entries()[0]
    check('GS: setGroup(3) på parkert skrog huskes, formen beholder 14', w.objs[shp]['group'] == 14 and e['pending'] == 3 and not w.errors, str(e))
    # ombordstigning
    n0 = len(w.log); setdriver(w, boat, HERO)
    check('ombord: dekk kollisjon AV straks (H1), grupper tilbake (ventende 3)', w.objs[deck]['aflags'] & 1 and all(w.objs[s]['group'] == 3 for s in st['shapes']))
    lg = calls(w, n0)
    i_off = next(i for i, c in enumerate(lg) if c[0] == 'actor' and c[1] == deck and c[2] == 'raiseActorFlag')
    i_fr = next(i for i, c in enumerate(lg) if c[0] == 'actor' and c[1] == hull and c[2] == 'raiseBodyFlag')
    check('ombord: dekket av før SetDriver-frysingen', i_off < i_fr)
    n0 = len(w.log); site_h2(w, boat)
    check('ombord: tick med fører -> original 0x7079c0(0) tiner skroget (G1 slipper gjennom)', st['bflags'] & 0x7e == 0 and st['aflags'] & 1 == 0 and w.objs[deck]['aflags'] & 1 and not w.errors, str(w.errors))
    ok = v_site(w, boat)
    check('V under seiling: ingenting skjer', ok and w.objs[deck]['aflags'] & 1)
    # ny exit + parkering gjenbruker samme dekk
    setdriver(w, boat, 0); site_h2(w, boat)
    check('exit #2: samme dekk gjenbrukes og slås PÅ', deck_of(w) == deck and w.objs[deck]['aflags'] & 1 == 0 and len([a for a in w.objs[w.scene]['actors'] if w.objs[a]['kin']]) == 1)
    # V: skroget flytter seg (antakelse A1 brutt) -> fail-closed
    st['pose'][9] += 0.5; n0 = len(w.log); ok = v_site(w, boat)
    check('V: skrogposen endret -> dekket AV, grupper tilbake (fail-closed), registre bevart', ok and w.objs[deck]['aflags'] & 1 and all(w.objs[s]['group'] != 14 for s in st['shapes']))
    check('ingen feil i scenario 1', not w.errors, str(w.errors))
    if C.get('DIAG'):
        lines = [l.decode() for l in w.filelog]
        koder = [int(l.split()[1], 16) for l in lines]
        rekke = [0x0f, 0x11, 0x12, 0x13, 0x14, 0x15, 0x16, 0x17, 0x20, 0x21, 0x28, 0x22, 0x23, 0x25]
        it = iter(koder)
        check('logg: linjeformat og forventet rekkefølge ved første parkering', all(len(l) == 33 and l.startswith('DEKK ') and l.endswith('\r\n') for l in lines) and bool(lines)
              and all(k in it for k in rekke), ' | '.join(l.strip() for l in lines[:18]))

    # ---- 2: teleport (H4) -------------------------------------------------------------------------------------
    w = World(img, L, C); hull = w.new_actor(148); boat, phys = w.new_boat(hull)
    w.mu.mem_write(boat + 0x3e4, struct.pack('<I', 0)); site_h2(w, boat); deck = deck_of(w)
    newpose = [0, 1, 0, -1, 0, 0, 0, 0, 1, 500.0, -40.0, 2.0]; w.tele_hull = hull; w.tele_pose = newpose
    h4 = w.u32(0xca4488)
    w.call(h4, boat, [1, 2, 3])
    check('teleport: vtabell-slot peker på H4', h4 == L['h4_stub'])
    check('teleport: original 0x70bbe0 kjørt, dekket følger ny skrogpose, fortsatt PÅ', ('tw2', 'teleport') in w.log and w.objs[deck]['pose'] == newpose and w.objs[deck]['aflags'] & 1 == 0 and not w.errors, str(w.errors))
    check('teleport: H4 returnerer med ret 0xc og bevarer ebx/esi/edi/ebp', w.mu.reg_read(R['esp']) == STACK + 0xf0000 and
          all(w.mu.reg_read(R[k]) == v for k, v in dict(ebx=0x11111111, esi=0x22222222, edi=0x33333333, ebp=0x44444444).items()))
    ok = v_site(w, boat)
    check('teleport: V ser ingen avvik etterpå', ok and w.objs[deck]['aflags'] & 1 == 0)

    # ---- 3: lasting (vt[12]-frys) med foreldet innslag og gjenbrukt adresse -----------------------------------
    w = World(img, L, C); hull = w.new_actor(148); boat, phys = w.new_boat(hull)
    site_h2(w, boat); old_deck = deck_of(w)
    # "lasting": ny scene, gamle aktører borte uten R (verste tilfelle), fysikkobjektet gjenbrukes, ny skrogaktør
    w.kill(old_deck); w.kill(hull)
    w.scene = w.new_scene(); hull2 = w.new_actor(148, scene=w.scene)
    rec = w.u32(w.u32(phys + 0x4c)); w.mu.mem_write(rec, struct.pack('<I', hull2))
    w.mu.mem_write(boat + 0x17c, struct.pack('<I', HERO))
    w.mu.mem_map(HERO, 0x1000); w.mu.mem_write(HERO + 4, struct.pack('<I', 100))
    w.run(0x7ab219, 0x7ab22c, dict(esi=boat))                         # vt[12]: push 1 / mov ecx,esi / teller=5 / call (H3)
    check('lasting: H3 rører ikke den døde aktøren (ingen feil), innslaget forkastes', not w.errors and not any(e['hull'] == hull for e in w.entries()), str(w.errors))
    w.mu.mem_write(boat + 0x17c, struct.pack('<I', 0))
    site_h2(w, boat); e = w.entries()
    check('lasting: nytt dekk i den nye scenen, akkurat ett', len(e) == 1 and e[0]['hull'] == hull2 and e[0]['deck'] in w.objs[w.scene]['actors']
          and sum(1 for a in w.objs[w.scene]['actors'] if w.objs[a]['kin']) == 1 and not w.errors, str(w.errors))

    # ---- 4: fjerning / strømming ut (R i ekte 0x5c7a80) og inn igjen -----------------------------------------
    w = World(img, L, C); hull = w.new_actor(148); boat, phys = w.new_boat(hull)
    site_h2(w, boat); deck = deck_of(w)
    w.release_on_tw2 = [hull]
    n0 = len(w.log); w.call(0x5c7a80, phys, [boat])
    lg = calls(w, n0)
    i_rel = next((i for i, c in enumerate(lg) if c[0] == 'scene' and c[2] == 'releaseActor'), 99)
    i_tw2 = next((i for i, c in enumerate(lg) if c == ('tw2', 'tw2_slipp_aktører')), -1)
    check('fjerning: R frigjør dekket før TW2 frigjør skroget', 0 <= i_rel < i_tw2 and not w.objs[deck]['alive'] and not w.errors, '%d < %d %s' % (i_rel, i_tw2, w.errors))
    check('fjerning: innslaget slettet, ingen foreldreløs dekksaktør', not w.entries() and not any(w.objs[a]['kin'] for a in w.objs[w.scene]['actors']))
    # strømming inn: samme fysikkobjekt, ny skrogaktør
    hull2 = w.new_actor(148); rec = w.u32(w.u32(phys + 0x4c)); w.mu.mem_write(rec, struct.pack('<I', hull2)); w.mu.mem_write(phys + 0x78, bytes([0x0c]))
    site_h2(w, boat)
    check('strømming inn: ett nytt dekk', sum(1 for a in w.objs[w.scene]['actors'] if w.objs[a]['kin']) == 1 and deck_of(w) != deck and not w.errors, str(w.errors))

    # ---- 4b: TW2 river fysikken ~4 s etter parkering og bygger den på nytt (statisk skrog) -> V lager dekket igjen
    w = World(img, L, C); hull = w.new_actor(148); boat, phys = w.new_boat(hull)
    site_h2(w, boat); d1 = deck_of(w)
    w.release_on_tw2 = [hull]; w.call(0x5c7a80, phys, [boat])
    hs = w.new_actor(148, dynamic=False); rec = w.u32(w.u32(phys + 0x4c)); w.mu.mem_write(rec, struct.pack('<I', hs)); w.mu.mem_write(phys + 0x78, bytes([0x0a]))
    ok1 = v_site(w, boat); d2 = deck_of(w)
    check('gjenoppbygging: V lager nytt dekk på det nye (statiske) skroget', ok1 and d2 and d2 != d1 and w.objs[d2]['aflags'] & 1 == 0
          and all(w.objs[x]['group'] == 14 for x in w.objs[hs]['shapes']) and w.objs[d2]['pose'] == w.objs[hs]['pose'] and not w.errors, str(w.errors))
    for _ in range(3): v_site(w, boat)
    check('gjenoppbygging: flere ticks gir fortsatt ett dekk', sum(1 for a in w.objs[w.scene]['actors'] if w.objs[a]['kin']) == 1 and not w.errors)
    w.mu.mem_map(HERO, 0x1000); w.mu.mem_write(HERO + 4, struct.pack('<I', 100)); setdriver(w, boat, HERO)
    for _ in range(2): v_site(w, boat)
    check('gjenoppbygging: med fører lager V ikke dekk, dekket er AV', w.objs[d2]['aflags'] & 1 and not w.errors)
    # TW2-båt: V gjør ingenting
    w = World(img, L, C); h = w.new_actor(19); b, p = w.new_boat(h); v_site(w, b)
    check('TW2-båt: V lager ikke dekk', not w.entries() and not w.errors)

    # ---- 5: scenenedriving uten R, ABA: ny aktør på samme adresse -----------------------------------------------
    w = World(img, L, C); hull = w.new_actor(148); boat, phys = w.new_boat(hull)
    site_h2(w, boat); deck = deck_of(w)
    w.kill(deck); w.objs[hull]['alive'] = True                         # dekket borte med gammel scene; skrogadressen "gjenbrukt"
    w.objs[w.scene]['actors'].remove(deck); w.objs[hull]['bflags'] = 0x7e
    n0 = len(w.log); w.run(0x4fde47, 0x4fde69, dict(esi=hull))
    check('nedriving: G3 tiner skroget som normalt (dødt dekk -> ikke parkert), ingen kall på dødt dekk',
          w.objs[hull]['bflags'] & 0x7e == 0 and not w.errors, str(w.errors))
    w.objs[hull]['bflags'] = 0x7e; site_h2(w, boat)
    check('nedriving: ny parkering lager nytt dekk uten å røre det døde', deck_of(w) != deck and w.objs[deck_of(w)]['alive'] and not w.errors, str(w.errors))

    # ---- 6: to skip --------------------------------------------------------------------------------------------
    w = World(img, L, C); hA = w.new_actor(148); bA, pA = w.new_boat(hA); hB = w.new_actor(148, userdata=0x5000cccc); bB, pB = w.new_boat(hB)
    site_h2(w, bA); site_h2(w, bB); e = w.entries()
    dA = next(x['deck'] for x in e if x['hull'] == hA); dB = next(x['deck'] for x in e if x['hull'] == hB)
    check('to skip: to innslag, to dekk', len(e) == 2 and dA != dB and w.objs[dA]['aflags'] & 1 == 0 and w.objs[dB]['aflags'] & 1 == 0)
    w.release_on_tw2 = [hA]; w.call(0x5c7a80, pA, [bA])
    check('to skip: fjerning av A frigjør bare As dekk', not w.objs[dA]['alive'] and w.objs[dB]['alive'] and w.objs[dB]['aflags'] & 1 == 0 and len(w.entries()) == 1 and not w.errors, str(w.errors))
    st = w.objs[hB]; w.mu.mem_map(HERO, 0x1000); w.mu.mem_write(HERO + 4, struct.pack('<I', 100)); setdriver(w, bB, HERO)
    check('to skip: ombordstigning på B slår av Bs dekk', w.objs[dB]['aflags'] & 1 and not w.errors)

    # ---- 7: TW2-båt (19 former) og feilveier ---------------------------------------------------------------------
    w = World(img, L, C); h = w.new_actor(19); b, p = w.new_boat(h)
    n0 = len(w.log); site_h2(w, b)
    check('TW2-båt: gammel oppførsel (tines, ingen dekk)', w.objs[h]['bflags'] & 0x7e == 0 and not w.entries() and not any(w.objs[a]['kin'] for a in w.objs[w.scene]['actors']) and not w.errors)
    n0 = len(w.log); w.run(0x4fde47, 0x4fde69, dict(esi=h)); w.objs[h]['bflags'] = 0x7e; w.run(0x4fde47, 0x4fde69, dict(esi=h))
    check('TW2-båt: G3 tiner som før', w.objs[h]['bflags'] & 0x7e == 0)
    for lab, kw in (('createTriangleMesh = NULL', dict(mesh_ok=False)), ('createActor = NULL', dict(create_ok=False))):
        w = World(img, L, C, **kw); h = w.new_actor(148); b, p = w.new_boat(h)
        site_h2(w, b); site_h2(w, b)
        st = w.objs[h]
        ncreate = sum(1 for c in w.log if c[0] == 'scene' and c[2] == 'createActor'); nmesh = sum(1 for c in w.log if c[0] == 'sdk')
        check('feilvei %s: ingen dekk, skrog frosset med kollisjon PÅ og uendrede grupper, ingen gjentatte forsøk' % lab,
              not any(w.objs[a]['kin'] for a in w.objs[w.scene]['actors']) and st['bflags'] & 0x7e == 0x7e and st['aflags'] & 1 == 0
              and all(w.objs[s]['group'] == 0 for s in st['shapes']) and ncreate <= 1 and nmesh <= 1 and not w.errors, str(w.errors))
    w = World(img, L, C); h = w.new_actor(148); b, p = w.new_boat(h)
    w.objs[h]['dynamic'] = True
    # ikke frosset ved PARK_ON er umulig via H2 (H2 fryser selv); test is_frozen-vakten direkte gjennom H4 etter manuell tining
    site_h2(w, b); d = deck_of(w); w.objs[h]['bflags'] = 0; w.tele_hull = h; w.tele_pose = w.objs[h]['pose']
    w.call(w.u32(0xca4488), b, [0, 0, 0])
    check('ikke frosset ved teleport: dekket AV (fail-closed)', w.objs[d]['aflags'] & 1 and not w.errors)
    # full tabell
    w = World(img, L, C); boats = []
    for i in range(9):
        h = w.new_actor(148); b, p = w.new_boat(h); boats.append((b, h)); site_h2(w, b)
    check('full tabell (9. skip): ingen dekk for det niende, ingen feil', len(w.entries()) == 8 and sum(1 for a in w.objs[w.scene]['actors'] if w.objs[a]['kin']) == 8
          and all(w.objs[s]['group'] == 0 for s in w.objs[boats[8][1]]['shapes']) and not w.errors)

    # ---- 8: minnestrømmen (A3) ---------------------------------------------------------------------------------------
    w = World(img, L, C); ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
    T = 0x0d800000; w.mu.mem_map(T, 0x10000); OUTB = T + 0x8000
    vt = w.u32(C['STREAM_OBJ'])
    def m(i): return w.u32(vt + 4 * i)
    mesh = C['mesh']; seq = []; pos = 0
    prog = 'mov dword ptr [%#x], 0\n' % C['STREAM_POS']; o = 0
    pat = [1, 2, 4, 4, 8, 37, 1, 4, 100]
    while pos < len(mesh):
        for n in pat:
            if pos >= len(mesh): break
            n = min(n, len(mesh) - pos)
            if n in (1, 2) or (n == 4 and len(seq) % 2 == 0):
                idx = {1: 1, 2: 2, 4: 3}[n]
                prog += 'mov ecx, %#x\ncall dword ptr [%#x]\nmov dword ptr [%#x], eax\n' % (C['STREAM_OBJ'], vt + 4 * idx, OUTB + o)
            elif n == 4:
                prog += 'mov ecx, %#x\ncall dword ptr [%#x]\nfstp dword ptr [%#x]\n' % (C['STREAM_OBJ'], vt + 16, OUTB + o)
            elif n == 8:
                prog += 'mov ecx, %#x\ncall dword ptr [%#x]\nfstp qword ptr [%#x]\n' % (C['STREAM_OBJ'], vt + 20, OUTB + o)
            else:
                prog += 'push %d\npush %#x\nmov ecx, %#x\ncall dword ptr [%#x]\n' % (n, OUTB + o, C['STREAM_OBJ'], vt + 24)
            seq.append((o, n)); o += 8 if n <= 8 else n; pos += n
        if len(seq) > 60: break
    prog += 'ret\n'
    code = bytes(ks.asm(prog, T)[0]); w.mu.mem_write(T, code); w.call(T)
    got = b''.join(bytes(w.mu.mem_read(OUTB + a, n)) for a, n in seq)
    check('minnestrøm: blandede lesinger gir nøyaktig meshbytene i rekkefølge', got == mesh[:len(got)] and w.u32(C['STREAM_POS']) == len(got) and not w.errors, '%d byte' % len(got))
    rest = len(mesh) - w.u32(C['STREAM_POS'])
    BIG = 0x0a000000; w.mu.mem_map(BIG, (rest + 0x1fff) & ~0xfff)
    prog = 'push %d\npush %#x\nmov ecx, %#x\ncall dword ptr [%#x]\nmov ecx, %#x\ncall dword ptr [%#x]\nmov dword ptr [%#x], eax\nret\n' % (
        rest, BIG, C['STREAM_OBJ'], vt + 24, C['STREAM_OBJ'], vt + 12, OUTB)
    T2 = T + 0x4000; code = bytes(ks.asm(prog, T2)[0]); w.mu.mem_write(T2, code); w.call(T2, limit=50_000_000)  # ny adresse: unicorn cacher oversatt kode
    tail = bytes(w.mu.mem_read(BIG, rest))
    check('minnestrøm: resten via readBuffer = slutten av meshen; lesing forbi slutten gir 0 og ingen overløp',
          tail == mesh[len(mesh) - rest:] and w.u32(OUTB) == 0 and w.u32(C['STREAM_POS']) == len(mesh) and not w.errors, '%s pos=%d len=%d out=%#x tail_ok=%s' % (str(w.errors)[:200], w.u32(C['STREAM_POS']), len(mesh), w.u32(OUTB), tail == mesh[len(mesh) - rest:]))
    prog = 'mov ecx, %#x\npush 7\ncall dword ptr [%#x]\nmov dword ptr [%#x], eax\nret\n' % (C['STREAM_OBJ'], vt + 4 * 7, OUTB)
    T3 = T + 0x6000; code = bytes(ks.asm(prog, T3)[0]); w.mu.mem_write(T3, code); w.call(T3)
    check('minnestrøm: store* returnerer this og rydder stakken', w.u32(OUTB) == C['STREAM_OBJ'] and w.mu.reg_read(R['esp']) == STACK + 0xf0000 and not w.errors, '%#x %#x %s' % (w.u32(OUTB), w.mu.reg_read(R['esp']), w.errors))
    return all(res)
