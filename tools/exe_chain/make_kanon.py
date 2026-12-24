"""Kanoner på skonnerten, første vertikale skive (Rancor/ChatGPT 24.12). Bygger på TwoWorlds2_RCMusket_Skonnert.exe (07b4e4a4…).

Gjelder bare når spillerhelten står ved roret på skonnerten (helt+0x140 = båten, båtens aktør har >= 100 former).
1. Sikte: musehjulet. TW2s hjulfunksjon 0x4dfee0(hjul, dx, dy) legger hjulet til båtkameraets zoom ([0xdd82d8]). Ved roret på
   skonnerten går hjulet i stedet til kanonvinkelen G_ELEV (1° per hakk, 0°–20°, start 5°), og zoomen står i ro; musebevegelsen
   (dx, dy) behandles som før. Ellers er funksjonen uendret.
2. Fyr: venstre museknapp = babord, høyre museknapp = styrbord (GetAsyncKeyState, bare ved nytt trykk). Nedkjøling 4 s per side.
3. Skudd: TW2s egen våpenløse missilvei, kopiert fra sjefsskuddet 0x82d620 (MIS_BOSS_BALL):
   id = 0x4cb910(navn); m = 0xa59e50(0x240, 0x264, 0xc7e7b0); 0x7b50c0(m) (konstruktør); sektor->0x468a10(&matrise);
   m->0x7b8f80(id, helten, sektor, &matrise, 0); referansen slippes (m+4 -1, ved 0 vt+8(1)).
   Missilmalen er foreløpig TW2s MIS_BOSS_BALL (finnes, har egen skade og effekt). Egen RC-kanonkule kommer i neste skive.
   Matrisen: rad 0 høyre, rad 1 framover (flyveretning), rad 2 opp, rad 3 posisjon. Munning: cfg (±55, −57, 15) = like utenfor
   kanonene CANNON_01 (cfg ±32,3, −57, 13), regnet til verden med skipets pose (getGlobalPose) og .phs-origo O = (1,6, −152, 28,5):
   verden = t + R·(cfg − O). Retning: lokal (±cos e, 0, sin e) ganget med R.
4. Lyd: RCMusket\\kanon.wav (RCs SHOT_CANNONS_1.ogg) med PlaySoundA (samme lyd-rutine som kant2).
Logg: RCMusket\\kanon.bin, én post på 32 byte per skudd (tick, side, elevasjon, id, munning 3f, missil).
usage: make_kanon.py <TwoWorlds2_RCMusket_Skonnert.exe (07b4e4a4)> <ut>"""
import struct, hashlib, sys, math, pefile, keystone
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_PROT_ALL
from unicorn.x86_const import *
IN, OUT = sys.argv[1:3]
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); orig = bytes(data)
pe = pefile.PE(IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - IB)
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('PASS' if ok else 'FAIL', n, info)
WSITE, WBACK, WZOOMSKIP = 0x4dfee0, 0x4dfee6, 0x4dff6f
TSITE = 0x7abd4d
GTC, GAKS, CREATE, WRITE, HERO_PTR = 0xc7c234, 0xc7c438, 0xc7c230, 0xc7c178, 0xdd4b6c
LOOKUP, ALLOC, CTOR, SECTFN, LAUNCH = 0x4cb910, 0xa59e50, 0x7b50c0, 0x468a10, 0x7b8f80
LYD = 0xf10153
CODE, DAT = 0xf11800, 0xf10c00
G_ELEV, G_PREVL, G_PREVR, G_COOLL, G_COOLR, G_ID, G_LOGH, G_N = DAT, DAT + 4, DAT + 8, DAT + 12, DAT + 16, DAT + 20, DAT + 24, DAT + 28
POSE, MAT, REC, WR, TMP = DAT + 0x40, DAT + 0x80, DAT + 0xc0, DAT + 0xe0, DAT + 0xe4
K = DAT + 0x100        # konstanter
S_NAME, S_WAV, S_LOG = DAT + 0x180, DAT + 0x1a0, DAT + 0x1c0
KV = dict(STEP=1.0, EMAX=20.0, EMIN=0.0, DEG=math.pi / 180, MX=55.0, MY=-57.0 + 152.0, MZ=15.0 - 28.5, ONE=1.0, OX=1.6)
KOFF = {k: K + 4 * i for i, k in enumerate(KV)}
STRS = {S_NAME: b'MIS_BOSS_BALL\0', S_WAV: b'RCMusket\\kanon.wav\0', S_LOG: b'RCMusket\\kanon.bin\0'}
COOL_MS, ELEV0 = 4000, 5.0
check('inn = TwoWorlds2_RCMusket_Skonnert.exe (07b4e4a4...)', sha(orig).startswith('07b4e4a4edcb6af4'))
check('0x4dfee0 = mov eax,[esp+4] / test eax,eax / je 0x4dff6f', bytes(data[off(WSITE):off(WSITE) + 8]) == bytes.fromhex('8b44240485c00f84')
      and WSITE + 12 + struct.unpack_from('<i', data, off(WSITE) + 8)[0] == WZOOMSKIP)
