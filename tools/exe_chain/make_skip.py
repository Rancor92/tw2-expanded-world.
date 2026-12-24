"""Skipsstyring for RC-skonnerten (Rancor 24.12, runde 4). Bygger på exit40_kant2 (b91a7bef…).

Gjelder bare skip med minst 100 fysikkformer (skonnerten: 143 i RC_SKONNERT_11, 148 i 06; TW2-båtene har 19). TW2s båter er uendret.
1. PARK (0xf10058): 'cmp eax,148 / jne' -> 'cmp eax,100 / jb', så parkert frys gjelder skonnerten også med 143 former.
2. Hvert tick (krokstubben på 0x7abd4d fra kant2, som før kaller tikk): KSKIP regner ut om båten er skonnerten (getNbShapes vt+0x4c >= 100)
   og lagrer G_SKIPBOAT = båten (eller 0). Resten av krokene sjekker 'esi == G_SKIPBOAT' (esi = båten i hele tick-funksjonen 0x7abd00).
3. Fart (TW2s seilmodell, tick 0x7ac810-0x7ac874): motstand [båt+0x1ec] = 0.2*exp(v/20) + 0.05*v, der v = [esp+0x24].
   For skonnerten deles v med FART (standard 2,0) i begge ledd (krok 0x7ac838 divss og 0x7ac861 mulss): motstanden ved fart 2v blir
   som før ved v. Er drivkraften uavhengig av farten, dobles toppfarten. ANTATT – derfor fartslogg (punkt 6).
4. Sving: rorets dreiemoment (0x7ad2f7-0x7ad365: |v|/1000 * sin(ror) * (-40) * …, addLocalTorque om lokal z) ganges med SVING
   (standard 0,25) i krok 0x7ad329. Momentet vokser med farten; med dobbel fart gir 0,25 omtrent halv svingevne. ANTATT.
5. Bakover (ny): mens spillerhelten står ved roret på skonnerten og S holdes nede (GetAsyncKeyState 'S'), legges en akselerasjon
   REVERS (standard 15) bakover langs lokal -y (addLocalForce vt+0x124, modus 5 som spillets egne krefter), men bare så lenge farten
   bakover (lineær hastighet vt+0xe8 projisert på skipets lokale y-akse fra getGlobalPose vt+0x24) er mindre enn REVERSFART (standard 15).
6. Fartslogg: hvert 500. ms mens spillerhelten styrer en båt: RCMusket\\skip_fart.bin, 32 byte per post
   (tick, skonnert 0/1, vx, vy, vz, fart langs skipet, S nede 0/1, FART*100).
7. Tall kan justeres uten ny exe i RCMusket\\skip.ini, [skip] fart=200 sving=25 revers=150 reversfart=150 losavstand=500
   (prosent / tideler / enheter), lest én gang (GetPrivateProfileIntA). Mangler fila, brukes standardverdiene.
8. Løs fra land (skip2, Rancor 24.12 kl. 15:16): fartsloggen viste at rygging ikke får skipet løs når det har kjørt hardt opp på en
   strand (fart langs skipet 0 til -7 med S nede i 20 s). Holdes S i 3 s mens farten langs skipet er under 3, flyttes skipet LOSAVSTAND
   (standard 500, ca. 1,4 skipslengder) bakover langs sin egen vannrette akse, rettes opp (dekket vannrett, samme kurs), og fart og
   rotasjon nulles (setGlobalPose vt+0x14, setLinearVelocity vt+0xe0, setAngularVelocity vt+0xe4). Høyden beholdes; skipet legger seg
   i vannet selv. Ligger målet nærmere enn 400 en sektorkant, flyttes det ikke (klikklyd i stedet). Etter flyttet: ready.wav.
   Helten står ved roret og følger skipet (ANTATT: spillet plasserer føreren ved roret hver frame).
9. Minstefart i dårlig vind (Rancor 24.12 kl. 15:39, bakt inn i TwoWorlds2_RCMusket_Skonnert.exe): seilets drivkraft er
   |vind| (båt+0x18c..0x194) * heis (båt+0x1e4) * virkningsgrad * 0.5. Virkningsgraden er TW2s kurve 0x7aa160(vinkel) * 0.01 (0x7ac7b7):
   1,0 ved 10°, 0,8 ved 30°, 0,42 ved 90°, 0,1 ved 150°, negativ rett i vinden. For skonnerten brukes max(virkningsgrad, MINSTE),
   MINSTE = minstefart/100 (standard 60) i krok 0x7ac81c (mulss xmm0,[esp+0x20]). Toppfarten i god vind er uendret.
   (Spillet har en lignende innebygd nedre grense, boat.AutoSailLiftVal, når båt+0x31c er satt.)
usage: make_skip.py <exit40_kant2 inn> <ut>   (ut: ..._skip2.exe)"""
import struct, hashlib, sys, math, pefile, keystone
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_PROT_ALL, UC_HOOK_CODE
from unicorn.x86_const import *
IN, OUT = sys.argv[1:3]
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); orig = bytes(data)
pe = pefile.PE(IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - IB)
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('PASS' if ok else 'FAIL', n, info)
TSTUB_CALL = None
PARKCMP, RSITE, RBACK, VSITE, VBACK, CSITE, CBACK = 0xf10058, 0x7ad329, 0x7ad331, 0x7ac838, 0x7ac840, 0x7ac861, 0x7ac869
GMH, GPA, GTC, GAKS, CREATE, WRITE, HERO_PTR = 0xc7c2a8, 0xc7c2a4, 0xc7c234, 0xc7c438, 0xc7c230, 0xc7c178, 0xdd4b6c
CODE, DAT = 0xf11000, 0xf10a00
G_SKIPBOAT, G_INIT, F_FART, F_SVING, F_REV, F_REVV, G_LOGT, G_LOGH, G_S = DAT, DAT + 4, DAT + 8, DAT + 12, DAT + 16, DAT + 20, DAT + 24, DAT + 28, DAT + 32
VEC, POSE, VEL, REC, WR, TMPF = DAT + 0x40, DAT + 0x50, DAT + 0x80, DAT + 0x90, DAT + 0xb0, DAT + 0xb4
C100, C10 = DAT + 0xb8, DAT + 0xbc
S_K32, S_GPPI, S_INI, S_SEC, S_K = DAT + 0xc0, DAT + 0xd0, DAT + 0xf0, DAT + 0x110, DAT + 0x118
S_LOG = DAT + 0x140
G_STUCK, F_LOS, NEWPOSE, ZERO, C_STUCKV, C_EDGE, C_EDGE2 = DAT + 0x160, DAT + 0x164, DAT + 0x170, DAT + 0x1a0, DAT + 0x1c0, DAT + 0x1c4, DAT + 0x1c8
LYD, READY, DRY, NLOS, C_EPS = 0xf10153, 0xf10920, 0xf10940, DAT + 0x1d0, DAT + 0x1cc
F_MINEFF, SAVE0, ESITE, EBACK = DAT + 0x1d4, DAT + 0x1d8, 0x7ac81c, 0x7ac822
STRS = {S_K32: b'kernel32.dll\0', S_GPPI: b'GetPrivateProfileIntA\0', S_INI: b'.\\RCMusket\\skip.ini\0', S_SEC: b'skip\0',
        S_K: b'fart\0sving\0revers\0reversfart\0losavstand\0minstefart\0', S_LOG: b'RCMusket\\skip_fart.bin\0'}
