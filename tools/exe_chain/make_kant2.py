"""Sektorkant-sperre MED LYD (kant2): som make_kant.py, pluss to lydsignaler (Rancor 24.12):
  - forsøk på å gå fra roret mens det er sperret: RCMusket\dry.wav (klikk, finnes fra musket-oppsettet)
  - når skipet seiles inn igjen så avstigning blir tillatt (mens helten står ved roret): RCMusket\ready.wav (flintlås klar)
Lyd spilles med winmm PlaySoundA (asynkron, filnavn), slått opp med GetModuleHandleA/GetProcAddress som i patch_flintlock.py.
Tilstanden sjekkes i båtens tick (krok 0x7abd4d, mov eax,[esi+0x168]; kjører hver frame etter parkeringsnedtellingen) høyst hvert
200. ms, bare når heltens båt (helt+0x140) er denne båten. Tilstand: 0 = ikke ved roret, 1 = tillatt, 2 = sperret; ready.wav bare ved 2 -> 1.
Ikon på skjermen kommer i en egen runde.

Sektorkant-sperre: helten kan ikke gå fra roret når skipets skrog ligger for nær en sektorgrense.

Hvorfor (docs/rc-skonnert-fase3-dekk.md §4): posisjoner i TW2 er sektorlokale, 0..5120 i x og y (exe-en klemmer til [0, 5120],
0x4e9174 / konstant 0xc8d698). Går helten over grensen, bytter han til nabosektorens ramme mens et parkert skip blir liggende
i den gamle sektoren, og han faller i sjøen. Derfor nektes avstigning til hele skroget ligger innenfor sektoren med margin.

Kallsted (sporet statisk):
  - Spillerens avstigning er heltkommando 0x1b i kommandofordeleren 0x52e140 (hopptabell 0x52e52c/0x52e5b4) -> case 0x52e2c3
    -> 0x52c7c0 (eneste kaller). 0x52c7c0 kaller 0x5287d0 (SetDriver(0), SetBoat(0), helten 40 fram, vt+0x118).
  - Tvungne avstigninger (død, skript, teleport, båtens setter 0x7aac10/0x7aac50, nettverk) går andre veier og røres ikke.
Krok: 0x52c7c0 (push esi; mov esi,ecx; mov eax,[esi+0x24]) -> KSTUB. Har helten en båt (hero+0x140), leses båtens
fysikkobjekt (båt+0x9c, aktørliste +0x4c..+0x50, samme vei som kollisjonsdumpen). For hver form i hver aktør:
NxShape::getWorldBounds (vt+0x10, NxBounds3 min/maks). Ligger noen form med min x/y < MARGIN eller maks x/y > 5120 - MARGIN,
returnerer 0x52c7c0 uten å gjøre noe (helten blir ved roret). Ellers kjører originalen uendret. Mangler båt, fysikkobjekt eller
aktør, kjører originalen. Grensen bindes altså til skrogets faktiske former og posisjon/retning, ikke til et fast tall.
MARGIN = 30 (3 m): rom for kapselradius (ANTATT < 10) + avdrift/avrunding (20). Kollisjon og sektorgrenser endres ikke.
Teller for blokkeringer på DAT+0x40 (bare til feilsøking).
usage: make_kant.py <exit40_park inn> <ut> [skip_dump.bin for emulering med ekte former]"""
import struct, hashlib, sys, math, pefile, keystone
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_PROT_ALL
from unicorn.x86_const import *
IN, OUT = sys.argv[1:3]; DUMP = sys.argv[3] if len(sys.argv) > 3 else None
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); orig = bytes(data)
pe = pefile.PE(IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - IB)
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('PASS' if ok else 'FAIL', n, info)
SITE, BACK, CALLDM, EPI = 0x52c7c0, 0x52c7c6, 0x52c7e5, 0x52c800
TSITE, TBACK = 0x7abd4d, 0x7abd53
GMH, GPA, GTC, HERO_PTR = 0xc7c2a8, 0xc7c2a4, 0xc7c234, 0xdd4b6c
CODE, DAT = 0xf10100, 0xf10800
SECT, MARGIN = 5120.0, 30.0
BND, OKV, NSHK, NBLOKK, LO, HI = DAT, DAT + 0x20, DAT + 0x24, DAT + 0x40, DAT + 0x30, DAT + 0x34
G_STATE, G_LAST, NREADY, NDRY = DAT + 0x44, DAT + 0x48, DAT + 0x4c, DAT + 0x50
WINMM, PSN, READY, DRY = DAT + 0x100, DAT + 0x10a, DAT + 0x120, DAT + 0x140
STRS = {WINMM: b'winmm.dll\0', PSN: b'PlaySoundA\0', READY: b'RCMusket\\ready.wav\0', DRY: b'RCMusket\\dry.wav\0'}
check('inn = exit40_park (43c01c5f...)', sha(orig).startswith('43c01c5f80b1c213'))
check('0x52c7c0 = push esi; mov esi,ecx; mov eax,[esi+0x24]', bytes(data[off(SITE):off(SITE) + 6]) == bytes.fromhex('568bf18b4624'))
check('0x52c800 = pop esi; ret', bytes(data[off(EPI):off(EPI) + 2]) == bytes.fromhex('5ec3'))
check('kommando 0x1b -> 0x52e2c3 -> call 0x52c7c0', struct.unpack_from('<I', data, off(0x52e52c) + 4 * data[off(0x52e5b4) + 0x1a])[0] == 0x52e2c3
      and bytes(data[off(0x52e2c5):off(0x52e2c5) + 5]) == b'\xe8' + struct.pack('<i', SITE - (0x52e2c5 + 5)))