check('0x4dfeec = mov ecx,[0xd717d4] (hjulretning)', bytes(data[off(0x4dfeec):off(0x4dfeec) + 6]) == bytes.fromhex('8b0dd417d700'))
tj = bytes(data[off(TSITE):off(TSITE) + 6]); check('0x7abd4d = jmp kpre (skip)', tj[0] == 0xe9)
OLDKPRE = TSITE + 5 + struct.unpack('<i', tj[1:5])[0]
check('sjefsskuddet bruker samme kall: 0x4cb910 / 0xa59e50 / 0x7b50c0 / 0x7b8f80', all(
    data[off(a)] == 0xe8 and a + 5 + struct.unpack_from('<i', data, off(a) + 1)[0] == t for a, t in ((0x82d7ea, LOOKUP), (0x82d79f, ALLOC), (0x82d7bc, CTOR), (0x82d7f5, LAUNCH), (0x82d78b, SECTFN))))
check('MIS_BOSS_BALL-strengen i exe (sjefen bruker samme navn)', bytes(data[off(0xcab610):off(0xcab610) + 14]) == b'MIS_BOSS_BALL\0')
check('lyd-rutinen fra kant2 på 0xf10153', bytes(data[off(LYD):off(LYD) + 6]) == bytes.fromhex('60680009f100'))
check('kode/data ledig', not any(data[off(CODE):off(CODE) + 0x800]) and not any(data[off(DAT):off(DAT) + 0x200]))
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
k = KOFF
ASM = f"""
kpre2:
    pushad
    push esi
    call ktick
    add esp, 4
    popad
    jmp {OLDKPRE:#x}
erhelm:
    mov eax, dword ptr [{HERO_PTR:#x}]
    test eax, eax
    jz eh_no
    mov ecx, dword ptr [eax+0x140]
    test ecx, ecx
    jz eh_no
    mov ecx, dword ptr [ecx+0x178]
    test ecx, ecx
    jz eh_no
    mov edx, dword ptr [ecx]
    call dword ptr [edx+0x4c]
    cmp eax, 100
    jb eh_no
    mov eax, 1
    ret
eh_no:
    xor eax, eax
    ret
wstub:
    mov eax, dword ptr [esp+4]
    test eax, eax
    jz w_zoomskip
    pushad
    call erhelm
    test eax, eax
    popad
    jz w_orig
    cmp dword ptr [{G_ELEV:#x}+0x1fc], 0
    jne w_have
    mov dword ptr [{G_ELEV:#x}+0x1fc], 1
    mov dword ptr [{G_ELEV:#x}], {struct.unpack('<I', struct.pack('<f', ELEV0))[0]:#x}
w_have:
    movss xmm0, dword ptr [{G_ELEV:#x}]
    test eax, eax
    jl w_down
    addss xmm0, dword ptr [{k['STEP']:#x}]
    minss xmm0, dword ptr [{k['EMAX']:#x}]
    jmp w_set
w_down:
    subss xmm0, dword ptr [{k['STEP']:#x}]
    maxss xmm0, dword ptr [{k['EMIN']:#x}]
w_set:
    movss dword ptr [{G_ELEV:#x}], xmm0
w_zoomskip:
    jmp {WZOOMSKIP:#x}
w_orig:
    mov eax, dword ptr [esp+4]
    test eax, eax
    jmp {WBACK:#x}
ktick:
    push ebx
    push esi
    push edi
    mov esi, dword ptr [esp+16]
    mov eax, dword ptr [{HERO_PTR:#x}]
    test eax, eax
    jz kt_end
    cmp dword ptr [eax+0x140], esi
    jne kt_end
    mov ecx, dword ptr [esi+0x178]
    test ecx, ecx
    jz kt_end
    mov edx, dword ptr [ecx]
    call dword ptr [edx+0x4c]
    cmp eax, 100
    jb kt_end
    cmp dword ptr [{G_ELEV:#x}+0x1fc], 0
    jne kt_e
    mov dword ptr [{G_ELEV:#x}+0x1fc], 1
    mov dword ptr [{G_ELEV:#x}], {struct.unpack('<I', struct.pack('<f', ELEV0))[0]:#x}
kt_e:
    push 1
    call dword ptr [{GAKS:#x}]
    and eax, 0x8000
    mov ebx, dword ptr [{G_PREVL:#x}]
    mov dword ptr [{G_PREVL:#x}], eax
    test eax, eax
    jz kt_r
    test ebx, ebx
    jnz kt_r
    push {G_COOLL:#x}
    push -1
    call skudd
    add esp, 8
kt_r:
    push 2
    call dword ptr [{GAKS:#x}]
    and eax, 0x8000
    mov ebx, dword ptr [{G_PREVR:#x}]
    mov dword ptr [{G_PREVR:#x}], eax
    test eax, eax
    jz kt_end
    test ebx, ebx
    jnz kt_end
    push {G_COOLR:#x}
    push 1
    call skudd
    add esp, 8
kt_end:
    pop edi
    pop esi
    pop ebx
    ret
skudd:
    push ebp
    mov ebp, esp
    call dword ptr [{GTC:#x}]
    mov ecx, dword ptr [ebp+12]
    mov edx, eax
    sub edx, dword ptr [ecx]
    cmp dword ptr [ecx], 0
    je sk_ok
    cmp edx, {COOL_MS}
    jb sk_end
sk_ok:
    or eax, 1
    mov dword ptr [ecx], eax
    cmp dword ptr [{G_ID:#x}], 0
    jne sk_id
    push {S_NAME:#x}
    call {LOOKUP:#x}
    add esp, 4
    mov dword ptr [{G_ID:#x}], eax
sk_id:
    cmp dword ptr [{G_ID:#x}], 0
    jle sk_end
    mov ecx, dword ptr [esi+0x178]
    push {POSE:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    cvtsi2ss xmm7, dword ptr [ebp+8]
    movss xmm0, dword ptr [{G_ELEV:#x}]
    mulss xmm0, dword ptr [{k['DEG']:#x}]
    movss dword ptr [{TMP:#x}], xmm0
    fld dword ptr [{TMP:#x}]
    fsincos
    fstp dword ptr [{TMP:#x}]
    movss xmm1, dword ptr [{TMP:#x}]
    fstp dword ptr [{TMP:#x}]
    movss xmm2, dword ptr [{TMP:#x}]
    mulss xmm1, xmm7
    movss xmm3, dword ptr [{k['MX']:#x}]
    mulss xmm3, xmm7
    subss xmm3, dword ptr [{k['OX']:#x}]
    movss xmm4, dword ptr [{k['MY']:#x}]
    movss xmm5, dword ptr [{k['MZ']:#x}]
    movss xmm0, dword ptr [{POSE + 0:#x}]
    mulss xmm0, xmm1
    movss xmm6, dword ptr [{POSE + 8:#x}]
    mulss xmm6, xmm2
    addss xmm0, xmm6
    movss dword ptr [{MAT + 16:#x}], xmm0
    movss xmm0, dword ptr [{POSE + 0:#x}]
    mulss xmm0, xmm3
    movss xmm6, dword ptr [{POSE + 4:#x}]
    mulss xmm6, xmm4
    addss xmm0, xmm6
    movss xmm6, dword ptr [{POSE + 8:#x}]
    mulss xmm6, xmm5
    addss xmm0, xmm6
    addss xmm0, dword ptr [{POSE + 36:#x}]
    movss dword ptr [{MAT + 48:#x}], xmm0
    movss xmm0, dword ptr [{POSE + 12:#x}]
    mulss xmm0, xmm1
    movss xmm6, dword ptr [{POSE + 20:#x}]
    mulss xmm6, xmm2
    addss xmm0, xmm6
    movss dword ptr [{MAT + 20:#x}], xmm0
    movss xmm0, dword ptr [{POSE + 12:#x}]
    mulss xmm0, xmm3
    movss xmm6, dword ptr [{POSE + 16:#x}]
    mulss xmm6, xmm4
    addss xmm0, xmm6
    movss xmm6, dword ptr [{POSE + 20:#x}]
    mulss xmm6, xmm5
    addss xmm0, xmm6
    addss xmm0, dword ptr [{POSE + 40:#x}]
    movss dword ptr [{MAT + 52:#x}], xmm0
    movss xmm0, dword ptr [{POSE + 24:#x}]
    mulss xmm0, xmm1
    movss xmm6, dword ptr [{POSE + 32:#x}]
    mulss xmm6, xmm2
    addss xmm0, xmm6
    movss dword ptr [{MAT + 24:#x}], xmm0
    movss xmm0, dword ptr [{POSE + 24:#x}]
    mulss xmm0, xmm3
    movss xmm6, dword ptr [{POSE + 28:#x}]
    mulss xmm6, xmm4
    addss xmm0, xmm6
    movss xmm6, dword ptr [{POSE + 32:#x}]
    mulss xmm6, xmm5
    addss xmm0, xmm6
    addss xmm0, dword ptr [{POSE + 44:#x}]
    movss dword ptr [{MAT + 56:#x}], xmm0
    movss xmm0, dword ptr [{MAT + 20:#x}]
    movss dword ptr [{MAT:#x}], xmm0
    movss xmm0, dword ptr [{MAT + 16:#x}]
    xorps xmm6, xmm6
    subss xmm6, xmm0
    movss dword ptr [{MAT + 4:#x}], xmm6
    mov dword ptr [{MAT + 8:#x}], 0
    movss xmm0, dword ptr [{MAT:#x}]
    mulss xmm0, xmm0
    movss xmm6, dword ptr [{MAT + 4:#x}]
    mulss xmm6, xmm6
    addss xmm0, xmm6
    sqrtss xmm0, xmm0
    movss xmm6, dword ptr [{MAT:#x}]
    divss xmm6, xmm0
    movss dword ptr [{MAT:#x}], xmm6
    movss xmm6, dword ptr [{MAT + 4:#x}]
    divss xmm6, xmm0
    movss dword ptr [{MAT + 4:#x}], xmm6
    movss xmm0, dword ptr [{MAT + 4:#x}]
    mulss xmm0, dword ptr [{MAT + 24:#x}]
    movss dword ptr [{MAT + 32:#x}], xmm0
    movss xmm0, dword ptr [{MAT:#x}]
    mulss xmm0, dword ptr [{MAT + 24:#x}]
    xorps xmm6, xmm6
    subss xmm6, xmm0
    movss dword ptr [{MAT + 36:#x}], xmm6
    movss xmm0, dword ptr [{MAT:#x}]
    mulss xmm0, dword ptr [{MAT + 20:#x}]
    movss xmm6, dword ptr [{MAT + 4:#x}]
    mulss xmm6, dword ptr [{MAT + 16:#x}]
    subss xmm0, xmm6
    movss dword ptr [{MAT + 40:#x}], xmm0
    mov dword ptr [{MAT + 12:#x}], 0
    mov dword ptr [{MAT + 28:#x}], 0
    mov dword ptr [{MAT + 44:#x}], 0
    mov dword ptr [{MAT + 60:#x}], 0x3f800000
    mov edi, dword ptr [{HERO_PTR:#x}]
    mov ecx, dword ptr [edi+0x24]
    test ecx, ecx
    jz sk_end
    push {MAT:#x}
    call {SECTFN:#x}
    push 0xc7e7b0
    push 0x264
    push 0x240
    call {ALLOC:#x}
    add esp, 12
    test eax, eax
    jz sk_end
    mov ecx, eax
    call {CTOR:#x}
    mov ebx, eax
    test ebx, ebx
    jz sk_end
    push 0
    push {MAT:#x}
    push dword ptr [edi+0x24]
    push edi
    push dword ptr [{G_ID:#x}]
    mov ecx, ebx
    call {LAUNCH:#x}
    call dword ptr [{GTC:#x}]
    mov dword ptr [{REC:#x}], eax
    mov eax, dword ptr [ebp+8]
    mov dword ptr [{REC + 4:#x}], eax
    mov eax, dword ptr [{G_ELEV:#x}]
    mov dword ptr [{REC + 8:#x}], eax
    mov eax, dword ptr [{G_ID:#x}]
    mov dword ptr [{REC + 12:#x}], eax
    mov eax, dword ptr [{MAT + 48:#x}]
    mov dword ptr [{REC + 16:#x}], eax
    mov eax, dword ptr [{MAT + 52:#x}]
    mov dword ptr [{REC + 20:#x}], eax
    mov eax, dword ptr [{MAT + 56:#x}]
    mov dword ptr [{REC + 24:#x}], eax
    mov dword ptr [{REC + 28:#x}], ebx
    add dword ptr [ebx+4], -1
    jne sk_rel
    mov eax, dword ptr [ebx]
    push 1
    mov ecx, ebx
    call dword ptr [eax+8]
sk_rel:
    inc dword ptr [{G_N:#x}]
    push {S_WAV:#x}
    call {LYD:#x}
    add esp, 4
    call kloggen
sk_end:
    pop ebp
    ret
kloggen:
    mov eax, dword ptr [{G_LOGH:#x}]
    test eax, eax
    jnz kl_have
    push 0
    push 0x80
    push 2
    push 0
    push 1
    push 0x40000000
    push {S_LOG:#x}
    call dword ptr [{CREATE:#x}]
    cmp eax, -1
    je kl_end
    mov dword ptr [{G_LOGH:#x}], eax
kl_have:
    push 0
    push {WR:#x}
    push 32
    push {REC:#x}
    push eax
    call dword ptr [{WRITE:#x}]
kl_end:
    ret
"""
enc, _ = ks.asm(ASM, CODE); code = bytes(enc)
check('kode passer', len(code) < 0x800, '%d byte' % len(code))
def lab(name):
    b = bytes(ks.asm(ASM + '\n    mov eax, ' + name, CODE)[0]); assert b[:len(code)] == code
    return struct.unpack('<I', b[len(code) + 1:len(code) + 5])[0]