KOFF = {'fart': 0, 'sving': 5, 'revers': 11, 'reversfart': 18, 'losavstand': 29, 'minstefart': 40}
DEF = {'fart': 200, 'sving': 25, 'revers': 150, 'reversfart': 150, 'losavstand': 500, 'minstefart': 60}
check('inn = exit40_kant2 (b91a7bef...)', sha(orig).startswith('b91a7befc805efd5'))
check('PARK: cmp eax,148 / jne', bytes(data[off(PARKCMP):off(PARKCMP) + 7]) == bytes.fromhex('3d94000000750a'))
check('0x7ad329 = mulss xmm0,[0xd81cec] (-40, ror)', bytes(data[off(RSITE):off(RSITE) + 8]) == bytes.fromhex('f30f5905ec1cd800'))
check('0x7ac838 = divss xmm0,[0xd81d04] (20)', bytes(data[off(VSITE):off(VSITE) + 8]) == bytes.fromhex('f30f5e05041dd800'))
check('0x7ac861 = mulss xmm1,[0xd81cfc] (0.05)', bytes(data[off(CSITE):off(CSITE) + 8]) == bytes.fromhex('f30f590dfc1cd800'))
check('konstantene -40 / 20 / 0.05', [struct.unpack_from('<f', data, off(a))[0] for a in (0xd81cec, 0xd81d04, 0xd81cfc)] == [-40.0, 20.0, struct.unpack('<f', struct.pack('<f', 0.05))[0]])
check('0x7ac81c = mulss xmm0,[esp+0x20] (virkningsgrad)', bytes(data[off(ESITE):off(ESITE) + 6]) == bytes.fromhex('f30f59442420'))
check('virkningsgradkurven: konstantene som gir maks 1,0 ved 10°', [round(struct.unpack_from('<f', data, off(a))[0], 4) for a in (0xc80f08, 0xc7fab0, 0xc81dc0)] == [10.0, 100.0, 0.01])
check('kode/data-område ledig', not any(data[off(CODE):off(CODE) + 0x800]) and not any(data[off(DAT):off(DAT) + 0x400]))
# kant2-stubben på 0x7abd4d: 'pushad / push esi / call tikk' - vi legger inn et kall til KSKIP først ved å gjøre om tstub-hoppet
TSITE = 0x7abd4d
tj = bytes(data[off(TSITE):off(TSITE) + 6]); check('0x7abd4d = jmp tstub (kant2)', tj[0] == 0xe9 and tj[5] == 0x90)
TSTUB = TSITE + 5 + struct.unpack('<i', tj[1:5])[0]
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
ASM = f"""
kpre:
    pushad
    push esi
    call kskip
    add esp, 4
    popad
    jmp {TSTUB:#x}
kskip:
    push ebx
    push esi
    mov esi, dword ptr [esp+12]
    cmp dword ptr [{G_INIT:#x}], 0
    jne ks_ini_ok
    call lesini
ks_ini_ok:
    mov dword ptr [{G_SKIPBOAT:#x}], 0
    mov ecx, dword ptr [esi+0x178]
    test ecx, ecx
    jz ks_end
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
    cmp eax, 100
    jb ks_end
    mov dword ptr [{G_SKIPBOAT:#x}], esi
    call revers
ks_end:
    call logg
    pop esi
    pop ebx
    ret
lesini:
    mov dword ptr [{G_INIT:#x}], 1
    push {S_K32:#x}
    call dword ptr [{GMH:#x}]
    test eax, eax
    jz li_def
    push {S_GPPI:#x}
    push eax
    call dword ptr [{GPA:#x}]
    test eax, eax
    jz li_def
    mov ebx, eax
    push {S_INI:#x}
    push {DEF['fart']}
    push {S_K + KOFF['fart']:#x}
    push {S_SEC:#x}
    call ebx
    cvtsi2ss xmm0, eax
    divss xmm0, dword ptr [{C100:#x}]
    movss dword ptr [{F_FART:#x}], xmm0
    push {S_INI:#x}
    push {DEF['sving']}
    push {S_K + KOFF['sving']:#x}
    push {S_SEC:#x}
    call ebx
    cvtsi2ss xmm0, eax
    divss xmm0, dword ptr [{C100:#x}]
    movss dword ptr [{F_SVING:#x}], xmm0
    push {S_INI:#x}
    push {DEF['revers']}
    push {S_K + KOFF['revers']:#x}
    push {S_SEC:#x}
    call ebx
    cvtsi2ss xmm0, eax
    divss xmm0, dword ptr [{C10:#x}]
    movss dword ptr [{F_REV:#x}], xmm0
    push {S_INI:#x}
    push {DEF['reversfart']}
    push {S_K + KOFF['reversfart']:#x}
    push {S_SEC:#x}
    call ebx
    cvtsi2ss xmm0, eax
    divss xmm0, dword ptr [{C10:#x}]
    movss dword ptr [{F_REVV:#x}], xmm0
    push {S_INI:#x}
    push {DEF['losavstand']}
    push {S_K + KOFF['losavstand']:#x}
    push {S_SEC:#x}
    call ebx
    cvtsi2ss xmm0, eax
    movss dword ptr [{F_LOS:#x}], xmm0
    push {S_INI:#x}
    push {DEF['minstefart']}
    push {S_K + KOFF['minstefart']:#x}
    push {S_SEC:#x}
    call ebx
    cvtsi2ss xmm0, eax
    divss xmm0, dword ptr [{C100:#x}]
    movss dword ptr [{F_MINEFF:#x}], xmm0
li_def:
    ret
fartlangs:
    mov ecx, dword ptr [esi+0x178]
    push {VEL:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xe8]
    mov ecx, dword ptr [esi+0x178]
    push {POSE:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    movss xmm0, dword ptr [{VEL:#x}]
    mulss xmm0, dword ptr [{POSE + 4:#x}]
    movss xmm1, dword ptr [{VEL + 4:#x}]
    mulss xmm1, dword ptr [{POSE + 16:#x}]
    addss xmm0, xmm1
    movss xmm1, dword ptr [{VEL + 8:#x}]
    mulss xmm1, dword ptr [{POSE + 28:#x}]
    addss xmm0, xmm1
    movss dword ptr [{TMPF:#x}], xmm0
    ret
revers:
    mov dword ptr [{G_S:#x}], 0
    mov eax, dword ptr [{HERO_PTR:#x}]
    test eax, eax
    jz rv_nos
    cmp dword ptr [eax+0x140], esi
    jne rv_nos
    push 0x53
    call dword ptr [{GAKS:#x}]
    test ax, 0x8000
    jz rv_nos
    mov dword ptr [{G_S:#x}], 1
    call fartlangs
    call fast
    movss xmm0, dword ptr [{TMPF:#x}]
    addss xmm0, dword ptr [{F_REVV:#x}]
    xorps xmm1, xmm1
    comiss xmm0, xmm1
    jbe rv_end
    mov dword ptr [{VEC:#x}], 0
    movss xmm0, dword ptr [{F_REV:#x}]
    xorps xmm1, xmm1
    subss xmm1, xmm0
    movss dword ptr [{VEC + 4:#x}], xmm1
    mov dword ptr [{VEC + 8:#x}], 0
    mov ecx, dword ptr [esi+0x178]
    push 1
    push 5
    push {VEC:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x124]
rv_end:
    ret
rv_nos:
    mov dword ptr [{G_STUCK:#x}], 0
    ret
fast:
    movss xmm0, dword ptr [{TMPF:#x}]
    andps xmm0, xmmword ptr [{ZERO + 0x10:#x}]
    comiss xmm0, dword ptr [{C_STUCKV:#x}]
    jae fs_reset
    call dword ptr [{GTC:#x}]
    cmp dword ptr [{G_STUCK:#x}], 0
    jne fs_have
    or eax, 1
    mov dword ptr [{G_STUCK:#x}], eax
    ret
fs_have:
    sub eax, dword ptr [{G_STUCK:#x}]
    cmp eax, 3000
    jb fs_ret
    mov dword ptr [{G_STUCK:#x}], 0
    call losne
fs_ret:
    ret
fs_reset:
    mov dword ptr [{G_STUCK:#x}], 0
    ret
losne:
    mov ecx, dword ptr [esi+0x178]
    push {POSE:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    movss xmm0, dword ptr [{POSE + 4:#x}]
    movss xmm1, dword ptr [{POSE + 16:#x}]
    movaps xmm2, xmm0
    mulss xmm2, xmm0
    movaps xmm3, xmm1
    mulss xmm3, xmm1
    addss xmm2, xmm3
    sqrtss xmm2, xmm2
    xorps xmm3, xmm3
    comiss xmm2, dword ptr [{C_EPS:#x}]
    jbe ls_nei
    divss xmm0, xmm2
    divss xmm1, xmm2
    movss xmm4, dword ptr [{POSE + 36:#x}]
    movss xmm5, dword ptr [{POSE + 40:#x}]
    movaps xmm6, xmm0
    mulss xmm6, dword ptr [{F_LOS:#x}]
    subss xmm4, xmm6
    movaps xmm6, xmm1
    mulss xmm6, dword ptr [{F_LOS:#x}]
    subss xmm5, xmm6
    comiss xmm4, dword ptr [{C_EDGE:#x}]
    jb ls_nei
    comiss xmm4, dword ptr [{C_EDGE2:#x}]
    ja ls_nei
    comiss xmm5, dword ptr [{C_EDGE:#x}]
    jb ls_nei
    comiss xmm5, dword ptr [{C_EDGE2:#x}]
    ja ls_nei
    movss dword ptr [{NEWPOSE:#x}], xmm1
    movss dword ptr [{NEWPOSE + 4:#x}], xmm0
    mov dword ptr [{NEWPOSE + 8:#x}], 0
    xorps xmm6, xmm6
    subss xmm6, xmm0
    movss dword ptr [{NEWPOSE + 12:#x}], xmm6
    movss dword ptr [{NEWPOSE + 16:#x}], xmm1
    mov dword ptr [{NEWPOSE + 20:#x}], 0
    mov dword ptr [{NEWPOSE + 24:#x}], 0
    mov dword ptr [{NEWPOSE + 28:#x}], 0
    mov dword ptr [{NEWPOSE + 32:#x}], 0x3f800000
    movss dword ptr [{NEWPOSE + 36:#x}], xmm4
    movss dword ptr [{NEWPOSE + 40:#x}], xmm5
    mov eax, dword ptr [{POSE + 44:#x}]
    mov dword ptr [{NEWPOSE + 44:#x}], eax
    mov ecx, dword ptr [esi+0x178]
    push {NEWPOSE:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x14]
    mov ecx, dword ptr [esi+0x178]
    push {ZERO:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xe0]
    mov ecx, dword ptr [esi+0x178]
    push {ZERO:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xe4]
    inc dword ptr [{NLOS:#x}]
    push {READY:#x}
    call {LYD:#x}
    add esp, 4
    ret
ls_nei:
    push {DRY:#x}
    call {LYD:#x}
    add esp, 4
    ret
logg:
    mov eax, dword ptr [{HERO_PTR:#x}]
    test eax, eax
    jz lg_end
    cmp dword ptr [eax+0x140], esi
    jne lg_end
    cmp dword ptr [esi+0x178], 0
    je lg_end
    call dword ptr [{GTC:#x}]
    mov edx, eax
    sub edx, dword ptr [{G_LOGT:#x}]
    cmp edx, 500
    jb lg_end
    mov dword ptr [{G_LOGT:#x}], eax
    mov dword ptr [{REC:#x}], eax
    xor eax, eax
    cmp dword ptr [{G_SKIPBOAT:#x}], esi
    sete al
    mov dword ptr [{REC + 4:#x}], eax
    call fartlangs
    mov eax, dword ptr [{VEL:#x}]
    mov dword ptr [{REC + 8:#x}], eax
    mov eax, dword ptr [{VEL + 4:#x}]
    mov dword ptr [{REC + 12:#x}], eax
    mov eax, dword ptr [{VEL + 8:#x}]
    mov dword ptr [{REC + 16:#x}], eax
    mov eax, dword ptr [{TMPF:#x}]
    mov dword ptr [{REC + 20:#x}], eax
    mov eax, dword ptr [{G_S:#x}]
    mov dword ptr [{REC + 24:#x}], eax
    movss xmm0, dword ptr [{F_FART:#x}]
    mulss xmm0, dword ptr [{C100:#x}]
    cvtss2si eax, xmm0
    mov dword ptr [{REC + 28:#x}], eax
    mov eax, dword ptr [{G_LOGH:#x}]
    test eax, eax
    jnz lg_have
    push 0
    push 0x80
    push 2
    push 0
    push 1
    push 0x40000000
    push {S_LOG:#x}
    call dword ptr [{CREATE:#x}]
    cmp eax, -1
    je lg_end
    mov dword ptr [{G_LOGH:#x}], eax
lg_have:
    push 0
    push {WR:#x}
    push 32
    push {REC:#x}
    push eax
    call dword ptr [{WRITE:#x}]
lg_end:
    ret
rstub:
    mulss xmm0, dword ptr [0xd81cec]
    cmp esi, dword ptr [{G_SKIPBOAT:#x}]
    jne r_back
    mulss xmm0, dword ptr [{F_SVING:#x}]
r_back:
    jmp {RBACK:#x}
vstub:
    divss xmm0, dword ptr [0xd81d04]
    cmp esi, dword ptr [{G_SKIPBOAT:#x}]
    jne v_back
    divss xmm0, dword ptr [{F_FART:#x}]
v_back:
    jmp {VBACK:#x}
estub:
    cmp esi, dword ptr [{G_SKIPBOAT:#x}]
    jne e_orig
    movss dword ptr [{SAVE0:#x}], xmm0
    movss xmm0, dword ptr [esp+0x20]
    maxss xmm0, dword ptr [{F_MINEFF:#x}]
    mulss xmm0, dword ptr [{SAVE0:#x}]
    jmp {EBACK:#x}
e_orig:
    mulss xmm0, dword ptr [esp+0x20]
    jmp {EBACK:#x}
cstub:
    mulss xmm1, dword ptr [0xd81cfc]
    cmp esi, dword ptr [{G_SKIPBOAT:#x}]
    jne c_back
    divss xmm1, dword ptr [{F_FART:#x}]
c_back:
    jmp {CBACK:#x}
"""
enc, _ = ks.asm(ASM, CODE); code = bytes(enc)
check('kode passer', len(code) < 0x800, '%d byte' % len(code))
def lab(name):
    b = bytes(ks.asm(ASM + '\n    mov eax, ' + name, CODE)[0]); assert b[:len(code)] == code and b[len(code)] == 0xb8
    return struct.unpack('<I', b[len(code) + 1:len(code) + 5])[0]
