"""Kollisjonsdump: henter ut den EKTE kollisjonen TW2 har bygd for et parkert skip (alle aktører og former, med pose
slik PhysX har dem), og skriver den til skip_dump.bin i spillmappa. Bygger på ..._exit40_park.exe; ellers uendret oppførsel.
Kroken: 0x7abd38 (der PARK kalles) -> DSTUB: kaller PARK som før, og når skipet ikke har fører dumpes fysikkobjektet.
Format (little endian):
  'DUMP' u32 båt, u32 fysobj, u32 antall aktørposter
  per aktør:  u32 aktør, u32 dynamisk, u32 aktørgruppe, u32 antall former, 12 f32 global pose (NxMat34: M rad-major + t)
  per form:   u32 form, u32 type, u32 gruppe, u32 DISABLE_COLLISION-flagg, 12 f32 lokal pose, 12 f32 global pose,
              3 f32 halvmål (bare boks, type 2) -> 124 byte
I tillegg: heltlogg. Etter kontrollerens move (0xa05abe) skrives én post per kall for kontrollere av type 1 til helt_logg.bin:
  u32 tick, u32 kontroller-objekt, u32 kollisjonsflagg (+0x100; 4 = bakke under), u32 tilstandsflagg (+0xe8), u32 type (+0xec),
  3 f32 forflytning (+0xf4), 3 f32 posisjon (NxController::getPosition, vt+0xc), u32 +0x108, u32 aktive grupper (+0xf0), 2 u32 0 -> 64 byte
usage: make_dump.py <exit40_park inn> <ut>"""
import struct, hashlib, sys, pefile, keystone
IN, OUT = sys.argv[1:3]
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); orig = bytes(data)
pe = pefile.PE(IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - IB)
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('PASS' if ok else 'FAIL', n, info)
SITE, PARK, CODE, DAT = 0x7abd38, 0xf10000, 0xf10100, 0xf10800
MSITE = 0xa05abe; HFN, HHND, HN, HBUF, TICK = DAT + 0x100, DAT + 0x120, DAT + 0x124, DAT + 0x140, 0xc7c234
FNAME, HND, PHYS, WRIT, NSH, BUF = DAT, DAT + 0x20, DAT + 0x24, DAT + 0x28, DAT + 0x2c, DAT + 0x40
CREATE, WRITE, CLOSE = 0xc7c230, 0xc7c178, 0xc7c204
check('inn = exit40_park', sha(orig).startswith('43c01c5f80b1c213'))
check('0x7abd38 = call PARK + 4 nop', bytes(data[off(SITE):off(SITE) + 9]) == b'\xe8' + struct.pack('<i', PARK - (SITE + 5)) + b'\x90' * 4)
check('0xf10100..0xf10a00 ledig', not any(data[off(CODE):off(CODE) + 0x900]))
check('0xa05abe = pop edi/esi/ebx; mov esp,ebp; pop ebp; ret 4', bytes(data[off(MSITE):off(MSITE) + 8]) == bytes.fromhex('5f5e5b8be55dc204'))
ASM = f"""
hstub:
    cmp dword ptr [esi+0xec], 1
    jne hdone
    cmp dword ptr [{HN:#x}], 120000
    jae hdone
    pushad
    cmp dword ptr [{HHND:#x}], 0
    jne hopen
    push 0
    push 0x80
    push 2
    push 0
    push 3
    push 0x40000000
    push {HFN:#x}
    call dword ptr [{CREATE:#x}]
    mov dword ptr [{HHND:#x}], eax
hopen:
    cmp dword ptr [{HHND:#x}], -1
    je hpop
    inc dword ptr [{HN:#x}]
    call dword ptr [{TICK:#x}]
    mov dword ptr [{HBUF:#x}], eax
    mov dword ptr [{HBUF + 4:#x}], esi
    mov eax, dword ptr [esi+0x100]
    mov dword ptr [{HBUF + 8:#x}], eax
    mov eax, dword ptr [esi+0xe8]
    mov dword ptr [{HBUF + 12:#x}], eax
    mov eax, dword ptr [esi+0xec]
    mov dword ptr [{HBUF + 16:#x}], eax
    mov eax, dword ptr [esi+0xf4]
    mov dword ptr [{HBUF + 20:#x}], eax
    mov eax, dword ptr [esi+0xf8]
    mov dword ptr [{HBUF + 24:#x}], eax
    mov eax, dword ptr [esi+0xfc]
    mov dword ptr [{HBUF + 28:#x}], eax
    mov ecx, dword ptr [esi+0x50]
    test ecx, ecx
    jz hnopos
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xc]
    test eax, eax
    jz hnopos
    mov ecx, dword ptr [eax]
    mov dword ptr [{HBUF + 32:#x}], ecx
    mov ecx, dword ptr [eax+4]
    mov dword ptr [{HBUF + 36:#x}], ecx
    mov ecx, dword ptr [eax+8]
    mov dword ptr [{HBUF + 40:#x}], ecx
hnopos:
    mov eax, dword ptr [esi+0x108]
    mov dword ptr [{HBUF + 44:#x}], eax
    mov eax, dword ptr [esi+0xf0]
    mov dword ptr [{HBUF + 48:#x}], eax
    push 0
    push {WRIT:#x}
    push 64
    push {HBUF:#x}
    push dword ptr [{HHND:#x}]
    call dword ptr [{WRITE:#x}]
hpop:
    popad
hdone:
    pop edi
    pop esi
    pop ebx
    mov esp, ebp
    pop ebp
    ret 4
dstub:
    call {PARK:#x}
    cmp dword ptr [esi+0x17c], 0
    jne dret
    pushad
    push esi
    call dodump
    add esp, 4
    popad
dret:
    ret
wr:
    push 0
    push {WRIT:#x}
    push dword ptr [esp+12]
    push {BUF:#x}
    push dword ptr [{HND:#x}]
    call dword ptr [{WRITE:#x}]
    ret 4
dodump:
    push ebx
    push esi
    push edi
    push ebp
    mov ebp, dword ptr [esp+20]
    mov edi, dword ptr [ebp+0x9c]
    test edi, edi
    jz dend
    test byte ptr [edi+0x78], 0xc
    jz dend
    mov dword ptr [{PHYS:#x}], edi
    push 0
    push 0x80
    push 2
    push 0
    push 3
    push 0x40000000
    push {FNAME:#x}
    call dword ptr [{CREATE:#x}]
    cmp eax, -1
    je dend
    mov dword ptr [{HND:#x}], eax
    mov dword ptr [{BUF:#x}], 0x504d5544
    mov dword ptr [{BUF + 4:#x}], ebp
    mov dword ptr [{BUF + 8:#x}], edi
    mov eax, dword ptr [edi+0x50]
    sub eax, dword ptr [edi+0x4c]
    sar eax, 2
    mov dword ptr [{BUF + 12:#x}], eax
    push 16
    call wr
    mov ebx, dword ptr [edi+0x4c]
aloop:
    mov eax, dword ptr [{PHYS:#x}]
    cmp ebx, dword ptr [eax+0x50]
    jae dclose
    mov esi, dword ptr [ebx]
    test esi, esi
    jz anext
    mov esi, dword ptr [esi]
    test esi, esi
    jz anext
    mov dword ptr [{BUF:#x}], esi
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x74]
    movzx eax, al
    mov dword ptr [{BUF + 4:#x}], eax
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x58]
    movzx eax, ax
    mov dword ptr [{BUF + 8:#x}], eax
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
    mov dword ptr [{BUF + 12:#x}], eax
    mov dword ptr [{NSH:#x}], eax
    push {BUF + 16:#x}
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    push 64
    call wr
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x50]
    mov ebp, eax
    xor edi, edi
sloop:
    cmp edi, dword ptr [{NSH:#x}]
    jae anext
    mov ecx, dword ptr [ebp+edi*4]
    mov dword ptr [{BUF:#x}], ecx
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x5c]
    mov dword ptr [{BUF + 4:#x}], eax
    mov ecx, dword ptr [ebp+edi*4]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xc]
    movzx eax, ax
    mov dword ptr [{BUF + 8:#x}], eax
    push 0x10
    mov ecx, dword ptr [ebp+edi*4]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x18]
    mov dword ptr [{BUF + 12:#x}], eax
    push {BUF + 16:#x}
    mov ecx, dword ptr [ebp+edi*4]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x28]
    push {BUF + 64:#x}
    mov ecx, dword ptr [ebp+edi*4]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x40]
    mov dword ptr [{BUF + 112:#x}], 0
    mov dword ptr [{BUF + 116:#x}], 0
    mov dword ptr [{BUF + 120:#x}], 0
    cmp dword ptr [{BUF + 4:#x}], 2
    jne nodim
    push {BUF + 112:#x}
    mov ecx, dword ptr [ebp+edi*4]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xa0]
nodim:
    push 124
    call wr
    inc edi
    jmp sloop
anext:
    add ebx, 4
    jmp aloop
dclose:
    push dword ptr [{HND:#x}]
    call dword ptr [{CLOSE:#x}]
dend:
    pop ebp
    pop edi
    pop esi
    pop ebx
    ret
"""
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
code = bytes(ks.asm(ASM, CODE)[0])
check('kode < 0x700', len(code) < 0x700, '%d byte' % len(code))
new = bytearray(data)
DST = CODE + bytes(ks.asm(ASM.split('dstub:')[0], CODE)[0]).__len__()
new[off(SITE):off(SITE) + 5] = b'\xe8' + struct.pack('<i', DST - (SITE + 5))
new[off(CODE):off(CODE) + len(code)] = code
new[off(FNAME):off(FNAME) + 14] = b'skip_dump.bin\0'
new[off(HFN):off(HFN) + 14] = b'helt_logg.bin\0'
hst = CODE  # hstub ligger først
new[off(MSITE):off(MSITE) + 5] = b'\xe9' + struct.pack('<i', hst - (MSITE + 5))