L = {n: lab(n) for n in ('kpre2', 'wstub', 'ktick', 'skudd', 'erhelm')}
new = bytearray(data)
new[off(CODE):off(CODE) + len(code)] = code
new[off(K):off(K) + 4 * len(KV)] = struct.pack('<%df' % len(KV), *KV.values())
for a, b in STRS.items(): new[off(a):off(a) + len(b)] = b
new[off(TSITE):off(TSITE) + 5] = b'\xe9' + struct.pack('<i', L['kpre2'] - (TSITE + 5))
new[off(WSITE):off(WSITE) + 6] = b'\xe9' + struct.pack('<i', L['wstub'] - (WSITE + 5)) + b'\x90'
# ---------------- emulering
STOP, HEAP, STACK = 0x0f000000, 0x0c000000, 0x0b000000
def world():
    mu = Uc(UC_ARCH_X86, UC_MODE_32); p = pefile.PE(data=bytes(new))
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
LOG = HEAP + 0x3f0000
def rdu(mu, a): return struct.unpack('<I', mu.mem_read(a, 4))[0]
def rdf(mu, a): return struct.unpack('<f', mu.mem_read(a, 4))[0]
def cstr(mu, a): return bytes(mu.mem_read(a, 40)).split(b'\0')[0]
def setup(mu, h, keys=(0, 0), tick=100000, nshapes=143, driver=True, yaw=0.0, pos=(2560, 2560, -126), tid=777):
    W = LOG
    def cnt(i): return 'inc dword ptr [%#x]\n' % (W + 4 * i)
    mu.mem_write(W + 0x200, struct.pack('<2I', *keys))
    gaks = h.fn(cnt(0) + 'mov eax, dword ptr [esp+4]\nmov eax, dword ptr [%#x+eax*4-4]\nret 4' % (W + 0x200))
    gtc = h.fn(cnt(1) + 'mov eax, %d\nret' % tick)
    for cell, f in ((GTC, gtc), (GAKS, gaks)): mu.mem_write(cell, struct.pack('<I', f))
    # TW2-funksjonene erstattes med logg-stubber i en kopi av bildet (bare i emulatoren)
    look = h.fn(cnt(2) + 'mov eax, dword ptr [esp+4]\nmov dword ptr [%#x], eax\nmov eax, %d\nret' % (W + 0x40, tid))
    alloc = h.fn(cnt(3) + 'mov eax, %#x\nret' % (W + 0x1000))
    ctor = h.fn(cnt(4) + 'mov eax, ecx\nmov dword ptr [ecx+4], 1\nmov dword ptr [ecx], %#x\nret' % (W + 0x1100))
    sect = h.fn(cnt(5) + 'mov dword ptr [%#x], ecx\nret 4' % (W + 0x44))
    launch = h.fn(cnt(6) + '\n'.join('mov eax, dword ptr [esp+%d]\nmov dword ptr [%#x], eax' % (4 + 4 * i, W + 0x50 + 4 * i) for i in range(5))
                  + '\nmov dword ptr [%#x], ecx\npush esi\npush edi\nmov esi, dword ptr [esp+24]\nmov edi, %#x\nmov ecx, 16\nrep movsd dword ptr es:[edi], dword ptr [esi]\npop edi\npop esi\nret 20' % (W + 0x64, W + 0x80))
    rel = h.fn(cnt(7) + 'ret 4'); mu.mem_write(W + 0x1100 + 8, struct.pack('<I', rel))
    lyd = h.fn(cnt(8) + 'mov eax, dword ptr [esp+4]\nmov dword ptr [%#x], eax\nret' % (W + 0x48))
    create = h.fn(cnt(9) + 'mov eax, 0x44\nret 28'); write = h.fn(cnt(10) + 'ret 20')
    mu.mem_write(CREATE, struct.pack('<I', create)); mu.mem_write(WRITE, struct.pack('<I', write))
    for addr, f in ((LOOKUP, look), (ALLOC, alloc), (CTOR, ctor), (SECTFN, sect), (LAUNCH, launch), (LYD, lyd)):
        mu.mem_write(addr, b'\xe9' + struct.pack('<i', f - (addr + 5)))
    c, s_ = math.cos(yaw), math.sin(yaw)
    pose = (c, -s_, 0, s_, c, 0, 0, 0, 1) + tuple(pos)       # radvis; kolonne 1 = skipets framover-akse (-sin, cos, 0)
    pb = h.alloc(48, struct.pack('<12f', *pose))
    nb = h.fn('mov eax, %d\nret' % nshapes)
    gp = h.fn('push esi\npush edi\nmov edi, dword ptr [esp+12]\nmov esi, %#x\nmov ecx, 12\nrep movsd dword ptr es:[edi], dword ptr [esi]\nmov eax, dword ptr [esp+12]\npop edi\npop esi\nret 4' % pb)
    avt = h.alloc(0x200, b''.join(struct.pack('<I', {0x4c: nb, 0x24: gp}.get(o, 0xdeadbeef)) for o in range(0, 0x200, 4)))
    act = h.alloc(16, struct.pack('<I', avt)); boat = h.alloc(0x400); mu.mem_write(boat + 0x178, struct.pack('<I', act))
    sector = h.alloc(0x100)
    hero = h.alloc(0x400); mu.mem_write(hero + 0x140, struct.pack('<I', boat if driver else 0)); mu.mem_write(hero + 0x24, struct.pack('<I', sector))
    mu.mem_write(HERO_PTR, struct.pack('<I', hero))
    return boat, hero, sector, pose
