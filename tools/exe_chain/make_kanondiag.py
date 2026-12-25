r"""DIAGNOSE-utgave av kanoner runde 2 (Rancor 25.12): byte-lik make_kanon2.py i alt som gjelder spillet, pluss et spor av én kule.
Den midterste kula i hver salve beholdes (referansen slippes ikke straks), og hver frame (båtens tick, helten ved roret) skrives
missilobjektet rått (0x240 byte) med et 16-byte hode ('SPOR', tick, frame-nr, objekt) til RCMusket\kanon_spor.bin, i 240 frames;
så slippes referansen som før. Formål: se kulas faktiske posisjon/fart/fall og tilstandsbitene over tid (Rancor: «treffer skipet
med en gang, fortsetter uten fall, lav fart») før noe endres. Ingen ny oppførsel ellers.
usage: make_kanondiag.py <TwoWorlds2_RCMusket_Skonnert.exe (07b4e4a4)> <ut>"""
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
LOOKUP, ALLOC, CTOR, SECTFN, LAUNCH, EFFECT = 0x4cb910, 0xa59e50, 0x7b50c0, 0x468a10, 0x7b8f80, 0x599e50
LYD = 0xf10153
CODE, DAT = 0xf11800, 0xf10c00
G_ELEV, G_PREVL, G_PREVR, G_COOLL, G_COOLR, G_ID, G_LOGH, G_N, G_FX, G_I, G_CE, G_SE, G_LAUNCHED = DAT, DAT + 4, DAT + 8, DAT + 12, DAT + 16, DAT + 20, DAT + 24, DAT + 28, DAT + 32, DAT + 36, DAT + 40, DAT + 44, DAT + 48
G_TRACK, G_TRN, G_TRLOGH, TRH, S_TRLOG = DAT + 52, DAT + 56, DAT + 60, DAT + 0x260, DAT + 0x280
TRFRAMES = 240
POSE, MAT, REC, WR, TMP = DAT + 0x40, DAT + 0x80, DAT + 0xc0, DAT + 0xe0, DAT + 0xe4
K = DAT + 0x100        # konstanter
S_NAME, S_WAV, S_LOG, S_FX = DAT + 0x180, DAT + 0x1a0, DAT + 0x1c0, DAT + 0x1e0
TAB = DAT + 0x200           # munninger cfg - O: babord 3, styrbord 3
KV = dict(STEP=1.0, EMAX=20.0, EMIN=0.0, DEG=math.pi / 180, ONE=1.0)
OO = (1.6, -152.0, 28.5)
MUZ = {-1: [(-55.0, -57.1, 15.0), (-56.7, 23.5, 12.6), (-47.5, 78.4, 15.7)], 1: [(55.0, -56.8, 15.0), (57.8, 22.9, 12.2), (48.6, 77.5, 15.1)]}
TABV = [c - o for side in (-1, 1) for m in MUZ[side] for c, o in zip(m, OO)]
KOFF = {k: K + 4 * i for i, k in enumerate(KV)}
STRS = {S_NAME: b'MIS_STONE\0', S_WAV: b'RCMusket\\kanon.wav\0', S_LOG: b'RCMusket\\kanon.bin\0', S_FX: b'EXPLOSION_DLC\0', S_TRLOG: b'RCMusket\\kanon_spor.bin\0'}
COOL_MS, ELEV0 = 4000, 5.0
check('inn = TwoWorlds2_RCMusket_Skonnert.exe (07b4e4a4...)', sha(orig).startswith('07b4e4a4edcb6af4'))
check('0x4dfee0 = mov eax,[esp+4] / test eax,eax / je 0x4dff6f', bytes(data[off(WSITE):off(WSITE) + 8]) == bytes.fromhex('8b44240485c00f84')
      and WSITE + 12 + struct.unpack_from('<i', data, off(WSITE) + 8)[0] == WZOOMSKIP)