# ---- emulering: falskt skip med 2 former (boks + ukjent), sjekk filinnholdet
import dekk_emu
from dekk_emu import World, R
dekk_emu.SHP.update({0x5c: ('getType', 0), 0x18: ('getFlag', 4), 0x28: ('getLocalPose', 4), 0x40: ('getGlobalPose', 4), 0xa0: ('getDimensions', 4)})
w = World(bytes(new), {}, {})
hull = w.new_actor(2); w.objs[w.objs[hull]['shapes'][1]]['type'] = 5
boat, phys = w.new_boat(hull)
# den opprinnelige hooken er allerede registrert; legg den nye først ved å pakke handlers
for a, h in list(w.handlers.items()):
    if h[0] == 'shape' and h[1] in ('getType', 'getFlag', 'getLocalPose', 'getGlobalPose', 'getDimensions'):
        w.handlers[a] = ('dump', h[1], h[2])
def dump_hook(mu, addr, size, u):
    h = w.handlers.get(addr)
    if h and h[0] == 'dump':
        esp = mu.reg_read(R['esp']); a0 = w.u32(esp + 4); st = w.objs[mu.reg_read(R['ecx'])]
        if h[1] == 'getType': mu.reg_write(R['eax'], st.get('type', 2))
        elif h[1] == 'getFlag': mu.reg_write(R['eax'], 0)
        elif h[1] == 'getLocalPose': mu.mem_write(a0, struct.pack('<12f', *range(1, 13))); mu.reg_write(R['eax'], a0)
        elif h[1] == 'getGlobalPose': mu.mem_write(a0, struct.pack('<12f', *range(21, 33))); mu.reg_write(R['eax'], a0)
        elif h[1] == 'getDimensions': mu.mem_write(a0, struct.pack('<3f', 1.5, 2.5, 3.5)); mu.reg_write(R['eax'], a0)