def calls(mu): return [rdu(mu, LOG + 4 * i) for i in range(11)]
def run_tick(prev=(0, 0), cool=(0, 0), elev=None, **kw):
    mu = world(); h = Heap(mu); boat, hero, sector, pose = setup(mu, h, **kw)
    mu.mem_write(G_PREVL, struct.pack('<2I', *prev)); mu.mem_write(G_COOLL, struct.pack('<2I', *cool))
    if elev is not None: mu.mem_write(G_ELEV, struct.pack('<f', elev)); mu.mem_write(G_ELEV + 0x1fc, struct.pack('<I', 1))
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, boat)); mu.reg_write(UC_X86_REG_ESP, sp)
    for r_, v in ((UC_X86_REG_EBX, 0x1111), (UC_X86_REG_ESI, 0x2222), (UC_X86_REG_EDI, 0x3333), (UC_X86_REG_EBP, 0x4444)): mu.reg_write(r_, v)
    err = None
    try: mu.emu_start(L['ktick'], STOP, count=300000)
    except Exception as ex: err = str(ex)
    kept = [mu.reg_read(r_) for r_ in (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP)] == [0x1111, 0x2222, 0x3333, 0x4444, sp + 4]
    return dict(mu=mu, boat=boat, hero=hero, sector=sector, pose=pose, err=err, ok=err is None and kept)