L = {n: lab(n) for n in ('kpre', 'rstub', 'vstub', 'cstub', 'estub', 'revers', 'logg', 'lesini', 'kskip')}
new = bytearray(data)
new[off(CODE):off(CODE) + len(code)] = code
for a, b in STRS.items(): new[off(a):off(a) + len(b)] = b
new[off(C100):off(C100) + 8] = struct.pack('<2f', 100.0, 10.0)
new[off(F_FART):off(F_FART) + 16] = struct.pack('<4f', DEF['fart'] / 100, DEF['sving'] / 100, DEF['revers'] / 10, DEF['reversfart'] / 10)
new[off(F_LOS):off(F_LOS) + 4] = struct.pack('<f', DEF['losavstand'])
new[off(F_MINEFF):off(F_MINEFF) + 4] = struct.pack('<f', DEF['minstefart'] / 100)
new[off(ZERO):off(ZERO) + 0x20] = bytes(16) + struct.pack('<4I', 0x7fffffff, 0, 0, 0)       # nullvektor + abs-maske
new[off(C_STUCKV):off(C_STUCKV) + 12] = struct.pack('<3f', 3.0, 400.0, 5120.0 - 400.0)     # fast-grense, sektormargin, 5120 - margin
new[off(C_EPS):off(C_EPS) + 4] = struct.pack('<f', 0.1)                                        # skipets akse må ha vannrett del
new[off(PARKCMP):off(PARKCMP) + 7] = bytes.fromhex('3d64000000720a')
def jmp6(site, to): new[off(site):off(site) + 5] = b'\xe9' + struct.pack('<i', to - (site + 5))
jmp6(TSITE, L['kpre']); jmp6(RSITE, L['rstub']); jmp6(VSITE, L['vstub']); jmp6(CSITE, L['cstub'])
for s_ in (RSITE, VSITE, CSITE): new[off(s_) + 5:off(s_) + 8] = b'\x90' * 3
jmp6(ESITE, L['estub']); new[off(ESITE) + 5] = 0x90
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
LOG = HEAP + 0x3f0000          # [0] antall kall per API, se under
def rdu(mu, a): return struct.unpack('<I', mu.mem_read(a, 4))[0]
def rdf(mu, a): return struct.unpack('<f', mu.mem_read(a, 4))[0]
def cstr(mu, a): return bytes(mu.mem_read(a, 40)).split(b'\0')[0]
def setup(mu, h, nshapes=143, key=0, tick=100000, vel=(0, 0, 0), yaxis=(0, 1, 0), ini=None, driver=True, pos=(2560, 2560, -126), fullpose=None):
    """falske API-er og PhysX-aktør. ini: dict med verdier som GetPrivateProfileIntA svarer, None = fila mangler (standard)."""
    W = LOG
    def cnt(i): return 'inc dword ptr [%#x]\n' % (W + 4 * i)
    gtc = h.fn(cnt(0) + 'mov eax, %d\nret' % tick)
    gaks = h.fn(cnt(1) + 'cmp dword ptr [esp+4], 0x53\njne no\nmov eax, %d\nret 4\nno:\nxor eax,eax\nret 4' % key)
    # GetPrivateProfileIntA(sec, key, def, file): svarer ini[key] eller def; lagrer nøkkelpekere
    vals = h.alloc(64, b''.join(struct.pack('<i', -1 if ini is None or k not in ini else ini[k]) for k in ('fart', 'sving', 'revers', 'reversfart', 'losavstand', 'minstefart')))
    gppi = h.fn(cnt(2) + f"""mov eax, dword ptr [esp+8]
sub eax, {S_K:#x}
mov ecx, 0
cmp eax, {KOFF['sving']}
jne a1
mov ecx, 1
a1:
cmp eax, {KOFF['revers']}
jne a2
mov ecx, 2
a2:
cmp eax, {KOFF['reversfart']}
jne a3
mov ecx, 3
a3:
cmp eax, {KOFF['losavstand']}
jne a3b
mov ecx, 4
a3b:
cmp eax, {KOFF['minstefart']}
jne a3c
mov ecx, 5
a3c:
mov eax, dword ptr [{vals:#x}+ecx*4]
cmp eax, -1
jne a4
mov eax, dword ptr [esp+12]
a4:
ret 16""")
    ps = h.fn('mov eax, dword ptr [esp+4]\nmov dword ptr [%#x], eax\ninc dword ptr [%#x]\nmov eax, 1\nret 0xc' % (W + 0x60, W + 0x64))
    gmh = h.fn(cnt(3) + 'mov eax, dword ptr [esp+4]\nmov al, byte ptr [eax]\nmovzx eax, al\nret 4')
    gpa = h.fn(cnt(4) + 'mov eax, %#x\ncmp dword ptr [esp+4], 0x77\nje g_ps\nmov eax, %#x\ng_ps:\nret 8' % (ps, gppi))   # GetModuleHandle('winmm.dll') -> 'w'=0x77 -> PlaySoundA, 'kernel32' -> GetPrivateProfileIntA
    create = h.fn(cnt(5) + 'mov eax, 0x44\nret 28'); write = h.fn(cnt(6) + 'mov eax, dword ptr [esp+12]\nmov dword ptr [%#x], eax\nmov eax, 1\nret 20' % (W + 0x40))
    for cell, f in ((GTC, gtc), (GAKS, gaks), (GMH, gmh), (GPA, gpa), (CREATE, create), (WRITE, write)): mu.mem_write(cell, struct.pack('<I', f))
    # aktør: getNbShapes (0x4c), getGlobalPose (0x24, skjult returpeker), getLinearVelocity (0xe8), addLocalForce (0x124: logger vektor/modus)
    pose = h.alloc(48, struct.pack('<12f', *(fullpose or (1, yaxis[0], 0, 0, yaxis[1], 0, 0, yaxis[2], 1)), *pos))
    velb = h.alloc(12, struct.pack('<3f', *vel))
    nb = h.fn('mov eax, %d\nret' % nshapes)
    gp = h.fn('push esi\npush edi\nmov edi, dword ptr [esp+12]\nmov esi, %#x\nmov ecx, 12\nrep movsd dword ptr es:[edi], dword ptr [esi]\nmov eax, dword ptr [esp+12]\npop edi\npop esi\nret 4' % pose)
    lv = h.fn('mov eax, dword ptr [esp+4]\nmov ecx, dword ptr [%#x]\nmov dword ptr [eax], ecx\nmov ecx, dword ptr [%#x]\nmov dword ptr [eax+4], ecx\nmov ecx, dword ptr [%#x]\nmov dword ptr [eax+8], ecx\nret 4' % (velb, velb + 4, velb + 8))
    alf = h.fn(cnt(7) + 'mov eax, dword ptr [esp+4]\nmov ecx, dword ptr [eax+4]\nmov dword ptr [%#x], ecx\nmov ecx, dword ptr [esp+8]\nmov dword ptr [%#x], ecx\nret 12' % (W + 0x44, W + 0x48))
    sgp = h.fn(cnt(8) + 'push esi\npush edi\nmov esi, dword ptr [esp+12]\nmov edi, %#x\nmov ecx, 12\nrep movsd dword ptr es:[edi], dword ptr [esi]\npop edi\npop esi\nret 4' % (W + 0x80))
    slv = h.fn(cnt(9) + 'mov eax, dword ptr [esp+4]\nmov eax, dword ptr [eax]\nor eax, dword ptr [%#x]\nmov dword ptr [%#x], eax\nret 4' % (W + 0x100, W + 0x100))
    sav = h.fn(cnt(10) + 'ret 4')
    avt = h.alloc(0x200, b''.join(struct.pack('<I', {0x4c: nb, 0x24: gp, 0xe8: lv, 0x124: alf, 0x14: sgp, 0xe0: slv, 0xe4: sav}.get(o, 0xdeadbeef)) for o in range(0, 0x200, 4)))
    act = h.alloc(16, struct.pack('<I', avt))
    boat = h.alloc(0x400); mu.mem_write(boat + 0x178, struct.pack('<I', act))
    hero = h.alloc(0x400); mu.mem_write(hero + 0x140, struct.pack('<I', boat if driver else 0)); mu.mem_write(HERO_PTR, struct.pack('<I', hero))
    return boat