check('sektorstørrelse 5120.0 på 0xc8d698', struct.unpack_from('<f', data, off(0xc8d698))[0] == SECT)
check('0x7abd4d = mov eax,[esi+0x168]; test eax,eax', bytes(data[off(TSITE):off(TSITE) + 8]) == bytes.fromhex('8b866801000085c0'))
check('0xf10100..0xf10a00 ledig', not any(data[off(CODE):off(CODE) + 0x900]))
ASM = f"""
kstub:
    push esi
    mov esi, ecx
    mov eax, dword ptr [esi+0x140]
    test eax, eax
    jz korig
    pushad
    push eax
    call kantsjekk
    add esp, 4
    mov dword ptr [{OKV:#x}], eax
    popad
    cmp dword ptr [{OKV:#x}], 0
    jne korig
    inc dword ptr [{NBLOKK:#x}]
    mov dword ptr [{G_STATE:#x}], 2
    push {DRY:#x}
    call lyd
    add esp, 4
    inc dword ptr [{NDRY:#x}]
    pop esi
    ret
korig:
    mov eax, dword ptr [esi+0x24]
    jmp {BACK:#x}
lyd:
    pushad
    push {WINMM:#x}
    call dword ptr [{GMH:#x}]
    test eax, eax
    jz lyd_slutt
    push {PSN:#x}
    push eax
    call dword ptr [{GPA:#x}]
    test eax, eax
    jz lyd_slutt
    push 0x20003
    push 0
    push dword ptr [esp+44]
    call eax
lyd_slutt:
    popad
    ret
tstub:
    pushad
    push esi
    call tikk
    add esp, 4
    popad
    mov eax, dword ptr [esi+0x168]
    jmp {TBACK:#x}
tikk:
    mov ecx, dword ptr [esp+4]
    mov eax, dword ptr [{HERO_PTR:#x}]
    test eax, eax
    jz t_ingen
    cmp dword ptr [eax+0x140], ecx
    jne t_ingen
    call dword ptr [{GTC:#x}]
    mov edx, eax
    sub edx, dword ptr [{G_LAST:#x}]
    cmp edx, 200
    jb t_ret
    mov dword ptr [{G_LAST:#x}], eax
    push dword ptr [esp+4]
    call kantsjekk
    add esp, 4
    test eax, eax
    jz t_blokk
    cmp dword ptr [{G_STATE:#x}], 2
    jne t_ok
    push {READY:#x}
    call lyd
    add esp, 4
    inc dword ptr [{NREADY:#x}]
t_ok:
    mov dword ptr [{G_STATE:#x}], 1
    ret
t_blokk:
    mov dword ptr [{G_STATE:#x}], 2
    ret
t_ingen:
    mov dword ptr [{G_STATE:#x}], 0
t_ret:
    ret
kantsjekk:
    push ebx
    push esi
    push edi
    push ebp
    mov eax, dword ptr [esp+20]
    mov edi, dword ptr [eax+0x9c]
    test edi, edi
    jz kok
    test byte ptr [edi+0x78], 0xc
    jz kok
    mov ebx, dword ptr [edi+0x4c]
kal:
    cmp ebx, dword ptr [edi+0x50]
    jae kok
    mov esi, dword ptr [ebx]
    test esi, esi
    jz knext
    mov esi, dword ptr [esi]
    test esi, esi
    jz knext
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
    mov dword ptr [{NSHK:#x}], eax
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x50]
    mov ebp, eax
    xor esi, esi
ksl:
    cmp esi, dword ptr [{NSHK:#x}]
    jae knext
    mov ecx, dword ptr [ebp+esi*4]
    test ecx, ecx
    jz ksn
    push {BND:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x10]
    movss xmm0, dword ptr [{BND:#x}]
    comiss xmm0, dword ptr [{LO:#x}]
    jb kblokk
    movss xmm0, dword ptr [{BND + 4:#x}]
    comiss xmm0, dword ptr [{LO:#x}]
    jb kblokk
    movss xmm0, dword ptr [{BND + 12:#x}]
    comiss xmm0, dword ptr [{HI:#x}]
    ja kblokk
    movss xmm0, dword ptr [{BND + 16:#x}]
    comiss xmm0, dword ptr [{HI:#x}]
    ja kblokk
ksn:
    inc esi
    jmp ksl
knext:
    add ebx, 4
    jmp kal
kok:
    mov eax, 1
    jmp kend
kblokk:
    xor eax, eax
kend:
    pop ebp
    pop edi
    pop esi
    pop ebx
    ret
"""
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
code = bytes(ks.asm(ASM, CODE)[0])
check('kode passer i hulen', len(code) < 0x700, '%d byte' % len(code))
new = bytearray(data)
new[off(CODE):off(CODE) + len(code)] = code
new[off(LO):off(LO) + 8] = struct.pack('<2f', MARGIN, SECT - MARGIN)
new[off(SITE):off(SITE) + 6] = b'\xe9' + struct.pack('<i', CODE - (SITE + 5)) + b'\x90'
TSTUB = CODE + code.index(bytes(ks.asm('pushad\npush esi', 0)[0]) + b'\xe8')
new[off(TSITE):off(TSITE) + 6] = b'\xe9' + struct.pack('<i', TSTUB - (TSITE + 5)) + b'\x90'
for a, b in STRS.items(): new[off(a):off(a) + len(b)] = b
check('kroken hopper til KSTUB', bytes(ks.asm('jmp %#x' % CODE, SITE)[0]) == bytes(new[off(SITE):off(SITE) + 5]))