O = (1.6, -152.0, 28.5)
def expect(pose, side, elev):
    R = [pose[0:3], pose[3:6], pose[6:9]]; t = pose[9:12]
    loc = (side * 55.0 - O[0], -57.0 - O[1], 15.0 - O[2])
    p = [t[i] + sum(R[i][j] * loc[j] for j in range(3)) for i in range(3)]
    d_l = (side * math.cos(math.radians(elev)), 0, math.sin(math.radians(elev)))
    f = [sum(R[i][j] * d_l[j] for j in range(3)) for i in range(3)]
    return p, f
r = run_tick(keys=(0x8000, 0)); mu = r['mu']
M = struct.unpack('<16f', bytes(mu.mem_read(LOG + 0x80, 64))); A = [rdu(mu, LOG + 0x50 + 4 * i) for i in range(5)]
p, f = expect(r['pose'], -1, 5.0)
check('venstre knapp, nytt trykk: babord-skudd via TW2s missilvei (oppslag, alloc, ctor, sektor, launch, slipp, lyd)', r['ok'] and calls(mu)[2:9] == [1, 1, 1, 1, 1, 1, 1]
      and A[0] == 777 and A[1] == r['hero'] and A[2] == r['sector'] and A[4] == 0 and rdu(mu, LOG + 0x44) == r['sector'] and cstr(mu, rdu(mu, LOG + 0x40)) == b'MIS_BOSS_BALL'
      and cstr(mu, rdu(mu, LOG + 0x48)) == b'RCMusket\\kanon.wav', '%s %s' % (A, r['err'] or ''))