def calls(mu): return [rdu(mu, LOG + 4 * i) for i in range(11)]
def run_kskip(**kw):
    mu = world(); h = Heap(mu); boat = setup(mu, h, **kw)
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, boat)); mu.reg_write(UC_X86_REG_ESP, sp)
    for r_, v in ((UC_X86_REG_EBX, 0x1111), (UC_X86_REG_ESI, 0x2222), (UC_X86_REG_EDI, 0x3333), (UC_X86_REG_EBP, 0x4444)): mu.reg_write(r_, v)
    err = None
    try: mu.emu_start(L['kskip'], STOP, count=200000)
    except Exception as ex: err = str(ex)
    kept = [mu.reg_read(r_) for r_ in (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP)] == [0x1111, 0x2222, 0x3333, 0x4444]
    return dict(mu=mu, boat=boat, err=err, kept=kept, ok=err is None and mu.reg_read(UC_X86_REG_EIP) == STOP and kept)
# a) skonnert vs TW2-båt
r = run_kskip(); check('KSKIP: 143 former -> skonnert (G_SKIPBOAT = båten)', r['ok'] and rdu(r['mu'], G_SKIPBOAT) == r['boat'])
r = run_kskip(nshapes=148); check('KSKIP: 148 former (06) -> skonnert', r['ok'] and rdu(r['mu'], G_SKIPBOAT) == r['boat'])
r = run_kskip(nshapes=19); check('KSKIP: 19 former (TW2-båt) -> ikke skonnert, ingen revers', r['ok'] and rdu(r['mu'], G_SKIPBOAT) == 0 and calls(r['mu'])[7] == 0)
# b) INI
r = run_kskip(); mu = r['mu']
check('INI mangler -> standard 2.0 / 0.25 / 15 / 15', r['ok'] and [round(rdf(mu, a), 4) for a in (F_FART, F_SVING, F_REV, F_REVV)] == [2.0, 0.25, 15.0, 15.0] and rdu(mu, G_INIT) == 1)
r = run_kskip(ini=dict(fart=300, sving=40, revers=80, reversfart=100)); mu = r['mu']
check('INI fart=300 sving=40 revers=80 reversfart=100 -> 3.0 / 0.4 / 8 / 10', r['ok'] and [round(rdf(mu, a), 4) for a in (F_FART, F_SVING, F_REV, F_REVV)] == [3.0, 0.4, 8.0, 10.0])
# c) revers
r = run_kskip(key=0x8000); mu = r['mu']
check('revers: S nede, står stille -> addLocalForce (0,-15,0) modus 5', r['ok'] and calls(mu)[7] == 1 and rdf(mu, LOG + 0x44) == -15.0 and rdu(mu, LOG + 0x48) == 5)
r = run_kskip(key=0x8000, vel=(0, -20, 0)); check('revers: S nede, allerede 20 bakover (> 15) -> ingen kraft', r['ok'] and calls(r['mu'])[7] == 0)
r = run_kskip(key=0x8000, vel=(0, -10, 0)); check('revers: S nede, 10 bakover (< 15) -> kraft', r['ok'] and calls(r['mu'])[7] == 1)
r = run_kskip(key=0x8000, vel=(20, 0, 0), yaxis=(1, 0, 0)); check('revers: skipet dreid 90°, fart 20 framover langs skipet -> kraft (fart framover teller ikke som bakover)', r['ok'] and calls(r['mu'])[7] == 1)
r = run_kskip(key=0x8000, vel=(-20, 0, 0), yaxis=(1, 0, 0)); check('revers: skipet dreid 90°, 20 bakover langs skipet -> ingen kraft', r['ok'] and calls(r['mu'])[7] == 0)
r = run_kskip(key=0); check('revers: S ikke nede -> ingen kraft', r['ok'] and calls(r['mu'])[7] == 0)
r = run_kskip(key=0x8000, driver=False); check('revers: helten er ikke ved roret -> ingen kraft, ingen logg', r['ok'] and calls(r['mu'])[7] == 0 and calls(r['mu'])[6] == 0)
# d) logg
r = run_kskip(vel=(3, 4, 0)); mu = r['mu']
rec = bytes(mu.mem_read(REC, 32))
check('logg: én post på 32 byte (tick, skonnert, v, fart langs, S, FART*100)', r['ok'] and calls(mu)[5] == 1 and calls(mu)[6] == 1 and rdu(mu, LOG + 0x40) == 32
      and struct.unpack('<II4fII', rec) == (100000, 1, 3.0, 4.0, 0.0, 4.0, 0, 200))