# ---------------- emulering: hele den patchede exe-en, falske fysikkobjekter med ekte x86-stubber
STOP, HEAP, STACK = 0x0f000000, 0x0c000000, 0x0b000000
def world(img):
    mu = Uc(UC_ARCH_X86, UC_MODE_32); p = pefile.PE(data=img)
    mu.mem_map(IB, (p.OPTIONAL_HEADER.SizeOfImage + 0xfff) & ~0xfff)
    for s in p.sections: mu.mem_write(IB + s.VirtualAddress, s.get_data()[:s.SizeOfRawData])
    for b, n in ((STOP, 0x1000), (HEAP, 0x400000), (STACK, 0x100000)): mu.mem_map(b, n, UC_PROT_ALL)
    mu.mem_write(STOP, b'\xf4'); return mu
class Heap:
    def __init__(s, mu): s.mu, s.p = mu, HEAP
    def alloc(s, n, b=b''):
        a = s.p; s.p += (n + 15) & ~15; s.mu.mem_write(a, b.ljust(n, b'\0')); return a
    def fn(s, asm):
        b = bytes(ks.asm(asm, s.p)[0]); return s.alloc(len(b) + 1, b)
def boat_setup(mu, h, actors, physflags=0xc):
    """actors: liste av lister med AABB (minx,miny,minz,maxx,maxy,maxz). Lager vtabeller for aktør og form."""
    wb = h.fn('mov eax, dword ptr [esp+4]\n' + ''.join('mov edx, dword ptr [ecx+%d]\nmov dword ptr [eax+%d], edx\n' % (4 + 4 * i, 4 * i) for i in range(6)) + 'ret 4')
    svt = h.alloc(0x100, b''.join(struct.pack('<I', wb if o == 0x10 else 0xdeadbeef) for o in range(0, 0x100, 4)))
    entries = []
    for shapes in actors:
        arr = h.alloc(4 * max(1, len(shapes)), b''.join(struct.pack('<I', h.alloc(32, struct.pack('<I6f', svt, *bb))) for bb in shapes))
        nb = h.fn('mov eax, %d\nret' % len(shapes)); gs = h.fn('mov eax, %#x\nret' % arr)
        avt = h.alloc(0x100, b''.join(struct.pack('<I', {0x4c: nb, 0x50: gs}.get(o, 0xdeadbeef)) for o in range(0, 0x100, 4)))
        act = h.alloc(16, struct.pack('<I', avt)); entries.append(h.alloc(4, struct.pack('<I', act)))
    lst = h.alloc(4 * max(1, len(entries)), b''.join(struct.pack('<I', e) for e in entries))
    phys = h.alloc(0x100); mu.mem_write(phys + 0x78, bytes([physflags]))
    mu.mem_write(phys + 0x4c, struct.pack('<2I', lst, lst + 4 * len(entries)))
    boat = h.alloc(0x400); mu.mem_write(boat + 0x9c, struct.pack('<I', phys)); return boat