check('babord: munning = t + R(cfg - O), retning ut til venstre med 5° elevasjon, matrisen ortonormal', r['ok']
      and max(abs(M[12 + i] - p[i]) for i in range(3)) < 1e-3 and max(abs(M[4 + i] - f[i]) for i in range(3)) < 1e-5 and abs(M[15] - 1) < 1e-6
      and abs(sum(M[i] * M[4 + i] for i in range(3))) < 1e-5 and abs(sum(M[8 + i] * M[4 + i] for i in range(3))) < 1e-5 and M[10] > 0.99,
      'pos %s retning %s' % ([round(x, 2) for x in M[12:15]], [round(x, 3) for x in M[4:7]]))
r = run_tick(keys=(0, 0x8000), yaw=math.radians(30), elev=12.0); mu = r['mu']
M = struct.unpack('<16f', bytes(mu.mem_read(LOG + 0x80, 64))); p, f = expect(r['pose'], 1, 12.0)
check('høyre knapp: styrbord-skudd, skipet dreid 30°, elevasjon 12°', r['ok'] and calls(mu)[6] == 1 and max(abs(M[12 + i] - p[i]) for i in range(3)) < 1e-3
      and max(abs(M[4 + i] - f[i]) for i in range(3)) < 1e-5, '%s' % [round(x, 3) for x in M[4:7]])