# e) krokene: faktorene bare for skonnerten
def run_stub(start, back, xmm, xmmreg, skip=True, boat=0x5000):
    mu = world(); h = Heap(mu); setup(mu, h)
    mu.mem_write(G_SKIPBOAT, struct.pack('<I', boat if skip else 0)); mu.mem_write(F_FART, struct.pack('<2f', 2.0, 0.25))
    mu.reg_write(UC_X86_REG_ESI, boat); mu.reg_write(xmmreg, int.from_bytes(struct.pack('<f', xmm), 'little'))
    mu.emu_start(start, back, count=100)
    return mu.reg_read(UC_X86_REG_EIP), struct.unpack('<f', (mu.reg_read(xmmreg) & 0xffffffff).to_bytes(4, 'little'))[0]
for nm, site, back, reg, x, want_s, want_n in (('ror (x -40, x 0.25)', RSITE, RBACK, UC_X86_REG_XMM0, 1.0, -10.0, -40.0),
                                               ('motstand exp-ledd (v/20/2)', VSITE, VBACK, UC_X86_REG_XMM0, 40.0, 1.0, 2.0),
                                               ('motstand lineært ledd (v*0.05/2)', CSITE, CBACK, UC_X86_REG_XMM1, 40.0, 1.0, 2.0)):
    e1, v1 = run_stub(site, back, x, reg); e2, v2 = run_stub(site, back, x, reg, skip=False)
    check('krok %s: skonnert %.3g, annen båt %.3g' % (nm, v1, v2), e1 == back and e2 == back and abs(v1 - want_s) < 1e-4 and abs(v2 - want_n) < 1e-4)