check('0x4dfeec = mov ecx,[0xd717d4] (hjulretning)', bytes(data[off(0x4dfeec):off(0x4dfeec) + 6]) == bytes.fromhex('8b0dd417d700'))
tj = bytes(data[off(TSITE):off(TSITE) + 6]); check('0x7abd4d = jmp kpre (skip)', tj[0] == 0xe9)
OLDKPRE = TSITE + 5 + struct.unpack('<i', tj[1:5])[0]
check('sjefsskuddet bruker samme kall: 0x4cb910 / 0xa59e50 / 0x7b50c0 / 0x7b8f80', all(
    data[off(a)] == 0xe8 and a + 5 + struct.unpack_from('<i', data, off(a) + 1)[0] == t for a, t in ((0x82d7ea, LOOKUP), (0x82d79f, ALLOC), (0x82d7bc, CTOR), (0x82d7f5, LAUNCH), (0x82d78b, SECTFN))))
check('treff-effekten bruker sektor->0x599e50(id, &matrise, 0,0,0,0,0,-1,0) (0x7b2d9c), og den rydder 9 argumenter (ret 0x24)',
      data[off(0x7b2d9c)] == 0xe8 and 0x7b2d9c + 5 + struct.unpack_from('<i', data, off(0x7b2d9c) + 1)[0] == EFFECT and bytes(data[off(0x599e86):off(0x599e86) + 3]) == bytes.fromhex('c22400')
      and bytes(data[off(0x7b2d86):off(0x7b2d9a)]) == bytes.fromhex('6a006aff6a006a006a006a006a008d44244c5057'))