LOGP, LOGN, TICK = HEAP + 0x3f0000, HEAP + 0x3f0004, HEAP + 0x3f0008
def fakes(mu, h, tick=100000):
    """falske GetModuleHandleA / GetProcAddress / PlaySoundA / GetTickCount i IAT-cellene"""
    ps = h.fn('mov eax, dword ptr [esp+4]\nmov dword ptr [%#x], eax\ninc dword ptr [%#x]\ncmp dword ptr [esp+12], 0x20003\njne bad\nmov eax, 1\nret 0xc\nbad:\nhlt' % (LOGP, LOGN))
    gpa = h.fn('mov eax, %#x\nret 8' % ps); gmh = h.fn('mov eax, 0x1234\nret 4'); gtc = h.fn('mov eax, dword ptr [%#x]\nret' % TICK)
    for cell, f in ((GPA, gpa), (GMH, gmh), (GTC, gtc)): mu.mem_write(cell, struct.pack('<I', f))
    mu.mem_write(TICK, struct.pack('<I', tick))
def rdu(mu, a): return struct.unpack('<I', mu.mem_read(a, 4))[0]
def cstr(mu, a): return bytes(mu.mem_read(a, 40)).split(b'\0')[0]
def run_case(boat, sect358=0, noboat=False):
    mu = world(bytes(new)); h = Heap(mu); fakes(mu, h)
    bt = boat(mu, h) if boat else 0
    sector = h.alloc(0x400); mu.mem_write(sector + 0x358, struct.pack('<I', sect358))
    hero = h.alloc(0x1000); mu.mem_write(hero + 0x24, struct.pack('<I', sector)); mu.mem_write(hero + 0x140, struct.pack('<I', 0 if noboat else bt))
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<I', STOP))
    regs = dict(ebx=0x1111, edi=0x2222, ebp=0x3333, esi=0x4444)
    for k, v in regs.items(): mu.reg_write(globals()['UC_X86_REG_' + k.upper()], v)
    mu.reg_write(UC_X86_REG_ESP, sp); mu.reg_write(UC_X86_REG_ECX, hero)
    hit = {}
    from unicorn import UC_HOOK_CODE
    def hk(m, a, sz, u):
        if a == CALLDM: hit['dm'] = (m.reg_read(UC_X86_REG_ESI), m.reg_read(UC_X86_REG_EAX)); m.emu_stop()
        if a == BACK: hit['back'] = (m.reg_read(UC_X86_REG_ESI), m.reg_read(UC_X86_REG_EAX))
    mu.hook_add(UC_HOOK_CODE, hk)
    err = None
    try: mu.emu_start(SITE, STOP, count=500000)
    except Exception as ex: err = str(ex)
    blocked = 'dm' not in hit
    kept = all(mu.reg_read(globals()['UC_X86_REG_' + k.upper()]) == v for k, v in regs.items() if k != 'esi' or blocked)
    return dict(blocked=blocked, hit=hit, err=err, hero=hero, sector=sector, kept=kept, esp=mu.reg_read(UC_X86_REG_ESP) - sp,
                eip=mu.reg_read(UC_X86_REG_EIP), nblokk=struct.unpack('<I', mu.mem_read(NBLOKK, 4))[0],
                nlyd=rdu(mu, LOGN), lyd=cstr(mu, rdu(mu, LOGP)) if rdu(mu, LOGN) else None, state=rdu(mu, G_STATE))