# e2) hele kjeden fra 0x7abd4d: kpre -> kskip -> kant2s tstub/tikk -> tilbake til 0x7abd53 med eax = [båt+0x168]
mu = world(); h = Heap(mu); boat = setup(mu, h, key=0x8000); mu.mem_write(boat + 0x168, struct.pack('<I', 0x5555))
sp = STACK + 0x80000; mu.reg_write(UC_X86_REG_ESP, sp); mu.reg_write(UC_X86_REG_ESI, boat); mu.reg_write(UC_X86_REG_EBX, 0x1111); mu.reg_write(UC_X86_REG_EDI, 0x3333)
err = None
try: mu.emu_start(TSITE, 0x7abd53, count=300000)
except Exception as ex: err = str(ex)
check('kjede fra 0x7abd4d: tilbake på 0x7abd53, eax=[båt+0x168], esp/ebx/edi/esi uendret, revers og logg kjørt', err is None and mu.reg_read(UC_X86_REG_EIP) == 0x7abd53
      and mu.reg_read(UC_X86_REG_EAX) == 0x5555 and mu.reg_read(UC_X86_REG_ESP) == sp and mu.reg_read(UC_X86_REG_ESI) == boat
      and mu.reg_read(UC_X86_REG_EBX) == 0x1111 and mu.reg_read(UC_X86_REG_EDI) == 0x3333 and calls(mu)[7] == 1 and calls(mu)[6] == 1, err or '')