r = run_tick(keys=(0x8000, 0), prev=(0x8000, 0)); check('knappen holdt fra forrige frame -> ikke nytt skudd', r['ok'] and calls(r['mu'])[6] == 0)
r = run_tick(keys=(0x8000, 0), cool=(100000 - 3000, 0)); check('nedkjøling: 3 s siden forrige babord-skudd -> ikke skudd', r['ok'] and calls(r['mu'])[6] == 0)
r = run_tick(keys=(0x8000, 0), cool=(100000 - 4100, 0)); check('nedkjøling: 4,1 s -> skudd', r['ok'] and calls(r['mu'])[6] == 1)
r = run_tick(keys=(0x8000, 0x8000)); check('begge knapper -> to skudd (én hver side)', r['ok'] and calls(r['mu'])[6] == 2)
r = run_tick(keys=(0x8000, 0), driver=False); check('helten ikke ved roret -> ingenting', r['ok'] and calls(r['mu'])[0] == 0 and calls(r['mu'])[6] == 0)
r = run_tick(keys=(0x8000, 0), nshapes=19); check('TW2-båt (19 former) -> ingenting', r['ok'] and calls(r['mu'])[6] == 0)
r = run_tick(keys=(0x8000, 0), tid=0); check('missilmalen finnes ikke (id 0) -> intet skudd, ingen krasj', r['ok'] and calls(r['mu'])[3] == 0 and calls(r['mu'])[6] == 0)
# hjulet
def run_wheel(wheel, driver=True, elev=None, nshapes=143):
    mu = world(); h = Heap(mu); setup(mu, h, driver=driver, nshapes=nshapes)
    if elev is not None: mu.mem_write(G_ELEV, struct.pack('<f', elev)); mu.mem_write(G_ELEV + 0x1fc, struct.pack('<I', 1))
    mu.mem_write(0xdd82d8, struct.pack('<f', 7.0)); mu.mem_write(0xdd8300, struct.pack('<f', 0.0))
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<Iiii', STOP, wheel, 3, 0)); mu.reg_write(UC_X86_REG_ESP, sp)
    err = None
    try: mu.emu_start(WSITE, STOP, count=100000)
    except Exception as ex: err = str(ex)
    return dict(err=err, zoom=rdf(mu, 0xdd82d8), elev=rdf(mu, G_ELEV), dx=rdf(mu, 0xdd8300), esp=mu.reg_read(UC_X86_REG_ESP) - sp)