check('tyngdekraft-flagget: 0x7b3af6 test [mal+0x11],0x400 (mal = [missil+0x10]+0x20 -> felt 18 på +0x31)', bytes(data[off(0x7b3af6):off(0x7b3af6) + 7]) == bytes.fromhex('f7401100040000'))
check('lyd-rutinen fra kant2 på 0xf10153', bytes(data[off(LYD):off(LYD) + 6]) == bytes.fromhex('60680009f100'))
check('kode/data ledig', not any(data[off(CODE):off(CODE) + 0xc00]) and not any(data[off(DAT):off(DAT) + 0x300]))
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
    call spor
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
    cmp dword ptr [{G_FX:#x}], 0
    jne sk_fx
    push {S_FX:#x}
    call {LOOKUP:#x}
    add esp, 4
    test eax, eax
    jg sk_fxset
    or eax, -1
sk_fxset:
    mov dword ptr [{G_FX:#x}], eax
sk_fx:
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
    movss dword ptr [{G_CE:#x}], xmm1
    movss dword ptr [{G_SE:#x}], xmm2
    mov dword ptr [{G_LAUNCHED:#x}], 0
    mov dword ptr [{G_I:#x}], 0
sk_loop:
    mov eax, dword ptr [{G_I:#x}]
    imul eax, eax, 12
    cmp dword ptr [ebp+8], 0
    jl sk_port
    add eax, 36
sk_port:
    add eax, {TAB:#x}
    push eax
    call ettskudd
    add esp, 4
    inc dword ptr [{G_I:#x}]
    cmp dword ptr [{G_I:#x}], 3
    jb sk_loop
    cmp dword ptr [{G_LAUNCHED:#x}], 0
    je sk_end
    push {S_WAV:#x}
    call {LYD:#x}
    add esp, 4
sk_end:
    pop ebp
    ret
ettskudd:
    mov edx, dword ptr [esp+4]
    movss xmm1, dword ptr [{G_CE:#x}]
    movss xmm2, dword ptr [{G_SE:#x}]
    movss xmm3, dword ptr [edx]
    movss xmm4, dword ptr [edx+4]
    movss xmm5, dword ptr [edx+8]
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
    jz es_end
    push {MAT:#x}
    call {SECTFN:#x}
    push 0xc7e7b0
    push 0x264
    push 0x240
    call {ALLOC:#x}
    add esp, 12
    test eax, eax
    jz es_end
    mov ecx, eax
    call {CTOR:#x}
    mov ebx, eax
    test ebx, ebx
    jz es_end
    push 0
    push {MAT:#x}
    push dword ptr [edi+0x24]
    push edi
    push dword ptr [{G_ID:#x}]
    mov ecx, ebx
    call {LAUNCH:#x}
    inc dword ptr [{G_LAUNCHED:#x}]
    call dword ptr [{GTC:#x}]
    mov dword ptr [{REC:#x}], eax
    mov eax, dword ptr [{G_I:#x}]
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
    cmp dword ptr [{G_I:#x}], 1
    jne es_slipp
    mov eax, dword ptr [{G_TRACK:#x}]
    test eax, eax
    jz es_tr
    push ebx
    mov ebx, eax
    call relref
    pop ebx
es_tr:
    mov dword ptr [{G_TRACK:#x}], ebx
    mov dword ptr [{G_TRN:#x}], 0
    jmp es_rel
es_slipp:
    call relref
es_rel:
    inc dword ptr [{G_N:#x}]
    mov eax, dword ptr [{G_FX:#x}]
    test eax, eax
    jle es_log
    mov edi, dword ptr [{HERO_PTR:#x}]
    mov ecx, dword ptr [edi+0x24]
    test ecx, ecx
    jz es_log
    push 0
    push -1
    push 0
    push 0
    push 0
    push 0
    push 0
    push {MAT:#x}
    push eax
    call {EFFECT:#x}
es_log:
    call kloggen
es_end:
    ret
relref:
    add dword ptr [ebx+4], -1
    jne rr_end
    mov eax, dword ptr [ebx]
    push 1
    mov ecx, ebx
    call dword ptr [eax+8]
rr_end:
    ret
spor:
    mov ebx, dword ptr [{G_TRACK:#x}]
    test ebx, ebx
    jz sp_end
    mov eax, dword ptr [{G_TRLOGH:#x}]
    test eax, eax
    jnz sp_have
    push 0
    push 0x80
    push 2
    push 0
    push 1
    push 0x40000000
    push {S_TRLOG:#x}
    call dword ptr [{CREATE:#x}]
    mov dword ptr [{G_TRLOGH:#x}], eax
sp_have:
    cmp dword ptr [{G_TRLOGH:#x}], -1
    je sp_cnt
    mov dword ptr [{TRH:#x}], 0x524f5053
    call dword ptr [{GTC:#x}]
    mov dword ptr [{TRH + 4:#x}], eax
    mov eax, dword ptr [{G_TRN:#x}]
    mov dword ptr [{TRH + 8:#x}], eax
    mov dword ptr [{TRH + 12:#x}], ebx
    push 0
    push {WR:#x}
    push 16
    push {TRH:#x}
    push dword ptr [{G_TRLOGH:#x}]
    call dword ptr [{WRITE:#x}]
    push 0
    push {WR:#x}
    push 0x240
    push ebx
    push dword ptr [{G_TRLOGH:#x}]
    call dword ptr [{WRITE:#x}]
sp_cnt:
    inc dword ptr [{G_TRN:#x}]
    cmp dword ptr [{G_TRN:#x}], {TRFRAMES}
    jb sp_end
    call relref
    mov dword ptr [{G_TRACK:#x}], 0
sp_end:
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
check('kode passer', len(code) < 0xc00, '%d byte' % len(code))
def lab(name):
    b = bytes(ks.asm(ASM + '\n    mov eax, ' + name, CODE)[0]); assert b[:len(code)] == code
    return struct.unpack('<I', b[len(code) + 1:len(code) + 5])[0]
L = {n: lab(n) for n in ('kpre2', 'wstub', 'ktick', 'skudd', 'erhelm', 'ettskudd', 'spor')}
new = bytearray(data)
new[off(CODE):off(CODE) + len(code)] = code
new[off(K):off(K) + 4 * len(KV)] = struct.pack('<%df' % len(KV), *KV.values())
new[off(TAB):off(TAB) + 4 * len(TABV)] = struct.pack('<%df' % len(TABV), *TABV)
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
def setup(mu, h, keys=(0, 0), tick=100000, nshapes=163, driver=True, yaw=0.0, pos=(2560, 2560, -126), tid=777, fxid=999):
    W = LOG
    def cnt(i): return 'inc dword ptr [%#x]\n' % (W + 4 * i)
    mu.mem_write(W + 0x200, struct.pack('<2I', *keys))
    gaks = h.fn(cnt(0) + 'mov eax, dword ptr [esp+4]\nmov eax, dword ptr [%#x+eax*4-4]\nret 4' % (W + 0x200))
    gtc = h.fn(cnt(1) + 'mov eax, %d\nret' % tick)
    for cell, f in ((GTC, gtc), (GAKS, gaks)): mu.mem_write(cell, struct.pack('<I', f))
    # TW2-funksjonene erstattes med logg-stubber i en kopi av bildet (bare i emulatoren)
    look = h.fn(cnt(2) + 'mov eax, dword ptr [esp+4]\ncmp byte ptr [eax], 0x45\nje lk_fx\nmov dword ptr [%#x], eax\nmov eax, %d\nret\nlk_fx:\nmov dword ptr [%#x], eax\nmov eax, %d\nret' % (W + 0x40, tid, W + 0x4c, fxid))
    alloc = h.fn(cnt(3) + 'mov eax, %#x\nret' % (W + 0x1000))
    ctor = h.fn(cnt(4) + 'mov eax, ecx\nmov dword ptr [ecx+4], 1\nmov dword ptr [ecx], %#x\nret' % (W + 0x1100))
    sect = h.fn(cnt(5) + 'mov dword ptr [%#x], ecx\nret 4' % (W + 0x44))
    launch = h.fn(cnt(6) + '\n'.join('mov eax, dword ptr [esp+%d]\nmov dword ptr [%#x], eax' % (4 + 4 * i, W + 0x50 + 4 * i) for i in range(5))
                  + '\nmov dword ptr [%#x], ecx\npush esi\npush edi\nmov esi, dword ptr [esp+24]\nmov edi, dword ptr [%#x]\nshl edi, 6\nadd edi, %#x\nmov ecx, 16\nrep movsd dword ptr es:[edi], dword ptr [esi]\npop edi\npop esi\nret 20' % (W + 0x64, W + 4 * 6, W + 0x2000 - 64))
    rel = h.fn(cnt(7) + 'ret 4'); mu.mem_write(W + 0x1100 + 8, struct.pack('<I', rel))
    eff = h.fn(cnt(11) + 'mov dword ptr [%#x], ecx\n' % (W + 0x58) + 'push esi\npush edi\nmov edi, dword ptr [%#x]\nshl edi, 6\nadd edi, %#x\nmov esi, dword ptr [esp+16]\nmov ecx, 16\nrep movsd dword ptr es:[edi], dword ptr [esi]\nmov edi, dword ptr [%#x]\nshl edi, 6\nadd edi, %#x\nmov ecx, 9\nlea esi, [esp+12]\nrep movsd dword ptr es:[edi], dword ptr [esi]\npop edi\npop esi\nret 0x24' % (W + 4 * 11, W + 0x3000 - 64, W + 4 * 11, W + 0x3800 - 64))
    lyd = h.fn(cnt(8) + 'mov eax, dword ptr [esp+4]\nmov dword ptr [%#x], eax\nret' % (W + 0x48))
    create = h.fn(cnt(9) + 'mov eax, 0x44\nret 28'); write = h.fn(cnt(10) + 'ret 20')
    mu.mem_write(CREATE, struct.pack('<I', create)); mu.mem_write(WRITE, struct.pack('<I', write))
    for addr, f in ((LOOKUP, look), (ALLOC, alloc), (CTOR, ctor), (SECTFN, sect), (LAUNCH, launch), (LYD, lyd), (EFFECT, eff)):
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
def calls(mu): return [rdu(mu, LOG + 4 * i) for i in range(12)]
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
def expect(pose, side, elev, i=0):
    R = [pose[0:3], pose[3:6], pose[6:9]]; t = pose[9:12]
    loc = tuple(c - o for c, o in zip(MUZ[side][i], O))
    p = [t[i] + sum(R[i][j] * loc[j] for j in range(3)) for i in range(3)]
    d_l = (side * math.cos(math.radians(elev)), 0, math.sin(math.radians(elev)))
    f = [sum(R[i][j] * d_l[j] for j in range(3)) for i in range(3)]
    return p, f

def mats(mu, base, n): return [struct.unpack('<16f', bytes(mu.mem_read(LOG + base + 64 * i, 64))) for i in range(n)]
def okmat(M, p, f): return (max(abs(M[12 + i] - p[i]) for i in range(3)) < 1e-3 and max(abs(M[4 + i] - f[i]) for i in range(3)) < 1e-5 and abs(M[15] - 1) < 1e-6
    and abs(sum(M[i] * M[4 + i] for i in range(3))) < 1e-5 and abs(sum(M[8 + i] * M[4 + i] for i in range(3))) < 1e-5 and abs(sum(M[i] * M[i] for i in range(3)) - 1) < 1e-5)
r = run_tick(keys=(0x8000, 0)); mu = r['mu']; c = calls(mu); A = [rdu(mu, LOG + 0x50 + 4 * i) for i in range(5)]
check('venstre knapp: babord-salve = 3 kuler via TW2s missilvei (alloc/ctor/sektor/launch/slipp x3), lyd 1 gang, MIS_STONE + EXPLOSION_DLC slått opp',
      r['ok'] and c[3:7] == [3, 3, 3, 3] and c[7] == 2 and rdu(mu, G_TRACK) == LOG + 0x1000 and c[8] == 1 and A[0] == 777 and A[1] == r['hero'] and A[2] == r['sector'] and A[4] == 0
      and cstr(mu, rdu(mu, LOG + 0x40)) == b'MIS_STONE' and cstr(mu, rdu(mu, LOG + 0x4c)) == b'EXPLOSION_DLC' and cstr(mu, rdu(mu, LOG + 0x48)) == b'RCMusket\\kanon.wav',
      '%s %s' % (c, r['err'] or ''))
ML = mats(mu, 0x2000 - 64 + 64, 3); EM = mats(mu, 0x3000 - 64 + 64, 3); EA = [struct.unpack('<9I', bytes(mu.mem_read(LOG + 0x3800 + 64 * i, 36))) for i in range(3)]
ex = [expect(r['pose'], -1, 5.0, i) for i in range(3)]
check('babord: de tre munningene = t + R(cfg - O) for kanon 1-3, retning ut til venstre med 5°, matrisene ortonormale', r['ok'] and all(okmat(ML[i], *ex[i]) for i in range(3)),
      str([[round(x, 1) for x in M[12:15]] for M in ML]))
check('munningsrøyk: sektor->0x599e50(999, &samme matrise, 0,0,0,0,0,-1,0) etter hver kule, ecx = sektoren', r['ok'] and c[11] == 3 and all(EM[i] == ML[i] for i in range(3))
      and all(e[0] == 999 and e[2:] == (0, 0, 0, 0, 0, 0xffffffff, 0) for e in EA) and rdu(mu, LOG + 0x58) == r['sector'], str(EA[0]))
r = run_tick(keys=(0, 0x8000), yaw=math.radians(30), elev=12.0); mu = r['mu']; ML = mats(mu, 0x2000, 3)
check('høyre knapp: styrbord-salve, skipet dreid 30°, elevasjon 12°, munningene på styrbord side', r['ok'] and calls(mu)[6] == 3
      and all(okmat(ML[i], *expect(r['pose'], 1, 12.0, i)) for i in range(3)), str([[round(x, 1) for x in M[12:15]] for M in ML]))
r = run_tick(keys=(0x8000, 0), prev=(0x8000, 0)); check('knappen holdt fra forrige frame -> ikke ny salve', r['ok'] and calls(r['mu'])[6] == 0)
r = run_tick(keys=(0x8000, 0), cool=(100000 - 3000, 0)); check('nedkjøling: 3 s siden forrige babord-salve -> ingen salve', r['ok'] and calls(r['mu'])[6] == 0)
r = run_tick(keys=(0x8000, 0), cool=(100000 - 4100, 0)); check('nedkjøling: 4,1 s -> salve', r['ok'] and calls(r['mu'])[6] == 3)
r = run_tick(keys=(0x8000, 0x8000)); check('begge knapper -> to salver (6 kuler, 2 lyder)', r['ok'] and calls(r['mu'])[6] == 6 and calls(r['mu'])[8] == 2)
r = run_tick(keys=(0x8000, 0), driver=False); check('helten ikke ved roret -> ingenting', r['ok'] and calls(r['mu'])[0] == 0 and calls(r['mu'])[6] == 0)
r = run_tick(keys=(0x8000, 0), nshapes=19); check('TW2-båt (19 former) -> ingenting', r['ok'] and calls(r['mu'])[6] == 0)
r = run_tick(keys=(0x8000, 0), nshapes=143); check('forrige skonnert (143 former) -> fortsatt skonnert, salve', r['ok'] and calls(r['mu'])[6] == 3)
r = run_tick(keys=(0x8000, 0), tid=0); check('missilmalen finnes ikke (id 0) -> ingen kule, ingen lyd, ingen krasj', r['ok'] and calls(r['mu'])[3] == 0 and calls(r['mu'])[6] == 0 and calls(r['mu'])[8] == 0)
r = run_tick(keys=(0x8000, 0), fxid=0); mu = r['mu']
check('røykeffekten finnes ikke (id 0) -> kulene går likevel, ingen effekt-kall, id huskes som -1 (ikke nytt oppslag)', r['ok'] and calls(mu)[6] == 3 and calls(mu)[11] == 0
      and rdu(mu, G_FX) == 0xffffffff and calls(mu)[2] == 2)

def run_spor(track, trn, frames=1):
    mu = world(); h = Heap(mu); boat, hero, sector, pose = setup(mu, h)
    obj = h.alloc(0x240, struct.pack('<II', LOG + 0x1100, 2) + bytes(range(256)) * 2); mu.mem_write(G_TRACK, struct.pack('<II', obj if track else 0, trn))
    err = None
    for _ in range(frames):
        sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, boat)); mu.reg_write(UC_X86_REG_ESP, sp)
        try: mu.emu_start(L['ktick'], STOP, count=300000)
        except Exception as ex: err = str(ex); break
    return mu, obj, err
mu, obj, err = run_spor(True, 0)
check('spor: én frame -> fil åpnes, hode (SPOR, tick, 0, objekt) + 0x240 byte skrives, referansen holdes', err is None and calls(mu)[9] == 1 and calls(mu)[10] == 2
      and rdu(mu, G_TRN) == 1 and rdu(mu, G_TRACK) == obj and calls(mu)[7] == 0 and bytes(mu.mem_read(TRH, 16)) == struct.pack('<4I', 0x524f5053, 100000, 0, obj), err or '')
mu, obj, err = run_spor(True, TRFRAMES - 1)
check('spor: siste frame -> referansen slippes (vt+8 når den når 0 i neste), sporet nullstilles', err is None and rdu(mu, G_TRACK) == 0 and rdu(mu, obj + 4) == 1 and calls(mu)[10] == 2)
mu, obj, err = run_spor(False, 0)
check('spor: ingen kule -> ingen skriving', err is None and calls(mu)[10] == 0)
r = run_tick(keys=(0x8000, 0)); mu = r['mu']
mu2 = r['mu']
check('ny salve: midterste kule spores (ikke sluppet), de to andre slippes', r['ok'] and calls(mu)[7] == 2 and rdu(mu, G_TRACK) != 0 and rdu(mu, G_TRN) == 0)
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
for a, n in ((TSITE, 5), (WSITE, 6), (CODE, len(code)), (K, 4 * len(KV)), (TAB, 4 * len(TABV)), (TRH, 0), (S_TRLOG, 0)): allowed |= set(range(off(a), off(a) + n))
for a, b in STRS.items(): allowed |= set(range(off(a), off(a) + len(b)))
check('bare de to krokene, ny kode, konstanter og strenger endret', set(diff) <= allowed, '%d byte' % len(diff))
print('resultat: %d/%d PASS' % (sum(res), len(res)))
if not all(res): sys.exit('STOPP')
open(OUT, 'xb').write(new); print('ut', OUT, sha(bytes(new)))