# g) løs fra land
def run_stuck(stuck0, tick, vel=(0, 0, 0), pos=(2560, 2560, -126), fullpose=None, key=0x8000, ini=None):
    mu = world(); h = Heap(mu); boat = setup(mu, h, key=key, tick=tick, vel=vel, pos=pos, fullpose=fullpose, ini=ini)
    mu.mem_write(G_STUCK, struct.pack('<I', stuck0))
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, boat)); mu.reg_write(UC_X86_REG_ESP, sp)
    err = None
    try: mu.emu_start(L['kskip'], STOP, count=300000)
    except Exception as ex: err = str(ex)
    return mu, err
mu, err = run_stuck(0, 100000); check('løs: S nede og stille, første frame -> start tidtaking, ikke flyttet', err is None and rdu(mu, G_STUCK) == 100000 | 1 and calls(mu)[8] == 0)
mu, err = run_stuck(100001, 102000); check('løs: 2 s -> ikke flyttet ennå', err is None and calls(mu)[8] == 0 and rdu(mu, G_STUCK) == 100001)
mu, err = run_stuck(100001, 100000 + 3001)
P = struct.unpack('<12f', bytes(mu.mem_read(LOG + 0x80, 48)))
check('løs: 3 s -> flyttet 500 bakover, rettet opp, fart og rotasjon nullet, ready.wav', err is None and calls(mu)[8] == 1 and calls(mu)[9] == 1 and calls(mu)[10] == 1
      and P[9:12] == (2560.0, 2060.0, -126.0) and P[:9] == (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0) and cstr(mu, rdu(mu, LOG + 0x60)) == b'RCMusket\\ready.wav'
      and rdu(mu, NLOS) == 1 and rdu(mu, G_STUCK) == 0, '%s %s' % (P[9:12], err or ''))