w = run_wheel(1); check('hjul opp ved roret: vinkel 5 -> 6, zoom urørt, musebevegelse behandlet', w['err'] is None and w['elev'] == 6.0 and w['zoom'] == 7.0 and w['dx'] == 3.0 and w['esp'] == 4, str(w))
w = run_wheel(-1, elev=0.0); check('hjul ned ved 0° -> blir 0 (nedre grense)', w['err'] is None and w['elev'] == 0.0 and w['zoom'] == 7.0)
w = run_wheel(1, elev=20.0); check('hjul opp ved 20° -> blir 20 (øvre grense)', w['err'] is None and w['elev'] == 20.0)
w = run_wheel(1, driver=False); check('hjul uten ror -> TW2s zoom som før (zoom endret, vinkel ikke)', w['err'] is None and w['zoom'] != 7.0 and w['dx'] == 3.0 and w['esp'] == 4, str(w))
w = run_wheel(1, nshapes=19); check('hjul ved roret på TW2-båt -> zoom som før', w['err'] is None and w['zoom'] != 7.0)
w = run_wheel(0); check('ingen hjulbevegelse -> bare musebevegelsen, som før', w['err'] is None and w['zoom'] == 7.0 and w['dx'] == 3.0)
diff = [i for i in range(len(orig)) if orig[i] != new[i]]
allowed = set()
for a, n in ((TSITE, 5), (WSITE, 6), (CODE, len(code)), (K, 4 * len(KV))): allowed |= set(range(off(a), off(a) + n))
for a, b in STRS.items(): allowed |= set(range(off(a), off(a) + len(b)))
check('bare de to krokene, ny kode, konstanter og strenger endret', set(diff) <= allowed, '%d byte' % len(diff))
print('resultat: %d/%d PASS' % (sum(res), len(res)))
if not all(res): sys.exit('STOPP')
open(OUT, 'xb').write(new); print('ut', OUT, sha(bytes(new)))