# Former: ekte bokser fra kollisjonsdumpen (06) hvis gitt, ellers et rektangel på skonnertens størrelse
def boxes_from_dump(path):
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; p = 16; acts = []
    for _ in range(n):
        a, dyn, grp, ns = struct.unpack_from('<4I', b, p); pose = struct.unpack_from('<12f', b, p + 16); p += 64; sh = []
        for _ in range(ns):
            typ = struct.unpack_from('<I', b, p + 4)[0]; g = struct.unpack_from('<12f', b, p + 64); dims = struct.unpack_from('<3f', b, p + 112); p += 124
            sh.append((typ, g, dims))
        acts.append((pose, sh))
    return acts
def aabbs(acts, tx, ty, th):
    """Flytt aktørens posisjon til (tx,ty) og drei th rundt z (om aktørens origo); AABB per boks = |M| h + t."""
    out = []; c, s = math.cos(th), math.sin(th)
    for pose, sh in acts:
        ax, ay = pose[9], pose[10]; L = []
        for typ, g, d in sh:
            M = [g[0:3], g[3:6], g[6:9]]; t = g[9:12]
            Rz = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
            M2 = [[sum(Rz[i][k] * M[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
            rx, ry = t[0] - ax, t[1] - ay
            t2 = (tx + c * rx - s * ry, ty + s * rx + c * ry, t[2])
            hh = [sum(abs(M2[i][j]) * d[j] for j in range(3)) for i in range(3)]
            L.append(tuple(t2[i] - hh[i] for i in range(3)) + tuple(t2[i] + hh[i] for i in range(3)))
        out.append(L)
    return out
if DUMP:
    acts = boxes_from_dump(DUMP); src = 'ekte former fra %s (%d former)' % (DUMP.split('/')[-1], sum(len(s) for _, s in acts))
    pose0 = acts[0][0]
else:
    acts = None; src = 'syntetisk rektangel 351 x 105'
def shapes_at(tx, ty, th):
    if acts: return aabbs(acts, tx, ty, th)
    c, s = abs(math.cos(th)), abs(math.sin(th)); hx = 52.5 * c + 175.5 * s; hy = 52.5 * s + 175.5 * c
    return [[(tx - hx, ty - hy, -10, tx + hx, ty + hy, 30)]]
def ext(L): return (min(b[0] for a in L for b in a), min(b[1] for a in L for b in a), max(b[3] for a in L for b in a), max(b[4] for a in L for b in a))
print('emulering med', src)
# 1) heading fra dumpen (th=0 = slik skipet lå) ved de målte posisjonene
cases = [('Alsorna-testen (5114.7, 2219.7): blokkeres', 5114.7, 2219.7, 0.0, True),
         ('stranda (3862.8, 1743.1): tillatt', 3862.8, 1743.1, 0.0, False),
         ('midt i sektoren (2560, 2560): tillatt', 2560.0, 2560.0, 0.0, False)]
for th in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2, math.pi / 4):
    cases.append(('midt i sektoren, dreid %d°: tillatt' % round(math.degrees(th)), 2560.0, 2560.0, th, False))
for nm, x, y in (('x=0', None, 2560.0), ('x=5120', None, 2560.0), ('y=0', 2560.0, None), ('y=5120', 2560.0, None)):
    for th in (0.0, math.pi / 2):
        L = shapes_at(2560.0, 2560.0, th); e = ext(L)
        # plasser skipet slik at nærmeste skrogkant ligger 29 (blokk) eller 31 (tillatt) fra grensen
        for gap, want in ((MARGIN - 1, True), (MARGIN + 1, False)):
            if nm == 'x=0': px, py = 2560.0 - (e[0] - gap), 2560.0
            elif nm == 'x=5120': px, py = 2560.0 + (SECT - gap - e[2]), 2560.0
            elif nm == 'y=0': px, py = 2560.0, 2560.0 - (e[1] - gap)
            else: px, py = 2560.0, 2560.0 + (SECT - gap - e[3])
            cases.append(('skrog %g fra %s, dreid %d°: %s' % (gap, nm, round(math.degrees(th)), 'blokkeres' if want else 'tillatt'), px, py, th, want))
for nm, x, y, th, want in cases:
    L = shapes_at(x, y, th)
    r = run_case(lambda mu, h, L=L: boat_setup(mu, h, L))
    ok = r['blocked'] == want and r['kept'] and r['err'] is None   # ved tillatt stopper emuleringen ved kallet til 0x5287d0 (esi = helten der)
    if want: ok = ok and r['esp'] == 4 and r['eip'] == STOP and r['nblokk'] == 1 and r['nlyd'] == 1 and r['lyd'] == b'RCMusket\\dry.wav' and r['state'] == 2
    else: ok = ok and r['hit']['dm'][0] == r['hero'] and r['hit']['back'] == (r['hero'], r['sector']) and r['nblokk'] == 0 and r['nlyd'] == 0
    e = ext(L)
    check('emu: ' + nm, ok, 'skrog x %.0f..%.0f y %.0f..%.0f %s' % (e[0], e[2], e[1], e[3], r['err'] or ''))
# 2) uten båt / uten fysikkobjekt / fysikk ikke klar / sektorflagg: originalen uendret
r = run_case(None, noboat=True)
check('emu: uten båt -> originalen (ingen sjekk, ingen avstigning)', 'dm' not in r['hit'] and r['hit'].get('back') == (r['hero'], r['sector']) and r['esp'] == 4 and r['eip'] == STOP and r['kept'] and r['err'] is None and r['nblokk'] == 0)
def nophys(mu, h):
    return h.alloc(0x400)
r = run_case(nophys); check('emu: båt uten fysikkobjekt -> avstigning som før', 'dm' in r['hit'] and r['kept'] and r['err'] is None)
r = run_case(lambda mu, h: boat_setup(mu, h, shapes_at(5114.7, 2219.7, 0.0), physflags=0)); check('emu: fysikk ikke opprettet (flagg 0x78) -> avstigning som før', 'dm' in r['hit'] and r['err'] is None)
r = run_case(lambda mu, h: boat_setup(mu, h, shapes_at(2560, 2560, 0.0)), sect358=1)
check('emu: sektorflagg +0x358 satt -> originalens eget hopp til pop esi; ret', not r['hit'].get('dm') and r['hit'].get('back') == (r['hero'], r['sector']) and r['esp'] == 4 and r['eip'] == STOP and r['kept'])
r = run_case(lambda mu, h: boat_setup(mu, h, [[(float('nan'),) * 6]])); check('emu: ugyldige grenser (NaN) -> blokkeres (sikker side)', r['blocked'] and r['err'] is None)
# 3) båtens tick (krok 0x7abd4d): tilstand og ready-lyd
def run_tick(shapes, driver=True, state0=0, last0=0, tick=100000, f168=0x5555):
    mu = world(bytes(new)); h = Heap(mu); fakes(mu, h, tick)
    bt = boat_setup(mu, h, shapes); mu.mem_write(bt + 0x168, struct.pack('<I', f168))
    hero = h.alloc(0x1000); mu.mem_write(hero + 0x140, struct.pack('<I', bt if driver else 0)); mu.mem_write(HERO_PTR, struct.pack('<I', hero))
    mu.mem_write(G_STATE, struct.pack('<I', state0)); mu.mem_write(G_LAST, struct.pack('<I', last0))
    regs = dict(ebx=0x1111, edi=0x2222, ebp=0x3333, esi=bt, ecx=0x7777, edx=0x8888)
    for k, v in regs.items(): mu.reg_write(globals()['UC_X86_REG_' + k.upper()], v)
    sp = STACK + 0x80000; mu.reg_write(UC_X86_REG_ESP, sp); err = None
    try: mu.emu_start(TSITE, TBACK, count=500000)
    except Exception as ex: err = str(ex)
    kept = all(mu.reg_read(globals()['UC_X86_REG_' + k.upper()]) == v for k, v in regs.items())
    return dict(err=err, eip=mu.reg_read(UC_X86_REG_EIP), eax=mu.reg_read(UC_X86_REG_EAX), esp=mu.reg_read(UC_X86_REG_ESP) - sp, kept=kept,
                state=rdu(mu, G_STATE), last=rdu(mu, G_LAST), nlyd=rdu(mu, LOGN), lyd=cstr(mu, rdu(mu, LOGP)) if rdu(mu, LOGN) else None, nready=rdu(mu, NREADY))
MID, EDGE = shapes_at(2560.0, 2560.0, 0.0), shapes_at(5114.7, 2219.7, 0.0)
def tick_ok(r): return r['err'] is None and r['eip'] == TBACK and r['eax'] == 0x5555 and r['esp'] == 0 and r['kept']
r = run_tick(MID); check('tick: ved roret midt i sektoren -> tillatt (1), ingen lyd', tick_ok(r) and r['state'] == 1 and r['nlyd'] == 0 and r['last'] == 100000)
r = run_tick(EDGE); check('tick: ved roret ved sektorgrensen -> sperret (2), ingen lyd', tick_ok(r) and r['state'] == 2 and r['nlyd'] == 0)
r = run_tick(MID, state0=2); check('tick: sperret -> tillatt: ready.wav én gang', tick_ok(r) and r['state'] == 1 and r['nlyd'] == 1 and r['lyd'] == b'RCMusket\\ready.wav' and r['nready'] == 1)
r = run_tick(MID, state0=1); check('tick: tillatt -> tillatt: ingen lyd', tick_ok(r) and r['state'] == 1 and r['nlyd'] == 0)
r = run_tick(EDGE, state0=1); check('tick: tillatt -> sperret: ingen lyd', tick_ok(r) and r['state'] == 2 and r['nlyd'] == 0)
r = run_tick(MID, state0=2, last0=100000 - 150); check('tick: < 200 ms siden sist -> ingen sjekk, ingen endring', tick_ok(r) and r['state'] == 2 and r['nlyd'] == 0 and r['last'] == 100000 - 150)
r = run_tick(MID, state0=2, driver=False); check('tick: helten er ikke ved roret på denne båten -> tilstand 0, ingen lyd', tick_ok(r) and r['state'] == 0 and r['nlyd'] == 0)
r = run_tick(MID, state0=0); check('tick: går om bord midt i sektoren (0 -> 1): ingen lyd', tick_ok(r) and r['state'] == 1 and r['nlyd'] == 0)
diff = [i for i in range(len(orig)) if orig[i] != new[i]]
allowed = set(range(off(SITE), off(SITE) + 6)) | set(range(off(CODE), off(CODE) + len(code))) | set(range(off(LO), off(LO) + 8)) | set(range(off(TSITE), off(TSITE) + 6))
for a, b in STRS.items(): allowed |= set(range(off(a), off(a) + len(b)))
check('bare krokstedet, koden og grensekonstantene endret', set(diff) <= allowed, '%d byte' % len(diff))
print('resultat: %d/%d PASS' % (sum(res), len(res)))
if not all(res): sys.exit('STOPP')
open(OUT, 'xb').write(new); print('ut', OUT, sha(bytes(new)))