# skrått og krenget skip: kurs 30° (framover = (sin30, cos30) i x/y), krengning 20° om lengdeaksen
c, s_, cr, sr = math.cos(math.radians(30)), math.sin(math.radians(30)), math.cos(math.radians(20)), math.sin(math.radians(20))
fwd = (s_, c, 0.0); up = (-c * 0 + sr * c, -sr * s_, cr)   # vilkårlig krenget opp-akse; bare framover-aksen brukes
right = (fwd[1] * up[2] - fwd[2] * up[1], fwd[2] * up[0] - fwd[0] * up[2], fwd[0] * up[1] - fwd[1] * up[0])
fp = (right[0], fwd[0], up[0], right[1], fwd[1], up[1], right[2], fwd[2], up[2])
mu, err = run_stuck(100001, 103500, fullpose=fp, pos=(3000, 3000, -120))
P = struct.unpack('<12f', bytes(mu.mem_read(LOG + 0x80, 48)))
want_t = (3000 - 500 * s_, 3000 - 500 * c, -120)
check('løs: kurs 30°, krenget -> 500 bakover langs kursen, samme kurs, dekket vannrett', err is None and calls(mu)[8] == 1
      and max(abs(P[9 + i] - want_t[i]) for i in range(3)) < 0.01 and abs(P[1] - s_) < 1e-5 and abs(P[4] - c) < 1e-5 and abs(P[7]) < 1e-6
      and abs(P[8] - 1) < 1e-6 and abs(P[0] - c) < 1e-5 and abs(P[3] + s_) < 1e-5, '%s' % (P,))
mu, err = run_stuck(100001, 103500, pos=(2560, 700, -126)); check('løs: målet ville ligget nær sektorkanten (y 200) -> ikke flyttet, klikklyd', err is None and calls(mu)[8] == 0 and cstr(mu, rdu(mu, LOG + 0x60)) == b'RCMusket\\dry.wav')
mu, err = run_stuck(100001, 103500, vel=(0, -5, 0)); check('løs: farten bakover er 5 (> 3) -> ikke fast, tidtaking nullstilt', err is None and calls(mu)[8] == 0 and rdu(mu, G_STUCK) == 0)
mu, err = run_stuck(100001, 103500, key=0); check('løs: S sluppet -> tidtaking nullstilt', err is None and calls(mu)[8] == 0 and rdu(mu, G_STUCK) == 0)
mu, err = run_stuck(100001, 103500, ini=dict(losavstand=800)); P = struct.unpack('<12f', bytes(mu.mem_read(LOG + 0x80, 48)))
check('løs: losavstand=800 i ini -> 800 bakover', err is None and calls(mu)[8] == 1 and P[10] == 1760.0)
# h) minstefart: virkningsgrad i [esp+0x20], delprodukt i xmm0
def run_e(eff, skip=True, mineff=0.6, part=100.0, boat=0x5000):
    mu = world(); h = Heap(mu); setup(mu, h)
    mu.mem_write(G_SKIPBOAT, struct.pack('<I', boat if skip else 0)); mu.mem_write(F_MINEFF, struct.pack('<f', mineff))
    sp = STACK + 0x80000; mu.mem_write(sp + 0x20, struct.pack('<f', eff)); mu.reg_write(UC_X86_REG_ESP, sp); mu.reg_write(UC_X86_REG_ESI, boat)
    mu.reg_write(UC_X86_REG_XMM0, int.from_bytes(struct.pack('<f', part), 'little')); mu.reg_write(UC_X86_REG_XMM1, 0x1234567)
    mu.emu_start(ESITE, EBACK, count=100)
    x0 = struct.unpack('<f', (mu.reg_read(UC_X86_REG_XMM0) & 0xffffffff).to_bytes(4, 'little'))[0]
    return mu.reg_read(UC_X86_REG_EIP), round(x0, 4), mu.reg_read(UC_X86_REG_XMM1) == 0x1234567, mu.reg_read(UC_X86_REG_ESP) == sp
for nm, eff, skip, want in (('god vind (1,0)', 1.0, True, 100.0), ('90° (0,42)', 0.416, True, 60.0), ('rett i vinden (-0,5)', -0.5, True, 60.0),
                            ('0,8 > 0,6 -> uendret', 0.8, True, 80.0), ('annen båt, 0,42 -> uendret', 0.416, False, 41.6)):
    e, x0, k1, k2 = run_e(eff, skip)
    check('minstefart: %s -> %.1f' % (nm, want), e == EBACK and abs(x0 - want) < 1e-3 and k1 and k2, 'fikk %s' % x0)
r = run_kskip(ini=dict(minstefart=75)); check('INI minstefart=75 -> 0,75', r['ok'] and round(rdf(r['mu'], F_MINEFF), 4) == 0.75)
r = run_kskip(); check('INI mangler -> minstefart 0,6', r['ok'] and round(rdf(r['mu'], F_MINEFF), 4) == 0.6)
# f) PARK-vakt
check('PARK: cmp eax,100 / jb (>= 100 former fryses)', bytes(new[off(PARKCMP):off(PARKCMP) + 7]) == bytes.fromhex('3d64000000720a'))
diff = [i for i in range(len(orig)) if orig[i] != new[i]]
allowed = set()
for a, n in ((PARKCMP, 7), (TSITE, 5), (RSITE, 8), (VSITE, 8), (CSITE, 8), (CODE, len(code)), (C100, 8), (F_FART, 16), (F_LOS, 4), (ZERO, 0x20), (C_STUCKV, 12), (C_EPS, 4), (ESITE, 6), (F_MINEFF, 4)): allowed |= set(range(off(a), off(a) + n))
for a, b in STRS.items(): allowed |= set(range(off(a), off(a) + len(b)))
check('bare krokene, ny kode, strenger og konstanter endret', set(diff) <= allowed, '%d byte' % len(diff))
print('resultat: %d/%d PASS' % (sum(res), len(res)))
if not all(res): sys.exit('STOPP')
open(OUT, 'xb').write(new); print('ut', OUT, sha(bytes(new)))