w.mu.hook_add(dekk_emu.UC_HOOK_CODE, dump_hook)
regs = dict(esi=boat, ebx=0x11, edi=0x22, ebp=0x33)
w.run(SITE, SITE + 9, regs)
w.filelog_dump = list(w.filelog)
blob = b''.join(w.filelog) if hasattr(w, 'filelog') else b''
ok = blob[:4] == b'DUMP' and len(blob) == 16 + 64 + 2 * 124 and not w.errors
if ok:
    sh0 = blob[80:204]; sh1 = blob[204:328]
    ok = struct.unpack('<I', sh0[4:8])[0] == 2 and struct.unpack('<3f', sh0[112:124]) == (1.5, 2.5, 3.5) and struct.unpack('<I', sh1[4:8])[0] == 5 \
         and struct.unpack('<3f', sh1[112:124]) == (0, 0, 0) and struct.unpack('<12f', sh0[16:64]) == tuple(map(float, range(1, 13)))
check('emulering: dumpfil har riktig format og innhold', ok, '%d byte %s' % (len(blob), w.errors))
check('emulering: registre bevart og PARK kjørt', all(w.mu.reg_read(R[k]) == v for k, v in regs.items()) and w.objs[hull]['bflags'] & 0x7e == 0)
# ---- emulering av heltloggen: falsk kontroller-wrapper (type 1) med kontroller som gir posisjon
w = World(bytes(new), {}, {})
mu = w.mu; HEROW = w.alloc(0x200); CTRL = w.alloc(0x40); CVT = w.alloc(0x40); POS = w.alloc(16)
stub = w.alloc(16); mu.mem_write(stub, b'\xb8' + struct.pack('<I', POS) + b'\xc3')       # getPosition: mov eax, POS; ret
mu.mem_write(CVT + 0xc, struct.pack('<I', stub)); mu.mem_write(CTRL, struct.pack('<I', CVT)); mu.mem_write(POS, struct.pack('<3f', 11.0, 22.0, 33.0))
mu.mem_write(HEROW + 0x50, struct.pack('<I', CTRL)); mu.mem_write(HEROW + 0xec, struct.pack('<I', 1)); mu.mem_write(HEROW + 0x100, struct.pack('<I', 4))
mu.mem_write(HEROW + 0xf4, struct.pack('<3f', 0.5, 0.25, -9.5)); mu.mem_write(HEROW + 0xf0, struct.pack('<I', 0xfeffbfef))
SP = 0x0b0e0000; frame = SP + 0x40
mu.mem_write(SP, struct.pack('<3I', 0x77, HEROW, 0x99)); mu.mem_write(frame, struct.pack('<3I', 0x5555, 0x0f000000, 0))
mu.reg_write(R['esp'], SP); mu.reg_write(R['ebp'], frame); mu.reg_write(R['esi'], HEROW)
try: mu.emu_start(MSITE, 0x0f000000, count=100000)
except Exception as ex: w.errors.append(str(ex))
rec = b''.join(w.filelog)
ok = len(rec) == 64 and struct.unpack('<I', rec[4:8])[0] == HEROW and struct.unpack('<I', rec[8:12])[0] == 4 and struct.unpack('<3f', rec[32:44]) == (11.0, 22.0, 33.0) \
     and struct.unpack('<3f', rec[20:32]) == (0.5, 0.25, -9.5) and mu.reg_read(R['edi']) == 0x77 and mu.reg_read(R['esi']) == HEROW and mu.reg_read(R['ebx']) == 0x99 \
     and mu.reg_read(R['ebp']) == 0x5555 and mu.reg_read(R['esp']) == frame + 12 and not w.errors
check('emulering: heltlogg skriver riktig post og avslutter move-funksjonen som før', ok, '%d byte %s' % (len(rec), w.errors))
diff = [i for i in range(len(orig)) if orig[i] != new[i]]
allowed = set(range(off(SITE), off(SITE) + 5)) | set(range(off(MSITE), off(MSITE) + 5)) | set(range(off(HFN), off(HFN) + 14)) | set(range(off(CODE), off(CODE) + len(code))) | set(range(off(FNAME), off(FNAME) + 14))
check('bare krokstedet, koden og filnavnet endret', set(diff) <= allowed, '%d byte' % len(diff))
if not all(res): sys.exit('STOPP')
open(OUT, 'xb').write(new); print('ut', OUT, sha(bytes(new)))
