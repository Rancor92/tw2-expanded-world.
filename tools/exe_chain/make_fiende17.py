r"""Runde 15: lanternene på mastene svinger som pendler og har TW2-lys (fiende.c lanterner()), se docs/rc-skonnert-fase3-dekk.md. Bygger på runde 14:
Runde 14: muskettpiraten skader helten i prosent av full helse (krok 0x525a88), se docs/rc-pirat-fiende.md. Bygger på runde 13:
Runde 13: kanonene er egne modeller som ruller inn ved skudd og skyves ut av mannskapet, se docs 26 (runde 12 var bare wd_5). Bygger på runde 11:
Runde 11: skademerkene låses til skipet, rorstilling uten forsinkelse, lyd som følger fart og sving, se docs 24. Bygger på runde 10:
Runde 10: havets merketabell 8192 -> 131072 (årsaken til 0xb1cfdb/0xb1ce64 og hullene i havet), se docs 23. Bygger på runde 9:
Runde 9: heltens tilstandsmaskin er +0x3f8 (ikke +0x360), se docs 22. Bygger på runde 8:
Runde 8: vern om grafikkpekerne (krasj 0xb1cfdb), rettet loggnavn. Bygger på runde 7:
Runde 7: krasjloggeren først, og innkjøring av hver ny del (RCMusket\steg.bin). Bygger på runde 6:
Runde 6: synlig mannskap og ladetid etter antall, se docs §19. Bygger på runde 5:
Runde 5: rorets utslag til hero.smt (res1 = 1/2/3), se docs §18. Bygger på runde 4:
Runde 4 (Rancor 26.12: skipet tar skade av land, helsa huskes, roranimasjon på RC-skip): se docs §17. Bygger på runde 3:
Fiendeskip runde 3 (Rancor 26.12: «fysisk skade på skroget, evt at det brenner … lydeffekter når man seiler»): RCs skadelag (FX_RC_SKADE_*),
skipsbrann og røyk festet til fiendeskipet, og seilelyder fra egen mikser styrt av fart, sving, ror og seil. Bygger på runde 2b:
Fiendeskip runde 2b (Rancor 26.12: «det ligger veldig lavt i vannet før fysikken blir aktivert») – som runde 2, pluss: høyde, rett kjøl
og gynging styres av vår kode, uavhengig av spillets flytefysikk.
Runde 2 (Rancor 26.12: «Du skal fikse et skip som gir meg skade, mottar skade og kan seile rundt med logikken fra RC»).
Fiendelogikken er skrevet om i C (fiende.c). Rettet: skudd, treffsjekk og effekter bruker nå riktig sektor (før: heltens sektor),
sikting mot spillerens skip med forhold, seiling (jage/sirkle/flykte/patrulje, unngår land), skade på helten, synking.
Bygger på kanoner runde 8b (se make_kanon12b.py) og runde 1c (aktivt område).
usage: make_fiende14.py <TwoWorlds2_RCMusket_Skonnert.exe (07b4e4a4)> <ut>"""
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
V = DAT + 0x300               # runde 3: tilstand og INI-verdier
G_KINIT, G_REML, G_REMR, G_T0L, G_T0R, G_OVR, G_GST, G_RNG, G_SALVEMS, G_SAVEOVR, G_L0 = [V + 4 * i for i in range(11)]
S_KSEC, S_KKEYS = DAT + 0x340, DAT + 0x350
KDEF = dict(kulefart=900, tyngde=98, rekkevidde=8000, salve_ms=200, emax=20, vannjust=0)
D2 = 0xf12400                 # runde 4: egen dataplass etter kodeområdet (DAT+0x400 er skip-koden)
SL_M, SL_WZ, SL_AGE, MAT2, G_FX2, G_WZ, G_VJ, S_SPL, S_NAME2 = D2, D2 + 0x20, D2 + 0x40, D2 + 0x80, D2 + 0xc0, D2 + 0xc4, D2 + 0xc8, D2 + 0xd0, D2 + 0xf0
G_FX3, S_TREFF = D2 + 0xcc, D2 + 0x100
HCODE, SREC, POSE2, G_SLH, S_SLOG, ENDF = 0xf12600, D2 + 0x120, D2 + 0x180, D2 + 0x1b0, D2 + 0x1c0, 0x7b6810
RECN = 80
VCODE = 0xf12900
KCODE = 0xf12b00
KD = 0xf12e00
G_PREVF, G_KINST, S_SUEF, S_IBRP, S_KLOG = KD, KD + 4, KD + 0x10, KD + 0x30, KD + 0x40
KBUF = 0xf13000
VTSTUB, VTE, VTORIG = 0xf12e80, 0xca46ec + 0x90, 0x7b0f40
G_C1, G_C2 = KD + 0x5c, KD + 0x60      # sto på +0x50, midt i S_KLOG (derfor 'kanon_k')
VT2, VTE2, VT2ORIG, KEEPC = 0xf12f00, 0xca46ec + 0x28, 0x7b0820, 0xf13700
KS_ = 0xf13900
SL_KM, SL_LX, SL_LY, SL_LZ, G_NKEEP, G_NTICK = KS_, KS_ + 0x20, KS_ + 0x40, KS_ + 0x60, KS_ + 0x80, KS_ + 0x84
G_TZ, TERRH, TCODE, K_VEGG = KS_ + 0x90, 0x462780, 0xf13800, KS_ + 0x94
FCODE, FD = 0xf14000, 0xf15000
FREG, FAI, FVAKT, FNORM, G_SEK = FCODE, FCODE + 5, FCODE + 10, FCODE + 15, 0xf3c000
FKULE = FCODE + 25   # 25: peker-celle (4 byte i de ubrukte nop-ene etter hopptabellen) = adressen til c_kuler(side)
S_OWN = 0xf3c000 + 0x24
E_BOAT, E_HP, E_T0, E_REM, E_SIDE, E_ELEV, E_TLAST, E_DEAD = [FD + 8 * i for i in range(8)]
G_OWN, G_EIER, F_INIT, F_HP, F_DMG, F_R2, F_OML, F_TAN, F_V, F_G = [FD + 0x40 + 4 * i for i in range(10)]
F_MIN2, F_HALF, F_R2D, F_EMAX, F_ONE, F_ABSM = FD + 0x68, FD + 0x6c, FD + 0x70, FD + 0x74, FD + 0x78, FD + 0x7c
F_BOX = FD + 0x280
F_A, F_SAVEL, F_PB, F_SIDET, F_DEG = FD + 0xa0, FD + 0xa4, FD + 0xa8, FD + 0xac, FD + 0xb0
POSEE, POSEP, POSEH = FD + 0x100, FD + 0x140, FD + 0x180
NE = 2
FDEF = dict(hp=100, dmg=10, avstand=5000, omlading_ms=10000, bredside=60, aktiv_radius=2400)
AKTR, AKTSET, F_AKTR = 0xdd4888, 0x411720, FD + 0x2f0
BOXES = [(-53.0, 50.0, -54.0, 308.0, -62.0, 30.0),    # skrog i .phs-ramma (cfg - O): SHIP x -50..47, y -46..300, z -61..16 (meshkilde) + litt
         (-30.0, 30.0, -30.0, 370.0, 16.0, 265.0),    # master (x -23..20, z ..224, topp 261) og gaffelseil (x -5..2, y -26..367, z 34..206)
         (-82.0, 80.0, 210.0, 238.0, 16.0, 226.0)]    # råseil foran (x -79..76, y 217..230, z 19..223)
BOX = BOXES[0]
FSTR = {FD + 0x200: b'fiende\0'}
_q = FD + 0x210; FKEY = {}
for _k in FDEF: FKEY[_k] = _q; FSTR[_q] = _k.encode() + b'\0'; _q += len(_k) + 1
NSL, MAXAGE = 8, 3000
KKOFF = {}; _p = 0
for _k in KDEF: KKOFF[_k] = S_KKEYS + _p; _p += len(_k) + 1
GMH, GPA, OVRCELL = 0xc7c2a8, 0xc7c2a4, 0xddf6c8
S_K32, S_GPPI, S_INI = 0xf10ac0, 0xf10ad0, 0xf10af0      # strengene fra skip (make_skip.py)
POSE, MAT, REC, WR, TMP = DAT + 0x40, DAT + 0x80, DAT + 0xc0, DAT + 0xe0, DAT + 0xe4
K = DAT + 0x100        # konstanter
S_NAME, S_WAV, S_LOG, S_FX = DAT + 0x180, DAT + 0x1a0, DAT + 0x1c0, DAT + 0x1e0
TAB = DAT + 0x200           # munninger cfg - O: babord 3, styrbord 3
KV = dict(STEP=1.0, EMAX=20.0, EMIN=0.0, DEG=math.pi / 180, ONE=1.0, S254=2.54, S2540=25.4, WL=28.5, VTOL=10.0)
OO = (1.6, -152.0, 28.5)
MUZ = {-1: [(-55.0, -57.1, 15.0), (-56.7, 23.5, 12.6), (-47.5, 78.4, 15.7)], 1: [(55.0, -56.8, 15.0), (57.8, 22.9, 12.2), (48.6, 77.5, 15.1)]}
TABV = [c - o for side in (-1, 1) for m in MUZ[side] for c, o in zip(m, OO)]
KOFF = {k: K + 4 * i for i, k in enumerate(KV)}
STRS = {S_NAME: b'MIS_RC_KANONKULE\0', S_SPL: b'FX_RC_KANON_VANN\0', S_NAME2: b'MIS_STONE\0', S_TREFF: b'FX_RC_KANON_LAND\0', S_SLOG: b'RCMusket\\kanon_slutt.bin\0', S_SUEF: b'SetUnhandledExceptionFilter\0', S_IBRP: b'IsBadReadPtr\0', S_KLOG: b'RCMusket\\kanon_krasj.bin\0', S_WAV: b'RCMusket\\kanon.wav\0', S_LOG: b'RCMusket\\kanon.bin\0', S_FX: b'FX_RC_KANON_SKUDD\0', S_TRLOG: b'RCMusket\\kanon_spor.bin\0', S_KSEC: b'kanon\0', S_KKEYS: b''.join(k.encode() + b'\0' for k in KDEF)}
COOL_MS, ELEV0 = 4000, 5.0
G_LADE = 0xf1bdf0       # ladetid i ms, settes av mannskap() i fiende.c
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
check('kode/data ledig', not any(data[off(CODE):off(CODE) + 0xc00]) and not any(data[off(DAT):off(DAT) + 0x400]) and not any(data[off(D2):off(D2) + 0x200]) and not any(data[off(HCODE):off(HCODE) + 0x500]) and not any(data[off(KD):off(KD) + 0x64]) and not any(data[off(VTSTUB):off(VTSTUB) + 0x80]) and not any(data[off(VT2):off(VT2) + 0x100]) and not any(data[off(KEEPC):off(KEEPC) + 0x200]) and not any(data[off(KS_):off(KS_) + 0x100]) and not any(data[off(KCODE):off(KCODE) + 0x300]) and not any(data[off(KBUF):off(KBUF) + 0x800]))
check('0x7b6810 = mov eax, fs:[0] (avslutningen, 6 byte) og fortsetter på 0x7b6816 push -1', bytes(data[off(ENDF):off(ENDF) + 8]) == bytes.fromhex('64a1000000006aff'))
check('skip-strengene finnes (kernel32.dll, GetPrivateProfileIntA, .\\RCMusket\\skip.ini)', bytes(data[off(S_K32):off(S_K32) + 13]) == b'kernel32.dll\0'
      and bytes(data[off(S_GPPI):off(S_GPPI) + 22]) == b'GetPrivateProfileIntA\0' and bytes(data[off(S_INI):off(S_INI) + 20]) == b'.\\RCMusket\\skip.ini\0')
check('fart-overstyringen: 0x7b3683 movss xmm0,[0xddf6c8]; rekkevidde 0x7b3a9b-0x7b3ab1 = 1,5·arg -> [m+0x1d4]; 0x7ba4b9 cmp [m+0x1d0],[m+0x1d4]',
      bytes(data[off(0x7b3683):off(0x7b3683) + 8]) == bytes.fromhex('f30f1005c8f6dd00') and bytes(data[off(0x7ba4b9):off(0x7ba4b9) + 6]) == bytes.fromhex('3b86d4010000')
      and bytes(data[off(0x7b3ab1):off(0x7b3ab1) + 6]) == bytes.fromhex('8986d4010000'))
check('tyngden: 0x7b359b movss [ebx+0x88],xmm0 etter 0x7b9390; baneobjektet kobles til m+0x98 (0x7b3b6a -> 0xa0ea70: [arg+8] = bane)',
      bytes(data[off(0x7b359b):off(0x7b359b) + 8]) == bytes.fromhex('f30f118388000000') and bytes(data[off(0xa0ea83):off(0xa0ea83) + 3]) == bytes.fromhex('894808'))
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
    call {FREG:#x}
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
    call {FVAKT:#x}
    cmp dword ptr [{G_KINIT:#x}], 0
    jne kt_ini
    call leskanon
kt_ini:
    call {FAI:#x}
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
    jz kt_salve
    test ebx, ebx
    jnz kt_salve
    push {G_COOLR:#x}
    push 1
    call skudd
    add esp, 8
kt_salve:
    push -1
    push {G_REML:#x}
    push {G_T0L:#x}
    call salveside
    add esp, 12
    push 1
    push {G_REMR:#x}
    push {G_T0R:#x}
    call salveside
    add esp, 12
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
    cmp edx, dword ptr [{G_LADE:#x}]
    jb sk_end
sk_ok:
    push eax
    push ecx
    push dword ptr [ebp+8]
    call dword ptr [{FKULE:#x}]
    add esp, 4
    mov edx, eax
    pop ecx
    pop eax
    test edx, edx
    jz sk_end
    or eax, 1
    mov dword ptr [ecx], eax
    cmp dword ptr [{G_ID:#x}], 0
    jne sk_id
    push {S_NAME:#x}
    call {LOOKUP:#x}
    add esp, 4
    test eax, eax
    jg sk_id1
    push {S_NAME2:#x}
    call {LOOKUP:#x}
    add esp, 4
sk_id1:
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
    cmp dword ptr [{G_FX2:#x}], 0
    jne sk_fx2
    push {S_SPL:#x}
    call {LOOKUP:#x}
    add esp, 4
    test eax, eax
    jg sk_fx2set
    or eax, -1
sk_fx2set:
    mov dword ptr [{G_FX2:#x}], eax
sk_fx2:
    cmp dword ptr [{G_FX3:#x}], 0
    jne sk_fx3
    push {S_TREFF:#x}
    call {LOOKUP:#x}
    add esp, 4
    test eax, eax
    jg sk_fx3set
    or eax, -1
sk_fx3set:
    mov dword ptr [{G_FX3:#x}], eax
sk_fx3:
    mov ecx, dword ptr [ebp+12]
    mov eax, dword ptr [ecx]
    and eax, -2
    cmp dword ptr [ebp+8], 0
    jl sk_l
    mov dword ptr [{G_T0R:#x}], eax
    mov dword ptr [{G_REMR:#x}], 3
    jmp sk_end
sk_l:
    mov dword ptr [{G_T0L:#x}], eax
    mov dword ptr [{G_REML:#x}], 3
sk_end:
    pop ebp
    ret
salveside:
    push ebp
    mov ebp, esp
ss_loop:
    mov ecx, dword ptr [ebp+12]
    cmp dword ptr [ecx], 0
    je ss_end
    call dword ptr [{GTC:#x}]
    mov ecx, dword ptr [ebp+8]
    sub eax, dword ptr [ecx]
    mov ecx, dword ptr [ebp+12]
    mov edx, 3
    sub edx, dword ptr [ecx]
    mov dword ptr [{G_I:#x}], edx
    imul edx, dword ptr [{G_SALVEMS:#x}]
    cmp eax, edx
    jb ss_end
    push dword ptr [ebp+16]
    call fyr
    add esp, 4
    mov ecx, dword ptr [ebp+12]
    dec dword ptr [ecx]
    jmp ss_loop
ss_end:
    pop ebp
    ret
fyr:
    push ebp
    mov ebp, esp
    cmp dword ptr [{G_ID:#x}], 0
    jle fy_end
    mov ecx, dword ptr [esi+0x178]
    push {POSE:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    movss xmm0, dword ptr [{POSE + 32:#x}]
    mulss xmm0, dword ptr [{k['WL']:#x}]
    movss xmm1, dword ptr [{POSE + 44:#x}]
    subss xmm1, xmm0
    addss xmm1, dword ptr [{G_VJ:#x}]
    movss dword ptr [{G_WZ:#x}], xmm1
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
    mov eax, dword ptr [{G_LAUNCHED:#x}]
    mov dword ptr [{G_L0:#x}], eax
    mov eax, dword ptr [{G_I:#x}]
    imul eax, eax, 12
    cmp dword ptr [ebp+8], 0
    jl fy_port
    add eax, 36
fy_port:
    add eax, {TAB:#x}
    push eax
    call ettskudd
    add esp, 4
    mov eax, dword ptr [{G_LAUNCHED:#x}]
    cmp eax, dword ptr [{G_L0:#x}]
    je fy_end
    cmp dword ptr [{G_FX:#x}], 0
    jg fy_end
    push {S_WAV:#x}
    call {LYD:#x}
    add esp, 4
fy_end:
    pop ebp
    ret
leskanon:
    mov dword ptr [{G_KINIT:#x}], 1
    call {KCODE:#x}
    mov eax, {KDEF['kulefart']}
    mov dword ptr [{TMP:#x}], eax
    mov eax, {KDEF['tyngde']}
    mov dword ptr [{TMP + 4:#x}], eax
    mov eax, {KDEF['rekkevidde']}
    mov dword ptr [{TMP + 8:#x}], eax
    mov eax, {KDEF['salve_ms']}
    mov dword ptr [{TMP + 12:#x}], eax
    mov eax, {KDEF['emax']}
    mov dword ptr [{TMP + 16:#x}], eax
    mov eax, {KDEF['vannjust']}
    mov dword ptr [{TMP + 20:#x}], eax
    push {S_K32:#x}
    call dword ptr [{GMH:#x}]
    test eax, eax
    jz lk_conv
    push {S_GPPI:#x}
    push eax
    call dword ptr [{GPA:#x}]
    test eax, eax
    jz lk_conv
    mov ebx, eax
    push {S_INI:#x}
    push {KDEF['kulefart']}
    push {KKOFF['kulefart']:#x}
    push {S_KSEC:#x}
    call ebx
    mov dword ptr [{TMP + 0:#x}], eax
    push {S_INI:#x}
    push {KDEF['tyngde']}
    push {KKOFF['tyngde']:#x}
    push {S_KSEC:#x}
    call ebx
    mov dword ptr [{TMP + 4:#x}], eax
    push {S_INI:#x}
    push {KDEF['rekkevidde']}
    push {KKOFF['rekkevidde']:#x}
    push {S_KSEC:#x}
    call ebx
    mov dword ptr [{TMP + 8:#x}], eax
    push {S_INI:#x}
    push {KDEF['salve_ms']}
    push {KKOFF['salve_ms']:#x}
    push {S_KSEC:#x}
    call ebx
    mov dword ptr [{TMP + 12:#x}], eax
    push {S_INI:#x}
    push {KDEF['emax']}
    push {KKOFF['emax']:#x}
    push {S_KSEC:#x}
    call ebx
    mov dword ptr [{TMP + 16:#x}], eax
    push {S_INI:#x}
    push {KDEF['vannjust']}
    push {KKOFF['vannjust']:#x}
    push {S_KSEC:#x}
    call ebx
    mov dword ptr [{TMP + 20:#x}], eax
lk_conv:
    cvtsi2ss xmm0, dword ptr [{TMP:#x}]
    mulss xmm0, dword ptr [{k['S254']:#x}]
    movss dword ptr [{G_OVR:#x}], xmm0
    cvtsi2ss xmm0, dword ptr [{TMP + 4:#x}]
    mulss xmm0, dword ptr [{k['S2540']:#x}]
    movss dword ptr [{G_GST:#x}], xmm0
    cvtsi2ss xmm0, dword ptr [{TMP + 8:#x}]
    mulss xmm0, dword ptr [{k['S254']:#x}]
    cvttss2si eax, xmm0
    mov dword ptr [{G_RNG:#x}], eax
    mov eax, dword ptr [{TMP + 12:#x}]
    mov dword ptr [{G_SALVEMS:#x}], eax
    cvtsi2ss xmm0, dword ptr [{TMP + 16:#x}]
    movss dword ptr [{k['EMAX']:#x}], xmm0
    cvtsi2ss xmm0, dword ptr [{TMP + 20:#x}]
    movss dword ptr [{G_VJ:#x}], xmm0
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
    call {FNORM:#x}
    mov dword ptr [{G_SEK:#x}], eax
    mov ecx, eax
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
    push dword ptr [{G_SEK:#x}]
    push dword ptr [{G_EIER:#x}]
    push dword ptr [{G_ID:#x}]
    mov eax, dword ptr [{OVRCELL:#x}]
    mov dword ptr [{G_SAVEOVR:#x}], eax
    mov eax, dword ptr [{G_OVR:#x}]
    mov dword ptr [{OVRCELL:#x}], eax
    mov ecx, ebx
    call {LAUNCH:#x}
    mov eax, dword ptr [{G_SAVEOVR:#x}]
    mov dword ptr [{OVRCELL:#x}], eax
    mov eax, dword ptr [{G_RNG:#x}]
    mov dword ptr [ebx+0x1d4], eax
    mov eax, dword ptr [ebx+0xa0]
    test eax, eax
    jz es_nog
    mov edx, dword ptr [{G_GST:#x}]
    mov dword ptr [eax+0x88], edx
es_nog:
    xor ecx, ecx
es_sl:
    cmp dword ptr [{SL_M:#x}+ecx*4], 0
    je es_slfree
    inc ecx
    cmp ecx, {NSL}
    jb es_sl
    jmp es_sldone
es_slfree:
    mov dword ptr [{SL_M:#x}+ecx*4], ebx
    inc dword ptr [ebx+4]
    mov eax, dword ptr [{G_WZ:#x}]
    mov dword ptr [{SL_WZ:#x}+ecx*4], eax
    mov dword ptr [{SL_AGE:#x}+ecx*4], 0
    mov dword ptr [{S_OWN:#x}+ecx*4], 0
es_sldone:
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
    mov ecx, dword ptr [{G_SEK:#x}]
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
lagfx:
    test eax, eax
    jle lf_end
    mov ecx, dword ptr [ebx+0x24]
    test ecx, ecx
    jnz lf_s
    mov ecx, dword ptr [{HERO_PTR:#x}]
    test ecx, ecx
    jz lf_end
    mov ecx, dword ptr [ecx+0x24]
lf_s:
    test ecx, ecx
    jz lf_end
    mov dword ptr [{MAT2:#x}], 0x3f800000
    mov dword ptr [{MAT2 + 4:#x}], 0
    mov dword ptr [{MAT2 + 8:#x}], 0
    mov dword ptr [{MAT2 + 12:#x}], 0
    mov dword ptr [{MAT2 + 16:#x}], 0
    mov dword ptr [{MAT2 + 20:#x}], 0x3f800000
    mov dword ptr [{MAT2 + 24:#x}], 0
    mov dword ptr [{MAT2 + 28:#x}], 0
    mov dword ptr [{MAT2 + 32:#x}], 0
    mov dword ptr [{MAT2 + 36:#x}], 0
    mov dword ptr [{MAT2 + 40:#x}], 0x3f800000
    mov dword ptr [{MAT2 + 44:#x}], 0
    mov dword ptr [{MAT2 + 56:#x}], edx
    mov edx, dword ptr [ebx+0x58]
    mov dword ptr [{MAT2 + 48:#x}], edx
    mov edx, dword ptr [ebx+0x5c]
    mov dword ptr [{MAT2 + 52:#x}], edx
    mov dword ptr [{MAT2 + 60:#x}], 0x3f800000
    push 0
    push -1
    push 0
    push 0
    push 0
    push 0
    push 0
    push {MAT2:#x}
    push eax
    call {EFFECT:#x}
lf_end:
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
L = {n: lab(n) for n in ('kpre2', 'wstub', 'ktick', 'skudd', 'erhelm', 'ettskudd', 'spor', 'leskanon', 'salveside', 'fyr', 'lagfx', 'relref')}
new = bytearray(data)
new[off(CODE):off(CODE) + len(code)] = code
new[off(K):off(K) + 4 * len(KV)] = struct.pack('<%df' % len(KV), *KV.values())
new[off(TAB):off(TAB) + 4 * len(TABV)] = struct.pack('<%df' % len(TABV), *TABV)
for a, b in STRS.items(): new[off(a):off(a) + len(b)] = b
new[off(TSITE):off(TSITE) + 5] = b'\xe9' + struct.pack('<i', L['kpre2'] - (TSITE + 5))
new[off(WSITE):off(WSITE) + 6] = b'\xe9' + struct.pack('<i', L['wstub'] - (WSITE + 5)) + b'\x90'

HASM = f"""
slutt:
    pushad
    mov eax, ecx
    cmp eax, dword ptr [{G_TRACK:#x}]
    je sl_ours
    xor edx, edx
sl_l:
    cmp eax, dword ptr [{SL_M:#x}+edx*4]
    je sl_ours
    inc edx
    cmp edx, {NSL}
    jb sl_l
    jmp sl_out
sl_ours:
    test eax, eax
    jz sl_out
    mov ebx, eax
    mov dword ptr [{SREC:#x}], 0x54554c53
    call dword ptr [{GTC:#x}]
    mov dword ptr [{SREC + 4:#x}], eax
    mov eax, dword ptr [esp+32]
    mov dword ptr [{SREC + 8:#x}], eax
    mov dword ptr [{SREC + 12:#x}], ebx
    mov eax, dword ptr [ebx+0x58]
    mov dword ptr [{SREC + 16:#x}], eax
    mov eax, dword ptr [ebx+0x5c]
    mov dword ptr [{SREC + 20:#x}], eax
    mov eax, dword ptr [ebx+0x60]
    mov dword ptr [{SREC + 24:#x}], eax
    mov eax, dword ptr [ebx+0x1d0]
    mov dword ptr [{SREC + 28:#x}], eax
    mov eax, dword ptr [ebx+0x1d4]
    mov dword ptr [{SREC + 32:#x}], eax
    mov eax, dword ptr [ebx+8]
    mov dword ptr [{SREC + 36:#x}], eax
    mov eax, dword ptr [esp+36]
    mov dword ptr [{SREC + 40:#x}], eax
    mov eax, dword ptr [esp+40]
    mov dword ptr [{SREC + 44:#x}], eax
    mov eax, dword ptr [esp+44]
    mov dword ptr [{SREC + 48:#x}], eax
    mov eax, dword ptr [esp+48]
    mov dword ptr [{SREC + 52:#x}], eax
    mov dword ptr [{SREC + 56:#x}], 0
    mov dword ptr [{SREC + 60:#x}], 0
    mov dword ptr [{SREC + 64:#x}], 0
    mov dword ptr [{SREC + 68:#x}], -1
    mov dword ptr [{SREC + 72:#x}], 0
    mov dword ptr [{SREC + 76:#x}], 0
    cmp dword ptr [esp+32], 0x7b73d0
    jne sl_nv
    mov eax, dword ptr [esp+40]
    test eax, eax
    jz sl_nv
    mov eax, dword ptr [eax]
    mov dword ptr [{SREC + 64:#x}], eax
sl_nv:
    xor edx, edx
sl_ag:
    cmp ebx, dword ptr [{SL_M:#x}+edx*4]
    je sl_agf
    inc edx
    cmp edx, {NSL}
    jb sl_ag
    jmp sl_age_done
sl_agf:
    mov eax, dword ptr [{SL_AGE:#x}+edx*4]
    mov dword ptr [{SREC + 68:#x}], eax
sl_age_done:
    mov eax, dword ptr [{HERO_PTR:#x}]
    test eax, eax
    jz sl_w
    mov ecx, dword ptr [eax+0x140]
    test ecx, ecx
    jz sl_w
    mov ecx, dword ptr [ecx+0x178]
    test ecx, ecx
    jz sl_w
    push {POSE2:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    mov eax, dword ptr [{POSE2 + 36:#x}]
    mov dword ptr [{SREC + 56:#x}], eax
    mov eax, dword ptr [{POSE2 + 40:#x}]
    mov dword ptr [{SREC + 60:#x}], eax
sl_w:
    mov eax, dword ptr [{G_SLH:#x}]
    test eax, eax
    jnz sl_have
    push 0
    push 0x80
    push 2
    push 0
    push 1
    push 0x40000000
    push {S_SLOG:#x}
    call dword ptr [{CREATE:#x}]
    mov dword ptr [{G_SLH:#x}], eax
sl_have:
    cmp eax, -1
    je sl_out
    push 0
    push {WR:#x}
    push {RECN}
    push {SREC:#x}
    push eax
    call dword ptr [{WRITE:#x}]
sl_out:
    popad
    mov eax, dword ptr fs:[0]
    jmp {ENDF + 6:#x}
"""
hcode = bytes(ks.asm(HASM, HCODE)[0]); check('krokkoden passer', len(hcode) < 0x200, '%d byte' % len(hcode))
new[off(HCODE):off(HCODE) + len(hcode)] = hcode
new[off(ENDF):off(ENDF) + 6] = b'\xe9' + struct.pack('<i', HCODE - (ENDF + 5)) + b'\x90'
VASM = f'''
vannlogg:
    push edx
    mov dword ptr [{SREC:#x}], eax
    call dword ptr [{GTC:#x}]
    mov dword ptr [{SREC + 4:#x}], eax
    pop edx
    mov dword ptr [{SREC + 8:#x}], edx
    mov dword ptr [{SREC + 12:#x}], ebx
    mov eax, dword ptr [ebx+0x58]
    mov dword ptr [{SREC + 16:#x}], eax
    mov eax, dword ptr [ebx+0x5c]
    mov dword ptr [{SREC + 20:#x}], eax
    mov eax, dword ptr [ebx+0x60]
    mov dword ptr [{SREC + 24:#x}], eax
    mov eax, dword ptr [ebx+0x1d0]
    mov dword ptr [{SREC + 28:#x}], eax
    mov eax, dword ptr [ebx+0x1d4]
    mov dword ptr [{SREC + 32:#x}], eax
    mov eax, dword ptr [ebx+8]
    mov dword ptr [{SREC + 36:#x}], eax
    mov eax, dword ptr [{SL_WZ:#x}+edi*4]
    mov dword ptr [{SREC + 40:#x}], eax
    mov eax, dword ptr [{G_TZ:#x}]
    mov dword ptr [{SREC + 44:#x}], eax
    mov dword ptr [{SREC + 48:#x}], 0
    mov dword ptr [{SREC + 52:#x}], 0
    mov dword ptr [{SREC + 56:#x}], 0
    mov dword ptr [{SREC + 60:#x}], 0
    mov dword ptr [{SREC + 64:#x}], 0
    mov eax, dword ptr [{SL_AGE:#x}+edi*4]
    mov dword ptr [{SREC + 68:#x}], eax
    mov eax, dword ptr [{G_C1:#x}]
    mov dword ptr [{SREC + 72:#x}], eax
    mov eax, dword ptr [{G_C2:#x}]
    mov dword ptr [{SREC + 76:#x}], eax
    mov dword ptr [{G_C1:#x}], 0
    mov dword ptr [{G_C2:#x}], 0
    mov eax, dword ptr [{G_SLH:#x}]
    test eax, eax
    jnz vl_have
    push 0
    push 0x80
    push 2
    push 0
    push 1
    push 0x40000000
    push {S_SLOG:#x}
    call dword ptr [{CREATE:#x}]
    mov dword ptr [{G_SLH:#x}], eax
vl_have:
    cmp eax, -1
    je vl_end
    push 0
    push {WR:#x}
    push {RECN}
    push {SREC:#x}
    push eax
    call dword ptr [{WRITE:#x}]
vl_end:
    ret
'''
vcode = bytes(ks.asm(VASM, VCODE)[0]); check('vann-loggkoden passer', len(vcode) < 0x200, '%d byte' % len(vcode))
new[off(VCODE):off(VCODE) + len(vcode)] = vcode

KASM = f"""
kinst:
    cmp dword ptr [{G_KINST:#x}], 0
    jne ki_end
    mov dword ptr [{G_KINST:#x}], 1
    push {S_K32:#x}
    call dword ptr [{GMH:#x}]
    test eax, eax
    jz ki_end
    push eax
    push {S_IBRP:#x}
    push eax
    call dword ptr [{GPA:#x}]
    mov dword ptr [{KD + 8:#x}], eax
    pop eax
    push {S_SUEF:#x}
    push eax
    call dword ptr [{GPA:#x}]
    test eax, eax
    jz ki_end
    push {KCODE + 0x100:#x}
    call eax
    mov dword ptr [{G_PREVF:#x}], eax
ki_end:
    ret
"""
KASM2 = f"""
krasj:
    push ebp
    mov ebp, esp
    pushad
    mov esi, dword ptr [ebp+8]
    mov edi, {KBUF:#x}
    mov dword ptr [edi], 0x4a53524b
    mov eax, dword ptr [esi]
    mov ecx, dword ptr [eax]
    mov dword ptr [edi+4], ecx
    mov ecx, dword ptr [eax+12]
    mov dword ptr [edi+8], ecx
    mov ecx, dword ptr [eax+20]
    mov dword ptr [edi+12], ecx
    mov ecx, dword ptr [eax+24]
    mov dword ptr [edi+16], ecx
    mov eax, dword ptr [esi+4]
    mov ecx, dword ptr [eax+0xb8]
    mov dword ptr [edi+20], ecx
    mov ecx, dword ptr [eax+0xc4]
    mov dword ptr [edi+24], ecx
    mov ecx, dword ptr [eax+0xb4]
    mov dword ptr [edi+28], ecx
    mov ecx, dword ptr [eax+0xb0]
    mov dword ptr [edi+32], ecx
    mov ecx, dword ptr [eax+0xa4]
    mov dword ptr [edi+36], ecx
    mov ecx, dword ptr [eax+0xac]
    mov dword ptr [edi+40], ecx
    mov ecx, dword ptr [eax+0xa8]
    mov dword ptr [edi+44], ecx
    mov ecx, dword ptr [eax+0xa0]
    mov dword ptr [edi+48], ecx
    mov ecx, dword ptr [eax+0x9c]
    mov dword ptr [edi+52], ecx
    mov ebx, dword ptr [eax+0xc4]
    mov eax, dword ptr [{KD + 8:#x}]
    test eax, eax
    jz kr_nost
    push 256
    push ebx
    call eax
    test eax, eax
    jnz kr_nost
    mov esi, ebx
    lea edi, [{KBUF + 64:#x}]
    mov ecx, 64
    rep movsd dword ptr es:[edi], dword ptr [esi]
kr_nost:
    mov esi, {D2:#x}
    mov edi, {KBUF + 0x140:#x}
    mov ecx, 0x90
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov esi, {DAT:#x}
    mov edi, {KBUF + 0x380:#x}
    mov ecx, 0xd0
    rep movsd dword ptr es:[edi], dword ptr [esi]
    push 0
    push 0x80
    push 2
    push 0
    push 1
    push 0x40000000
    push {S_KLOG:#x}
    call dword ptr [{CREATE:#x}]
    cmp eax, -1
    je kr_chain
    push 0
    push {KD + 12:#x}
    push 0x6c0
    push {KBUF:#x}
    push eax
    call dword ptr [{WRITE:#x}]
kr_chain:
    popad
    mov eax, dword ptr [{G_PREVF:#x}]
    test eax, eax
    jz kr_zero
    push dword ptr [ebp+8]
    call eax
    pop ebp
    ret 4
kr_zero:
    xor eax, eax
    pop ebp
    ret 4
"""
kcode = bytes(ks.asm(KASM, KCODE)[0]); kcode2 = bytes(ks.asm(KASM2, KCODE + 0x100)[0])
check('alle strengadresser brukt i krasjloggeren er satt', all(x in STRS for x in (S_SUEF, S_IBRP, S_KLOG, S_K32 if False else S_SUEF)))
check('krasjloggeren passer', len(kcode) < 0x100 and len(kcode2) < 0x200, '%d + %d byte' % (len(kcode), len(kcode2)))
new[off(KCODE):off(KCODE) + len(kcode)] = kcode; new[off(KCODE + 0x100):off(KCODE + 0x100) + len(kcode2)] = kcode2
KL = {'kinst': KCODE, 'krasj': KCODE + 0x100}
REG = [('DAT', DAT, 0x380), ('CODE', CODE, len(code)), ('D2-data', D2, 0x1e0), ('SREC', SREC, RECN), ('HCODE', HCODE, len(hcode)), ('VCODE', VCODE, len(vcode)), ('KCODE', KCODE, len(kcode)), ('KCODE2', KCODE + 0x100, len(kcode2)), ('KD', KD, 0x60), ('KBUF', KBUF, 0x6c0), ('VTSTUB', VTSTUB, 0x80)]
ovl = [(a[0], b[0]) for i, a in enumerate(REG) for b in REG[i + 1:] if a[1] < b[1] + b[2] and b[1] < a[1] + a[2] and not (a[0] == 'D2-data' and b[0] == 'SREC')]
check('ingen av kode-/dataområdene overlapper (diagnose 2 krasjet fordi SREC (D2+0x1e0, 80 byte) skrev over starten av krokkoden 0xf12600)', not ovl, str(ovl))
check('SREC ligger inne i D2-dataområdet og under 0xf12600', SREC >= D2 and SREC + RECN <= D2 + 0x180)

VTASM = f"""
    pushad
    mov eax, ecx
    test eax, eax
    jz vt_out
    cmp eax, dword ptr [{G_TRACK:#x}]
    je vt_ours
    xor edx, edx
vt_l:
    cmp eax, dword ptr [{SL_M:#x}+edx*4]
    je vt_ours
    inc edx
    cmp edx, {NSL}
    jb vt_l
    jmp vt_out
vt_ours:
    mov ebx, eax
    xor edi, edi
vt_a:
    cmp ebx, dword ptr [{SL_M:#x}+edi*4]
    je vt_af
    inc edi
    cmp edi, {NSL}
    jb vt_a
    xor edi, edi
vt_af:
    mov ecx, dword ptr [esp+8]
    lea eax, [esp+0x100000]
    cmp ecx, esp
    jbe vt_noc
    cmp ecx, eax
    jae vt_noc
    mov edx, dword ptr [ecx+4]
    mov dword ptr [{G_C1:#x}], edx
    mov ecx, dword ptr [ecx]
    cmp ecx, esp
    jbe vt_noc
    cmp ecx, eax
    jae vt_noc
    mov edx, dword ptr [ecx+4]
    mov dword ptr [{G_C2:#x}], edx
vt_noc:
    mov eax, 0x4e524a46
    mov edx, dword ptr [esp+32]
    call {VCODE:#x}
vt_out:
    popad
    jmp {VTORIG:#x}
"""
vtcode = bytes(ks.asm(VTASM, VTSTUB)[0]); check('fjern-stubben passer', len(vtcode) < 0x80, '%d byte' % len(vtcode))
new[off(VTSTUB):off(VTSTUB) + len(vtcode)] = vtcode
check('0xca46ec+0x90 = 0x7b0f40 (fjern fra verden), og 0x7b0f40 slutter med ret 8', struct.unpack_from('<I', data, off(VTE))[0] == VTORIG and bytes(data[off(0x7b0ffa):off(0x7b0ffa) + 3]) == bytes.fromhex('c20800'))
new[off(VTE):off(VTE) + 4] = struct.pack('<I', VTSTUB)

V2ASM = f"""
    cmp dword ptr [esp+4], 2
    je v2_orig
    test ecx, ecx
    jz v2_orig
    xor edx, edx
v2_l:
    cmp ecx, dword ptr [{SL_M:#x}+edx*4]
    je v2_ours
    inc edx
    cmp edx, {NSL}
    jb v2_l
    jmp v2_orig
v2_ours:
    mov dword ptr [{SL_KM:#x}+edx*4], ecx
    mov eax, dword ptr [ecx+0x58]
    mov dword ptr [{SL_LX:#x}+edx*4], eax
    mov eax, dword ptr [ecx+0x5c]
    mov dword ptr [{SL_LY:#x}+edx*4], eax
    mov eax, dword ptr [ecx+0x60]
    mov dword ptr [{SL_LZ:#x}+edx*4], eax
    inc dword ptr [{G_NKEEP:#x}]
    pushad
    mov ebx, ecx
    mov edi, edx
    mov eax, 0x4f484542
    mov edx, dword ptr [esp+32]
    call {VCODE:#x}
    popad
    xor eax, eax
    ret 4
v2_orig:
    jmp {VT2ORIG:#x}
"""
v2code = bytes(ks.asm(V2ASM, VT2)[0]); check('deaktiver-stubben passer', len(v2code) < 0x100, '%d byte' % len(v2code))
KCASM = f"""
    mov eax, dword ptr [{SL_KM:#x}+edi*4]
    cmp eax, ebx
    jne kc_end
    cmp dword ptr [{SL_AGE:#x}+edi*4], {MAXAGE - 2}
    jb kc_live
    mov dword ptr [{SL_KM:#x}+edi*4], 0
    mov eax, dword ptr [ebx]
    push 0
    push 1
    mov ecx, ebx
    call dword ptr [eax+0x90]
    ret
kc_live:
    test byte ptr [ebx+8], 1
    jz kc_save
    mov eax, dword ptr [ebx+0x58]
    cmp eax, dword ptr [{SL_LX:#x}+edi*4]
    jne kc_save
    mov eax, dword ptr [ebx+0x5c]
    cmp eax, dword ptr [{SL_LY:#x}+edi*4]
    jne kc_save
    mov eax, dword ptr [ebx+0x60]
    cmp eax, dword ptr [{SL_LZ:#x}+edi*4]
    jne kc_save
    mov eax, dword ptr [ebx]
    mov ecx, ebx
    call dword ptr [eax+0x20]
    inc dword ptr [{G_NTICK:#x}]
kc_save:
    mov eax, dword ptr [ebx+0x58]
    mov dword ptr [{SL_LX:#x}+edi*4], eax
    mov eax, dword ptr [ebx+0x5c]
    mov dword ptr [{SL_LY:#x}+edi*4], eax
    mov eax, dword ptr [ebx+0x60]
    mov dword ptr [{SL_LZ:#x}+edi*4], eax
kc_end:
    ret
"""
kccode = bytes(ks.asm(KCASM, KEEPC)[0]); check('beholde-koden passer', len(kccode) < 0x200, '%d byte' % len(kccode))
HAV, HAVN = 0xf1c000, 0x20000
pe_ = struct.unpack_from('<I', new, 0x3c)[0]; opt_ = pe_ + 24; ns_ = struct.unpack_from('<H', new, pe_ + 6)[0]; sh_ = opt_ + struct.unpack_from('<H', new, pe_ + 20)[0] + 40 * (ns_ - 1)
check('siste seksjon er .reloc, skrivbar, og bildet slutter på 0xf1c000', bytes(new[sh_:sh_ + 6]) == b'.reloc' and struct.unpack_from('<I', new, sh_ + 36)[0] & 0x80000000 and struct.unpack_from('<I', new, opt_ + 56)[0] + 0x400000 == HAV)
HHDR = [sh_ + 8 + i_ for i_ in range(4)] + [opt_ + 56 + i_ for i_ in range(4)]
struct.pack_into('<I', new, sh_ + 8, HAV + HAVN + 0x1000 - 0x400000 - struct.unpack_from('<I', new, sh_ + 12)[0]); struct.pack_into('<I', new, opt_ + 56, HAV + HAVN + 0x1000 - 0x400000)
NOWN_ = 4; C2ADR, C2SLUTT = 0xf14240, 0xf15000; C3ADR, C3SLUTT = 0xf0e300, 0xf0f000; C4ADR, C4SLUTT = 0xf0c400, 0xf0e000; C5ADR, C5SLUTT = 0xf08400, 0xf0c400; CADR = 0xf15300;   # 29.12: C4 = plasseringsmodus (.t4) i ledig hull i den ubrukte reloc-tabellen (katalog 5 har størrelse 0);   # runde 16: andre C-del (.t2) i det ledige hullet før FD
CDATA = 0xf3c000; CSLUTT = 0xf1bd00      # runde 15: C-koden starter på 0xf15300 (rett etter fiendedataene FD..FD+0x300) fordi lanternene ikke fikk plass; dataene ligger i egen plass etter havtabellen (bare minne)
SEKKONV, SETHP = 0x56e400, 0x533c00
HELT_SM = struct.unpack('<I', data[off(0x53a020) + 2:off(0x53a020) + 6])[0]     # leses ut av spillets egen instruksjon: mov ecx, [helt+X] foran tilstandsmaskinens oppdatering 0x89bc80
check('heltens tilstandsmaskin: spillets egen kode foran 0x89bc80 (0x53a020) bruker +0x3f8', data[off(0x53a020):off(0x53a020) + 2] == b'\x8b\x8e' and HELT_SM == 0x3f8 and data[off(0x53a034)] == 0xe8, hex(HELT_SM))
VSITE = 0xb1cfd0; check('krok ved 0xb1cfd0: originalbyte', data[off(VSITE):off(VSITE) + 7].hex() == '568bf185f60f84'); new[off(VSITE):off(VSITE) + 5] = b'\xe9' + struct.pack('<i', FCODE + 20 - (VSITE + 5))
def bygg_c():
    import subprocess, os, tempfile, shutil
    d_ = tempfile.mkdtemp(); here = os.path.dirname(os.path.abspath(__file__))
    ns = dict(DATA=CDATA, GTC=GTC, GAKS=GAKS, KEMIN=KOFF['EMIN'], KEMAX=KOFF['EMAX'], G_ELEV=G_ELEV, GMH=GMH, GPA=GPA, S_K32=S_K32, S_GPPI=S_GPPI, S_INI=S_INI, HERO_PTR=HERO_PTR, SEKKONV=SEKKONV, SETHP=SETHP, SKADE=0x5d6670, VCODE=VCODE,
              EFFECT=EFFECT, ALLOC=ALLOC, CTOR=CTOR, LAUNCH=LAUNCH, LOOKUP=LOOKUP, TERRH=TERRH, AKTR=AKTR, AKTSET=AKTSET, G_TZ=G_TZ, G_ID=G_ID, G_FX=G_FX, G_FX3=G_FX3,
              G_EIER=G_EIER, G_OVR=G_OVR, G_RNG=G_RNG, G_GST=G_GST, G_SALVEMS=G_SALVEMS, OVRCELL=OVRCELL, SL_M=SL_M, SL_WZ=SL_WZ, SL_AGE=SL_AGE, TAB=TAB, F_BOX=F_BOX, MAT=MAT, G_COOLL=G_COOLL, G_COOLR=G_COOLR, HENTATTR=0x6222b0, SETTATTR=0x6234d0, STRFRI=0x401310, G_LADE=G_LADE, MODNY=0x4591d0, MODPLASS=0x453030, MODBILDE=0x451f30, MODFJERN=0x4521c0, KINST=KCODE, IBRP=KD + 8, HELT_SM=HELT_SM, SEKTM=0x468a10, SAMMESEK=0x4fd650)
    open(d_ + '/fiende_adr.h', 'w').write(''.join('#define %s %#x\n' % kv for kv in ns.items())); shutil.copy(here + '/fiende.c', d_)
    open(d_ + '/l.ld', 'w').write('SECTIONS { . = %#x; .text : { *(EXCLUDE_FILE(nothing) .text .text.* ) *(.rodata*) *(.data*) *(.bss*) } .t2 %#x : { *(.t2) *(.t2d) } .t3 %#x : { *(.t3) *(.t3d) } .t4 %#x : { *(.t4) *(.t4d) } .t5 %#x : { *(.t5) *(.t5d) *(.t5w) } /DISCARD/ : { *(.eh_frame*) *(.comment) *(.note*) } }' % (CADR, C2ADR, C3ADR, C4ADR, C5ADR))
    run = lambda *c: (lambda r_: r_.stdout if r_.returncode == 0 else (_ for _ in ()).throw(SystemExit("KOMPILERING FEILET:\n" + r_.stderr[-3000:])))(subprocess.run(c, cwd=d_, capture_output=True, text=True))
    run('gcc', '-m32', '-march=pentium4', '-mfpmath=sse', '-msse2', '-Os', '-ffreestanding', '-fno-pic', '-fno-pie', '-fno-stack-protector', '-fcf-protection=none', '-fno-asynchronous-unwind-tables',
        '-fno-tree-loop-distribute-patterns', '-mpreferred-stack-boundary=2', '-fno-strict-aliasing', '-fno-math-errno', '-fno-tree-vectorize', '-c', 'fiende.c', '-o', 'f.o')
    run('ld', '-m', 'elf_i386', '-T', 'l.ld', '-e', 'c_ai', 'f.o', '-o', 'f.elf'); run('objcopy', '-O', 'binary', '-R', '.t2', '-R', '.t3', '-R', '.t4', '-R', '.t5', 'f.elf', 'f.bin'); run('objcopy', '-O', 'binary', '-j', '.t5', 'f.elf', 'f5.bin'); run('objcopy', '-O', 'binary', '-j', '.t4', 'f.elf', 'f4.bin'); run('objcopy', '-O', 'binary', '-j', '.t3', 'f.elf', 'f3.bin'); run('objcopy', '-O', 'binary', '-j', '.t2', 'f.elf', 'f2.bin')
    sy = {l.split()[2]: int(l.split()[0], 16) for l in run('nm', 'f.elf').splitlines() if len(l.split()) == 3}
    open(d_ + '/s.c', 'w').write(open(d_ + '/fiende.c').read() + '\nchar dstr_[sizeof(Data)]; char dtre_[__builtin_offsetof(Data,idtreff)]; char dmy_[__builtin_offsetof(Data,my)]; char dvs_[__builtin_offsetof(Data,vs)]; char dniv_[__builtin_offsetof(En,niva)]; char dfi_[__builtin_offsetof(Data,f_init)]; char dsp_[__builtin_offsetof(Data,sp)]; char dfl_[__builtin_offsetof(Data,fl)]; char dmid_[__builtin_offsetof(Data,mid)]; char dvl_[__builtin_offsetof(Data,vl)]; char dkb_[__builtin_offsetof(Data,kb)]; char dnm_[__builtin_offsetof(Data,nmann)]; char dnk_[__builtin_offsetof(Data,nkontr)]; char dzr_[__builtin_offsetof(Data,zref)]; char dmk_[__builtin_offsetof(Data,nmk)]; char dpl_[__builtin_offsetof(Data,plsek)]; char dpm_[__builtin_offsetof(Data,pm)];'); run('gcc', '-m32', '-msse2', '-ffreestanding', '-fno-pic', '-w', '-c', 's.c', '-o', 's.o')
    for z_ in ('dstr', 'dtre', 'dmy', 'dvs', 'dniv', 'dfi', 'dsp', 'dfl', 'dmid', 'dvl', 'dkb', 'dnm', 'dnk', 'dzr', 'dmk', 'dpl', 'dpm'): sy[z_] = [int(l.split()[1], 16) for l in run('nm', '-S', 's.o').splitlines() if l.endswith(' ' + z_ + '_')][0]
    sy['_c2'] = open(d_ + '/f2.bin', 'rb').read(); sy['_c3'] = open(d_ + '/f3.bin', 'rb').read(); sy['_c4'] = open(d_ + '/f4.bin', 'rb').read(); sy['_c5'] = open(d_ + '/f5.bin', 'rb').read(); return open(d_ + '/f.bin', 'rb').read(), sy
cbin, CS = bygg_c(); c2bin = CS.pop('_c2'); c3bin = CS.pop('_c3'); c4bin = CS.pop('_c4'); c5bin = CS.pop('_c5')
CDATA_E = CDATA + 4 * (4 + NOWN_ + 1 + 8 + 10 + 1) + 64 + 64 + 3 * 48; E_STATE = 4 * 12
check('C-koden passer', len(cbin) < CSLUTT - CADR, '%d byte' % len(cbin))
check('C-områdene er ledige (0xf15300-0xf1bd00), og fiendedataene (FD, 0x2f4 byte brukt) slutter før', not any(data[off(CADR):off(CSLUTT)]) and F_AKTR + 4 <= CADR and FD + 0x300 == CADR)
check('dataene får plass (0xf3c000-0xf3d000)', CS['dstr'] <= 0x1000, '%d byte' % CS['dstr'])
new[off(CADR):off(CADR) + len(cbin)] = cbin
check('C-del 2 (.t2) passer og området var ledig', 0 < len(c2bin) < C2SLUTT - C2ADR and not any(data[off(C2ADR):off(C2SLUTT)]), '%d byte' % len(c2bin))
new[off(C2ADR):off(C2ADR) + len(c2bin)] = c2bin
check('C-del 3 (.t3, HUD) passer og området var ledig', 0 < len(c3bin) < C3SLUTT - C3ADR and not any(data[off(C3ADR):off(C3SLUTT)]), '%d byte' % len(c3bin))
new[off(C3ADR):off(C3ADR) + len(c3bin)] = c3bin
check('C-del 4 (.t4, plassering) passer: 0xf0c400-0xf0d3c2 er gamle reloc-poster (katalog 5 har størrelse 0, lasteren leser dem ikke), resten var ledig', 0 < len(c4bin) < C4SLUTT - C4ADR and pefile.PE(data=bytes(data), fast_load=True).OPTIONAL_HEADER.DATA_DIRECTORY[5].Size == 0 and not any(data[off(0xf0d3c2):off(C4SLUTT)]), '%d byte' % len(c4bin))
new[off(C4ADR):off(C4ADR) + len(c4bin)] = c4bin
check('C-del 5 (.t5, fjern2-diagnose) passer i den døde reloc-tabellen (0xe99000-0xf0d3c2, katalog 5 har størrelse 0) foran .t4', 0 < len(c5bin) <= C5SLUTT - C5ADR and 0xe99000 <= C5ADR and C5SLUTT <= C4ADR and pefile.PE(data=bytes(data), fast_load=True).OPTIONAL_HEADER.DATA_DIRECTORY[5].Size == 0, '%d byte' % len(c5bin))
new[off(C5ADR):off(C5ADR) + len(c5bin)] = c5bin
# runde 23: spillerens avstigning (0x52e2c5: call 0x52c7c0) -> avstub
AVSK = 0x52e2c5
check('avstigningskallet 0x52e2c5 = call 0x52c7c0', data[off(AVSK)] == 0xe8 and struct.unpack_from('<i', data, off(AVSK) + 1)[0] + AVSK + 5 == 0x52c7c0)
new[off(AVSK):off(AVSK) + 5] = b'\xe8' + struct.pack('<i', CS['avstub'] - (AVSK + 5))
# runde 19: krok i HUD-tegningen (0x80ceeb: mov ecx,[esp+0xc] / test ecx,ecx) -> hudstub (c_hudv(&lokale), gjør de to instruksjonene, jmp 0x80cef1)
# vendor steg 1: Create-kommandoens kall 0x8f6d54 (call 0x59b250; ret 0x1c) -> jmp vendstub
VENDK = 0x8f6d54
check('Create-kroken: originalbyte e8 (0x59b250) c2 1c 00 ved 0x8f6d54', data[off(VENDK)] == 0xe8 and struct.unpack_from('<i', data, off(VENDK) + 1)[0] + VENDK + 5 == 0x59b250 and bytes(data[off(VENDK) + 5:off(VENDK) + 8]) == b'\xc2\x1c\x00')
new[off(VENDK):off(VENDK) + 8] = b'\xe9' + struct.pack('<i', CS['vendstub'] - (VENDK + 5)) + b'\x90' * 3
# 24c: samtale med samtaleenhet (0x62ea84: mov ecx,[esi+0x3f4]) -> jmp talestub
TALEK = 0x62ea84
check('samtalekroken: originalbyte 8b8ef4030000 85c9 7416 ved 0x62ea84', bytes(data[off(TALEK):off(TALEK) + 10]) == bytes.fromhex('8b8ef403000085c97416'))
new[off(TALEK):off(TALEK) + 6] = b'\xe9' + struct.pack('<i', CS['talestub'] - (TALEK + 5)) + b'\x90'
# 26e: kamerakroken fra 26–26d (0x4e4d29) er tatt bort; kameraet er spillets eget. Bare kamera.bin-loggen leser verdier.
CAMK = 0x4e4d29
# 26f: lesekrok der den ferdige kameramatrisen sendes til motoren (0x4404b5: push 0xdd53bc) -> matstub (teller + kopi, endrer ingenting)
MATK = 0x4404b5
# 27: kamerafunksjonen leser båtflagget [0xdd5328] bare ved 0x4e46a5 (mov eax,[0xdd5328], 5 byte) -> bstub
BFK = 0x4e46a5
check('båtflaggkroken: originalbyte a1 2853dd00 ved 0x4e46a5', bytes(data[off(BFK):off(BFK) + 5]) == b'\xa1' + struct.pack('<I', 0xdd5328))
check('matrisekroken: originalbyte 68 bc53dd00 (push 0xdd53bc) ved 0x4404b5', bytes(data[off(MATK):off(MATK) + 5]) == b'\x68' + struct.pack('<I', 0xdd53bc))
# 26: «hold S i 3 s» (skip2, losne) slås av: Pirat-DLC-ens Tab setter skipet ut i vannet. Ryggingen med S er urørt.
LOSK = 0xf112c9
check('losne-kallet: mov [G_STUCK],0 ; call losne ved 0xf112c9', bytes(data[off(LOSK) - 10:off(LOSK) - 4]) == b'\xc7\x05' + struct.pack('<I', 0xf10b60) and data[off(LOSK)] == 0xe8)
new[off(LOSK):off(LOSK) + 5] = b'\x90' * 5
HUDK = 0x80ceeb
check('HUD-kroken: originalbyte 8b4c240c85c9 0f8e ved 0x80ceeb', bytes(data[off(HUDK):off(HUDK) + 8]) == bytes.fromhex('8b4c240c85c90f8e'))
new[off(HUDK):off(HUDK) + 6] = b'\xe9' + struct.pack('<i', CS['hudstub'] - (HUDK + 5)) + b'\x90'
PSITE = 0x525a88
check('krok ved 0x525a88: spillets eget kall til skadeskriptet, og skytteren leses fra [ebp+0x10] like etter (0x525b37)', data[off(PSITE)] == 0xe8 and PSITE + 5 + struct.unpack_from('<i', data, off(PSITE) + 1)[0] == 0x5d6670 and data[off(0x525b37):off(0x525b37) + 3].hex() == '8b5d10')
new[off(PSITE) + 1:off(PSITE) + 5] = struct.pack('<i', CS['c_pkrok'] - (PSITE + 5))
assert not any(data[off(G_LADE):off(G_LADE) + 4]); new[off(G_LADE):off(G_LADE) + 4] = struct.pack('<I', COOL_MS)
FASM = f'''
    jmp freg
    jmp fai
    jmp fvakt
    jmp fnorm
    jmp fvern
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
freg:
    pushad
    push esi
    call {CS['c_tick']:#x}
    add esp, 4
    popad
    ret
fnorm:
    push esi
    call {CS['c_norm']:#x}
    add esp, 4
    ret
fhit:
    push edi
    push ebx
    call {CS['c_hit']:#x}
    add esp, 8
    ret
fvern:
    push esi
    push edx
    push ecx
    call {CS['c_vern']:#x}
    add esp, 4
    pop edx
    mov ecx, eax
    mov esi, eax
    test esi, esi
    jmp {VSITE + 5:#x}
flook:
    push dword ptr [esp+4]
    call {LOOKUP:#x}
    add esp, 4
    test eax, eax
    jg fl_ok
    or eax, -1
fl_ok:
    ret 4
fai:
    pushad
    call fids
    push esi
    call {CS['c_ai']:#x}
    add esp, 4
    popad
    ret
fids:
    cmp dword ptr [{G_ID:#x}], 0
    jne fd_r
    push {S_NAME:#x}
    call {LOOKUP:#x}
    add esp, 4
    test eax, eax
    jg fa_id1
    push {S_NAME2:#x}
    call {LOOKUP:#x}
    add esp, 4
fa_id1:
    mov dword ptr [{G_ID:#x}], eax
    push {S_FX:#x}
    call flook
    mov dword ptr [{G_FX:#x}], eax
    push {S_SPL:#x}
    call flook
    mov dword ptr [{G_FX2:#x}], eax
    push {S_TREFF:#x}
    call flook
    mov dword ptr [{G_FX3:#x}], eax
fd_r:
    ret
fvakt:
    pushad
    call fids
    popad
    push edi
    xor edi, edi
vk_loop:
    mov ebx, dword ptr [{SL_M:#x}+edi*4]
    test ebx, ebx
    jz vk_next
    inc dword ptr [{SL_AGE:#x}+edi*4]
    call {KEEPC:#x}
    test byte ptr [ebx+8], 1
    jnz vk_alive
    mov eax, 0x4b4b4556
    xor edx, edx
    call {VCODE:#x}
    jmp vk_rel
vk_alive:
    call fhit
    test eax, eax
    jnz vk_rel
    test dword ptr [ebx+8], 0x8000
    jnz vk_hit
    movss xmm0, dword ptr [ebx+0x60]
    comiss xmm0, dword ptr [{SL_WZ:#x}+edi*4]
    ja vk_terr
    mov eax, 0x4e4e4156
    xor edx, edx
    call {VCODE:#x}
    mov eax, dword ptr [{G_FX2:#x}]
    mov edx, dword ptr [{SL_WZ:#x}+edi*4]
    call {L['lagfx']:#x}
    mov eax, dword ptr [ebx+0x1d4]
    inc eax
    mov dword ptr [ebx+0x1d0], eax
    jmp vk_rel
vk_hit:
    movss xmm0, dword ptr [ebx+0x60]
    movss xmm1, dword ptr [{SL_WZ:#x}+edi*4]
    addss xmm1, dword ptr [{k['VTOL']:#x}]
    mov eax, dword ptr [{G_FX3:#x}]
    comiss xmm0, xmm1
    ja vk_land
    mov eax, dword ptr [{G_FX2:#x}]
vk_land:
    mov edx, dword ptr [ebx+0x60]
    call {L['lagfx']:#x}
    jmp vk_rel
vk_terr:
    call {TCODE:#x}
    test eax, eax
    jnz vk_rel
vk_age:
    cmp dword ptr [{SL_AGE:#x}+edi*4], {MAXAGE}
    jb vk_next
vk_rel:
    call {L['relref']:#x}
    mov dword ptr [{SL_M:#x}+edi*4], 0
vk_next:
    inc edi
    cmp edi, {NSL}
    jb vk_loop
    pop edi
    ret
'''
fcode = bytes(ks.asm(FASM, FCODE)[0]); check('fiendekoden passer (slutter før .t2 på C2ADR)', len(fcode) <= C2ADR - FCODE, '%d byte' % len(fcode))
check('hopptabellen har 5 byte per hopp', all(fcode[5 * k_] == 0xe9 for k_ in range(5)))
check('fiende-områdene er ledige (0xf14000-0xf15300)', not any(data[off(FCODE):off(FCODE) + 0x1300]))
new[off(FCODE):off(FCODE) + len(fcode)] = fcode
assert fcode[25:29] == b'\x90' * 4; new[off(FKULE):off(FKULE) + 4] = struct.pack('<I', CS['c_kuler'])   # 25: c_kuler-pekeren
FCONST = {F_MIN2: 40000.0, F_HALF: 0.5, F_R2D: 180.0 / math.pi, F_EMAX: KDEF['emax'] * 1.0, F_ONE: 1.0}
for a_, v_ in FCONST.items(): new[off(a_):off(a_) + 4] = struct.pack('<f', v_)
new[off(F_ABSM):off(F_ABSM) + 4] = struct.pack('<I', 0x7fffffff)
new[off(F_BOX):off(F_BOX) + 24 * len(BOXES)] = b''.join(struct.pack('<6f', *bx) for bx in BOXES)
for a_, b_ in FSTR.items(): new[off(a_):off(a_) + len(b_)] = b_
TASM = f'''
    mov ecx, dword ptr [ebx+0x24]
    test ecx, ecx
    jz tc_no
    cmp dword ptr [ecx+0x90], 0
    je tc_no
    cvttss2si eax, dword ptr [ebx+0x5c]
    cvttss2si edx, dword ptr [ebx+0x58]
    cmp eax, 0
    jl tc_no
    cmp eax, 5110
    jg tc_no
    cmp edx, 0
    jl tc_no
    cmp edx, 5110
    jg tc_no
    push eax
    push edx
    call {TERRH:#x}
    fstp dword ptr [{G_TZ:#x}]
    movss xmm0, dword ptr [ebx+0x60]
    comiss xmm0, dword ptr [{G_TZ:#x}]
    ja tc_no
    mov eax, 0x52524554
    xor edx, edx
    call {VCODE:#x}
    movss xmm0, dword ptr [ebx+0x60]
    movss xmm1, dword ptr [{G_TZ:#x}]
    subss xmm1, dword ptr [{K_VEGG:#x}]
    mov edx, dword ptr [{G_TZ:#x}]
    comiss xmm0, xmm1
    jae tc_fx
    mov edx, dword ptr [ebx+0x60]
tc_fx:
    mov eax, dword ptr [{G_FX3:#x}]
    call {L['lagfx']:#x}
    mov eax, dword ptr [ebx+0x1d4]
    inc eax
    mov dword ptr [ebx+0x1d0], eax
    mov eax, 1
    ret
tc_no:
    xor eax, eax
    ret
'''
tcode = bytes(ks.asm(TASM, TCODE)[0]); check('terrengkoden passer', len(tcode) < 0x100 and len(kccode) < 0x100, '%d byte' % len(tcode))
new[off(TCODE):off(TCODE) + len(tcode)] = tcode
new[off(K_VEGG):off(K_VEGG) + 4] = struct.pack('<f', 30.0)
check('0xca46ec+0x28 = 0x7b0820 (deaktiver: grunn != 2 -> vt+0x90(1,0)), vt+0x20 = 0x7b9290 (oppdatering, ret uten argumenter)',
      struct.unpack_from('<I', data, off(VTE2))[0] == VT2ORIG and bytes(data[off(VT2ORIG):off(VT2ORIG) + 24]) == bytes.fromhex('837c240402740e8b018b90900000006a006a01ffd233c0c2')
      and struct.unpack_from('<I', data, off(0xca46ec + 0x20))[0] == 0x7b9290 and bytes(data[off(0x7b9323):off(0x7b9325)]) == bytes.fromhex('5ec3'))
new[off(VT2):off(VT2) + len(v2code)] = v2code
new[off(KEEPC):off(KEEPC) + len(kccode)] = kccode
new[off(VTE2):off(VTE2) + 4] = struct.pack('<I', VT2)
REG2 = REG + [('VT2', VT2, len(v2code)), ('KEEPC', KEEPC, len(kccode)), ('KS', KS_, 0x88)]
ovl2 = [(a[0], b[0]) for i, a in enumerate(REG2) for b in REG2[i + 1:] if a[1] < b[1] + b[2] and b[1] < a[1] + a[2] and not (a[0] == 'D2-data' and b[0] == 'SREC')]
check('ingen overlapp med de nye områdene (deaktiver-stubb, beholde-kode, data)', not ovl2, str(ovl2))
# ---------------- emulering
STOP, HEAP, STACK = 0x0f000000, 0x0c000000, 0x0b000000
def world():
    mu = Uc(UC_ARCH_X86, UC_MODE_32); p = pefile.PE(data=bytes(new))
    mu.mem_map(IB, (p.OPTIONAL_HEADER.SizeOfImage + 0xfff) & ~0xfff)
    for s in p.sections: mu.mem_write(IB + s.VirtualAddress, s.get_data()[:s.SizeOfRawData])
    for b, n in ((STOP, 0x1000), (HEAP, 0x400000), (STACK, 0x100000)): mu.mem_map(b, n, UC_PROT_ALL)
    mu.mem_write(STOP, b'\xf4'); mu.mem_write(CDATA + CS['dtre'], struct.pack('<i', -1))      # klassene er slått opp
    for a_, b_ in ((0x6222b0, b'\x31\xc0\xc2\x08\0'), (0x6234d0, b'\xc2\x08\0'), (0x401310, b'\xc3')): mu.mem_write(a_, b_)      # tomt navnelager
    return mu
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
def setup(mu, h, keys=(0, 0), tick=100000, nshapes=163, driver=True, yaw=0.0, pos=(2560, 2560, -126), tid=777, fxid=999, ini=None, mover=True, rcid=888, splid=555, trid=444):
    W = LOG
    def cnt(i): return 'inc dword ptr [%#x]\n' % (W + 4 * i)
    mu.mem_write(W + 0x200, struct.pack('<2I', *keys))
    gaks = h.fn(cnt(0) + 'mov eax, dword ptr [esp+4]\nmov eax, dword ptr [%#x+eax*4-4]\nret 4' % (W + 0x200))
    mu.mem_write(W + 0x208, struct.pack('<I', tick))
    gtc = h.fn(cnt(1) + 'mov eax, dword ptr [%#x]\nret' % (W + 0x208))
    gppi = h.fn('mov eax, dword ptr [esp+8]\nmovzx eax, byte ptr [eax]\nmov edx, dword ptr [%#x+eax*8]\ntest edx, edx\njz gp_def\nmov eax, dword ptr [%#x+eax*8]\nret 16\ngp_def:\nmov eax, dword ptr [esp+12]\nret 16' % (W + 0x4800, W + 0x4804))
    gmh = h.fn('mov eax, %d\nret 4' % (0 if ini is None else 0x1234)); gpa = h.fn('mov eax, dword ptr [esp+8]\ncmp byte ptr [eax], 0x47\nmov eax, 0\njne gpa_no\nmov eax, %#x\ngpa_no:\nret 8' % gppi)
    for cell, f in ((GMH, gmh), (GPA, gpa)): mu.mem_write(cell, struct.pack('<I', f))
    for kk, vv in (ini or {}).items(): mu.mem_write(W + 0x4800 + 8 * ord(kk[0]), struct.pack('<Ii', 1, vv))
    for cell, f in ((GTC, gtc), (GAKS, gaks)): mu.mem_write(cell, struct.pack('<I', f))
    # TW2-funksjonene erstattes med logg-stubber i en kopi av bildet (bare i emulatoren)
    look = h.fn(cnt(2) + 'mov eax, dword ptr [esp+4]\ncmp dword ptr [eax], 0x435f4352\njne lk_ik\ncmp dword ptr [eax+4], 0x4f4e4e41\nje lk_0\ncmp dword ptr [eax+4], 0x00574552\njne lk_ik\nlk_0:\nxor eax, eax\nret\nlk_ik:\ncmp byte ptr [eax], 0x46\njne lk_m\ncmp byte ptr [eax+12], 0x53\nje lk_fx\ncmp byte ptr [eax+12], 0x56\nje lk_sp\njmp lk_tr\nlk_m:\ncmp byte ptr [eax+4], 0x52\nje lk_rc\nmov dword ptr [%#x], eax\nmov eax, %d\nret\nlk_rc:\nmov dword ptr [%#x], eax\nmov eax, %d\nret\nlk_fx:\nmov dword ptr [%#x], eax\nmov eax, %d\nret\nlk_sp:\nmov dword ptr [%#x], eax\nmov eax, %d\nret\nlk_tr:\nmov dword ptr [%#x], eax\nmov eax, %d\nret' % (W + 0x40, tid, W + 0x38, rcid, W + 0x4c, fxid, W + 0x3c, splid, W + 0x34, trid))
    alloc = h.fn(cnt(3) + 'mov eax, dword ptr [%#x]\nimul eax, eax, 0x300\nadd eax, %#x\nret' % (W + 4 * 3, W + 0x1000 - 0x300))
    ctor = h.fn(cnt(4) + 'mov eax, ecx\nmov dword ptr [ecx+4], 1\nmov dword ptr [ecx+8], 0x83007\nmov dword ptr [ecx], %#x\nret' % (W + 0x1100))
    sect = h.fn(cnt(5) + 'mov dword ptr [%#x], ecx\nret 4' % (W + 0x44))
    launch = h.fn(cnt(6) + '\n'.join('mov eax, dword ptr [esp+%d]\nmov dword ptr [%#x], eax' % (4 + 4 * i, W + 0x50 + 4 * i) for i in range(5))
                  + '\nmov dword ptr [%#x], ecx\nmov eax, dword ptr [%#x]\nmov edx, dword ptr [%#x]\nmov dword ptr [%#x+edx*4], eax\nmov dword ptr [ecx+0xa0], %#x\npush esi\npush edi\nmov esi, dword ptr [esp+24]\nmov edi, dword ptr [%#x]\nshl edi, 6\nadd edi, %#x\nmov ecx, 16\nrep movsd dword ptr es:[edi], dword ptr [esi]\npop edi\npop esi\nret 20' % (W + 0x64, OVRCELL, W + 4 * 6, W + 0x4000 - 4, (W + 0x1800) if mover else 0, W + 4 * 6, W + 0x2000 - 64))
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
    sector = h.alloc(0x700); mu.mem_write(sector + 0x254, struct.pack('<2i2f', 5120, 5120, 5120.0, 5120.0))
    hero = h.alloc(0x400); mu.mem_write(hero + 0x140, struct.pack('<I', boat if driver else 0)); mu.mem_write(hero + 0x24, struct.pack('<I', sector))
    mu.mem_write(HERO_PTR, struct.pack('<I', hero))
    return boat, hero, sector, pose
def calls(mu): return [rdu(mu, LOG + 4 * i) for i in range(12)]
def run_seq(times=(100000,), keys_seq=None, prev=(0, 0), cool=(0, 0), elev=None, ovr0=0.0, **kw):
    mu = world(); h = Heap(mu); boat, hero, sector, pose = setup(mu, h, tick=times[0], **kw)
    mu.mem_write(G_PREVL, struct.pack('<2I', *prev)); mu.mem_write(G_COOLL, struct.pack('<2I', *cool)); mu.mem_write(OVRCELL, struct.pack('<f', ovr0))
    if elev is not None: mu.mem_write(G_ELEV, struct.pack('<f', elev)); mu.mem_write(G_ELEV + 0x1fc, struct.pack('<I', 1))
    err = None; ok = True; per = []
    for n, t in enumerate(times):
        mu.mem_write(LOG + 0x208, struct.pack('<I', t))
        if keys_seq is not None: mu.mem_write(LOG + 0x200, struct.pack('<2I', *keys_seq[n]))
        sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, boat)); mu.reg_write(UC_X86_REG_ESP, sp)
        for r_, v in ((UC_X86_REG_EBX, 0x1111), (UC_X86_REG_ESI, 0x2222), (UC_X86_REG_EDI, 0x3333), (UC_X86_REG_EBP, 0x4444)): mu.reg_write(r_, v)
        try: mu.emu_start(L['ktick'], STOP, count=600000)
        except Exception as ex: err = str(ex); ok = False; break
        ok = ok and [mu.reg_read(r_) for r_ in (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP)] == [0x1111, 0x2222, 0x3333, 0x4444, sp + 4]
        per.append(rdu(mu, LOG + 4 * 6))
    return dict(mu=mu, boat=boat, hero=hero, sector=sector, pose=pose, err=err, ok=ok, per=per)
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
SEQ = (100000, 100150, 100200, 100399, 100400, 100600)
KS = [(0x8000, 0)] + [(0, 0)] * 5
r = run_seq(times=SEQ, keys_seq=KS, ovr0=7.0); mu = r['mu']; c = calls(mu)
check('venstre klikk: salve 1-2-3 med 200 ms mellom (kuler etter frame: %s), lyd og røyk per kule, MIS_STONE/EXPLOSION_DLC' % r['per'],
      r['ok'] and r['per'] == [1, 1, 2, 2, 3, 3] and c[8] == 0 and c[11] == 3 and c[7] == 0 and rdu(mu, G_TRACK) == LOG + 0x1300
      and cstr(mu, rdu(mu, LOG + 0x38)) == b'MIS_RC_KANONKULE' and cstr(mu, rdu(mu, LOG + 0x4c)) == b'FX_RC_KANON_SKUDD' and cstr(mu, rdu(mu, LOG + 0x3c)) == b'FX_RC_KANON_VANN'
      and [rdu(mu, LOG + 0x1000 + 0x300 * i + 4) for i in range(3)] == [1, 2, 1] and [rdu(mu, SL_M + 4 * i) for i in range(4)] == [LOG + 0x1000, LOG + 0x1300, LOG + 0x1600, 0]
      and rdu(mu, G_ID) == 888, '%s %s' % (c, r['err'] or ''))
ML = mats(mu, 0x2000, 3); ex = [expect(r['pose'], -1, 5.0, i) for i in range(3)]
check('babord: munning for kanon 1, 2, 3 i rekkefølge, retning ut til venstre 5°, ortonormal', r['ok'] and all(okmat(ML[i], *ex[i]) for i in range(3)), str([[round(x, 1) for x in M[12:15]] for M in ML]))
OV = [struct.unpack('<f', bytes(mu.mem_read(LOG + 0x4000 + 4 * i, 4)))[0] for i in range(3)]
check('fart: [0xddf6c8] = 900·2,54 under hver launch, tilbake til 7,0 etterpå', r['ok'] and all(abs(v - 2286.0) < 1e-3 for v in OV) and rdf(mu, OVRCELL) == 7.0, str(OV))
check('rekkevidde [m+0x1d4] = 20320 (8000·2,54), tyngde [bane+0x88] = 2489,2 (98·25,4)', r['ok'] and rdu(mu, LOG + 0x1000 + 0x1d4) == 20320
      and abs(rdf(mu, LOG + 0x1800 + 0x88) - 2489.2) < 1e-2, '%d %.2f' % (rdu(mu, LOG + 0x1000 + 0x1d4), rdf(mu, LOG + 0x1800 + 0x88)))
r = run_seq(times=SEQ, keys_seq=KS, ini=dict(kulefart=1500, tyngde=50, rekkevidde=10000, salve_ms=300, emax=30)); mu = r['mu']
OV = struct.unpack('<f', bytes(mu.mem_read(LOG + 0x4000, 4)))[0]
check('INI [kanon] kulefart=1500 tyngde=50 rekkevidde=10000 salve_ms=300 emax=30 -> verdiene brukes (kuler etter frame: %s)' % r['per'],
      r['ok'] and r['per'] == [1, 1, 1, 2, 2, 3] and abs(OV - 3810.0) < 1e-2 and rdu(mu, LOG + 0x1000 + 0x1d4) == 25400 and abs(rdf(mu, LOG + 0x1800 + 0x88) - 1270.0) < 1e-2
      and rdf(mu, KOFF['EMAX']) == 30.0)
r = run_seq(times=SEQ, keys_seq=KS, ini={}); check('INI-fila finnes, men uten [kanon] -> standardverdiene', r['ok'] and r['per'] == [1, 1, 2, 2, 3, 3] and rdu(r['mu'], LOG + 0x1000 + 0x1d4) == 20320)
r = run_seq(times=SEQ, keys_seq=KS, mover=False); check('kula har ingen bane (m+0xa0 = 0) -> tyngden hoppes over, ingen krasj', r['ok'] and r['per'][-1] == 3)
r = run_seq(times=SEQ, keys_seq=[(0, 0x8000)] + [(0, 0)] * 5, yaw=math.radians(30), elev=12.0); mu = r['mu']; ML = mats(mu, 0x2000, 3)
check('høyre klikk: styrbord-salve, skipet dreid 30°, elevasjon 12°', r['ok'] and r['per'][-1] == 3 and all(okmat(ML[i], *expect(r['pose'], 1, 12.0, i)) for i in range(3)))
r = run_seq(times=SEQ, keys_seq=[(0x8000, 0x8000)] + [(0, 0)] * 5); check('begge knapper -> to salver samtidig (6 kuler, lyden kommer fra effekten, ingen PlaySoundA)', r['ok'] and r['per'] == [2, 2, 4, 4, 6, 6] and calls(r['mu'])[8] == 0)
r = run_seq(times=SEQ, keys_seq=[(0x8000, 0)] * 6, prev=(0x8000, 0)); check('knappen holdt hele tiden -> ingen salve', r['ok'] and r['per'][-1] == 0)
r = run_seq(times=(100000, 100200, 100400, 103000, 103200, 103400, 104200), keys_seq=[(0x8000, 0), (0, 0), (0, 0), (0x8000, 0), (0, 0), (0, 0), (0x8000, 0)])
check('nedkjøling 4 s: nytt klikk etter 3 s gir ingenting, etter 4,2 s ny salve (kuler etter frame: %s)' % r['per'], r['ok'] and r['per'] == [1, 2, 3, 3, 3, 3, 4])
r = run_seq(keys_seq=[(0x8000, 0)], driver=False); check('helten ikke ved roret -> ingenting', r['ok'] and calls(r['mu'])[0] == 0 and r['per'] == [0])
r = run_seq(keys_seq=[(0x8000, 0)], nshapes=19); check('TW2-båt (19 former) -> ingenting', r['ok'] and r['per'] == [0])
r = run_seq(keys_seq=[(0x8000, 0)], tid=0, rcid=0); check('verken MIS_RC_KANONKULE eller MIS_STONE finnes -> ingen salve, ingen lyd', r['ok'] and r['per'] == [0] and calls(r['mu'])[8] == 0)
r = run_seq(keys_seq=[(0x8000, 0)], rcid=0); check('MIS_RC_KANONKULE mangler -> reserve MIS_STONE (id 777)', r['ok'] and r['per'] == [1] and rdu(r['mu'], G_ID) == 777 and cstr(r['mu'], rdu(r['mu'], LOG + 0x40)) == b'MIS_STONE')
r = run_seq(times=SEQ, keys_seq=KS, fxid=0); mu = r['mu']
check('munningseffekten finnes ikke -> kulene går, ingen effekt-kall, kanon.wav med PlaySoundA (3 ganger), id huskes som -1', r['ok'] and r['per'][-1] == 3 and calls(mu)[11] == 0 and calls(mu)[8] == 3 and rdu(mu, G_FX) == 0xffffffff)

r = run_seq(times=SEQ, keys_seq=KS, pos=(2560, 2560, -126), ini=dict(vannjust=-3)); mu = r['mu']
check('vannhøyden for kulene = t_z - 28,5·R_zz + vannjust = -157,5', r['ok'] and all(abs(rdf(mu, SL_WZ + 4 * i) - (-126 - 28.5 - 3)) < 1e-4 for i in range(3)), str([rdf(mu, SL_WZ + 4 * i) for i in range(3)]))
def run_vakt(z, flags=0, age=0, splid=555, terr=None, hm=True, xy=(2400.0, 2600.0)):
    r = run_seq(times=SEQ, keys_seq=KS, splid=splid); mu = r['mu']
    o = LOG + 0x1000
    if terr is not None:
        h = Heap(mu); h.p = HEAP + 0x300000; W_ = 513; raw = int(round(terr / 0.15625)) + 0x1000
        hmap = h.alloc(W_ * W_ * 2, struct.pack('<H', raw) * (W_ * W_)) if hm else 0
        sec = h.alloc(0x300); mu.mem_write(sec + 0x88, struct.pack('<I', W_)); mu.mem_write(sec + 0x90, struct.pack('<I', hmap)); mu.mem_write(sec + 0x270, struct.pack('<i', -9999))
        mu.mem_write(o + 0x24, struct.pack('<I', sec))
    else: mu.mem_write(o + 0x24, struct.pack('<I', 0))
    mu.mem_write(o + 0x58, struct.pack('<3f', xy[0], xy[1], z)); mu.mem_write(o + 8, struct.pack('<I', 0x83007 | flags)); mu.mem_write(o + 0x1d4, struct.pack('<I', 20320))
    mu.mem_write(SL_AGE, struct.pack('<I', age)); n0 = calls(mu)[11]
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, r['boat'])); mu.reg_write(UC_X86_REG_ESP, sp); err = None
    try: mu.emu_start(L['ktick'], STOP, count=600000)
    except Exception as ex: err = str(ex)
    return mu, o, err, calls(mu)[11] - n0
wz = -126 - 28.5
mu, o, err, ne = run_vakt(wz - 0.5); EM = struct.unpack('<16f', bytes(mu.mem_read(LOG + 0x3000 - 64 + 64 * calls(mu)[11], 64))); EA = struct.unpack('<9I', bytes(mu.mem_read(LOG + 0x3800 - 64 + 64 * calls(mu)[11], 36)))
VR = struct.unpack('<4I3f3If5i2f4i'.replace('3If5i2f','3I f 5i 2f').replace(' ',''), bytes(mu.mem_read(SREC, 80))) if False else struct.unpack('<4I3f3I f I I I 2f 4i'.replace(' ', ''), bytes(mu.mem_read(SREC, 80)))
check('vanntesten -> VANN-post (kule, posisjon, vannhøyde) skrives', VR[0] == 0x4e4e4156 and VR[3] == o and VR[6] == struct.unpack('<f', struct.pack('<f', wz - 0.5))[0] and abs(VR[10] - wz) < 1e-4, str(VR[:12]))
check('kula under vannet -> SPLASH_WATER_4 (555) på (x, y, vannhøyden), kula avsluttes ([m+0x1d0] = grense+1), plassen og referansen slippes', err is None and ne == 1 and EA[0] == 555
      and EM[12:16] == (2400.0, 2600.0, struct.unpack('<f', struct.pack('<f', wz))[0], 1.0) and EM[0] == EM[5] == EM[10] == 1.0 and rdu(mu, o + 0x1d0) == 20321 and rdu(mu, SL_M) == 0 and rdu(mu, o + 4) == 0, err or str(EM))
mu, o, err, ne = run_vakt(wz + 5); check('kula over vannet -> ingenting, plassen beholdes', err is None and ne == 0 and rdu(mu, SL_M) == o and rdu(mu, o + 0x1d0) != 20321)
mu, o, err, ne = run_vakt(wz + 3, flags=0x8000); EM = struct.unpack('<16f', bytes(mu.mem_read(LOG + 0x3000 - 64 + 64 * calls(mu)[11], 64))); EA = struct.unpack('<I', bytes(mu.mem_read(LOG + 0x3800 - 64 + 64 * calls(mu)[11], 4)))[0]
check('treff ved vannflaten (z = vann+3, flagg 0x8000) -> SPLASH_WATER_4 der kula er, kula slippes', err is None and ne == 1 and EA == 555 and abs(EM[14] - (wz + 3)) < 1e-4 and EM[12:14] == (2400.0, 2600.0) and rdu(mu, SL_M) == 0 and rdu(mu, o + 0x1d0) != 20321)
mu, o, err, ne = run_vakt(wz + 25, flags=0x8000); EA = struct.unpack('<I', bytes(mu.mem_read(LOG + 0x3800 - 64 + 64 * calls(mu)[11], 4)))[0]
check('treff høyt over vannet (z = vann+25: land/skip) -> EXP_TRAP_BOMB_01 der kula er, kula slippes', err is None and ne == 1 and EA == 444 and rdu(mu, SL_M) == 0 and cstr(mu, rdu(mu, LOG + 0x34)) == b'FX_RC_KANON_LAND')
def fxid(mu): return struct.unpack('<I', bytes(mu.mem_read(LOG + 0x3800 - 64 + 64 * calls(mu)[11], 4)))[0]
def fxz(mu): return struct.unpack('<16f', bytes(mu.mem_read(LOG + 0x3000 - 64 + 64 * calls(mu)[11], 64)))[14]
check('terrengfunksjonen 0x462780 er sektor->høyde(x, y): (ord & 0x7fff - 0x1000) * 0,15625, 10-enheters rutenett, ret 8', bytes(orig[off(0x462780):off(0x462780) + 6]) == bytes.fromhex('83b9900000000075') [:6] and abs(struct.unpack('<f', bytes(orig[off(0xc7f538):off(0xc7f538) + 4]))[0] - 0.15625) < 1e-9)
mu, o, err, ne = run_vakt(-20.0, terr=-10.0); TR = struct.unpack('<I', bytes(mu.mem_read(SREC, 4)))[0]
check('kula under terrenget (z -20, bakke -10, over vannet) -> TERR-post, FX_RC_KANON_LAND på bakkehøyden, kula avsluttes og slippes', err is None and ne == 1 and fxid(mu) == 444 and abs(fxz(mu) - (-10.0)) < 1e-4 and TR == 0x52524554 and abs(rdf(mu, SREC + 44) + 10.0) < 1e-4 and rdu(mu, o + 0x1d0) == 20321 and rdu(mu, SL_M) == 0, err or '')
mu, o, err, ne = run_vakt(-69.0, terr=268.0); check('kula inn i en bratt skrent (z -69, bakken 268 her) -> eksplosjonen der kula er (z -69), ikke oppe på kanten', err is None and ne == 1 and fxid(mu) == 444 and abs(fxz(mu) + 69.0) < 1e-4 and rdu(mu, SL_M) == 0, err or str(fxz(mu)))
mu, o, err, ne = run_vakt(5.0, terr=-10.0); check('kula over terrenget -> ingenting, følges videre', err is None and ne == 0 and rdu(mu, SL_M) == o and rdu(mu, o + 0x1d0) != 20321, err or '')
mu, o, err, ne = run_vakt(-20.0, terr=-10.0, hm=False); check('sektor uten lastet høydekart -> terrengsjekken hoppes over (ingen gjetning)', err is None and ne == 0 and rdu(mu, SL_M) == o, err or '')
mu, o, err, ne = run_vakt(-20.0, terr=-10.0, xy=(5300.0, 2600.0)); check('kula utenfor sektorens rutenett (x 5300) -> ingen oppslag utenfor kartet', err is None and ne == 0 and rdu(mu, SL_M) == o, err or '')
mu, o, err, ne = run_vakt(wz - 0.5, terr=-10.0); check('kula under vannet over sjøbunn -> fortsatt plask (vann før terreng)', err is None and ne == 1 and fxid(mu) == 555, err or '')
mu, o, err, ne = run_vakt(wz + 5, age=MAXAGE - 1); check('3000 frames -> slippes', err is None and ne == 0 and rdu(mu, SL_M) == 0)
mu, o, err, ne = run_vakt(wz - 0.5, splid=0); check('plaskeffekten finnes ikke -> kula avsluttes likevel, ingen effekt-kall', err is None and ne == 0 and rdu(mu, o + 0x1d0) == 20321 and rdu(mu, SL_M) == 0)
r = run_seq(times=(100000, 100200, 100400, 104500, 104700, 104900, 109000, 109200, 109400), keys_seq=[(0x8000, 0), (0, 0), (0, 0)] * 3); mu = r['mu']
check('9 kuler, 8 plasser -> den niende følges ikke, ingen krasj', r['ok'] and r['per'][-1] == 9 and all(rdu(mu, SL_M + 4 * i) != 0 for i in range(8)))

def run_slutt(ours=True):
    mu = world(); h = Heap(mu); boat, hero, sector, pose = setup(mu, h)
    mu.mem_map(0, 0x1000); mu.mem_write(0, struct.pack('<I', 0xfeedf00d))
    o = h.alloc(0x240); mu.mem_write(o + 0x58, struct.pack('<3f', 1.0, 2.0, 3.0)); mu.mem_write(o + 0x1d0, struct.pack('<iiI', 150, 20320, 0x8b207)) if False else None
    mu.mem_write(o + 0x1d0, struct.pack('<ii', 150, 20320)); mu.mem_write(o + 8, struct.pack('<I', 0x8b207))
    if ours: mu.mem_write(SL_M + 8, struct.pack('<I', o))
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<5I', 0x7ba523, 11, 22, 33, 44)); mu.reg_write(UC_X86_REG_ESP, sp); mu.reg_write(UC_X86_REG_ECX, o)
    for r_, v in ((UC_X86_REG_EBX, 0x1111), (UC_X86_REG_ESI, 0x2222), (UC_X86_REG_EDI, 0x3333), (UC_X86_REG_EBP, 0x4444)): mu.reg_write(r_, v)
    err = None
    try: mu.emu_start(ENDF, ENDF + 6, count=100000)
    except Exception as ex: err = str(ex)
    regs = [mu.reg_read(r_) for r_ in (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EAX, UC_X86_REG_EIP)]
    return mu, o, err, regs, pose, sp
mu, o, err, regs, pose, sp = run_slutt(True); R_ = struct.unpack('<4I3f3I4I2f4i', bytes(mu.mem_read(SREC, 80)))
check('avslutning av vår kule -> 64 byte (SLUT, tick, kaller 0x7ba523, missil, pos, 1d0/1d4, flagg, 4 arg, skipets x/y) skrives; registre urørt, eax = fs:[0], videre på 0x7b6816',
      err is None and calls(mu)[10] == 1 and R_[0] == 0x54554c53 and R_[2] == 0x7ba523 and R_[3] == o and R_[4:7] == (1.0, 2.0, 3.0) and R_[7:10] == (150, 20320, 0x8b207)
      and R_[10:14] == (11, 22, 33, 44) and abs(R_[14] - pose[9]) < 1e-3 and abs(R_[15] - pose[10]) < 1e-3
      and regs[:6] == [0x1111, 0x2222, 0x3333, 0x4444, sp, o] and regs[6] == 0xfeedf00d and regs[7] == ENDF + 6 and R_[16] == 0 and R_[17] == 0, err or str(R_))
mu, o, err, regs, pose, sp = run_slutt(False)
check('avslutning av andre missiler -> ingenting skrives, samme videreføring', err is None and calls(mu)[10] == 0 and regs[6] == 0xfeedf00d and regs[7] == ENDF + 6 and regs[:6] == [0x1111, 0x2222, 0x3333, 0x4444, sp, o])

def run_slutt2():
    mu = world(); h = Heap(mu); boat, hero, sector, pose = setup(mu, h)
    mu.mem_map(0, 0x1000); mu.mem_write(0, struct.pack('<I', 0xfeedf00d))
    o = h.alloc(0x240); obj = h.alloc(16, struct.pack('<I', 0xca1234)); mu.mem_write(SL_M + 4, struct.pack('<I', o)); mu.mem_write(SL_AGE + 4, struct.pack('<I', 77))
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<5I', 0x7b73d0, 0, obj, o + 0x38, 1)); mu.reg_write(UC_X86_REG_ESP, sp); mu.reg_write(UC_X86_REG_ECX, o)
    err = None
    try: mu.emu_start(ENDF, ENDF + 6, count=100000)
    except Exception as ex: err = str(ex)
    return mu, struct.unpack('<4I3f3I4I2f4i', bytes(mu.mem_read(SREC, 80))), err
mu, R_, err = run_slutt2()
check('treff-kalleren 0x7b73d0 -> posten har vtabellen til objektet (0xca1234) og kulas alder (77)', err is None and R_[2] == 0x7b73d0 and R_[16] == 0xca1234 and R_[17] == 77, err or str(R_))

def run_krasj(readable=True, prev=True):
    mu = world(); h = Heap(mu); setup(mu, h)
    W = LOG
    suef = h.fn('mov eax, dword ptr [esp+4]\nmov dword ptr [%#x], eax\nmov eax, %#x\nret 4' % (W + 0x5000, 0x77777777 if prev else 0))
    ibrp = h.fn('mov eax, %d\nret 8' % (0 if readable else 1))
    gpa = h.fn('mov eax, dword ptr [esp+8]\ncmp byte ptr [eax], 0x53\nje g_s\nmov eax, %#x\nret 8\ng_s:\nmov eax, %#x\nret 8' % (ibrp, suef))
    gmh = h.fn('mov eax, 0x1234\nret 4')
    mu.mem_write(GMH, struct.pack('<I', gmh)); mu.mem_write(GPA, struct.pack('<I', gpa))
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<I', STOP)); mu.reg_write(UC_X86_REG_ESP, sp); err = None
    try: mu.emu_start(KL['kinst'], STOP, count=100000)
    except Exception as ex: err = str(ex)
    inst = rdu(mu, W + 0x5000)
    # simulert unntak: EXCEPTION_POINTERS -> record + context
    prevf = h.fn('mov dword ptr [%#x], 1\nmov eax, 1\nret 4' % (W + 0x5004))
    mu.mem_write(G_PREVF, struct.pack('<I', prevf if prev else 0))
    stk = h.alloc(0x400, bytes(range(256)) * 4)
    rec = h.alloc(0x50, struct.pack('<5I', 0xc0000005, 0, 0, 0xdeadbeef, 2) + struct.pack('<2I', 0, 0x1c))
    ctx = h.alloc(0x2cc); mu.mem_write(ctx + 0xb8, struct.pack('<I', 0x7b1234)); mu.mem_write(ctx + 0xc4, struct.pack('<I', stk)); mu.mem_write(ctx + 0xb0, struct.pack('<I', 0xaaaa))
    ep = h.alloc(8, struct.pack('<2I', rec, ctx))
    mu.mem_write(sp, struct.pack('<II', STOP, ep)); mu.reg_write(UC_X86_REG_ESP, sp)
    for r_, v in ((UC_X86_REG_EBX, 0x1111), (UC_X86_REG_ESI, 0x2222), (UC_X86_REG_EDI, 0x3333), (UC_X86_REG_EBP, 0x4444)): mu.reg_write(r_, v)
    try: mu.emu_start(KL['krasj'], STOP, count=200000)
    except Exception as ex: err = (err or '') + str(ex)
    regs = [mu.reg_read(r_) for r_ in (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_EAX)]
    return mu, inst, err, regs, sp, stk
mu, inst, err, regs, sp, stk = run_krasj()
K_ = struct.unpack('<16I', bytes(mu.mem_read(KBUF, 64)))
check('krasjloggeren: filteret settes (SetUnhandledExceptionFilter(krasj)); ved unntak skrives KRSJ, kode, adresse, eip/esp/eax og 64 dword stakk, så kalles forrige filter og dets svar returneres',
      err is None and inst == KL['krasj'] and K_[0] == 0x4a53524b and K_[1] == 0xc0000005 and K_[2] == 0xdeadbeef and K_[3] == 0 and K_[4] == 0x1c and K_[5] == 0x7b1234 and K_[6] == stk and K_[8] == 0xaaaa
      and bytes(mu.mem_read(KBUF + 64, 256)) == bytes(range(256)) and calls(mu)[9] == 1 and calls(mu)[10] == 1 and rdu(mu, LOG + 0x5004) == 1 and regs[:5] == [0x1111, 0x2222, 0x3333, 0x4444, sp + 8] and regs[5] == 1, err or str(K_))
mu, inst, err, regs, sp, stk = run_krasj(readable=False, prev=False)
check('krasjloggeren: uleselig stakk -> hoppes over; uten forrige filter returneres 0 (EXCEPTION_CONTINUE_SEARCH)', err is None and not any(mu.mem_read(KBUF + 64, 256)) and regs[5] == 0 and regs[4] == sp + 8)

def run_fjern(ours=True):
    mu = world(); h = Heap(mu); setup(mu, h)
    o = h.alloc(0x240); mu.mem_write(o + 0x58, struct.pack('<3f', 5.0, 6.0, 7.0)); mu.mem_write(o + 8, struct.pack('<I', 0x82000))
    if ours: mu.mem_write(SL_M + 12, struct.pack('<I', o)); mu.mem_write(SL_AGE + 12, struct.pack('<I', 123))
    mu.mem_write(VTORIG, b'\xf4')                          # stopp der originalen starter
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<3I', 0x7b9321, 0, 0)); mu.reg_write(UC_X86_REG_ESP, sp); mu.reg_write(UC_X86_REG_ECX, o)
    for r_, v in ((UC_X86_REG_EBX, 0x1111), (UC_X86_REG_ESI, 0x2222), (UC_X86_REG_EDI, 0x3333), (UC_X86_REG_EBP, 0x4444)): mu.reg_write(r_, v)
    vt = rdu(mu, VTE); err = None
    try: mu.emu_start(vt, VTORIG, count=100000)
    except Exception as ex: err = str(ex)
    regs = [mu.reg_read(r_) for r_ in (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EIP)]
    return mu, o, err, regs, sp, struct.unpack('<4I3f13I', bytes(mu.mem_read(SREC, 80)))
mu, o, err, regs, sp, R_ = run_fjern(True)
check('fjern fra verden for vår kule -> FJRN-post (kule, posisjon, alder 123) og videre til 0x7b0f40 med urørte registre/stakk', err is None and calls(mu)[10] == 1
      and R_[0] == 0x4e524a46 and R_[2] == 0x7b9321 and R_[3] == o and R_[4:7] == (5.0, 6.0, 7.0) and R_[17] == 123 and regs[:6] == [0x1111, 0x2222, 0x3333, 0x4444, sp, o] and regs[6] == VTORIG, err or str(R_[:18]))
mu, o, err, regs, sp, R_ = run_fjern(False)
check('fjern fra verden for andre objekter -> ingen post, rett videre', err is None and calls(mu)[10] == 0 and regs[6] == VTORIG and regs[:6] == [0x1111, 0x2222, 0x3333, 0x4444, sp, o])

def run_vekk():
    r = run_seq(times=SEQ, keys_seq=KS); mu = r['mu']; o = LOG + 0x1000
    mu.mem_write(o + 0x58, struct.pack('<3f', 2400.0, 2600.0, -100.0)); mu.mem_write(o + 8, struct.pack('<I', 0x82000))
    n0 = calls(mu)[10]
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, r['boat'])); mu.reg_write(UC_X86_REG_ESP, sp); err = None
    try: mu.emu_start(L['ktick'], STOP, count=600000)
    except Exception as ex: err = str(ex)
    return mu, o, err, calls(mu)[10] - n0
mu, o, err, nw = run_vekk(); R_ = struct.unpack('<4I', bytes(mu.mem_read(SREC, 16)))
check('kula er fjernet (flagg-bit 0 av) -> VEKK-post, plassen slippes, ingen effekt', err is None and nw >= 1 and R_[0] == 0x4b4b4556 and R_[3] == o and rdu(mu, SL_M) == 0, err or str(R_))

def run_deakt(reason, ours=True):
    mu = world(); h = Heap(mu); setup(mu, h)
    o = h.alloc(0x240); mu.mem_write(o + 0x58, struct.pack('<3f', 5.0, 6.0, 7.0)); mu.mem_write(o + 8, struct.pack('<I', 0x83007))
    if ours: mu.mem_write(SL_M + 8, struct.pack('<I', o))
    mu.mem_write(VT2ORIG, b'\xf4')
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<2I', STOP, reason)); mu.reg_write(UC_X86_REG_ESP, sp); mu.reg_write(UC_X86_REG_ECX, o)
    for r_, v in ((UC_X86_REG_EBX, 0x1111), (UC_X86_REG_ESI, 0x2222), (UC_X86_REG_EDI, 0x3333), (UC_X86_REG_EBP, 0x4444)): mu.reg_write(r_, v)
    err = None
    try: mu.emu_start(rdu(mu, VTE2), VT2ORIG if reason == 2 or not ours else STOP, count=100000)
    except Exception as ex: err = str(ex)
    eip = mu.reg_read(UC_X86_REG_EIP)
    regs = [mu.reg_read(r_) for r_ in (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_EAX)]
    return mu, o, err, eip, regs, sp
mu, o, err, eip, regs, sp = run_deakt(1)
check('deaktiver(1) for vår kule -> beholdes (retur 0, ret 4), merkes i SL_KM, siste posisjon lagres, BEHO logges', err is None and eip == STOP and regs[4] == sp + 8 and regs[5] == 0
      and regs[:4] == [0x1111, 0x2222, 0x3333, 0x4444] and rdu(mu, SL_KM + 8) == o and rdf(mu, SL_LZ + 8) == 7.0 and rdu(mu, G_NKEEP) == 1 and bytes(mu.mem_read(SREC, 4)) == b'BEHO', err or str((hex(eip), regs)))
mu, o, err, eip, regs, sp = run_deakt(2); check('deaktiver(2) for vår kule -> originalen (0x7b0820)', eip == VT2ORIG and rdu(mu, SL_KM + 8) == 0)
mu, o, err, eip, regs, sp = run_deakt(1, ours=False); check('deaktiver(1) for andre objekter -> originalen', eip == VT2ORIG and rdu(mu, G_NKEEP) == 0)
def run_keep(moved, age=10, alive=True):
    mu = world(); h = Heap(mu); setup(mu, h)
    upd = h.fn('inc dword ptr [%#x]\nmov dword ptr [%#x], ecx\nxor eax, eax\nret' % (LOG + 0x5100, LOG + 0x5104))
    rem = h.fn('inc dword ptr [%#x]\nmov eax, dword ptr [esp+4]\nmov dword ptr [%#x], eax\nmov eax, dword ptr [esp+8]\nmov dword ptr [%#x], eax\nret 8' % (LOG + 0x5110, LOG + 0x5114, LOG + 0x5118))
    vt = h.alloc(0x100, b''.join(struct.pack('<I', {0x20: upd, 0x90: rem}.get(x, 0)) for x in range(0, 0x100, 4)))
    o = h.alloc(0x240, struct.pack('<III', vt, 2, 0x83007 if alive else 0x82000)); mu.mem_write(o + 0x58, struct.pack('<3f', 5.0, 6.0, 7.0))
    mu.mem_write(SL_M + 4, struct.pack('<I', o)); mu.mem_write(SL_KM + 4, struct.pack('<I', o)); mu.mem_write(SL_AGE + 4, struct.pack('<I', age))
    mu.mem_write(SL_LX + 4, struct.pack('<f', 5.0 if not moved else 4.0)); mu.mem_write(SL_LY + 4, struct.pack('<f', 6.0)); mu.mem_write(SL_LZ + 4, struct.pack('<f', 7.0))
    mu.reg_write(UC_X86_REG_EBX, o); mu.reg_write(UC_X86_REG_EDI, 1)
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<I', STOP)); mu.reg_write(UC_X86_REG_ESP, sp); err = None
    try: mu.emu_start(KEEPC, STOP, count=10000)
    except Exception as ex: err = str(ex)
    return mu, o, err
mu, o, err = run_keep(False); check('beholdt kule står stille -> egen oppdatering vt+0x20 én gang (ecx = kula)', err is None and rdu(mu, LOG + 0x5100) == 1 and rdu(mu, LOG + 0x5104) == o and rdu(mu, G_NTICK) == 1, err or '')
mu, o, err = run_keep(True); check('beholdt kule beveger seg (motoren oppdaterer den) -> ingen ekstra oppdatering, ny posisjon lagres', err is None and rdu(mu, LOG + 0x5100) == 0 and rdf(mu, SL_LX + 4) == 5.0)
mu, o, err = run_keep(False, alive=False); check('beholdt kule er fjernet (bit 0 av) -> ingen oppdatering', err is None and rdu(mu, LOG + 0x5100) == 0)
mu, o, err = run_keep(False, age=MAXAGE - 2); check('beholdt kule ved maks alder -> fjernes med vt+0x90(1, 0), merket slettes', err is None and rdu(mu, LOG + 0x5110) == 1 and rdu(mu, LOG + 0x5114) == 1 and rdu(mu, LOG + 0x5118) == 0 and rdu(mu, SL_KM + 4) == 0)
def run_spor(track, trn):
    mu = world(); h = Heap(mu); boat, hero, sector, pose = setup(mu, h)
    obj = h.alloc(0x240, struct.pack('<II', LOG + 0x1100, 2) + bytes(range(256)) * 2); mu.mem_write(G_TRACK, struct.pack('<II', obj if track else 0, trn))
    sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, boat)); mu.reg_write(UC_X86_REG_ESP, sp); err = None
    try: mu.emu_start(L['ktick'], STOP, count=300000)
    except Exception as ex: err = str(ex)
    return mu, obj, err
mu, obj, err = run_spor(True, 0)
check('spor: en frame -> hode + 0x240 byte skrives, referansen holdes', err is None and calls(mu)[10] == 2 and rdu(mu, G_TRN) == 1 and rdu(mu, G_TRACK) == obj, err or '')
mu, obj, err = run_spor(True, TRFRAMES - 1); check('spor: siste frame -> referansen slippes', err is None and rdu(mu, G_TRACK) == 0 and rdu(mu, obj + 4) == 1)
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

# ---- sjøslag: hele fiendelogikken i lukket sløyfe (ekte exe-kode, fysikk og kulebane simulert i Python) ----
class Slag:
    """2x1 sektorer (A vest, B øst). Skip og kuler lever i sektorkoordinater; global x = sektor*5120 + x."""
    def __init__(s, spiller, fiende, yaw_s=0.0, yaw_f=0.0, land=None, kin=False, hp=1000):
        s.mu = mu = Uc(UC_ARCH_X86, UC_MODE_32); p = pefile.PE(data=bytes(new))
        mu.mem_map(IB, (p.OPTIONAL_HEADER.SizeOfImage + 0xfff) & ~0xfff)
        for q in p.sections: mu.mem_write(IB + q.VirtualAddress, q.get_data()[:q.SizeOfRawData])
        for b, n in ((STOP, 0x1000), (HEAP, 0x2000000), (STACK, 0x100000)): mu.mem_map(b, n, UC_PROT_ALL)
        mu.mem_write(STOP, b'\xf4'); s.h = h = Heap(mu); s.t = 100000; s.kuler = {}; s.fxl = []; s.launch = []; s.skudd_fra = []; s.sethp = 0
        w = lambda a, *v: mu.mem_write(a, struct.pack('<%dI' % len(v), *[x & 0xffffffff for x in v]))
        s.w = w; s.T = h.alloc(16); s.arg = h.alloc(64); s.pool = h.alloc(0x240 * 64); s.pn = 0
        s.hook = {}
        def native(nret, cb):
            a = h.alloc(16, b'\x90' + (b'\xc2' + struct.pack('<H', nret) if nret else b'\xc3')); s.hook[a] = cb; return a
        S = lambda i: struct.unpack('<I', mu.mem_read(mu.reg_read(UC_X86_REG_ESP) + 4 + 4 * i, 4))[0]
        ecx = lambda: mu.reg_read(UC_X86_REG_ECX); ret = lambda v: mu.reg_write(UC_X86_REG_EAX, v & 0xffffffff)
        fl = lambda a, n: struct.unpack('<%df' % n, mu.mem_read(a, 4 * n))
        s.fl = fl
        ids = {}
        def look():
            n = cstr(mu, S(0)).decode('latin1')
            if n == 'RC_CANNONBALL' and not getattr(s, 'kuleid', 0): ret(0); return   # 25: uten pakka er kanonene gratis (gamle tester)
            if n == 'RC_CREW': ret(getattr(s, 'crewid', 0)); return   # 29: uten pakka trengs ikke mannskap (gamle tester)
            if n == 'RC_CANNONBALL': ret(s.kuleid); return
            ids.setdefault(n, 100 + len(ids)); ret(ids[n])
        s.ids = ids
        def alloc(): s.pn += 1; a = s.pool + 0x240 * (s.pn % 64); mu.mem_write(a, b'\0' * 0x240); ret(a)
        def ctor(): w(ecx(), s.mvt, 1, 0x83007); ret(ecx())
        def launch():
            m, idn, own, sek, mat = ecx(), S(0), S(1), S(2), S(3); M = fl(mat, 16); mv = h.alloc(0x100) if m not in s.kuler else s.kuler[m]['mv']
            w(m + 0xa0, mv); w(m + 0x24, sek); mu.mem_write(m + 0x58, struct.pack('<3f', *M[12:15]))
            v = rdf(mu, OVRCELL) / 2.54; s.kuler[m] = dict(v=[M[4] * v, M[5] * v, M[6] * v], mv=mv, own=own, liv=True); s.launch.append((s.t, own, s.glob(sek, M[12:15]), M[4:7], sek))
        def eff():
            s.fxl.append((s.t, S(0), s.glob(ecx(), fl(S(1) + 48, 3)), S(3)))
            if not S(3): return ret(0)
            assert [S(i) for i in (2, 4, 5, 6, 7, 8)] == [0, 1, 0, 1, 0xffffffff, 0], 'festeparametre'
            o = h.alloc(0x130); w(o, s.fvt, 1, 0x83007); w(o + 0xd0, S(3)); mu.mem_write(o + 0xdc, struct.pack('<16f', *[float(i % 5 == 0) for i in range(16)])); s.fest[o] = dict(id=S(0), b=S(3), t=s.t, liv=True); ret(o)
        s.fest = {}
        def frem(): assert (S(0), S(1)) == (0, 0); s.fest[ecx()]['liv'] = False; w(ecx() + 8, 0x82006)
        def fslipp(): s.fest[ecx()]['fri'] = True
        def mrel(): pass
        def sethp(): s.sethp += 1; w(ecx() + 0x1c4, S(0))
        s.fvt = h.alloc(0x100); w(s.fvt + 8, native(4, fslipp)); w(s.fvt + 0x90, native(8, frem)); s.mvt = h.alloc(0x100); w(s.mvt + 8, native(4, mrel)); w(s.mvt + 0x20, native(0, lambda: None)); s.fjernet = []
        def mfjern(): s.fjernet.append(ecx()); w(ecx() + 8, rdu(mu, ecx() + 8) & ~1 | 0x10)
        w(s.mvt + 0x90, native(8, mfjern))
        for cell, n, cb in ((GTC, 0, lambda: ret(s.t)), (GAKS, 4, lambda: ret(s.tast.get(S(0), 0))), (GMH, 4, lambda: ret(0)), (GPA, 8, lambda: ret(0)), (CREATE, 28, lambda: ret(0x44)), (WRITE, 20, lambda: s.logg(S(1), S(2)))):
            w(cell, native(n, cb))
        for a, n, cb in ((LOOKUP, 0, look), (ALLOC, 0, alloc), (CTOR, 0, ctor), (LAUNCH, 20, launch), (EFFECT, 0x24, eff), (LYD, 0, lambda: None)):
            f = native(n, cb); mu.mem_write(a, b'\xe9' + struct.pack('<i', f - (a + 5)))
        s.laget = []
        def lag():
            n_ = ecx(); s.laget.append((n_, cstr(mu, S(0)), fl(mu.reg_read(UC_X86_REG_ESP) + 8, 3), [S(i) for i in (4, 5, 6, 7)]))
            o = h.alloc(0x400); w(o, s.mvt, 1, 0xf027); w(o + 0x24, n_)
            if cstr(mu, S(0)) == b'RC_SHIP_VENDOR': w(o + 0xc, ids.setdefault('RC_SHIP_VENDOR', 100 + len(ids)))
            elif getattr(s, 'klasseid', 0): n__ = cstr(mu, S(0)).decode('latin1'); w(o + 0xc, ids.setdefault(n__, 100 + len(ids)))
            ret(o)
        f_ = native(0x20, lag); mu.mem_write(0x59b250, b'\xe9' + struct.pack('<i', f_ - (0x59b250 + 5)))
        s.avstig = []
        def avst_(): s.avstig.append((s.t, ecx())); w(ecx() + 0x140, 0)
        f_ = native(0, avst_); mu.mem_write(0x52c7c0, b'\xe9' + struct.pack('<i', f_ - (0x52c7c0 + 5)))   # runde 21: spillerens avstigning (tas opp)
        f2_ = h.alloc(16, b'\x5e\xc3')   # 29b: tvangav (forbi kant-sperra) hopper inn i 0x52c7c6 med esi = helten pushet: pop esi; ret
        def tvang_(*_): s.avstig.append((s.t, mu.reg_read(UC_X86_REG_ESI), 'tvang')); w(mu.reg_read(UC_X86_REG_ESI) + 0x140, 0)
        mu.hook_add(4, tvang_, None, f2_, f2_); mu.mem_write(0x52c7c6, b'\xe9' + struct.pack('<i', f2_ - (0x52c7c6 + 5)))
        s.butikk = []
        def lagbutikk(): s.butikk.append(('lag', S(0), S(1), S(2), S(3))); w(S(0) + 0x198, h.alloc(0x264))
        def vare(): s.butikk.append(('vare', S(0), cstr(mu, S(1)).decode(), S(2), S(3)))
        def apne(): s.butikk.append(('apne', S(0), S(1)))
        def samtale(): s.butikk.append(('samtale', S(0), S(1)))
        def pris(): s.butikk.append(('pris', mu.reg_read(UC_X86_REG_ECX), S(0)))
        for a_, n_, cb_ in ((0x8af360, 16, lagbutikk), (0x8b5bf0, 16, vare), (0x8af530, 8, apne), (0x8b26e0, 8, samtale), (0x85fa50, 12, lambda: s.butikk.append(('dialog', S(0), S(1), S(2)))), (0x53f940, 4, pris)):
            f_ = native(n_, cb_); mu.mem_write(a_, b'\xe9' + struct.pack('<i', f_ - (a_ + 5)))
        s.tin = []
        f_ = native(4, lambda: s.tin.append((s.t, ecx(), S(0)))); mu.mem_write(0x7079c0, b'\xe9' + struct.pack('<i', f_ - (0x7079c0 + 5)))   # 21b: tining av båten (tas opp)
        s.tast = {}; s.poster = []; s.lager = {}; s.modeller = {}; s.mliste = h.alloc(100 * 64); s.mn = 0; s.mfeil = 0; w(0xd6eff4, s.mliste, 0)
        def skrivliste():
            for i_, (id_, m_) in enumerate(s.modeller.items()): w(s.mliste + 100 * i_, id_, 4); mu.mem_write(s.mliste + 100 * i_ + 8, m_['mat'])
            w(0xd6eff8, len(s.modeller))
        def modny():
            assert (S(0), S(3), S(4)) == (4, 0, 0); s.modeller[s.mn] = dict(sti=cstr(mu, S(1)).decode(), mat=bytes(mu.mem_read(S(2), 64)), b=None); s.mn += 1; skrivliste(); ret(s.mn - 1)
        def modplass():
            k_ = list(s.modeller).index(S(0)); s.modeller[S(0)]['mat'] = bytes(mu.mem_read(s.mliste + 100 * k_ + 8, 64)); ret(0)
        def modbilde():
            if S(0) not in s.modeller: s.mfeil += 1; return
            s.modeller[S(0)]['b'] = fl(mu.reg_read(UC_X86_REG_ESP) + 8, 1)[0]
        def modfjern(): s.modeller.pop(S(0)); skrivliste(); ret(0)
        for a, cb in ((0x4591d0, modny), (0x453030, modplass), (0x451f30, modbilde), (0x4521c0, modfjern)):
            f = native(0, cb); mu.mem_write(a, b'\xe9' + struct.pack('<i', f - (a + 5)))
        def hentattr():
            v = s.lager.get(ecx(), {}).get(cstr(mu, S(0)))
            if v is None: return ret(0)
            a_ = h.alloc(48); mu.mem_write(a_ + 1, struct.pack('<I', 2)); mu.mem_write(a_ + 9, struct.pack('<I', len(v))); mu.mem_write(a_ + 13, v + b'\0'); w(S(1), a_); s.str_ = getattr(s, 'str_', 0) + 1; ret(1)
        def settattr(): s.lager.setdefault(ecx(), {})[cstr(mu, S(0))] = cstr(mu, S(1)); ret(0)
        def strfri():
            if rdu(mu, ecx()): s.str_ -= 1
        for a, n, cb in ((0x6222b0, 8, hentattr), (0x6234d0, 8, settattr), (0x401310, 0, strfri)):
            f = native(n, cb); mu.mem_write(a, b'\xe9' + struct.pack('<i', f - (a + 5)))
        # sektorer
        s.sek = [h.alloc(0x700), h.alloc(0x700)]
        for i, q in enumerate(s.sek):
            hm = bytearray(struct.pack('<H', 0x1000 - 3584) * (513 * 513))
            if land:
                for iy in range(513):
                    for ix in range(513):
                        if land(i * 5120 + ix * 10, iy * 10): struct.pack_into('<H', hm, 2 * (iy * 513 + ix), 0x1000 + 400)
            w(q + 0x310, i * 5120, 0); w(q + 0x88, 513); w(q + 0x90, h.alloc(len(hm), bytes(hm))); mu.mem_write(q + 0x254, struct.pack('<2i2f', 5120, 5120, 5120.0, 5120.0))
        w(s.sek[1] + 0x290, s.sek[0]); w(s.sek[0] + 0x294, s.sek[1])
        s.byact = {}
        nshapes = native(0, lambda: ret(163)); s.kin = kin
        def gp(): b = s.byact[ecx()]; mu.mem_write(S(0), struct.pack('<12f', *s.pose(b))); ret(S(0))
        def gv(): b = s.byact[ecx()]; mu.mem_write(S(0), struct.pack('<3f', *b['v'])); ret(S(0))
        def gw(): b = s.byact[ecx()]; mu.mem_write(S(0), struct.pack('<3f', *b['w'])); ret(S(0))
        def sv(): b = s.byact[ecx()]; b['v'] = list(fl(S(0), 3)); b['satt'] = b.get('satt', 0) + 1
        def sw(): b = s.byact[ecx()]; b['w'] = list(fl(S(0), 3))
        vt = h.alloc(0x200, struct.pack('<I', 0xdeadbeef) * 128)
        for o_, n, cb in ((0x24, 4, gp), (0xe8, 4, gv), (0xec, 4, gw), (0xe0, 4, sv), (0xe4, 4, sw), (0x16c, 4, lambda: ret(int(s.kin)))): w(vt + o_, native(n, cb))
        w(vt + 0x4c, nshapes)
        def skip(gx, y, yaw):
            act = h.alloc(16); w(act, vt); wr = h.alloc(16); w(wr, act); arr = h.alloc(16); w(arr, wr); ph = h.alloc(0x100); w(ph + 0x4c, arr, arr + 4)
            b = h.alloc(0x400); w(b, s.mvt, 1, 0xf027); w(b + 0x9c, ph); w(b + 0x178, act)
            d = dict(p=b, x=gx, y=y, z=-126.0, yaw=yaw, v=[0, 0, 0], w=[0, 0, 0], roll=0.0); s.byact[act] = d; s.sync(d); return d
        s.S = skip(*spiller, yaw_s); s.F = skip(*fiende, yaw_f)
        s.hero = h.alloc(0x1600); s.sm = h.alloc(0x400); w(s.hero + HELT_SM, s.sm); w(HERO_PTR, s.hero); w(s.hero + 0x140, s.S['p']); w(s.hero + 0x1c4, hp, hp)
        w(0xd6d968, 0)
        w(CDATA + CS['dfi'], 1, 0, 3, 30, 1000, 1600)        # runde 16: ingen nye fiender og ingen fjerning i de gamle prøvene
        def hk(mu_, addr, size, ud):
            cb = s.hook.get(addr)
            if cb: cb()
        from unicorn import UC_HOOK_CODE
        lo = min(s.hook); hi = max(s.hook); mu.hook_add(UC_HOOK_CODE, hk, None, lo, hi + 1)
    def logg(s, buf, n):
        if n == 80: s.poster.append((s.t, bytes(s.mu.mem_read(buf, 80))))
        s.mu.reg_write(UC_X86_REG_EAX, 1)
    def glob(s, sek, p): return (p[0] + (5120 if sek == s.sek[1] else 0), p[1], p[2])
    def sync(s, d):
        i = 1 if d['x'] >= 5120 else 0; d['sek'] = i; s.w(d['p'] + 0x24, s.sek[i])
        m = s.pose(d); s.mu.mem_write(d['p'] + 0x28, struct.pack('<16f', m[0], m[3], m[6], 0, m[1], m[4], m[7], 0, m[2], m[5], m[8], 0, m[9], m[10], m[11], 1))
    def pose(s, d):
        c, n = math.cos(d['yaw']), math.sin(d['yaw']); tx, ty = d.get('tx', 0.0), d.get('ty', 0.0); a = math.hypot(tx, ty)
        R = ((c, -n, 0), (n, c, 0), (0, 0, 1))
        if a > 1e-9:                                  # rotasjon a om verdensaksen (tx, ty, 0)
            kx, ky = tx / a, ty / a; C, S_ = math.cos(a), math.sin(a); Q = ((C + kx * kx * (1 - C), kx * ky * (1 - C), ky * S_), (kx * ky * (1 - C), C + ky * ky * (1 - C), -kx * S_), (-ky * S_, kx * S_, C))
            R = tuple(tuple(sum(Q[i][k] * R[k][j] for k in range(3)) for j in range(3)) for i in range(3))
        return R[0] + R[1] + R[2] + (d['x'] - 5120 * d['sek'], d['y'], d['z'])
    def senter(s, d, k=125): return (d['x'] - math.sin(d['yaw']) * k, d['y'] + math.cos(d['yaw']) * k)
    def avst(s): a, b = s.senter(s.S), s.senter(s.F); return math.hypot(a[0] - b[0], a[1] - b[1])
    def tikk(s, d):
        mu = s.mu; sp = STACK + 0x80000; mu.mem_write(sp, struct.pack('<II', STOP, d['p'])); mu.reg_write(UC_X86_REG_ESP, sp)
        for r_, v in ((UC_X86_REG_EBX, 0x1111), (UC_X86_REG_ESI, 0x2222), (UC_X86_REG_EDI, 0x3333), (UC_X86_REG_EBP, 0x4444)): mu.reg_write(r_, v)
        try: mu.emu_start(L['ktick'], STOP, count=3000000)
        except Exception: print('KRASJ eip %#x esp %#x' % (mu.reg_read(UC_X86_REG_EIP), mu.reg_read(UC_X86_REG_ESP)), [hex(struct.unpack('<I', mu.mem_read(mu.reg_read(UC_X86_REG_ESP) + 4 * i, 4))[0]) for i in range(6)]); raise
        assert [mu.reg_read(r_) for r_ in (UC_X86_REG_EBX, UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP)] == [0x1111, 0x2222, 0x3333, 0x4444, sp + 4], 'registre'
    def steg(s, dt=0.032):
        s.t += int(dt * 1000)
        s.tikk(s.F); s.tikk(s.S)
        for d in (s.S, s.F):
            d['x'] += d['v'][0] * dt; d['y'] += d['v'][1] * dt; d['z'] += d['v'][2] * dt; d['yaw'] += d['w'][2] * dt; d['tx'] = d.get('tx', 0.0) + d['w'][0] * dt; d['ty'] = d.get('ty', 0.0) + d['w'][1] * dt; s.sync(d)
        for m, k in list(s.kuler.items()):
            if rdu(s.mu, m + 0x1d0) > rdu(s.mu, m + 0x1d4) > 0: del s.kuler[m]; continue
            x, y, z = s.fl(m + 0x58, 3); sek = 1 if rdu(s.mu, m + 0x24) == s.sek[1] else 0
            k['v'][2] -= 98.0 * dt; x += k['v'][0] * dt; y += k['v'][1] * dt; z += k['v'][2] * dt
            if x < 0 and sek: x += 5120; sek = 0
            elif x >= 5120 and not sek: x -= 5120; sek = 1
            s.w(m + 0x24, s.sek[sek]); s.mu.mem_write(m + 0x58, struct.pack('<3f', x, y, z))
    def fienden(s):
        r = bytes(s.mu.mem_read(CDATA + EOFF, 112)); return dict(boat=struct.unpack('<I', r[:4])[0], hp=struct.unpack('<f', r[4:8])[0], dead=struct.unpack('<I', r[8:12])[0], state=struct.unpack('<i', r[ESTATE:ESTATE + 4])[0])
    def antall(s, tag): return sum(1 for t, r in s.poster if r[:4] == tag)
EOFF = CDATA_E - CDATA; ESTATE = E_STATE
def kjor(sl, sek, hver=None, dt=0.032):
    spor = []
    for i in range(int(sek / dt)):
        if hver: hver(sl, i * dt)
        sl.steg(dt); spor.append((i * dt, sl.F['x'], sl.F['y'], sl.F['yaw'], sl.avst(), sl.fienden()['state'], sl.fienden()['hp']))
    return spor
def tegn(spor, sl): return 'avstand start %.0f slutt %.0f, tilstander %s, salver %d, treff på deg %d, helse %d' % (spor[0][4], spor[-1][4], sorted({q[5] for q in spor}), sl.antall(b'FSKY'), sl.antall(b'FPTR'), rdu(sl.mu, sl.hero + 0x1c4))
if '--sim' in sys.argv or True:
    # 1. nettopp Rancors test: spilleren i B (x 140), fienden i A (x 5119)
    sl = Slag((5120 + 140, 2766), (5119, 3400), 0.0, math.radians(20)); sp = kjor(sl, 60)
    fs = [q for q in sl.launch if q[1] == 0]; F0 = [q for q in fs]
    check('sektorgrense (som testen 08:50): fienden seiler, skyter og treffer skipet ditt; helsa går ned', sl.antall(b'FSKY') >= 2 and sl.antall(b'FPTR') >= 2 and rdu(sl.mu, sl.hero + 0x1c4) < 1000 and max(abs(q[1] - 5119) + abs(q[2] - 3400) for q in sp) > 300, tegn(sp, sl))
    # 2. jage -> sirkle over sektorgrensen
    sl = Slag((6500, 2500), (4300, 2500), 0.0, 0.0); sp = kjor(sl, 150); d = [q[4] for q in sp]
    check('jage: fra 2200 unna seiler den inn over sektorgrensen, og sirkler så 400-1300 unna', {1, 2} <= {q[5] for q in sp} and all(330 < x < 1500 for x in d[-1800:]) and max(q[1] for q in sp) > 5120, tegn(sp, sl) + ', siste minutt %.0f-%.0f' % (min(d[-1800:]), max(d[-1800:])))
    check('sirkling: skyter bredsider jevnlig og treffer noe, ikke alt', sl.antall(b'FSKY') >= 6 and 0.15 < sl.antall(b'FPTR') / max(1, len([q for q in sl.launch if q[1] == 0])) < 0.98, '%d kuler, %d treff' % (len(sl.launch), sl.antall(b'FPTR')))
    fart = max(math.hypot(sp[i + 30][1] - sp[i][1], sp[i + 30][2] - sp[i][2]) / (30 * 0.032) for i in range(0, len(sp) - 31, 10)); sving = max(abs(sp[i + 1][3] - sp[i][3]) / 0.032 for i in range(len(sp) - 1))
    check('fart og sving holder seg i ro', fart < 125 and sving < 0.29, 'toppfart %.0f, sving %.2f rad/s' % (fart, sving))
    # 3. spilleren seiler
    def seil(q, t): q.S['v'] = [-math.sin(q.S['yaw']) * 80, math.cos(q.S['yaw']) * 80, 0]; q.S['w'] = [0, 0, 0.05]
    sl = Slag((3000, 1500), (4300, 2500)); sp = kjor(sl, 120, seil)
    check('spilleren seiler i 80: fienden henger med og treffer (forhold)', sl.antall(b'FSKY') >= 6 and sl.antall(b'FPTR') >= 4 and sp[-1][4] < 1900, tegn(sp, sl) + ', %d kuler' % len(sl.launch))
    def rett(q, t): q.S['v'] = [0, 100, 0]; q.S['w'] = [0, 0, 0]
    sl = Slag((3000, 200), (3900, 300)); sp = kjor(sl, 45, rett)
    check('spilleren seiler rett fram i 100: fienden får av flere bredsider på veien', sl.antall(b'FSKY') >= 3 and sl.antall(b'FPTR') >= 1, tegn(sp, sl) + ', %d kuler' % len(sl.launch))
    # 4. spillerens kanoner mot fienden på andre siden av sektorgrensen, til den synker
    def lad(q, t): q.tast = {2: 0x8000} if int(t * 4) % 2 == 0 else {}
    sl = Slag((4950, 2500), (5350, 2500), 0.0, 0.0); sl.w(CDATA + 0, 0)
    def fast(q, t):
        lad(q, t); f = q.F; f['x'], f['y'], f['yaw'], f['v'][0], f['v'][1], f['w'] = 5350, 2500, 0.0, 0, 0, [0, 0, 0]
        if q.fienden()['dead']: f['x'] = 5350
        q.mu.mem_write(G_ELEV, struct.pack('<f', 2.0))
    sp = kjor(sl, 45, fast); eg = [q for q in sl.launch if q[1] != 0]
    check('dine kuler over sektorgrensen treffer fienden: HP 100 -> 0, SENK', sl.antall(b'FTRF') == 10 and sl.antall(b'SENK') == 1 and sl.fienden()['dead'] == 1, '%d kuler, %d treff' % (len(eg), sl.antall(b'FTRF')))
    tr = [struct.unpack('<3f', r[16:28]) for t, r in sl.poster if r[:4] == b'FTRF']; FX3 = [q for q in sl.fxl if q[1] in (sl.ids.get('FX_RC_KANON_LAND'), sl.ids.get('FX_RC_SKIP_TREFF'))]
    check('treffeffekten kommer på fiendeskipet (før: i feil sektor, 5120 unna)', sum(5200 < q[2][0] < 5500 for q in FX3) >= 10 and all(4780 < q[2][0] < 5500 for q in FX3), str(sorted(round(q[2][0]) for q in FX3)))
    check('munningen til dine skudd ligger ved skipet ditt i riktig sektor', all(abs(q[2][0] - 4950) < 80 for q in eg), str([round(q[2][0]) for q in eg[:3]]))
    n = sl.antall(b'FSKY'); sp = kjor(sl, 30); check('senket: synker over 300 enheter og skyter ikke', sl.F['z'] < -430 and sl.antall(b'FSKY') == n, 'z %.0f' % sl.F['z'])
    # runde 3: skadelag, brann, røyk
    navn = {v: k_ for k_, v in sl.ids.items()}; F_ = [(navn[f['id']], f) for f in sl.fest.values() if f['b'] == sl.F['p']]
    ska = [(n_, f) for n_, f in F_ if 'SKADE' in n_]; ant = lambda t: sum(1 for n_, f in F_ if t in n_)
    check('skadelag: festet til fiendeskipet, nivå 1 -> 3 i truffet sone, gammelt lag fjernes', len(ska) >= 3 and all(f['b'] == sl.F['p'] for n_, f in F_) and any(n_.endswith('3') for n_, f in ska)
          and all(sum(f['liv'] for n_, f in ska if n_[:-1] == z) == 1 for z in {n_[:-1] for n_, f in ska}), str([(n_[-2:], f['liv']) for n_, f in ska]))
    check('treff på babord/styrbord side gir soner på den siden kulene kom fra', len({int(n_[-2]) % 2 for n_, f in ska}) == 1, str({n_[-2] for n_, f in ska}))
    check('brann (4) og røyk etter hvert som HP faller, eksplosjon ved senking; brannen slukkes under vann og referansene slippes', ant('BRANN') == 4 and ant('ROYK') == 1 and ant('DOD') == 1
          and all(not f['liv'] and f.get('fri') is None for n_, f in F_ if 'BRANN' in n_ or 'ROYK' in n_), str([(n_, f['liv']) for n_, f in F_ if 'SKADE' not in n_]))
    check('referanser: hver fjernet effekt er sluppet én gang', all(rdu(sl.mu, o) and rdu(sl.mu, o + 4) == (1 if not f['liv'] or 'DOD' in navn[f['id']] else 2) for o, f in sl.fest.items()), str([rdu(sl.mu, o + 4) for o in sl.fest]))
    check('treffeffekten på skipet er RCs treverk', sum(1 for q in sl.fxl if q[1] == sl.ids['FX_RC_SKIP_TREFF']) >= 9)
    ig = lambda: sum(f['liv'] for f in sl.fest.values() if f['b'] == sl.F['p'] and navn[f['id']] not in ('FX_RC_SKIP_DOD', 'FX_RC_LANTERNE_LYS')); n_f = ig(); sl.w(sl.F['p'] + 8, 0xf026); sl.tikk(sl.S); check('skipet fjernes fra verden: skadelagene fjernes', n_f >= 1 and ig() == 0, '%d før' % n_f)
    # høyde og kjøl uten flytefysikk (som loggen 09:45: fienden låst på z -152)
    sl = Slag((3000, 2500), (4900, 2500)); sl.F['z'] = -152.0; sl.F['tx'], sl.F['ty'] = 0.25, -0.2; zz = []
    kjor(sl, 40, lambda q, t: zz.append((t, q.F['z'], math.hypot(q.F.get('tx', 0), q.F.get('ty', 0)))))
    check('skip langt unna (1900) på z -152 og skjevt: opp i samme høyde som ditt skip (-126) på under 5 s, rett kjøl, rolig gynging', all(abs(z + 126) < 4 and k < 0.09 for t, z, k in zz if t > 5) and max(z for t, z, k in zz if t > 10) - min(z for t, z, k in zz if t > 10) > 1, 'z etter 5 s %.1f, siste %.1f, krenging maks %.3f rad' % (next(z for t, z, k in zz if t > 5), zz[-1][1], max(k for t, z, k in zz if t > 5)))
    sl = Slag((3000, 2500), (4900, 2500)); kjor(sl, 40, lambda q, t: q.F.__setitem__('z', q.F['z'] + 0.12)); check('med spillets oppdrift i tillegg (+0,12 per frame): fortsatt riktig høyde', abs(sl.F['z'] + 126) < 6, 'z %.1f' % sl.F['z'])
    # 5. flykte ved lav HP
    sl = Slag((3000, 2500), (3700, 2500)); kjor(sl, 1); sl.mu.mem_write(CDATA + EOFF + 4, struct.pack('<f', 20.0)); sp = kjor(sl, 40)
    check('HP 20 %: flykter (tilstand 3), avstanden øker', 3 in {q[5] for q in sp} and sp[-1][4] > 1500 and sp[-1][4] > sp[0][4] + 600, tegn(sp, sl))
    # 6. land imellom og rundt
    oy = lambda x, y: (x - 4600) ** 2 + (y - 2600) ** 2 < 500 ** 2 or y > 4300 or y < 700
    sl = Slag((5700, 2600), (3500, 2600), land=oy); sp = kjor(sl, 170)
    ned = [q for q in sp if any(oy(q[1] - math.sin(q[3]) * k, q[2] + math.cos(q[3]) * k) for k in (0, 150, 290))]
    check('øy mellom skipene: seiler rundt, går ikke på land, og kommer på skuddhold', len(ned) == 0 and min(q[4] for q in sp) < 1300 and sl.antall(b'FSKY') >= 1, tegn(sp, sl) + ', på land %d frames, nærmest %.0f' % (len(ned), min(q[4] for q in sp)))
    # 7. fienden slippes inntil fjellet (som Rancors): kommer seg ut
    fj = lambda x, y: x < 4900
    sl = Slag((5900, 2900), (5119, 3100), 0.0, 0.0, land=fj); sp = kjor(sl, 90)
    check('lagt inntil fjellvegg: kommer seg ut og skyter', max(q[1] for q in sp) > 5300 and sl.antall(b'FSKY') >= 1, tegn(sp, sl))
    # 8. andre tilfeller
    sl = Slag((3000, 2500), (3700, 2500), kin=True); sp = kjor(sl, 25); check('kinematisk (parkert) skip: flyttes ikke, ingen feil', 'satt' not in sl.F and abs(sl.F['x'] - 3700) < 1, tegn(sp, sl))
    sl = Slag((3000, 2500), (3700, 2500)); kjor(sl, 1); sl.w(sl.hero + 0x140, sl.F['p']); sl.tikk(sl.F); sl.w(sl.hero + 0x140, sl.S['p']); sp = kjor(sl, 15)
    check('et skip helten har styrt, blir aldri fiende igjen', sl.fienden()['boat'] == 0 and sl.antall(b'FSKY') == 0)
    sl = Slag((3000, 2500), (3700, 2500)); kjor(sl, 1); rf = rdu(sl.mu, sl.F['p'] + 4); sl.w(sl.F['p'] + 8, 0xf026); sl.tikk(sl.S); check('fienden fjernes fra verden: plassen og referansen slippes', sl.fienden()['boat'] == 0 and rdu(sl.mu, sl.F['p'] + 4) == rf - 1)
    sl = Slag((3000, 2500), (3700, 2500), hp=8); drept = []
    f_ = sl.h.alloc(16, b'\x90\xc3'); sl.hook[f_] = lambda: (drept.append((sl.t, sl.mu.reg_read(UC_X86_REG_ECX), rdu(sl.mu, sl.hero + 0x1c4))), sl.w(sl.hero + 0x1c4, 0)); sl.mu.mem_write(0x513000, b'\xe9' + struct.pack('<i', f_ - (0x513000 + 5)))
    from unicorn import UC_HOOK_CODE as _HC; sl.mu.hook_add(_HC, lambda mu_, ad, sz, ud: sl.hook[ad]() if ad == f_ else None, None, f_, f_ + 1)
    kjor(sl, 90)
    check('runde 20: når et treff tar resten av heltens helse, kalles spillets død 0x513000 (this = helten) én gang, og helsa blir 0', len(drept) == 1 and drept[0][1] == sl.hero and rdu(sl.mu, sl.hero + 0x1c4) == 0 and drept[0][2] > 0, str(drept) + ' hp %d' % rdu(sl.mu, sl.hero + 0x1c4))
# ---- runde 4: skipets helse, grunnstøting, lagring ----
MY = CDATA + CS['dmy']
def mitt(q): r = bytes(q.mu.mem_read(MY, 12)); return dict(boat=struct.unpack('<I', r[:4])[0], hp=struct.unpack('<f', r[4:8])[0], dead=struct.unpack('<i', r[8:])[0])
def fart(v, yaw=0.0):
    def f(q, t): q.S['v'] = [-math.sin(q.S['yaw']) * v(t), math.cos(q.S['yaw']) * v(t), 0]; q.S['w'] = [0, 0, 0]
    return f
FJERN = (3000 + 5100, 4900)
def alene(**k): sl = Slag((3000, 600), FJERN, **k); sl.w(sl.F['p'] + 0x178, 0); return sl      # ingen fiende: aktøren mangler
sl = alene(); kjor(sl, 40, fart(lambda t: min(130, 18 * t) if t < 12 else max(0, 130 - 13 * (t - 12))))
check('vanlig seiling med brattest målte bremsing (13 per s): ingen skade', mitt(sl)['hp'] == 100 and sl.antall(b'GRUN') == 0, str(mitt(sl)))
check('helten på RC-skip: res1 = 1 i tilstandsmaskinen', rdf(sl.mu, sl.sm + 0x14c) == 1.0)
def rorprove(vals):
    ut_ = []
    for v_ in vals: sl.mu.mem_write(sl.S['p'] + 0x32c, struct.pack('<f', v_)); sl.steg(); ut_.append(int(rdf(sl.mu, sl.sm + 0x14c)))
    return ut_
rp = rorprove([0, .1, .2, .1, .05, -.1, -.2, -.1, -.03, .3, -.3, 0]); check('ror -> res1: rett 1, styrbord 3, babord 2, med dødgang så det ikke hakker', rp == [1, 1, 3, 3, 1, 1, 2, 2, 1, 3, 2, 1], str(rp))
sl = alene(); kjor(sl, 20, fart(lambda t: min(130, 18 * t) if t < 12 else 0)); h1 = mitt(sl)['hp']
check('bråstopp i 130: ett støt, 20-30 i skade, lagret på skipet', sl.antall(b'GRUN') == 1 and 70 <= h1 <= 80 and int(sl.lager[sl.S['p']][b'RC_SKIP_HP']) == math.ceil(h1), '%s %s' % (h1, sl.lager[sl.S['p']]))
check('skadelag i baugen på ditt skip', sum(1 for f in sl.fest.values() if f['b'] == sl.S['p'] and f['liv'] and f['id'] != sl.ids.get('FX_RC_LANTERNE_LYS')) == 1 and sl.lager[sl.S['p']][b'RC_SKIP_SONER'][:2] in (b'10', b'01'))
sl = alene(); kjor(sl, 20, fart(lambda t: min(50, 18 * t) if t < 12 else 0)); check('bråstopp i 50: mindre skade', 90 <= mitt(sl)['hp'] <= 95, str(mitt(sl)['hp']))
sl = alene(); kjor(sl, 14, fart(lambda t: 100 if 2 < t < 9 else 0)); check('tar roret / kort brudd: hver bråstopp gir bare ett støt', sl.antall(b'GRUN') == 1, str(sl.antall(b'GRUN')))
sl = alene(land=lambda x, y: y > 2000); kjor(sl, 22, fart(lambda t: min(110, 18 * t) if t < 14 else 20)); g = [r for t, r in sl.poster if r[:4] == b'GRUN']
check('kjører opp på en strand: støt og deretter skraping (1 om gangen)', len(g) >= 3 and mitt(sl)['hp'] < 85, '%d poster, hp %.0f' % (len(g), mitt(sl)['hp']))
# lagring og lasting: nytt spill, samme lager på skipet
def last(gml, hvem='S'):
    ny = Slag((3000, 2500), (3700, 2500)); ny.lager[ny.S['p']] = dict(gml.lager[gml.S['p']]); return ny
ny = last(sl); ny.w(ny.hero + 0x140, 0); [ (ny.tikk(ny.S), ny.__setattr__('t', ny.t + 500)) for _ in range(6)]
check('lastet spill, helten står på land: ditt skip er IKKE fiende, helsa og skadelagene er tilbake', mitt(ny)['boat'] == ny.S['p'] and abs(mitt(ny)['hp'] - mitt(sl)['hp']) < 1 and rdu(ny.mu, CDATA + EOFF) != ny.S['p'] and any(f['b'] == ny.S['p'] and f['liv'] for f in ny.fest.values()), str(mitt(ny)))
ny.w(ny.hero + 0x140, ny.S['p']); kjor(ny, 2); check('tar roret igjen: samme helse', abs(mitt(ny)['hp'] - mitt(sl)['hp']) < 1)
# vrak
sl = alene(); sl.lager[sl.S['p']] = {b'RC_SKIP_HP': b'0010', b'RC_SKIP_EIER': b'1'}
def vr(q, t):
    if t < 6: fart(lambda t: 120)(q, t)
    elif t < 6.1: q.S['v'] = [0, 0, 0]
    elif 9 < t < 9.05: q.S['v'] = [0, 60, 0]
    q.mu.mem_write(q.S['p'] + 0x1dc, struct.pack('<f', 1.0)); q.tast = {1: 0x8000} if int(t * 4) % 2 == 0 else {}
    q.vr = getattr(q, 'vr', []); q.vr.append((t, math.hypot(*q.S['v'][:2]), len(q.launch)))
kjor(sl, 16, vr); n9 = [x[2] for x in sl.vr if x[0] < 6.6][-1]
check('helse 10 og hardt støt: helse 0 lagret, skipet synker (runde 21, før: vrak med firte seil), helten tas fra roret, farten dør ut, kanonene skyter ikke', mitt(sl)['hp'] == 0 and sl.lager[sl.S['p']][b'RC_SKIP_HP'] == b'0000' and mitt(sl)['dead'] == 1 and len(sl.avstig) == 1 and sl.vr[-1][1] < 2 and len(sl.launch) == n9 and n9 > 0, '%s, fart %.1f, skudd %d/%d' % (mitt(sl), sl.vr[-1][1], n9, len(sl.launch)))
check('det synkende skipet brenner', sum(1 for f in sl.fest.values() if f['liv'] and f['b'] == sl.S['p']) >= 4)
sl = Slag((3000, 2500), (3700, 2500)); kjor(sl, 60); n = sl.antall(b'FPTR'); check('fiendens treff går også ut over skipet ditt (3 per kule)', n >= 3 and mitt(sl)['hp'] == max(0, 100 - 3 * n), '%d treff, hp %.0f' % (n, mitt(sl)['hp']))
check('ingen tekst fra lageret blir liggende', getattr(sl, 'str_', 0) == 0)
sl = Slag((3000, 2500), (3700, 2500)); sl.lager[sl.F['p']] = {b'RC_SKIP_HP': b'0000', b'RC_SKIP_SONER': b'000000'}; kjor(sl, 20); check('senket fiende er fortsatt senket etter lasting', sl.fienden()['dead'] == 1 and sl.antall(b'FSKY') == 0)
# ---- mannskap ----
def mann(q): return [m_ for m_ in q.modeller.values() if 'KANON.chv' not in m_['sti'] and 'LANTERNE' not in m_['sti']]
def kan(q, b=None):                                       # kanonmodellene som står på båt b, i rekkefølgen babord/styrbord 1, 2, 3
    o_ = [m_ for m_ in q.modeller.values() if 'KANON.chv' in m_['sti']]
    if b is None: return o_
    gx, gy = q.glob(b) if hasattr(q, 'glob') else (b['x'] , b['y'])
    return [m_ for m_ in o_ if math.hypot(np_(m_['mat'])[12] - gx, np_(m_['mat'])[13] - gy) < 320]
def mpos(q): return {m_['sti'][:15] + m_['sti'][-10:]: np_(m_['mat']) for m_ in mann(q)}
np_ = lambda b_: struct.unpack('<16f', b_)
sl0 = alene(); sl0.lager[sl0.S['p']] = {b'RC_SKIP_MANN': b'0'}; kjor(sl0, 2); check('mannskap (29): skip med 0 mann (skip.ini start=0): ingen på dekk, ladetid 10 s', len(mann(sl0)) == 0 and rdu(sl0.mu, G_LADE) == 10000, str(len(mann(sl0))))
sl = alene(); sl.lager[sl.S['p']] = {b'RC_SKIP_MANN': b'4'}; kjor(sl, 2); check('mannskap: 4 mann (lagret) på dekk, én ny per tikk, ladetid 6 s', len(mann(sl)) == 4 and rdu(sl.mu, G_LADE) == 6000 and sl.mfeil == 0, str([m_['sti'] for m_ in mann(sl)]))
sl.S['x'], sl.S['y'], sl.S['yaw'] = 5120 + 300.0, 1000.0, 0.7; sl.sync(sl.S); sl.steg(); O_ = (1.6, -152.0, 28.5); ok = []
for m_, (kx, ky, kz) in zip(mann(sl), ((-32.3, -57.1, 12.7), (32.3, -56.8, 13.3), (-33.9, 23.5, 10.3), (35.1, 22.9, 10.5))):
    M_ = np_(m_['mat']); lx, ly, lz = kx - O_[0], ky - O_[1], kz - O_[2]; c_, s_ = math.cos(.7), math.sin(.7)
    gx, gy = 5420 + lx * c_ - ly * s_, 1000 + lx * s_ + ly * c_; fram = M_[4:6]; ut_ = (math.copysign(1, kx) * c_, math.copysign(1, kx) * s_)
    ok.append(math.hypot(M_[12] - gx, M_[13] - gy) < .1 and abs(M_[14] - (sl.S['z'] + lz)) < 1 and fram[0] * ut_[0] + fram[1] * ut_[1] > .98 and abs(M_[0] * M_[5] - M_[1] * M_[4] - 1) < .01)
check('hver mann står ved sin kanon i verdenskoordinater (også i nabosektoren) og vender ut mot rekka', all(ok), str(ok))
b0 = [m_['b'] for m_ in mann(sl)]; check('ladd kanon: sitter klar (bilde 0-130)', all(0 <= b_ < 130 for b_ in b0), str(b0))
sl.w(G_COOLL, sl.t); fr = []
for _ in range(220): sl.steg(); fr.append([m_['b'] for m_ in mann(sl)])
check('skudd til babord: babord mannskap lader fra bilde 130 til 417 på 6 s, styrbord sitter', fr[0][0] < 145 and 405 < max(f_[0] for f_ in fr) <= 417 and fr[-1][0] < 130 and all(f_[1] < 130 for f_ in fr) and all(fr[i_ + 1][0] > fr[i_][0] for i_ in range(150)))
sl.w(0xd6eff8, 0); sl.modeller.clear(); kjor(sl, 1); check('spillet tømmer modellista (lasting): mannskapet settes på plass igjen, uten feil', len(mann(sl)) == 4 and sl.mfeil == 0)
sl = alene(); sl.lager[sl.S['p']] = {b'RC_SKIP_MANN': b'10'}; kjor(sl, 2); check('10 mann lagret på skipet: 10 synlige, ladetid 4 s', len(mann(sl)) == 10 and rdu(sl.mu, G_LADE) == 4000)
# 29: crew-kontrakter
def fjern29(q):
    f_ = q.h.alloc(16, b'\x90\xc2\x0c\x00'); q.fj29 = []
    q.mu.hook_add(4, lambda *_: q.fj29.append(struct.unpack('<3i', q.mu.mem_read(q.mu.reg_read(UC_X86_REG_ESP) + 4, 12))), None, f_, f_)
    q.mu.mem_write(0x6481b0, b'\xe9' + struct.pack('<i', f_ - (0x6481b0 + 5)))
def inv29(q, par):
    l_ = q.h.alloc(0x2c * 4); q.w(q.hero + 0xa2c, l_); q.w(q.hero + 0xa30, len(par))
    for i_, (id_, n_) in enumerate(par): q.w(l_ + i_ * 0x2c + 4, id_); q.mu.mem_write(l_ + i_ * 0x2c + 0x18, struct.pack('<H', (n_ ^ 0x6a39) & 0xffff))
sl29 = alene(); sl29.lager[sl29.S['p']] = {b'RC_SKIP_MANN': b'0'}; sl29.crewid = 950; fjern29(sl29); inv29(sl29, [(950, 3)]); kjor(sl29, 2)
for _ in range(3): sl29.t += 1100; sl29.steg()
check('mannskap (29): ved roret tas kontrakter (0x6481b0(950, -1, 1)) til 10 mann, ikke en tredje (10 + 5 > 12); lagret som RC_SKIP_MANN = 10', sl29.fj29 == [(950, -1, 1), (950, -1, 1)] and sl29.lager[sl29.S['p']].get(b'RC_SKIP_MANN') == b'10' and len(mann(sl29)) == 10 and rdu(sl29.mu, G_LADE) == 4000, str((sl29.fj29, sl29.lager[sl29.S['p']])))
sl29b = alene(); sl29b.lager[sl29b.S['p']] = {b'RC_SKIP_MANN': b'0'}; sl29b.crewid = 950; fjern29(sl29b); inv29(sl29b, [(950, 0)]); kjor(sl29b, 2); sl29b.t += 1100; sl29b.steg()
check('mannskap (29): uten kontrakter i inventaret skjer ingenting (0 mann)', sl29b.fj29 == [] and len(mann(sl29b)) == 0)
sp29 = STACK + 0x80000; sl29b.mu.mem_write(sp29, struct.pack('<2I', STOP, 1)); sl29b.mu.reg_write(UC_X86_REG_ESP, sp29); sl29b.mu.emu_start(CS['c_kuler'], STOP, count=200000)
check('mannskap (29): uten mannskap ingen salve (c_kuler gir 0)', sl29b.mu.reg_read(UC_X86_REG_EAX) == 0)

sl.w(sl.S['p'] + 8, 0xf026); sl.tikk(sl.S); check('skipet fjernes: mannskapet fjernes', len(mann(sl)) == 0)
sl = alene(); sl.lager[sl.S['p']] = {b'RC_SKIP_HP': b'0000'}; kjor(sl, 1); check('vrak: ingen mannskap', len(mann(sl)) == 0)
# ---- kanoner som ruller (runde 13) ----
sl = alene(); kjor(sl, 2); K_ = kan(sl); check('kanoner: 6 på skipet mitt, i hvile', len(K_) == 6 and all(m_['b'] == 0 for m_ in K_) and sl.mfeil == 0, str(len(K_)))
M_ = [np_(m_['mat']) for m_ in K_]; Mm = [np_(m_['mat']) for m_ in mann(sl)]; check('mannen og kanonen hans har nøyaktig samme plass og retning', all(max(abs(a_ - b_) for a_, b_ in zip(x_, y_)) < 1e-3 for x_, y_ in zip(Mm, M_)))
for n_, lad in ((b'04', 6000), (b'10', 4000), (b'00', 10000)):
    sl = alene(); sl.lager[sl.S['p']] = {b'RC_SKIP_MANN': n_}; kjor(sl, 2); t0 = sl.t; sl.w(G_COOLL, t0); B_ = []; C_ = []; T_ = []
    while sl.t - t0 < lad - 60: sl.steg(); T_.append(sl.t - t0); B_.append([m_['b'] for m_ in kan(sl)]); C_.append([m_['b'] for m_ in mann(sl)][:6])
    port = [[r_[i_] for r_ in B_] for i_ in (0, 2, 4)]; st = [t_ for p_ in port for t_ in [next(T_[k_] for k_, v_ in enumerate(p_) if v_ > 150)]]
    check('%s mann: babord ruller én og én i takt med salven, styrbord står, alle er tilbake før neste salve' % n_.decode(), all(all(r_[i_] == 0 for r_ in B_) for i_ in (1, 3, 5)) and st[0] < 170 and 100 < st[1] - st[0] < 300 and 100 < st[2] - st[1] < 300 and all(max(p_) > 396 for p_ in port), str((st, [round(max(p_)) for p_ in port])))
    check('%s mann: mannen og kanonen viser samme bilde hele tiden' % n_.decode(), all(abs(b_[i_] - c_[i_]) < 1e-3 for b_, c_ in zip(B_, C_) for i_ in range(min(int(n_), 6)) if b_[i_] > 0))
sl.w(0xd6eff8, 0); sl.modeller.clear(); kjor(sl, 1); check('modellista tømmes (lasting): kanonene er tilbake', len(kan(sl)) == 6 and sl.mfeil == 0)
sl.t += 60000; sl.steg(); check('lang pause: ingen kanoner forsvinner', len(kan(sl)) == 6)
sl = Slag((3000, 2500), (3700, 2500)); kjor(sl, 2); check('fiendeskipet har også 6 kanoner', len(kan(sl)) == 12 and sl.mfeil == 0, str(len(kan(sl))))
r_ = []; kjor(sl, 40, lambda q, t: r_.append([m_['b'] for m_ in kan(q)])); mx = [max(x_[i_] for x_ in r_) for i_ in range(12)]; check('fienden skyter: noen av hans kanoner ruller, mine står i ro', sl.antall(b'FSKY') > 0 and sorted(round(v_) > 396 for v_ in mx) .count(True) in (3, 6) and any(v_ == 0 for v_ in mx), str([round(v_) for v_ in mx]) + ' ' + str(sl.antall(b'FSKY')))
fb = sl.F['p']; sl.w(fb + 8, 0xf026); sl.tikk(sl.F); check('fiendeskipet fjernes: bare hans kanoner fjernes', len(kan(sl)) == 6)
sl.w(sl.S['p'] + 8, 0xf026); sl.tikk(sl.S); check('skipet mitt fjernes: ingen kanoner igjen', len(sl.modeller) == 0)
sl = Slag((3000, 2500), (3700, 2500)); kjor(sl, 2)
for _ in range(150): sl.t += 33; sl.tikk(sl.S)
check('fiendeskipet lastes ut uten varsel: kanonene hans fjernes etter 3 s', len(kan(sl)) == 6)
check('... og lanternene og lysene hans også (runde 15)', len([m_ for m_ in sl.modeller.values() if 'LANTERNE' in m_['sti']]) == 2 and not any(f_['liv'] and f_['b'] == sl.F['p'] and f_['id'] == sl.ids.get('FX_RC_LANTERNE_LYS') for f_ in sl.fest.values()))
sl = alene(); sl.lager[sl.S['p']] = {b'RC_SKIP_HP': b'0000'}; kjor(sl, 2); check('vrak: kanonene står på dekk, i ro', len(kan(sl)) == 6 and all(m_['b'] == 0 or m_['b'] <= 150 for m_ in kan(sl)))
# ---- lyd: ekte kode for start, innlesing av banken, styring og miksing; waveOut og tråden er erstattet ----
import os, wave, numpy as np
BANK = os.environ.get('SKIPLYD', '/mnt/user-data/outputs/fiende3/skiplyd.bin'); bank = open(BANK, 'rb').read()
class Lyd(Slag):
    def __init__(s, *a, fil=bank, **k):
        super().__init__(*a, **k); mu, h, w = s.mu, s.h, s.w; mu.mem_map(0x20000000, 0x4000000); s.va = 0x20000000; s.traad = None; s.kall = []
        S = lambda i: struct.unpack('<I', mu.mem_read(mu.reg_read(UC_X86_REG_ESP) + 4 + 4 * i, 4))[0]; ret = lambda v: mu.reg_write(UC_X86_REG_EAX, v & 0xffffffff)
        def valloc(): a = s.va; s.va += (S(1) + 0xffff) & ~0xffff; ret(a)
        def les(): mu.mem_write(S(1), fil[:S(2)]); w(S(3), len(fil)); ret(1)
        def tr(): s.traad = (S(2), S(3)); assert S(1) >= 0x8000 and S(4) == 0; ret(0x99)
        def wopen():
            f = bytes(mu.mem_read(S(2), 18)); s.kall.append('open'); s.fmt = struct.unpack('<HHIIHHH', f); w(S(0), 0x77); ret(0)
        def wprep(): s.kall.append('prep'); w(S(1) + 16, 2); ret(0)
        def wwrite(): s.kall.append('write'); ret(0)
        def sover(): s.kall.append('sleep'); mu.emu_stop()
        API = dict(VirtualAlloc=(16, valloc), CreateFileA=(28, lambda: ret(0x55 if fil else -1)), ReadFile=(20, les), GetFileSize=(8, lambda: ret(len(fil))), CloseHandle=(4, lambda: ret(1)), Sleep=(4, sover), CreateThread=(24, tr), SetThreadPriority=(8, lambda: ret(1)),
                   waveOutOpen=(24, wopen), waveOutPrepareHeader=(12, wprep), waveOutWrite=(12, wwrite), GetPrivateProfileIntA=(16, lambda: ret(S(2))))
        s.api = {}
        for n_, (k_, cb) in API.items(): a_ = h.alloc(16, b'\x90' + b'\xc2' + struct.pack('<H', k_)); s.api[n_] = a_; s.hook[a_] = cb
        g1 = h.alloc(16, b'\x90\xc2\x04\0'); s.hook[g1] = lambda: ret(0x7000 if cstr(mu, S(0)) == b'kernel32.dll' else 0x7100 if cstr(mu, S(0)) == b'winmm.dll' else 0)
        g2 = h.alloc(16, b'\x90\xc2\x08\0'); s.hook[g2] = lambda: ret(s.api.get(cstr(mu, S(1)).decode(), 0))
        w(GMH, g1); w(GPA, g2)
        from unicorn import UC_HOOK_CODE
        def hk(mu_, addr, size, ud):
            cb = s.hook.get(addr)
            if cb: cb()
        mu.hook_add(UC_HOOK_CODE, hk, None, h.p - 0x1000 if False else min(list(s.api.values()) + [g1]), max(g2, *s.api.values()) + 1)
    def kjtraad(s):                                    # kjører den ekte tråden til første Sleep
        mu = s.mu; esp = STACK + 0xf0000; mu.mem_write(esp, struct.pack('<2I', STOP, s.traad[1])); mu.reg_write(UC_X86_REG_ESP, esp); mu.emu_start(s.traad[0], STOP, count=80000000)
    def miks(s, n):
        mu = s.mu; esp = STACK + 0xf0000; mu.mem_write(esp, struct.pack('<4I', STOP, s.traad[1], s.arg, n)); mu.reg_write(UC_X86_REG_ESP, esp); mu.emu_start(CS['c_mix'], STOP, count=80000000)
        return np.frombuffer(bytes(mu.mem_read(s.arg, 4 * n)), '<i2').reshape(-1, 2).copy()
sl = Lyd((3000, 2500), (3000 + 9000 - 5120 * 0, 2500)); sl.arg = sl.h.alloc(8192); sl.steg()
for _ in range(3): sl.steg()
check('lyd: tråden startes, og banken ligger på egen minneplass', sl.traad is not None)
sl.kjtraad(); check('lydtråden: leser banken, åpner 22050 Hz stereo 16 bit, 6 buffere klargjøres og sendes', sl.kall[:7] == ['open'] + ['prep'] * 6 and sl.kall[7:13] == ['write'] * 6 and sl.fmt == (1, 2, 22050, 88200, 4, 16, 0), str((sl.kall[:14], sl.fmt)))
LOGG = []; ut = []; acc = 0.0
def cruise(q, t):                                      # 0-8 ligger stille, 8 seil opp, fart opp, 25-33 sving babord, 45-50 krapp styrbord, 58 seil ned
    seil = 0.0 if t < 8 else 1.0 if t < 58 else 0.0; v = 0 if t < 8 else min(95, (t - 8) * 9) if t < 58 else max(0, 95 - (t - 58) * 12)
    yr = 0.10 if 25 < t < 33 else -0.14 if 45 < t < 50 else 0.0; ror = yr * 4
    d = q.S; d['v'] = [-math.sin(d['yaw']) * v, math.cos(d['yaw']) * v, 0]; d['w'] = [0, 0, yr]
    old = getattr(q, 'ror_', 0.0); q.ror_ = old + max(-0.02, min(0.02, ror - old)); olds = getattr(q, 'seil_', 0.0); q.seil_ = olds + max(-0.02, min(0.02, seil - olds))
    q.mu.mem_write(d['p'] + 0x32c, struct.pack('<f', q.ror_)); q.mu.mem_write(d['p'] + 0x1dc, struct.pack('<2f', q.seil_, 1.0))
niv = []
MIN = 70
for i in range(int(MIN / 0.032)):
    t = i * 0.032; cruise(sl, t); sl.steg(); acc += 0.032 * 22050
    while acc >= 512: b_ = sl.miks(512); ut.append(b_); acc -= 512
x = np.concatenate(ut).astype(float); rms = lambda a, b: float(np.sqrt((x[int(a * 22050):int(b * 22050)] ** 2).mean()))
check('lydnivå: stille ved ro < fart < fart med sving; ingen klipping', 60 < rms(3, 8) < rms(20, 25) and rms(20, 25) < rms(27, 33) * 1.25 and abs(x).max() < 32000, 'ro %.0f, seil opp %.0f, fart %.0f, sving %.0f, krapp %.0f, topp %.0f' % (rms(3, 8), rms(8.5, 11), rms(20, 25), rms(27, 33), rms(45, 51), abs(x).max()))
vx = [rdu(sl.mu, sl.traad[1] + k_) for k_ in (0,)]
for _ in range(20): sl.t += 40; y = sl.miks(512)
check('pause eller roret slippes: lyden tones ut til stillhet på under 0,5 s', abs(y).max() == 0 or abs(y).max() < 3, str(abs(y).max()))
check('stillhet igjen -> lyden kommer tilbake når spillet går', (sl.steg(), [sl.steg() or sl.miks(512) for _ in range(20)][-1])[1].astype(float).std() > 20)
s2 = Lyd((3000, 2500), (3700, 2500), fil=b''); [s2.steg() for _ in range(3)]
if s2.traad: s2.kjtraad()
kjor(s2, 5); check('mangler lydfila: ingen lyd, alt annet virker', s2.kall == [] or 'open' not in s2.kall)
with wave.open('/mnt/user-data/outputs/fiende3/seileproeve.wav', 'wb') as wf_: wf_.setnchannels(2); wf_.setsampwidth(2); wf_.setframerate(22050); wf_.writeframes(np.concatenate(ut).tobytes())
class Inn(Lyd):                                         # innkjøring med steg.bin
    def __init__(s, disk, **k):
        super().__init__((3000, 2500), (12000, 2500), **k); s.disk = disk; s.krasjinst = 0; mu = s.mu; S = lambda i: struct.unpack('<I', mu.mem_read(mu.reg_read(UC_X86_REG_ESP) + 4 + 4 * i, 4))[0]; ret = lambda v: mu.reg_write(UC_X86_REG_EAX, v & 0xffffffff)
        gl = dict(s.hook); a = s.api
        def cf():
            if b'steg.bin' not in cstr(mu, S(0)): return gl[a['CreateFileA']]()
            ret(0x66 if S(1) == 0x40000000 or s.disk else -1)
        def rf():
            if S(0) != 0x66: return gl[a['ReadFile']]()
            mu.mem_write(S(1), s.disk[0]); s.w(S(3), 16); ret(1)
        def wf():
            if S(0) != 0x66: s.w(S(3), S(2)); ret(1); return      # 26c: andre logger (kamera.bin) går forbi steg.bin-disken
            assert S(2) == 16; s.disk[:] = [bytes(mu.mem_read(S(1), 16))]; s.w(S(3), 16); ret(1)
        s.hook[a['CreateFileA']] = cf; s.hook[a['ReadFile']] = rf; s.api['WriteFile'] = a['Sleep'] + 0; q = s.h.alloc(16, b'\x90\xc2\x14\0'); s.api['WriteFile'] = q
        from unicorn import UC_HOOK_CODE
        mu.hook_add(UC_HOOK_CODE, lambda *z: wf(), None, q, q)
    def innsek(s, t):
        for _ in range(int(t / 0.032)): s.steg()
    innrec = lambda s: struct.unpack('<4I', s.disk[0]) if s.disk else None
dk = []; q = Inn(dk); q.steg(); r1 = (q.innrec()[1], len(mann(q)), q.traad, bool(q.lager)); q.innsek(6.5); r2 = (q.innrec()[1], len(mann(q)), q.traad); q.innsek(6.5); r3 = (q.innrec()[1], len(mann(q)) > 0, q.traad); q.innsek(6.5); r4 = (q.innrec()[1], q.traad is not None); q.innsek(6.5); r5 = q.innrec()
check('innkjøring: lagring, rormann, mannskap og lyd slås på hver for seg', r1 == (1, 0, None, True) and r2 == (2, 0, None) and r3 == (3, True, None) and r4 == (4, True) and r5 == (0x32475453, 0, 0, 1), str((r1, r2, r3, r4, r5)))
q = Inn(list(dk)); q.steg(); q.steg(); q.steg(); check('neste økt: alt er på med en gang', len(mann(q)) > 0 and q.traad is not None)
ok_ = []
for k_ in (1, 2, 3, 4):
    q = Inn([struct.pack('<4I', 0x32475453, k_, 0, 0)]); q.innsek(1); q.innsek(26); r = q.innrec(); ok_.append((r, bool(q.lager), len(mann(q)) > 0, q.traad is not None))
check('krasj i del k: bare del k er av neste gang, resten virker', [x_[0] for x_ in ok_] == [(0x32475453, 0, 1 << k_, 1) for k_ in (1, 2, 3, 4)] and ok_[2][1:] == (True, False, True) and ok_[3][1:] == (True, True, False) and ok_[1][1:] == (True, True, True), str(ok_))
def vtest(odelagt, p_, ibrp=True):                    # kjører den ekte kroken 0xb1cfd0 -> fvern -> c_vern i egen emulator
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBX, UC_X86_REG_ESI
    import pefile; q = pefile.PE(data=bytes(new), fast_load=True); u = Uc(UC_ARCH_X86, UC_MODE_32); u.mem_map(0x400000, q.OPTIONAL_HEADER.SizeOfImage)
    for s_ in q.sections: u.mem_write(0x400000 + s_.VirtualAddress, s_.get_data()[:s_.SizeOfRawData])
    u.mem_map(0x20000000, 0x10000); u.mem_map(0x21000000, 0x10000); W = lambda a, *v: u.mem_write(a, struct.pack('<%dI' % len(v), *v)); R_ = lambda a: struct.unpack('<I', u.mem_read(a, 4))[0]
    ok_ = [0x20000000 + 0x80 * i_ for i_ in range(77)]; W(0xe44c84, *ok_)
    W(0x21008000, 0); stub = {0x21009000: 8}; u.mem_write(0x21009000, b'\x90\xc2\x08\0'); W(KD + 8, 0x21009000 if ibrp else 0); W(GMH, 0); 
    u.hook_add(UC_HOOK_CODE, lambda m_, a_, z_, d_: u.reg_write(UC_X86_REG_EAX, 0 if 0x20000000 <= R_(u.reg_read(UC_X86_REG_ESP) + 4) < 0x20010000 else 1), None, 0x21009001, 0x21009001)
    W(GMH, 0x21009100); u.mem_write(0x21009100, b'\x31\xc0\xc2\x04\0')
    def kjr(a, ecx, stopp):
        W(0x2100f000, stopp, 0x1111, 0x2222); u.reg_write(UC_X86_REG_ESP, 0x2100f000); u.reg_write(UC_X86_REG_ECX, ecx); u.reg_write(UC_X86_REG_EDX, 0x77); u.reg_write(UC_X86_REG_EBX, 0x88); u.reg_write(UC_X86_REG_ESI, 0x99); u.emu_start(a, stopp, count=200000)
    for i_, v_ in enumerate(ok_): W(CDATA + CS['dvs'] + 4 * i_, v_)
    W(CDATA + CS['dvs'] - 4, 1)
    for i_, v_ in odelagt.items(): W(0xe44c84 + 4 * i_, v_)
    kjr(VSITE, p_, VSITE + 5)
    return u.reg_read(UC_X86_REG_ESI), u.reg_read(UC_X86_REG_ECX), u.reg_read(UC_X86_REG_EDX), u.reg_read(UC_X86_REG_EBX), R_(u.reg_read(UC_X86_REG_ESP)), 0x2100f000 - u.reg_read(UC_X86_REG_ESP), [R_(0xe44c84 + 4 * i_) for i_ in range(77)] == ok_, ok_, R_(CDATA + CS['dvs'] - 8)
r = vtest({}, 0x20000080); check('vern: frisk peker går urørt gjennom, registre og stabel som originalen', r[:7] == (0x20000080, 0x20000080, r[2], 0x88, 0x99, 4, True) and r[8] == 0, str(r[:7]))
r = vtest({61: 0x01010101}, 0x01010101); check('vern: krasjen fra 11:42 (0xe44d78 = 01010101) -> riktig peker brukes og settes tilbake', r[0] == r[1] == r[7][61] and r[6] and r[8] == 1, str(r[:7]))
r = vtest({0: 0x01011e08, 1: 0x01010101, 2: 0x01010101}, 0x01011e08); check('vern: krasjen fra 25.12 (0xe44c84 = 01011e08) og naboene settes tilbake', r[0] == r[7][0] and r[6])
r = vtest({}, 0x30000000); check('vern: ukjent uleselig peker -> 0, og originalen hopper over (test esi, esi)', r[0] == 0 and r[6])
# Havets merketabell (ReflectionsRender.cpp, "Table overload !"): 0xe42480 har 0x2000 plasser, én per synlig havbit. Flere enn det skriver 1-ere inn i grafikkpekerne (0xe44c84-) og gir hull i havet
# (bare de første 0x2000 nullstilles per bilde). Flyttes til egen plass etter .reloc (bare minne, ingen fil-byte): 0x20000 plasser.
HSITES = []
for a_, g_, n_ in ((0xb65dac, bytes.fromhex('6800200000'), b'\x68' + struct.pack('<I', HAVN)), (0xb65db3, bytes.fromhex('688024e400'), b'\x68' + struct.pack('<I', HAV)),
                   (0xb65e18, bytes.fromhex('3d00200000'), b'\x3d' + struct.pack('<I', HAVN)), (0xb660b9, bytes.fromhex('c6818024e40001'), b'\xc6\x81' + struct.pack('<I', HAV) + b'\1'),
                   (0xb660c7, bytes.fromhex('80b98024e40000'), b'\x80\xb9' + struct.pack('<I', HAV) + b'\0')):
    check('havtabellen %#x: originalbyte' % a_, bytes(new[off(a_):off(a_) + len(g_)]) == g_); new[off(a_):off(a_) + len(g_)] = n_; HSITES.append((a_, len(g_)))
check('ingen andre bruker den gamle tabellen', bytes(new).count(struct.pack('<I', 0xe42480)) == 0)
def havtest(bilde, n):                                 # kjører spillets egen nullstilling og merking (0xb65dac.., 0xb660b5.., 0xb660c2..) for n havbiter
    import pefile; from unicorn import Uc, UC_ARCH_X86, UC_MODE_32; from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_EAX
    q = pefile.PE(data=bytes(bilde), fast_load=True); u = Uc(UC_ARCH_X86, UC_MODE_32); u.mem_map(0x400000, q.OPTIONAL_HEADER.SizeOfImage)
    for s_ in q.sections: u.mem_write(0x400000 + s_.VirtualAddress, s_.get_data()[:min(s_.SizeOfRawData, s_.Misc_VirtualSize)])
    u.mem_map(0x20000000, 0x10000); sp = 0x20008000; vakt = bytes(range(1, 0x31)) * 6; u.mem_write(0xe44c84, vakt)
    def nullstill(): u.reg_write(UC_X86_REG_ESP, sp); u.emu_start(0xb65dac, 0xb65db8, count=100); u.reg_write(UC_X86_REG_EIP, 0xb65dc8); u.emu_start(0xb65dc8, 0xb65dcd, count=2000000)
    def pass0(i_): u.reg_write(UC_X86_REG_ESP, sp); u.mem_write(sp + 0x38, struct.pack('<I', i_)); u.emu_start(0xb660b5, 0xb660c0, count=5)
    def pass1(i_):                                      # True = tegnes i andre runde
        u.reg_write(UC_X86_REG_ESP, sp); u.reg_write(UC_X86_REG_EAX, 1); u.reg_write(UC_X86_REG_ECX, i_); u.emu_start(0xb660c7, 0xb660d4, count=2); return u.reg_read(UC_X86_REG_EIP) == 0xb660d4
    nullstill(); [pass0(i_) for i_ in range(0, n)]; hel = bytes(u.mem_read(0xe44c84, len(vakt))) == vakt
    nullstill(); hull = sum(not pass1(i_) for i_ in range(0, n, 7))     # neste bilde: ingen er merket ennå, så alle skal tegnes
    return hel, hull
g_ = havtest(data, 11000); check('originalen: 11000 havbiter ødelegger grafikkpekerne og gir hull i neste bilde (feilen er gjenskapt)', not g_[0] and g_[1] > 0, str(g_))
g_ = havtest(new, 11000); check('ny tabell: 11000 havbiter, pekerne er hele og ingen hull', g_ == (True, 0), str(g_))
g_ = havtest(new, 60000); check('ny tabell: 60000 havbiter, pekerne er hele og ingen hull', g_ == (True, 0), str(g_))
# runde 11: lyd etter fart og sving, laaste effekter, rorstilling paa forhaand
def lydmaal(v, yr, seil=0.0, sek_=9.0):
    q = Lyd((3000, 2500), (12000, 2500)); q.arg = q.h.alloc(8192); q.steg(); q.steg(); q.kjtraad(); ut_ = []; ac = 0.0
    for i_ in range(int(sek_ / 0.032)):
        d = q.S; d['x'], d['y'] = 3000, 2500; d['v'] = [-math.sin(d['yaw']) * v, math.cos(d['yaw']) * v, 0]; d['w'] = [0, 0, yr]
        q.mu.mem_write(d['p'] + 0x32c, struct.pack('<f', 0)); q.mu.mem_write(d['p'] + 0x1dc, struct.pack('<2f', seil, 1.0)); q.steg(); ac += 0.032 * 22050
        while ac >= 512: ut_.append(q.miks(512)); ac -= 512
    x_ = np.concatenate(ut_).astype(float)[int(3.5 * 22050):]; f_ = np.abs(np.fft.rfft(x_.mean(1))) ** 2; h_ = np.fft.rfftfreq(len(x_), 1 / 22050)
    return 20 * np.log10(x_.std() + 1e-9), float((f_ * h_).sum() / f_.sum()), x_.std(0)
LM = {k_: lydmaal(*k_) for k_ in ((0, 0), (30, 0), (60, 0), (90, 0), (130, 0), (60, .2), (130, .2), (130, -.2))}
for k_, l_ in LM.items(): print('   lyd fart %d sving %.1f: %.1f dB, tyngdepunkt %.0f Hz, v/h %.0f/%.0f' % (*k_, l_[0], l_[1], *l_[2]))
check('lyd: øker klart med farten (hvert trinn 30-60-90-130 minst 2 dB, til sammen minst 9 dB)', all(LM[(b_, 0)][0] - LM[(a_, 0)][0] >= 2 for a_, b_ in ((30, 60), (60, 90), (90, 130))) and LM[(130, 0)][0] - LM[(30, 0)][0] >= 9)
check('lyd: sving høres både i halv og full fart (minst 2,5 dB), og på riktig side', LM[(60, .2)][0] - LM[(60, 0)][0] >= 2.5 and LM[(130, .2)][0] - LM[(130, 0)][0] >= 2.5 and LM[(130, .2)][2][1] > LM[(130, .2)][2][0] and LM[(130, -.2)][2][0] > LM[(130, -.2)][2][1])
def laast(sektorbytte):
    q = alene(); kjor(q, 1); mu = q.mu; q.w(MY + 4, struct.unpack('<I', struct.pack('<f', 20.0))[0]); mu.mem_write(MY + CS['dniv'], struct.pack('<6i', 3, 3, 3, 3, 3, 3)); kjor(q, 3)
    O = [o_ for o_, f_ in q.fest.items() if f_['liv'] and f_['id'] != q.ids.get('FX_RC_LANTERNE_LYS')]; assert O; rng = np.random.default_rng(1); rel_ = {}   # lanternelysene flyttes med vilje (pendel)
    for o_ in O: M_ = np.eye(4); M_[:3, :3] = np.linalg.qr(rng.normal(size=(3, 3)))[0]; M_[3, :3] = rng.normal(size=3) * 50; rel_[o_] = M_; mu.mem_write(o_ + 0xdc, M_.astype('<f4').tobytes()); q.w(o_ + 0xc8, 1)
    got = {}; k1 = q.h.alloc(16, b'\x90\xc2\x04\0'); k2 = q.h.alloc(16, b'\x90\xc2\x08\0'); q.w(q.fvt + 0xb4, k1); q.w(q.fvt + 0xac, k2)
    from unicorn import UC_HOOK_CODE
    A_ = lambda i_: struct.unpack('<I', mu.mem_read(mu.reg_read(UC_X86_REG_ESP) + 4 + 4 * i_, 4))[0]
    mu.hook_add(UC_HOOK_CODE, lambda *z: got.__setitem__(mu.reg_read(UC_X86_REG_ECX), (np.array(q.fl(A_(0), 16)).reshape(4, 4), None)), None, k1, k1)
    mu.hook_add(UC_HOOK_CODE, lambda *z: got.__setitem__(mu.reg_read(UC_X86_REG_ECX), (np.array(q.fl(A_(1), 16)).reshape(4, 4), A_(0))), None, k2, k2)
    mu.mem_write(0x468a10, b'\xc2\x04\0'); mu.mem_write(0x4fd650, (b'\x31\xc0' if sektorbytte else b'\x31\xc0\x40') + b'\xc2\x04\0'); avv = 0
    for i_ in range(40):
        d = q.S; d['v'] = [90, 40, 0]; d['w'] = [0, 0, .2]; d['z'] = -126 + 5 * math.sin(i_ * .3); q.sync(d); got.clear(); q.tikk(q.S); B_ = np.array(q.fl(d['p'] + 0x28, 16)).reshape(4, 4)
        assert set(O) <= set(got); avv = max(avv, max(abs(got[o_][0] - rel_[o_] @ B_).max() for o_ in O)); assert not sektorbytte or all(g_[1] == q.sek[d['sek']] for g_ in got.values()); d['x'] += 3; d['yaw'] += .006
    return len(O), avv
r = laast(False); check('skademerker og brann: står i samme tikk nøyaktig der skipet er (største avvik i enheter)', r[1] < 0.01, str(r))
r = laast(True); check('samme når skipet krysser en rutegrense (sektoren følger med)', r[1] < 0.01, str(r))
def forhaand(avst_, baat=0):
    q = alene(); kjor(q, 1); q.w(q.sm + 0x14c, 0); q.w(q.hero + 0x140, baat); p_ = q.fl(q.S['p'] + 0x58, 3); q.w(q.hero + 0x24, rdu(q.mu, q.S['p'] + 0x24)); q.mu.mem_write(q.hero + 0x58, struct.pack('<3f', p_[0] + avst_, p_[1], p_[2])); q.tikk(q.S); return rdf(q.mu, q.sm + 0x14c)
r = (forhaand(100), forhaand(900)); check('rorstillingen meldes på forhånd nær skipet (1), ikke langt unna (0)', r == (1.0, 0.0), str(r))
# ---- runde 15: lanterner ----
LKs = [(-1.967, 62.432, 22.105), (-1.667, 199.032, 38.405)]
def lant(q, b=None): return [m_ for m_ in q.modeller.values() if 'LANTERNE' in m_['sti']]
def bmat(q, d): return np.array(q.fl(d['p'] + 0x28, 16)).reshape(4, 4)
def lys(q, b): return [o_ for o_, f_ in q.fest.items() if f_['liv'] and f_['b'] == b and f_['id'] == q.ids.get('FX_RC_LANTERNE_LYS')]
def vinkler(q, d):
    B = bmat(q, d); ut = []
    for m_ in lant(q):
        W = np.frombuffer(m_['mat'], '<f4').reshape(4, 4).astype(float); ned = -W[2, :3] / np.linalg.norm(W[2, :3])
        ut.append((np.degrees(np.arccos(np.clip(ned @ -B[2, :3], -1, 1))), np.degrees(np.arccos(np.clip(-ned[2], -1, 1)))))
    return ut
sl = alene(); kjor(sl, 2); B_ = bmat(sl, sl.S); Lm = lant(sl)
Wl = [np.frombuffer(m_['mat'], '<f4').reshape(4, 4).astype(float) for m_ in Lm]
forv = [np.array(k_) @ B_[:3, :3] + B_[3, :3] for k_ in LKs]
check('lanterner: 2 på skipet, festet i krokene og loddrette i ro', len(Lm) == 2 and sl.mfeil == 0 and all(min(np.abs(W_[3, :3] - f_).max() for f_ in forv) < 0.01 for W_ in Wl)
      and all(np.abs(W_[:3, :3] - B_[:3, :3]).max() < 0.01 for W_ in Wl), str([W_[3, :3].round(2) for W_ in Wl]))
print('   lanternemodeller', [(m_['sti'], m_['b']) for m_ in Lm]); check('lanterner: modellen er LANTERNE.chv med bilde 0', all(m_['sti'] == 'MOD\\RC\\LANTERNE.chv?MOD\\RC\\ANI_KANONREKYL.chm'[:40] and m_['b'] == 0 for m_ in Lm))
Lo = lys(sl, sl.S['p']); rp = sorted(tuple(np.round(sl.fl(o_ + 0xdc + 48, 3), 2)) for o_ in Lo)
check('lanterner: to lys (FX_RC_LANTERNE_LYS) festet 9,35 under krokene', len(Lo) == 2 and all(np.allclose(p_, (k_[0], k_[1], k_[2] - 9.35), atol=0.02) for p_, k_ in zip(rp, sorted(LKs))), str(rp))
sl.S['w'][0] = 0.5; V_ = []
def hv(q, t_):
    if t_ > 0.6: q.S['w'][0] = 0.0
    V_.append(vinkler(q, q.S))
kjor(sl, 10, hv)
mx = max(a_ for v_ in V_ for a_, _ in v_); slutt = V_[-1]
check('lanterner: skipet krenger 0,3 rad: lanternene svinger ut (over 5 grader mot skipet), aldri over 50', 5 < mx <= 50.5, 'største %.1f' % mx)
check('lanterner: etter 10 s henger de nesten loddrett i verden (under 3 grader), skipet står skjevt', all(w_ < 3 and abs(s_ - np.degrees(0.3)) < 4 for s_, w_ in slutt), str(np.round(slutt, 1)))
Lo2 = lys(sl, sl.S['p']); u_ = [np.array(sl.fl(o_ + 0xdc + 48, 3)) for o_ in Lo2]
check('lanterner: lyset følger pendelen (ikke lenger rett under kroken i skipets ramme)', len(Lo2) == 2 and all(min(np.hypot(*(p_[:2] - np.array(k_[:2]))) for k_ in LKs) > 1 for p_ in u_), str([p_.round(2) for p_ in u_]))
sl = Slag((3000, 2500), (3700, 2500)); kjor(sl, 2); check('fiendeskipet har også 2 lanterner og 2 lys', len(lant(sl)) == 4 and len(lys(sl, sl.F['p'])) == 2, str(len(lant(sl))))
fb = sl.F['p']; sl.w(fb + 8, 0xf026); sl.tikk(sl.F); check('fiendeskipet fjernes: hans lanterner og lys fjernes, dine blir', len(lant(sl)) == 2 and len(lys(sl, fb)) == 0 and len(lys(sl, sl.S['p'])) == 2)
sl = alene(); kjor(sl, 1); sl.w(0xd6eff8, 0); sl.modeller.clear(); kjor(sl, 1); check('modellista tømmes (lasting): lanternene er tilbake', len(lant(sl)) == 2 and sl.mfeil == 0)
def ptreff(skade, hvem, maks=2000, helt=True, m_=0, flagg=0, ini_=None):
    """kjører spillets egne instruksjoner 0x525a6b..0x525aa1 (argumenter + kall) med kroken; skadeskriptet er byttet med et fast svar"""
    q = alene(); mu = q.mu; w = q.w; e_ = q.h.alloc(0x2000) + 0x1000; esp0 = e_ - 0x400; u = q.h.alloc(0x400); at = q.h.alloc(0x100); ann = q.h.alloc(0x1600); sett = []; filer = []
    ids_ = {'RC_PIRAT_MUSKETT_01': 5001, 'RC_PIRAT_MUSKETT_02': 5002}
    S_ = lambda i: rdu(mu, mu.reg_read(UC_X86_REG_ESP) + 4 + 4 * i); ret_ = lambda v: mu.reg_write(UC_X86_REG_EAX, v & 0xffffffff)
    def nat(n, cb): a = q.h.alloc(16, b'\x90' + (b'\xc2' + struct.pack('<H', n) if n else b'\xc3')); q.hook[a] = cb; mu.hook_add(4, lambda *_: cb(), None, a, a); return a
    def skript(): sett.append([S_(i) for i in range(5)]); w(S_(5), skade); w(S_(6), m_); w(S_(7), flagg)
    def look_(): ret_(ids_.get(cstr(mu, S_(0)).decode(), 0))
    for a, cb in ((0x5d6670, skript), (LOOKUP, look_)): f_ = nat(0, cb); mu.mem_write(a, b'\xe9' + struct.pack('<i', f_ - (a + 5)))
    gpi = nat(16, lambda: ret_((ini_ or {}).get(cstr(mu, S_(1)).decode(), S_(2)))); cf = nat(28, lambda: (filer.append(cstr(mu, S_(0))), ret_(0x55))); wf = nat(20, lambda: (filer.append(bytes(mu.mem_read(S_(1), S_(2)))), ret_(1))); ch = nat(4, lambda: ret_(1))
    def gpa_(): ret_({b'GetPrivateProfileIntA': gpi, b'CreateFileA': cf, b'WriteFile': wf, b'CloseHandle': ch}.get(cstr(mu, S_(1)), 0))
    w(GMH, nat(4, lambda: ret_(0x77))); w(GPA, nat(8, gpa_))
    w(q.hero + 0x1c4, maks, maks); w(ann + 0x1c4, maks, maks); w(u + 0xc, {1: 5001, 2: 5002}.get(hvem, 77)); w(e_ + 0x10, u if hvem else 0); w(e_ + 0x1c, 11, 22, 33)
    mal = q.hero if helt else ann; mu.reg_write(UC_X86_REG_EBP, e_); mu.reg_write(UC_X86_REG_ESP, esp0); mu.reg_write(UC_X86_REG_ESI, mal); mu.reg_write(UC_X86_REG_EBX, at); mu.reg_write(UC_X86_REG_EDI, 0)
    mu.emu_start(0x525a6b, 0x525aa1, count=200000)
    assert mu.reg_read(UC_X86_REG_EIP) == 0x525aa1 and mu.reg_read(UC_X86_REG_ESP) == esp0 and (mu.reg_read(UC_X86_REG_EBP), mu.reg_read(UC_X86_REG_ESI), mu.reg_read(UC_X86_REG_EBX), mu.reg_read(UC_X86_REG_EDI)) == (e_, mal, at, 0)
    assert sett == [[at, mal, 11, 22, 33]], str(sett)
    return mu.reg_read(UC_X86_REG_ECX), rdu(mu, esp0 + 0x1c), rdu(mu, esp0 + 0x2c), filer
P_ = lambda *a, **k: ptreff(*a, **k)[0]
check('pirat 1 mot helt med 2000 i helse: 9 -> 500 (25 %), 600 -> 600, 9000 -> 800 (40 %)', (P_(9, 1), P_(600, 1), P_(9000, 1)) == (500, 600, 800), str((P_(9, 1), P_(600, 1), P_(9000, 1))))
check('pirat 2: 9 -> 800 (40 %), 9000 -> 1100 (55 %)', (P_(9, 2), P_(9000, 2)) == (800, 1100))
check('følger heltens helse: 300 -> 75, 12000 -> 3000', (P_(9, 1, 300), P_(9, 1, 12000)) == (75, 3000))
check('0 fra spillet (blokkert/udødelig) forblir 0', P_(0, 1) == 0)
check('andre fiender, ukjent skytter og andre mål er urørt', (P_(9, 3), P_(9, 0), P_(9, 1, helt=False), P_(9000, 2, helt=False)) == (9, 9, 9, 9000))
r = ptreff(9, 1, m_=7, flagg=1); check('de to andre svarene fra skriptet går urørt videre', r[1:3] == (7, 1), str(r[1:3]))
check('skip.ini [pirat] min/maks/elite virker', P_(9, 1, ini_=dict(min=10, maks=12)) == 200)
check('loggen RCMusket\\pirat.bin: treff 1, pirat 1, helse 2000, 9 -> 500', len(r[3]) == 2 and r[3][0] == b'RCMusket\\pirat.bin' and struct.unpack_from('<4s6i', r[3][1]) == (b'PIRT', 1, 1, 1, 2000, 9, 500), str(r[3]))

# ---- runde 16: fiendeskip i nabosektor og fjerning av sunkne skip ----
def nysek(sl, gx, gy):
    q = sl.h.alloc(0x700); hm = bytes(struct.pack('<H', 0x1000 - 3584) * (513 * 513))
    sl.w(q + 0x310, gx, gy); sl.w(q + 0x88, 513); sl.w(q + 0x90, sl.h.alloc(len(hm), hm)); sl.mu.mem_write(q + 0x254, struct.pack('<2i2f', 5120, 5120, 5120.0, 5120.0)); return q
def fset(sl, sj=100, maks=3, pause=0, fjern=20, avst=1600): sl.w(CDATA + CS['dfi'], 1, sj, maks, pause, fjern, avst)
def flog(sl):
    r = bytes(sl.mu.mem_read(CDATA + CS['dfl'], 8 + 16 * 24)); n = struct.unpack_from('<i', r, 4)[0]
    return [struct.unpack_from('<6i', r, 8 + 24 * (i % 16)) for i in range(max(0, n - 16), n)]
def kryss(sl, x0, x1, y=2500, yaw=-math.pi / 2):
    sl.S.update(x=x0, y=y, yaw=yaw, v=[0, 0, 0]); sl.sync(sl.S); sl.t += 32; sl.tikk(sl.S)
    sl.S.update(x=x1); sl.sync(sl.S); sl.t += 32; sl.tikk(sl.S)
sl = Slag((3000, 2500), (3700, 2500)); C = nysek(sl, 10240, 0); sl.w(sl.sek[1] + 0x294, C); sl.w(C + 0x290, sl.sek[1]); fset(sl)
kryss(sl, 5100, 5140)
lg = sl.laget; check('sektorbytte østover A -> B: nytt RC_SKONNERT_01 i nabosektoren C foran (ikke A bak)', len(lg) == 1 and lg[0][0] == C and lg[0][1] == b'RC_SKONNERT_01', str([(hex(a), b) for a, b, c, d in lg]) + ' ' + str(flog(sl)))
if lg:
    x_, y_, z_ = lg[0][2]
    check('plassen: kanten mot spilleren (x 700 i C), samme y, på flytehøyden til skipet ditt; parametrene som Create (0, 1, -1, 1)', abs(x_ - 700) < 1 and abs(y_ - 2500) < 1 and abs(z_ + 126) < 0.5 and lg[0][3] == [0, 1, 0xffffffff, 1], str(lg[0]))
    check('det nye skipet huskes (referanse +1)', rdu(sl.mu, CDATA + CS['dsp']) != 0 and rdu(sl.mu, rdu(sl.mu, CDATA + CS['dsp']) + 4) == 2)
n0 = len(sl.laget); sl.t += 32; sl.tikk(sl.S); check('ingen nye skip uten nytt sektorbytte', len(sl.laget) == n0)
sl2 = Slag((3000, 2500), (3700, 2500)); fset(sl2); kryss(sl2, 5140, 5100, yaw=math.pi / 2)
check('vestover B -> A: eneste nabo (B) ligger bak, ingen skip', not sl2.laget and flog(sl2)[-1][1] == 4, str(flog(sl2)))
sl3 = Slag((3000, 2500), (3700, 2500)); C3 = nysek(sl3, 10240, 0); sl3.w(sl3.sek[1] + 0x294, C3); fset(sl3, maks=1); sl3.t += 32; sl3.tikk(sl3.F); kryss(sl3, 5100, 5140)
check('maks 1: fienden som finnes teller, ingen nye', not sl3.laget and flog(sl3)[-1][1] == 1, str(flog(sl3)))
sl4 = Slag((3000, 2500), (3700, 2500)); C4 = nysek(sl4, 10240, 0); sl4.w(sl4.sek[1] + 0x294, C4); fset(sl4, sj=0); kryss(sl4, 5100, 5140)
check('sjanse 0: ingen skip', not sl4.laget and flog(sl4)[-1][1] == 3)
sl5 = Slag((3000, 2500), (3700, 2500)); C5 = nysek(sl5, 10240, 0); sl5.w(sl5.sek[1] + 0x294, C5); fset(sl5, pause=30); kryss(sl5, 5100, 5140); sl5.t += 1000; kryss(sl5, 5140, 5100, yaw=math.pi / 2)
D5 = nysek(sl5, 10240, 0); sl5.w(sl5.sek[0] + 0x290, 0); kryss(sl5, 5100, 5140)
check('pause 30 s: skip nummer to kommer ikke rett etter det første', len(sl5.laget) == 1 and flog(sl5)[-1][1] == 2, str(flog(sl5)))
sl6 = Slag((3000, 2500), (3700, 2500)); C6 = nysek(sl6, 10240, 0); sl6.w(sl6.sek[1] + 0x294, C6)
hmC = rdu(sl6.mu, C6 + 0x90); sl6.mu.mem_write(hmC, struct.pack('<H', 0x1000 + 400) * (513 * 513)); fset(sl6); kryss(sl6, 5100, 5140)
check('naboen er land: ingen skip (kode 6)', not sl6.laget and flog(sl6)[-1][1] == 6, str(flog(sl6)))
sl7 = Slag((3000, 2500), (3700, 2500)); C7 = nysek(sl7, 10240, 0); sl7.w(sl7.sek[1] + 0x294, C7); sl7.w(C7 + 0x90, 0); fset(sl7); kryss(sl7, 5100, 5140)
check('høydekartet til naboen er ikke lastet: ingen skip (ukjent grunn)', not sl7.laget)
# rydding: skipet i C, spilleren tilbake i A (C er to sektorer unna) -> fjernes
if sl.laget:
    o = rdu(sl.mu, CDATA + CS['dsp']); sl.fjernet.clear(); kryss(sl, 5140, 5100, yaw=math.pi / 2)
    check('aldri engasjert og to sektorer unna: fjernes fra verden og slippes', o in sl.fjernet and rdu(sl.mu, CDATA + CS['dsp']) == 0 and rdu(sl.mu, o + 4) == 1, str([hex(x) for x in sl.fjernet]))
# sunket fiende fjernes 20 s etter senking
def lad2(q, t): q.tast = {2: 0x8000} if int(t * 4) % 2 == 0 else {}
sl8 = Slag((4950, 2500), (5350, 2500), 0.0, 0.0); fset(sl8, sj=0)
def fast8(q, t):
    lad2(q, t); f = q.F; f['x'], f['y'], f['yaw'], f['v'][0], f['v'][1], f['w'] = 5350, 2500, 0.0, 0, 0, [0, 0, 0]
    q.mu.mem_write(G_ELEV, struct.pack('<f', 2.0))
fb = sl8.F['p']; spor8 = []
kjor(sl8, 45, lambda q, t: (fast8(q, t), spor8.append((q.t, fb in q.fjernet))))
check('(fjerning) fienden er senket', sl8.fienden()['dead'] == 1)
t_d = [t for t, r in sl8.poster if r[:4] == b'SENK']
kjor(sl8, 30, lambda q, t: spor8.append((q.t, fb in q.fjernet)))
tf = [t for t, f in spor8 if f]
check('sunket skip fjernes fra verden ca. 20 s etter senking (vt+0x90), effekter og referanser sluppet', t_d and tf and 19500 <= tf[0] - t_d[0] <= 21000 and sl8.fjernet.count(fb) >= 1
      and all(not f['liv'] for f in sl8.fest.values() if f['b'] == fb and f['id'] != sl8.ids.get('FX_RC_SKIP_DOD')), 'fjernet etter %s ms' % (tf[0] - t_d[0] if t_d and tf else None) + str([(k_, f['liv'], f['t']) for f in sl8.fest.values() if f['b'] == fb for k_ in [{v: k for k, v in sl8.ids.items()}[f['id']]] if f['liv']]))

# vannsprut (RC) rundt skroget
sl9 = Slag((3000, 2500), (3700, 2500)); fset(sl9, sj=0)
def sp9(q): return {k_: (o_, f_) for o_, f_ in q.fest.items() if f_['liv'] and f_['b'] == q.S['p'] for k_ in [{v: k for k, v in q.ids.items()}.get(f_['id'], '')] if k_.startswith('FX_RC_SPRUT_')}
kjor(sl9, 2, lambda q, t: (q.S.__setitem__('v', [0, 0, 0]),))
check('sprut: ingen ved stillstand', not sp9(sl9))
kjor(sl9, 2, lambda q, t: q.S.__setitem__('v', [0, 60, 0]))
S9 = sp9(sl9); pos9 = {k_: struct.unpack('<3f', sl9.mu.mem_read(o_ + 0xdc + 48, 12)) for k_, (o_, f_) in S9.items()}
check('sprut: fire effekter i fart 60 (baug, venstre, høyre, akter) ved RCs WATER-punkter, vannlinja -28,5', sorted(S9) == ['FX_RC_SPRUT_AKTER', 'FX_RC_SPRUT_BAUG', 'FX_RC_SPRUT_H', 'FX_RC_SPRUT_V']
      and np.allclose(pos9['FX_RC_SPRUT_BAUG'], (-1.6, 296.87, -28.5), atol=0.01) and pos9['FX_RC_SPRUT_V'][0] < -30 and pos9['FX_RC_SPRUT_H'][0] > 27 and np.allclose(pos9['FX_RC_SPRUT_AKTER'], (-1.6, 2.28, -28.5), atol=0.01), str(pos9))
o_b = S9['FX_RC_SPRUT_BAUG'][0]; sl9.w(o_b + 8, 0x82006); sl9.fest[o_b]['liv'] = False      # brent ut av seg selv
n9 = sum(1 for f_ in sl9.fest.values() if f_['id'] == sl9.ids.get('FX_RC_SPRUT_BAUG') and f_['b'] == sl9.S['p'])
kjor(sl9, 2.0, lambda q, t: (q.S.__setitem__('v', [0, 60, 0]), [q.w(o_ + 8, 0x82006) or q.fest[o_].__setitem__('liv', False) for o_, f_ in list(q.fest.items()) if f_['liv'] and f_['id'] == q.ids.get('FX_RC_SPRUT_BAUG')]))
n9b = sum(1 for f_ in sl9.fest.values() if f_['id'] == sl9.ids.get('FX_RC_SPRUT_BAUG') and f_['b'] == sl9.S['p']) - n9
check('sprut: brenner den ut hver frame, festes den høyst 2 ganger per sekund (4-5 på 2 s, ikke ~60)', 3 <= n9b <= 5, str(n9b))
kjor(sl9, 0.6, lambda q, t: q.S.__setitem__('v', [0, 60, 0])); S9b = sp9(sl9)
check('sprut: en effekt som er brent ut festes på nytt, de andre står', 'FX_RC_SPRUT_BAUG' in S9b and S9b['FX_RC_SPRUT_BAUG'][0] != o_b and S9b['FX_RC_SPRUT_V'][0] == S9['FX_RC_SPRUT_V'][0])
kjor(sl9, 0.5, lambda q, t: q.S.__setitem__('v', [0, 28, 0])); check('sprut: står i fart 28 (mellom 20 og 35)', len(sp9(sl9)) == 4)
kjor(sl9, 0.5, lambda q, t: q.S.__setitem__('v', [0, 10, 0])); check('sprut: tas bort under 20', not sp9(sl9))
kjor(sl9, 0.5, lambda q, t: q.S.__setitem__('v', [0, 28, 0])); check('sprut: kommer ikke tilbake før over 35', not sp9(sl9))

# runde 17: kameraet om bord
KAM = (0xd71918, 0xd7191c, 0xd71758, 0xd71788, 0xdd8314, 0xdd82e8, 0xdd82d0, 0xdd5328)
sl10 = Slag((3000, 2500), (3700, 2500))
for a_, v_ in zip(KAM, (30.0, 68.0, 100.0, 48.0, 120.0, 110.0, 5.0)): sl10.mu.mem_write(a_, struct.pack('<f', v_))
sl10.mu.mem_write(0xdd5328, struct.pack('<I', 1)); kam0 = [rdf(sl10.mu, a_) for a_ in KAM]
for _ in range(5): sl10.tast = {0x26: 0x8000, 0x28: 0x8000, 9: 0x8000}; sl10.t += 32; sl10.tikk(sl10.S)
sl10.tast = {}; sl10.w(sl10.hero + 0x140, 0); sl10.t += 32; sl10.tikk(sl10.S)
check('kamera (28): ved roret, med piler og Tab, endres ingen av spillets kameraverdier (zoom, glid, båtflagg osv.)', [rdf(sl10.mu, a_) for a_ in KAM] == kam0)
check('kamera (28): kamerakode og -konstanter byte-like originalen (0x4404b5, 0x4e46a5, 0x4e3b50–0x4eb600, 0xd71700–0xd71a80)', all(bytes(new[off(a_):off(b_)]) == bytes(data[off(a_):off(b_)]) for a_, b_ in ((0x440470, 0x440560), (0x4e3b50, 0x4eb600), (0xd71700, 0xd71a80))))
check('originalen: BoatZoomMax 100, AddZOnBoat 48', struct.unpack_from('<2f', data, off(0xd71758))[0] == 100.0 and struct.unpack_from('<f', data, off(0xd71788))[0] == 48.0)

# runde 19: TW2s egne HUD-elementer viser skipet
sl11 = Slag((3000, 2500), (3700, 2500)); fset(sl11, sj=0); sl11.t += 32; sl11.tikk(sl11.S)
def kallv(L):
    a_ = sl11.h.alloc(0x50, struct.pack('<20i', *L)); sp_ = STACK + 0x80000
    sl11.mu.mem_write(sp_, struct.pack('<II', STOP, a_)); sl11.mu.reg_write(UC_X86_REG_ESP, sp_); sl11.mu.emu_start(CS['c_hudv'], STOP, count=200000)
    return list(struct.unpack('<20i', sl11.mu.mem_read(a_, 0x50)))
L0 = [0] * 20; L0[1], L0[2], L0[11], L0[3], L0[12], L0[6], L0[15], L0[4], L0[13] = 300, 250, 250, 77, 66, 0, 0, 80, 40
sl11.mu.mem_write(G_ELEV, struct.pack('<f', 10.0)); L1 = kallv(L0)
shp_ = rdf(sl11.mu, CDATA + CS['dmy'] + 4) if 'dmy' in CS else None
check('HUD ved roret (runde 22): helsekula urørt (heltens helse), hestestolpen = kanonvinkel 10 av 0-20 = 50 %', L1[6] == 100 and L1[15] == 50 and (L1[1], L1[2], L1[11], L1[3], L1[12], L1[4], L1[13]) == (300, 250, 250, 77, 66, 80, 40), str(L1[:16]))
sl11.mu.mem_write(G_ELEV, struct.pack('<f', 0.0)); L2 = kallv(L0); sl11.mu.mem_write(G_ELEV, struct.pack('<f', 20.0)); L3 = kallv(L0)
check('HUD: laveste vinkel gir 1 % (så stolpen tegnes), høyeste 100 %', L2[15] == 1 and L3[15] == 100, str((L2[15], L3[15])))
sl11.kuleid = 900; sl11.w(CDATA + CS['dkb'], 61); L5 = kallv(L0)
check('HUD (25b): med kanonkuler viser element +0x2d8 magasinet: L[3] = 100 (per pakke), L[12] = 61 kuler; resten som før', (L5[3], L5[12]) == (100, 61) and L5[15] == 100 and (L5[1], L5[2], L5[4], L5[13]) == (300, 250, 80, 40), str(L5[:16]))
sl11.w(CDATA + CS['dkb'], 0); L6 = kallv(L0); check('HUD (25b): tomt magasin -> L[12] = 0 (kula tegnes ikke = tom)', (L6[3], L6[12]) == (100, 0), str(L6[:16]))
sl11.kuleid = 0
sl11.w(sl11.hero + 0x140, 0); L4 = kallv(L0); check('HUD: ingenting endres når du ikke står ved roret', L4 == L0)
# merkeverktøyet (29.12): pil opp legger én post per trykk, også til fots; HUD-verdiene røres ikke
sl11.w(sl11.hero + 0x24, rdu(sl11.mu, sl11.S['p'] + 0x24)); nmk_ = lambda: rdu(sl11.mu, CDATA + CS['dmk'])
sl11.tast = {0x26: 0x8000}; M1 = kallv(L0); m1_ = nmk_(); M2 = kallv(L0); m2_ = nmk_(); sl11.tast = {}; kallv(L0); sl11.tast = {0x26: 0x8000}; kallv(L0); m3_ = nmk_(); sl11.tast = {}
check('merk (29.12): pil opp gir én post per trykk (holdt nede = én), til fots, og HUD-verdiene er urørt', (m1_, m2_, m3_) == (1, 1, 2) and M1 == L0 and M2 == L0, str((m1_, m2_, m3_)))
sek_ = rdu(sl11.mu, sl11.S['p'] + 0x24); o310_ = struct.unpack('<2i', sl11.mu.mem_read(sek_ + 0x310, 8)); n_lag = len(sl11.laget)
sl11.mu.mem_write(sek_ + 0x310, struct.pack('<2i', 5120, 0)); sl11.w(CDATA + CS['dpl'], 0); kallv(L0)
check('plasser (29.12): i en sektor med opphav ulikt 0 lages ingen Shipwright, og ingenting krasjer', len(sl11.laget) == n_lag)
sl11.mu.mem_write(sek_ + 0x310, struct.pack('<2i', *o310_)); sl11.lager.setdefault(sl11.hero, {})[b'RC_SHIPWRIGHT_1'] = b'1'; sl11.mu.mem_write(sek_ + 0x310, struct.pack('<2i', 0, 0)); sl11.w(CDATA + CS['dpl'], 0); kallv(L0)
check('plasser (29.12): har helten RC_SHIPWRIGHT_1, lages han ikke igjen', len(sl11.laget) == n_lag)
sl11.mu.mem_write(sek_ + 0x310, struct.pack('<2i', *o310_))
# plasseringsmodus (29.12): numpad 0 av/på, 4/6 katalog, 8/2 avstand, 7/1 drei, 9/3 høyde, 5 plasser, desimal angre
pm_ = lambda i: rdu(sl11.mu, CDATA + CS['dpm'] + 4 * i)   # pm, pmned, pk, pn, pd, ph, pr, pnob
hx_, hy_ = rdf(sl11.mu, sl11.hero + 0x58), rdf(sl11.mu, sl11.hero + 0x5c); sl11.mu.mem_write(sl11.hero + 0x38, struct.pack('<2f', 1.0, 0.0))
def pmf(t_=None, dt=200):
    # plass1: to runder per kall (spillet har mange runder i sekundet); ny forhåndsvisning og ekte ting etter stedfortreder kommer runden etter
    sl11.tast = dict(t_ or {}); sl11.t += dt // 2; kallv(L0); sl11.t += dt - dt // 2; kallv(L0)
n_lag = len(sl11.laget); n_fj = len(sl11.fjernet)
tekst11 = []
def nat11(n, cb):
    a_ = sl11.h.alloc(16, b'\x90' + (b'\xc2' + struct.pack('<H', n) if n else b'\xc3')); sl11.mu.hook_add(4, lambda *_: cb(), None, a_, a_); return a_
_S11 = lambda i: rdu(sl11.mu, sl11.mu.reg_read(UC_X86_REG_ESP) + 4 + 4 * i)
sl11.w(sl11.mvt + 0xc, nat11(0, lambda: sl11.mu.reg_write(UC_X86_REG_EAX, 0x112 if getattr(sl11, 'enhet', 0) else 0)))
f_ = nat11(0, lambda: tekst11.append(bytes(sl11.mu.mem_read(_S11(0), 128)).split(b'\0')[0].decode())); sl11.mu.mem_write(0x47a170, b'\xe9' + struct.pack('<i', f_ - (0x47a170 + 5)))
pmf({}); check('plassering: av som standard -> ingenting lages', len(sl11.laget) == n_lag and pm_(0) == 0)
pmf({0x60: 0x8000}); pmf({}); l1_ = sl11.laget[n_lag:]
check('plassering: numpad 0 slår på; forhåndsvisning PHX_BARREL_01 30 (3 m) foran helten (retning +0x38/+0x3c), z 0 = bakken, retning 0', pm_(0) == 1 and len(l1_) >= 1 and l1_[-1][1] == b'PHX_BARREL_01' and abs(l1_[-1][2][0] - (hx_ + 30)) < 0.5 and abs(l1_[-1][2][1] - hy_) < 0.5 and l1_[-1][2][2] == 0 and l1_[-1][3] == [0, 1, 0xffffffff, 1], str(l1_))
o1_ = l1_[-1]; n1_ = len(sl11.laget); pmf({}); check('plassering: uten endring lages den ikke på nytt', len(sl11.laget) == n1_)
pmf({0x66: 0x8000}); pmf({}); l2_ = sl11.laget[-1]
check('plassering: numpad 6 -> neste i katalogen (PHX_CRATE_01), den gamle forhåndsvisningen fjernes', l2_[1] == b'PHX_CRATE_01' and len(sl11.fjernet) == n_fj + 1, str((l2_, sl11.fjernet[n_fj:])))
pmf({0x67: 0x8000}); pmf({0x68: 0x8000}); pmf({}); l3_ = sl11.laget[-1]
check('plassering: numpad 7 dreier (+4 av 256), numpad 8 skyver 5 lenger unna', l3_[3][0] == 4 and abs(l3_[2][0] - (hx_ + 35)) < 0.5 and pm_(6) == 4 and pm_(4) == 35, str(l3_))
pv_ = rdu(sl11.mu, CDATA + CS['dpm'] + 4 * 14); n5_ = len(sl11.fjernet); pmf({0x65: 0x8000}); pmf({})
check('plassering: numpad 5 plasserer: objektet blir stående (ikke fjernet), angrelista får 1, ny forhåndsvisning lages', pm_(7) == 1 and pv_ not in sl11.fjernet[n5_:] and sl11.laget[-1][1] == b'PHX_CRATE_01' and len(sl11.laget) > n1_ + 2, str((pm_(7), hex(pv_))))
# fjern3 (30.12): numpad - i plasseringsmodus = fjernemodus; nærmeste objekt innen 6 m fra siktepunktet i sektorens hovedrutenett
# (bredde +0x1d0, høyde +0x1d4, ruter +0x1d8 à 20 byte; liste 0 statiske: start +8, neste +0x1c; liste 1 løse: start +4, neste +0x18)
def ib3_():
    try: sl11.mu.mem_read(_S11(0), max(1, _S11(1))); sl11.mu.reg_write(UC_X86_REG_EAX, 0)
    except Exception: sl11.mu.reg_write(UC_X86_REG_EAX, 1)
n3_ = {b'IsBadReadPtr': nat11(8, ib3_)}; gmh3_, gpa3_ = rdu(sl11.mu, GMH), rdu(sl11.mu, GPA)
sl11.w(GMH, nat11(4, lambda: sl11.mu.reg_write(UC_X86_REG_EAX, 0x77))); sl11.w(GPA, nat11(8, lambda: sl11.mu.reg_write(UC_X86_REG_EAX, n3_.get(cstr(sl11.mu, _S11(1)), 0))))
g3b_ = bytes(sl11.mu.mem_read(sek_ + 0x1d0, 12)); cel3_ = sl11.h.alloc(32 * 32 * 20)
sl11.mu.mem_write(sek_ + 0x1d0, struct.pack('<3I', 32, 32, cel3_))
def obj3_(x_, y_, cid_, vt_=None):
    vt_ = vt_ or sl11.mvt
    o_ = sl11.h.alloc(0x100); sl11.mu.mem_write(o_, struct.pack('<I', vt_)); sl11.mu.mem_write(o_ + 8, struct.pack('<2I', 0x7027, cid_)); sl11.mu.mem_write(o_ + 0x58, struct.pack('<3f', x_, y_, 0)); return o_
ax3_ = hx_ + rdu(sl11.mu, CDATA + CS['dpm'] + 4 * 4); ay3_ = hy_
sA_ = obj3_(ax3_ + 12, ay3_, 18225); sB_ = obj3_(ax3_ + 40, ay3_ + 5, 6083); uC_ = obj3_(ax3_ + 20, ay3_, 2345, 0xc9106c); fD_ = obj3_(ax3_ + 300, ay3_, 999)
sl11.mu.mem_write(sl11.hero + 8, struct.pack('<I', rdu(sl11.mu, sl11.hero + 8) | 2))
cel_ = lambda x_, y_: cel3_ + (int(y_ // 160) * 32 + int(x_ // 160)) * 20
sl11.mu.mem_write(sA_ + 0x1c, struct.pack('<I', sB_)); sl11.mu.mem_write(cel_(ax3_ + 12, ay3_) + 8, struct.pack('<I', sA_))   # statisk liste: A -> B
sl11.mu.mem_write(uC_ + 0x18, struct.pack('<I', sl11.hero)); sl11.mu.mem_write(sl11.hero + 0x18, struct.pack('<I', 0)); sl11.mu.mem_write(cel_(ax3_ + 20, ay3_) + 4, struct.pack('<I', uC_))   # løs liste: C -> helten
sl11.mu.mem_write(cel_(ax3_ + 300, ay3_) + 8, struct.pack('<I', fD_))
pv3_ = rdu(sl11.mu, CDATA + CS['dpm'] + 4 * 14); nR_ = len(sl11.fjernet); nT_ = len(tekst11)
pmf({0x6d: 0x8000}); pmf({}); t3_ = tekst11[nT_:]
check('fjern3 (30.12): numpad - slår på fjernemodus: forhåndsvisningen tas bort, nærmeste objekt (statisk 18225, 1,2 m) vises med avstand; helten og objekter over 6 m velges ikke',
      pv3_ and pv3_ in sl11.fjernet[nR_:] and rdu(sl11.mu, CDATA + CS['dpm'] + 4 * 14) == 0 and t3_ and t3_[-1].startswith('Remove: object 18225 (1.2 m)'), str((t3_, hex(pv3_), sl11.fjernet[nR_:])))
nR_ = len(sl11.fjernet); pmf({0x6d: 0x8000}); pmf({}); r3_ = sl11.fjernet[nR_:]
check('fjern3: numpad - igjen fjerner det viste objektet (0x8ae730) og sier «Removed: object 18225»', r3_ == [sA_] and 'Removed: object 18225' in tekst11, str((r3_, tekst11[-3:])))
sl11.mu.mem_write(sA_ + 8, struct.pack('<I', 0x7025)); sl11.t += 2000; nT_ = len(tekst11); pmf({}); t3b_ = tekst11[nT_:]
check('fjern3: borte fra verden (flagg 2 av) -> neste nærmeste vises: personen 2345 (0,8 m bak) eller objekt 6083', t3b_ and t3b_[-1].startswith('Remove: person 2345'), str(t3b_))
sl11.mu.mem_write(sl11.hero + 0x58, struct.pack('<2f', ax3_ + 3000, ay3_)); sl11.t += 2000; nT_ = len(tekst11); pmf({}); t3c_ = tekst11[nT_:]
check('fjern3: ingenting innen 6 m (utenfor rutenettet) -> «Remove: nothing within 6 m», ingen krasj', t3c_ and t3c_[-1].startswith('Remove: nothing'), str(t3c_))
sl11.mu.mem_write(sl11.hero + 0x58, struct.pack('<2f', hx_, hy_)); nR_ = len(sl11.fjernet); pmf({0x6d: 0x8000}); pmf({})
check('fjern3: numpad - uten vist mål (målet var «nothing» forrige ramme) fjerner ingenting med en gang', len(sl11.fjernet) == nR_, str(sl11.fjernet[nR_:]))
# bake2: klassenavn fra spillets navnetabell (0xd71110) på skjermen og i fjerningen
hb_ = bytes(sl11.mu.mem_read(0xd71110, 12)); nm6_ = sl11.h.alloc(32, b'5_STAND_01\0'); nd6_ = sl11.h.alloc(16); bk6_ = sl11.h.alloc(16)
sl11.mu.mem_write(nd6_, struct.pack('<4I', 0, 0, nm6_, 6083)); sl11.mu.mem_write(bk6_, struct.pack('<2I', 0, nd6_)); sl11.mu.mem_write(0xd71110 + 4, struct.pack('<2I', bk6_, 2))
sl11.mu.mem_write(uC_ + 8, struct.pack('<I', 0x7025)); sl11.t += 2000; nT_ = len(tekst11); pmf({}); t6_ = tekst11[nT_:]
nR_ = len(sl11.fjernet); pmf({0x6d: 0x8000}); pmf({}); r6_ = sl11.fjernet[nR_:]
check('bake2: navnet slås opp i spillets navnetabell: «Remove: 5_STAND_01 (4.0 m)», og fjerningen sier «Removed: 5_STAND_01»', t6_ and t6_[-1].startswith('Remove: 5_STAND_01 (4.0 m)') and r6_ == [sB_] and 'Removed: 5_STAND_01' in tekst11, str((t6_, r6_, tekst11[-2:])))
sl11.mu.mem_write(0xd71110, hb_)
# bake2: [fjern] i skip.ini fjerner objekter når helten kommer inn i sektoren, én gang (PLR_<ID>)
o3_ = struct.unpack('<2i', sl11.mu.mem_read(sek_ + 0x310, 8)); sl11.ids['PL_TEST_FJ'] = 5555
fa_ = obj3_(500.0, 600.0, 4444); fb_ = obj3_(800.0, 900.0, 5555); fdk_ = obj3_(510.0, 600.0, 4444)
sl11.mu.mem_write(fa_ + 0x1c, struct.pack('<I', fdk_)); sl11.mu.mem_write(cel_(500, 600) + 8, struct.pack('<I', fa_)); sl11.mu.mem_write(cel_(800, 900) + 4, struct.pack('<I', fb_))
INIF = {('fjern', 'antall'): '3', ('fjern', '1'): 'R1,#4444,500,600,%d,%d' % o3_, ('fjern', '2'): 'R2,PL_TEST_FJ,801,900,%d,%d' % o3_, ('fjern', '3'): 'R3,#7777,100,100,%d,%d' % o3_}
def gpiF_():
    v_ = INIF.get((cstr(sl11.mu, _S11(0)).decode(), cstr(sl11.mu, _S11(1)).decode())); sl11.mu.reg_write(UC_X86_REG_EAX, int(v_) if v_ is not None else _S11(2))
def gpsF_():
    v_ = INIF.get((cstr(sl11.mu, _S11(0)).decode(), cstr(sl11.mu, _S11(1)).decode())); v_ = (v_.encode() if v_ is not None else cstr(sl11.mu, _S11(2)))[:_S11(4) - 1]
    sl11.mu.mem_write(_S11(3), v_ + b'\0'); sl11.mu.reg_write(UC_X86_REG_EAX, len(v_))
n3_[b'GetPrivateProfileIntA'] = nat11(16, gpiF_); n3_[b'GetPrivateProfileStringA'] = nat11(24, gpsF_)
nR_ = len(sl11.fjernet); sl11.w(CDATA + CS['dpm'] + 4 * 45, 0); pmf({}); rF_ = sl11.fjernet[nR_:]; lgF_ = dict(sl11.lager.get(sl11.hero, {}))
check('bake2 [fjern]: #4444 ved 500,600 og PL_TEST_FJ (5555) innen 3 enheter fra 801,900 fjernes (0x8ae730); samme klasse 1 m unna ikke; PLR_R1 og PLR_R2 settes, R3 (finnes ikke) ikke',
      sorted(rF_) == sorted([fa_, fb_]) and fdk_ not in rF_ and lgF_.get(b'PLR_R1') == b'1' and lgF_.get(b'PLR_R2') == b'1' and b'PLR_R3' not in lgF_, str((rF_, [hex(fa_), hex(fb_), hex(fdk_)], {k: v for k, v in lgF_.items() if k.startswith(b'PLR')})))
nR_ = len(sl11.fjernet); sl11.w(CDATA + CS['dpm'] + 4 * 45, 0); pmf({})
check('bake2 [fjern]: neste gang i sektoren fjernes ingenting igjen (PLR_ satt)', len(sl11.fjernet) == nR_, str(sl11.fjernet[nR_:]))
INIF.clear(); n3_.pop(b'GetPrivateProfileIntA'); n3_.pop(b'GetPrivateProfileStringA')
nL_ = len(sl11.laget); pmf({0x65: 0x8000}); pmf({}); pmf({})
check('fjern3: numpad 5 går tilbake til plassering: forhåndsvisningen lages igjen, ingenting plasseres', len(sl11.laget) > nL_ and pm_(7) == 1 and rdu(sl11.mu, CDATA + CS['dpm'] + 4 * 14) != 0 and any(t_.startswith('Placement: ') for t_ in tekst11[-3:]), str((sl11.laget[nL_:], pm_(7), tekst11[-3:])))
sl11.mu.mem_write(sek_ + 0x1d0, g3b_); sl11.w(GMH, gmh3_); sl11.w(GPA, gpa3_)
pmf({0x6e: 0x8000}); pmf({})
check('plassering: desimal angrer siste plassering (objektet fjernes), angrelista tom', pm_(7) == 0 and pv_ in sl11.fjernet, str((pm_(7), hex(pv_), sl11.fjernet[-3:])))
sl11.enhet = 1; pmf({0x66: 0x8000}); pmf({}); nE_ = len(sl11.laget); sl11.mu.mem_write(sl11.hero + 0x58, struct.pack('<f', hx_ + 10)); pmf({}, 300); nE2_ = len(sl11.laget); sl11.mu.mem_write(sl11.hero + 0x58, struct.pack('<f', hx_ + 40)); pmf({}, 300); nE3_ = len(sl11.laget); pmf({}, 800); nE4_ = len(sl11.laget)
sl11.mu.mem_write(sl11.hero + 0x58, struct.pack('<f', hx_)); sl11.enhet = 0
check('plassering (katalog1-krasj): en person flyttes ikke for 1 m, og lages høyst én gang i sekundet etter 3 m', nE2_ == nE_ and nE3_ == nE_ and nE4_ == nE_ + 1, str((nE_, nE2_, nE3_, nE4_)))
pmf({0x60: 0x8000}); pv2_ = sl11.fjernet[-1]; nl_ = len(sl11.laget); pmf({}); pmf({})
gr_ = [rdu(sl11.mu, CDATA + CS['dpm'] + 4 * (25 + i)) for i in range(8)]
check('plassering (plass2-krasj): fjernede objekter slippes ikke med en gang, men holdes i ringen (minst 3 der nå)', sum(1 for g_ in gr_ if g_) >= 3 and all(rdu(sl11.mu, g_ + 4) >= 1 for g_ in gr_ if g_), str([hex(g_) for g_ in gr_]))
check('plassering: numpad 0 igjen slår av, forhåndsvisningen fjernes, ingenting nytt lages', pm_(0) == 0 and len(sl11.laget) == nl_, str(pm_(0)))
check('plassering: tekst på skjermen via SetConsoleText (0x47a170): på, bytte, plassert, angret, av', tekst11[:1] == ['Placement: Props 1/12: PHX_BARREL_01'] and 'Placement: Props 2/12: PHX_CRATE_01' in tekst11 and 'Placed: PHX_CRATE_01' in tekst11 and 'Undone: ' in tekst11 and tekst11[-1] == 'Placement mode off', str(tekst11))
# kategorier fra skip.ini (GetPrivateProfileIntA/StringA emuleres her)
INI11 = {('plassering', 'kategorier'): '3', ('kat1', 'navn'): 'Barrels', ('kat1', 'antall'): '2', ('kat1', '1'): 'PHX_BARREL_01', ('kat1', '2'): 'PHX_BARREL_02',
         ('kat2', 'navn'): 'Empty', ('kat2', 'antall'): '0', ('kat3', 'navn'): 'People', ('kat3', 'antall'): '1', ('kat3', '1'): 'SHOPKEEPER_01|Shopkeeper'}
def gpi11():
    v_ = INI11.get((cstr(sl11.mu, _S11(0)).decode(), cstr(sl11.mu, _S11(1)).decode())); sl11.mu.reg_write(UC_X86_REG_EAX, int(v_) if v_ is not None else _S11(2))
def gps11():
    v_ = INI11.get((cstr(sl11.mu, _S11(0)).decode(), cstr(sl11.mu, _S11(1)).decode())); v_ = (v_.encode() if v_ is not None else cstr(sl11.mu, _S11(2)))[:_S11(4) - 1]
    sl11.mu.mem_write(_S11(3), v_ + b'\0'); sl11.mu.reg_write(UC_X86_REG_EAX, len(v_))
g1_, g2_ = nat11(16, gpi11), nat11(24, gps11)
def gpa11():
    sl11.mu.reg_write(UC_X86_REG_EAX, {b'GetPrivateProfileIntA': g1_, b'GetPrivateProfileStringA': g2_}.get(cstr(sl11.mu, _S11(1)), 0))
gmh0_, gpa0_ = rdu(sl11.mu, GMH), rdu(sl11.mu, GPA); sl11.w(GMH, nat11(4, lambda: sl11.mu.reg_write(UC_X86_REG_EAX, 0x77))); sl11.w(GPA, nat11(8, gpa11))
tekst11.clear(); sl11.w(CDATA + CS['dpm'] + 4 * 2, 1); sl11.w(CDATA + CS['dpm'] + 4 * 34, 1)
pmf({0x60: 0x8000}); pmf({}); k1_ = sl11.laget[-1][1]; pmf({0x66: 0x8000}); pmf({}); k2_ = sl11.laget[-1][1]; pmf({0x6a: 0x8000}); pmf({}); k3_ = sl11.laget[-1][1]; pmf({0x6a: 0x8000}); pmf({}); k4_ = sl11.laget[-1][1]
check('kategorier: [kat1] Barrels (2) -> 6 gir PHX_BARREL_02 -> * hopper over tom [kat2] til People (SHOPKEEPER_01) -> * tilbake til Barrels', (k1_, k2_, k3_, k4_) == (b'PHX_BARREL_01', b'PHX_BARREL_02', b'SHOPKEEPER_01', b'PHX_BARREL_01') and 'Placement: People 1/1: Shopkeeper' in tekst11 and 'Placement: Barrels 2/2: PHX_BARREL_02' in tekst11, str((k1_, k2_, k3_, k4_, tekst11)))
pmf({0x6f: 0x8000}); pmf({}); k5_ = sl11.laget[-1][1]
check('kategorier: numpad / går bakover (Barrels -> People)', k5_ == b'SHOPKEEPER_01', str(k5_))
INI11[('kat3', '1')] = 'SHOPKEEPER_01|Shopkeeper|PV_9'; pmf({0x6a: 0x8000}); pmf({}); pmf({0x6f: 0x8000}); pmf({}); pvS_ = sl11.laget[-1]; pvO_ = rdu(sl11.mu, CDATA + CS['dpm'] + 4 * 14); nS_ = len(sl11.fjernet); nSl_ = len(sl11.laget)
pmf({0x65: 0x8000}); tidlig_ = [l_[1] for l_ in sl11.laget[nSl_:]]; pmf({}, 500); reS_ = next((l_ for l_ in sl11.laget[nSl_:] if l_[1] == b'SHOPKEEPER_01'), (0, b'', 0, 0))   # plass1: den ekte lages runden etter, så kommer ny forhåndsvisning
check('plass2: 0,2 s etter numpad 5 er verken den ekte eller en ny forhåndsvisning laget (stedfortrederens kollisjon får 0,4 s)', tidlig_ == [], str(tidlig_))
check('stedfortreder (30.12): posten KLASSE|Navn|PV_9 viser PV_9 (statisk); numpad 5 lager SHOPKEEPER_01 på samme sted og fjerner stedfortrederen', pvS_[1] == b'PV_9' and reS_[1] == b'SHOPKEEPER_01' and reS_[2] == pvS_[2] and reS_[3] == pvS_[3] and pvO_ in sl11.fjernet[nS_:], str((pvS_, reS_, hex(pvO_), sl11.fjernet[nS_:])))
# fiender1 (30.12): posten «KLASSE|Navn|PV|L» er en fiende; numpad 9/3 velger nivå (ikke høyde), numpad 5 lager KLASSE_Lnn
INI11[('kat3', '1')] = 'EN_TEST|Enemy|PV_9|L'; pmf({0x6a: 0x8000}); pmf({}); pmf({0x6f: 0x8000}); pmf({}); ph0_ = pm_(5); nT_ = len(tekst11)
pmf({0x69: 0x8000}); pmf({}); tF_ = tekst11[nT_:]; nFl_ = len(sl11.laget); pmf({0x65: 0x8000}); pmf({}, 500); lF2_ = [l_[1] for l_ in sl11.laget[nFl_:]]
check('fiender1: numpad 9 på en fiende øker nivået (10 -> 13) i stedet for høyden og viser «Enemy: level 13»; numpad 5 lager EN_TEST_L13 (forhåndsvisning PV_9)',
      pm_(5) == ph0_ and tF_ and tF_[-1].startswith('Enemy: level 13') and b'EN_TEST_L13' in lF2_, str((pm_(5), ph0_, tF_, lF2_)))
INI11[('kat3', '1')] = 'SHOPKEEPER_01|Shopkeeper|PV_9'
# gud1 (31.12): Home/End i modusen ganger sprintfarten (0xd7f360 / 0xd7f364); tilbake når modusen slås av
rf_ = lambda a_: struct.unpack('<f', struct.pack('<I', rdu(sl11.mu, a_)))[0]; f0_ = (rf_(0xd7f360), rf_(0xd7f364)); nT_ = len(tekst11)
pmf({0x24: 0x8000}); pmf({}); pmf({0x24: 0x8000}); pmf({}); f1_ = (rf_(0xd7f360), rf_(0xd7f364)); tG_ = tekst11[nT_:]
pmf({0x23: 0x8000}); pmf({}); f2_ = rf_(0xd7f360)
pmf({0x60: 0x8000}); pmf({}); f3_ = (rf_(0xd7f360), rf_(0xd7f364))
check('gud1: Home to ganger gir sprintfart x2,0 (svømming også), End gir x1,5, og modus av gir spillets verdier tilbake', abs(f1_[0] - 2 * f0_[0]) < 1e-4 and abs(f1_[1] - 2 * f0_[1]) < 1e-4 and abs(f2_ - 1.5 * f0_[0]) < 1e-4 and f3_ == f0_ and tG_ and tG_[-1].startswith('Sprint speed x2,0'), str((f0_, f1_, f2_, f3_, tG_)))
pmf({0x60: 0x8000}); pmf({}); pmf({0x60: 0x8000}); pmf({}); sl11.w(GMH, gmh0_); sl11.w(GPA, gpa0_)
# lasting (fast1): ny helt -> modusen av, ingen gamle pekere røres
sl11.w(CDATA + CS['dpm'] + 4 * 46, sl11.hero); pmf({0x60: 0x8000}); pmf({}); nL_ = len(sl11.laget); nLf_ = len(sl11.fjernet); on_ = rdu(sl11.mu, CDATA + CS['dpm'])
sl11.w(CDATA + CS['dpm'] + 4 * 46, sl11.hero + 4); pmf({}); pmf({})
check('plassering (lasting): ny helt (spill lastet) slår modusen av; den gamle forhåndsvisningen røres ikke, ingenting nytt lages', on_ == 1 and pm_(0) == 0 and len(sl11.laget) == nL_ and len(sl11.fjernet) == nLf_ and rdu(sl11.mu, CDATA + CS['dpm'] + 4 * 14) == 0, str((on_, pm_(0), len(sl11.laget) - nL_, len(sl11.fjernet) - nLf_)))
pmf({0x60: 0x8000}); pmf({}); pvP_ = rdu(sl11.mu, CDATA + CS['dpm'] + 4 * 14); nPf_ = len(sl11.fjernet); pmf({}, 8000)   # plass1: to runder à 4 s
check('plassering (meny): HUD-en borte i 5 s med samme helt -> forhåndsvisningen fjernes og modusen slås av', pvP_ and pm_(0) == 0 and pvP_ in sl11.fjernet[nPf_:], str((hex(pvP_), pm_(0), sl11.fjernet[nPf_:])))
# faste plasseringer (29.12): [fast] lages én gang per lagring i sektoren med riktig opphav
INI11.update({('fast', 'antall'): '3', ('fast', '1'): 'F1,PHX_BARREL_01,100,200,0,128,0,0', ('fast', '2'): 'F2,PHX_CRATE_01,50,50,0,0,5120,0', ('fast', '3'): 'F3,CHEST_01,300,300,0,0,0,0,AR_QUIVER_36-AR_BULLETS_01:3;WP_BOW_01-WP_MUSKET_02'})
kiste11 = []
def kist11():
    kiste11.append((_S11(0), cstr(sl11.mu, _S11(1)), _S11(2), _S11(3))); sl11.mu.reg_write(UC_X86_REG_EAX, 0)
f_ = nat11(16, kist11); sl11.mu.mem_write(0x8b6a70, b'\xe9' + struct.pack('<i', f_ - (0x8b6a70 + 5)))
sl11.w(GMH, nat11(4, lambda: sl11.mu.reg_write(UC_X86_REG_EAX, 0x77))); sl11.w(GPA, nat11(8, gpa11))
o310b_ = struct.unpack('<2i', sl11.mu.mem_read(sek_ + 0x310, 8)); sl11.mu.mem_write(sek_ + 0x310, struct.pack('<2i', 0, 0))
nF_ = len(sl11.laget); sl11.w(CDATA + CS['dpm'] + 4 * 45, 0); sl11.tast = {}; sl11.t += 50; kallv(L0); lF_ = sl11.laget[nF_:]
check('fast (29.12): posten i sektoren med opphav 0,0 lages (PHX_BARREL_01 på 100, 200, z 0, retning 128); posten med annet opphav ikke; PLF_F1 settes',
      len(lF_) == 2 and lF_[0][1] == b'PHX_BARREL_01' and lF_[0][2] == (100.0, 200.0, 0.0) and lF_[0][3][0] == 128 and sl11.lager.get(sl11.hero, {}).get(b'PLF_F1') == b'1', str((lF_, sl11.lager.get(sl11.hero))))
sl11.w(CDATA + CS['dpm'] + 4 * 45, 0); kallv(L0)
check('fast (kiste): CHEST_01 lages, og innholdet legges i med 0x8b6a70(kisten, klasse, -1, antall): 3 Lead Shot og 1 muskett', len(lF_) == 2 and lF_[1][1] == b'CHEST_01' and [(c, n, b) for _, c, n, b in kiste11] == [(b'AR_QUIVER_36-AR_BULLETS_01', 0xffffffff, 3), (b'WP_BOW_01-WP_MUSKET_02', 0xffffffff, 1)] and len(set(o for o, _, _, _ in kiste11)) == 1, str((lF_, kiste11)))
check('fast (29.12): har helten PLF_F1 og PLF_F3, lages de ikke igjen', len(sl11.laget) == nF_ + 2 and len(kiste11) == 2, str(sl11.laget[nF_:]))
# sett1 (30.12): z = «@X;Y;tillegg» = terrenghøyden i X,Y + tillegg (absolutt), så bryggedeler i vannet står på samme høyde som brygga
INI11.update({('fast', 'antall'): '6', ('fast', '4'): 'F4,PL_TEST_A,400,400,@100;200;0,64,0,0', ('fast', '5'): 'F5,PL_TEST_B,410,400,@100;200;20,0,0,0', ('fast', '6'): 'F6,PL_TEST_C,420,400,@99999;5;0,0,0,0'})
nF_ = len(sl11.laget); sl11.w(CDATA + CS['dpm'] + 4 * 45, 0); sl11.t += 50; kallv(L0); lZ_ = sl11.laget[nF_:]
th_ = struct.unpack('<f', struct.pack('<f', terr_(100, 200)))[0] if 'terr_' in globals() else None
check('sett1: «@100;200;0» gir terrenghøyden i 100,200 (ikke 0), «@100;200;20» 20 høyere, ugyldig punkt = bakken (z 0); retning og opphav leses som før',
      len(lZ_) == 3 and [l_[1] for l_ in lZ_] == [b'PL_TEST_A', b'PL_TEST_B', b'PL_TEST_C'] and lZ_[0][2][2] != 0 and abs(lZ_[1][2][2] - lZ_[0][2][2] - 20) < 1e-3 and lZ_[2][2][2] == 0 and lZ_[0][3][0] == 64 and lZ_[0][2][:2] == (400.0, 400.0), str(lZ_))
for k_ in ('4', '5', '6'): INI11.pop(('fast', k_))
INI11[('fast', 'antall')] = '3'
sl11.mu.mem_write(sek_ + 0x310, struct.pack('<2i', *o310b_)); sl11.w(GMH, gmh0_); sl11.w(GPA, gpa0_)
sl11.tast = {}
check('HUD: kroken 0x80ceeb hopper til hudstub', struct.unpack_from('<i', new, off(0x80ceeb) + 1)[0] + 0x80ceeb + 5 == CS['hudstub'] and new[off(0x80ceeb)] == 0xe9 and new[off(0x80ceeb) + 5] == 0x90)
check('HUD: 0x80d0b4 (runde 18) er urørt', bytes(new[off(0x80d0b4):off(0x80d0b4) + 6]) == bytes(data[off(0x80d0b4):off(0x80d0b4) + 6]))

# runde 21: ditt skip synker ved 0 i helse
sl12 = Slag((3000, 2500), (3700, 2500)); fset(sl12, sj=0, fjern=20); av12 = []
av12 = sl12.avstig
kjor(sl12, 1)
check('synk: ditt skip med full helse synker ikke', not av12 and rdu(sl12.mu, CDATA + CS['dmy'] + 8) == 0)
mid0 = [rdu(sl12.mu, CDATA + CS['dmid'] + 4 * j_) for j_ in range(10)]
sl12.w(CDATA + CS['dmy'] + 4, 0); t12 = sl12.t; kjor(sl12, 3)
S12 = sl12.S
check('synk: mannskapet (som var om bord før) fjernes når skipet ødelegges (runde 22)', any(mid0) and rdu(sl12.mu, CDATA + CS['dmy'] + 8) == 1 and all(rdu(sl12.mu, CDATA + CS['dmid'] + 4 * j_) == 0 for j_ in range(10)), str(mid0) + ' -> ' + str([rdu(sl12.mu, CDATA + CS['dmid'] + 4 * j_) for j_ in range(10)]))
check('synk: helse 0 -> skipet merkes sunket, helten tas fra roret forbi kant-sperra (29b: rett i 0x52c7c6, this = helten) én gang, skipet tines (0x7079c0(båt, 0)) og får fart nedover', rdu(sl12.mu, CDATA + CS['dmy'] + 8) == 1 and len(av12) == 1 and av12[0][1] == sl12.hero and av12[0][2:] == ('tvang',) and S12['v'][2] < -3 and sl12.tin and all(t_[1] == S12['p'] and t_[2] == 0 for t_ in sl12.tin), str((av12, S12['v'], len(sl12.tin))))
kjor(sl12, 18.5)
check('synk (21b): skipet fjernes IKKE (krasjet i spillet), det er fortsatt ditt sunkne skip', S12['p'] not in sl12.fjernet and rdu(sl12.mu, CDATA + CS['dmy']) == S12['p'] and rdu(sl12.mu, CDATA + CS['dmy'] + 8) == 1, str(sl12.fjernet))
sl12.w(sl12.hero + 0x140, S12['p']); n12 = len(av12); kjor(sl12, 0.2)
check('synk (21b): tar du roret på det sunkne skipet, tas helten av igjen', len(av12) > n12)
S12['z'] = rdf(sl12.mu, CDATA + CS['dmy'] + 16) - 340; nt = len(sl12.tin); kjor(sl12, 1)
check('synk (21b): på bunnen (330 under) tines det ikke lenger, så parkeringa kan fryse det', len(sl12.tin) == nt, str(len(sl12.tin) - nt))
kjor(sl12, 9)
check('synk (29f): ditt sunkne skip fjernes ikke (krasjet i spillet ved 0x7abdca), også etter 30 s', S12['p'] not in sl12.fjernet and rdu(sl12.mu, CDATA + CS['dmy']) == S12['p'], str(sl12.fjernet))
sl13 = Slag((3000, 2500), (3700, 2500)); fset(sl13, sj=0); kjor(sl13, 0.5); sl13.w(CDATA + CS['dmy'] + 4, struct.unpack('<I', struct.pack('<f', 3.0))[0]); kjor(sl13, 1)
check('synk: helse 3 (over synk_ved 0) synker ikke', rdu(sl13.mu, CDATA + CS['dmy'] + 8) == 0)

# runde 23: ingen avstigning i skipskamp
sl14 = Slag((3000, 2500), (3600, 2500)); fset(sl14, sj=0); kjor(sl14, 3)
def avst14():
    sp_ = STACK + 0x80000; sl14.mu.mem_write(sp_, struct.pack('<I', STOP)); sl14.mu.reg_write(UC_X86_REG_ESP, sp_); sl14.mu.reg_write(UC_X86_REG_ECX, sl14.hero)
    sl14.mu.emu_start(CS['avstub'], STOP, count=200000); return sl14.mu.reg_read(UC_X86_REG_ESP) == sp_ + 4
st14 = sl14.fienden()['state']; n0 = len(sl14.avstig); ok14 = avst14()
check('kamp: fienden har deg som mål (tilstand %d): roret kan ikke forlates (ingen avstigning, stakken i orden)' % st14, ok14 and st14 in (1, 2, 4) and len(sl14.avstig) == n0 and rdu(sl14.mu, sl14.hero + 0x140) == sl14.S['p'])
# 29c: helten går fra roret midt i kampen -> fienden flykter (tilstand 3), øker avstanden og skyter ikke
d29 = sl14.avst(); sl14.w(sl14.hero + 0x140, 0); sk29 = sl14.antall(struct.pack('<I', 0x594b5346)); kjor(sl14, 6)
check('fiende (29c): du går fra roret i kamp -> fienden flykter (tilstand 3), avstanden øker, ingen nye salver', sl14.fienden()['state'] == 3 and sl14.avst() > d29 + 40 and sl14.antall(struct.pack('<I', 0x594b5346)) == sk29, str((sl14.fienden()['state'], round(d29), round(sl14.avst()), sk29, sl14.antall(struct.pack('<I', 0x594b5346)))))
zr29 = rdf(sl14.mu, CDATA + CS['dzr']); sl14.S['z'] -= 300; sl14.sync(sl14.S); kjor(sl14, 3)
check('fiende (29d): ditt skip synker 300 mens du er av roret -> fiendens flytehøyde (zref) står stille, fienden synker ikke med', abs(rdf(sl14.mu, CDATA + CS['dzr']) - zr29) < 0.01 and abs(sl14.F['z'] - (zr29)) < 40, str((zr29, rdf(sl14.mu, CDATA + CS['dzr']), sl14.F['z'])))
fj29 = []
for _ in range(90):
    kjor(sl14, 1)
    if sl14.F['p'] in sl14.fjernet: break
check('fiende (29e): det flyktende skipet fjernes fra spillet når det er utenfor rekkevidde (3000)', sl14.F['p'] in sl14.fjernet and sl14.fienden()['boat'] == 0, str((sl14.fjernet, round(sl14.avst()))))
sl15 = Slag((3000, 2500), (3700, 2500)); fset(sl15, sj=0); sl15.w(sl15.F['p'] + 8, rdu(sl15.mu, sl15.F['p'] + 8) & ~1); kjor(sl15, 1)
sp_ = STACK + 0x80000; sl15.mu.mem_write(sp_, struct.pack('<I', STOP)); sl15.mu.reg_write(UC_X86_REG_ESP, sp_); sl15.mu.reg_write(UC_X86_REG_ECX, sl15.hero); sl15.mu.emu_start(CS['avstub'], STOP, count=200000)
check('ingen kamp: avstigning som før (0x52c7c0 med helten)', len(sl15.avstig) == 1 and sl15.avstig[0][1] == sl15.hero)
check('avstigningskallet 0x52e2c5 går til avstub', struct.unpack_from('<i', new, off(0x52e2c5) + 1)[0] + 0x52e2c5 + 5 == CS['avstub'])
diff = [i for i in range(len(orig)) if orig[i] != new[i]]
allowed = set(HHDR) | set(range(off(0x525a88) + 1, off(0x525a88) + 5))
for a, n in (*HSITES, (TSITE, 5), (VSITE, 5), (WSITE, 6), (CODE, len(code)), (ENDF, 6), (HCODE, len(hcode)), (VCODE, len(vcode)), (KCODE, len(kcode)), (KCODE + 0x100, len(kcode2)), (VTSTUB, len(vtcode)), (VTE, 4), (VT2, len(v2code)), (KEEPC, len(kccode)), (VTE2, 4), (K, 4 * len(KV)), (G_TZ, 0), (TCODE, len(tcode)), (K_VEGG, 4), (FCODE, len(fcode)), (FD, 0x300), (CADR, len(cbin)), (C2ADR, len(c2bin)), (C3ADR, len(c3bin)), (C4ADR, len(c4bin)), (C5ADR, len(c5bin)), (HUDK, 6), (LOSK, 5), (AVSK, 5), (VENDK, 8), (TALEK, 6), (G_LADE, 4), (TAB, 4 * len(TABV)), (TRH, 0), (S_TRLOG, 0), (V, 0), (SL_M, 0)): allowed |= set(range(off(a), off(a) + n))
for a, b in STRS.items(): allowed |= set(range(off(a), off(a) + len(b)))
# vendor steg 1: Create RC_SHIP_VENDOR gir butikk med kanonkuler og mannskap; andre objekter røres ikke
def create16(q, navn):
    sp_ = STACK + 0x80000; nm = q.h.alloc(32, navn + b'\0')
    q.mu.mem_write(sp_, struct.pack('<I3fiiii', nm, 100.0, 200.0, 0.0, 0, 1, -1, 1) + struct.pack('<I', STOP) + b'\0' * 28)
    q.mu.reg_write(UC_X86_REG_ESP, sp_); q.mu.reg_write(UC_X86_REG_ECX, q.sek[0]); n0 = len(q.butikk)
    q.mu.emu_start(VENDK, STOP, count=400000)
    return q.mu.reg_read(UC_X86_REG_EAX), q.mu.reg_read(UC_X86_REG_ESP) - sp_, q.butikk[n0:]
sl16 = Slag((3000, 2500), (3700, 2500)); fset(sl16, sj=0); kjor(sl16, 0.2)
o16, d16, b16 = create16(sl16, b'RC_SHIP_VENDOR')
check('vendor: Create RC_SHIP_VENDOR -> objektet returneres, stakken som ret 0x1c (8 arg + retur + 7 arg)', o16 and d16 == 4 * 8 + 4 + 0x1c and sl16.laget[-1][1] == b'RC_SHIP_VENDOR', str((hex(o16), d16)))
check('vendor (24i): butikktype 50 (50,1,1), RC_CANNONBALL x300 og RC_CREW x20 legges inn, pris/antall settes på nytt (shop->0x53f940(1)), butikken åpnes, samtaleenhet (0x8b26e0(unit, 0))', b16 == [('lag', o16, 50, 1, 1), ('vare', o16, 'RC_CANNONBALL', 0, 300), ('vare', o16, 'RC_CREW', 0, 20), ('pris', rdu(sl16.mu, o16 + 0x198), 1), ('apne', o16, 1), ('samtale', o16, 0)], str(b16))
o16b, d16b, b16b = create16(sl16, b'RC_SKONNERT_01')
check('vendor: Create av noe annet (RC_SKONNERT_01) gir ingen butikk og samme retur', o16b and d16b == d16 and b16b == [], str(b16b))
sl16.w(o16 + 0xc, rdu(sl16.mu, o16 + 0xc)); n16 = len(sl16.butikk); sl16.mu.reg_write(UC_X86_REG_EAX, 0)
check('vendor: kroken 0x8f6d54 er jmp vendstub + 3 nop, 0x8f6d5c (xor eax,eax) urørt', new[off(VENDK)] == 0xe9 and struct.unpack_from('<i', new, off(VENDK) + 1)[0] + VENDK + 5 == CS['vendstub'] and bytes(new[off(VENDK) + 5:off(VENDK) + 10]) == b'\x90\x90\x90\x33\xc0')
# 24c: samtale med handleren åpner handelsvinduet; andre samtaleenheter går videre som før
def tale16(q, u, ra=0x64dead, h=None):
    for adr_, reg_ in ((0x62ea9a, b'\xb8\x9a\x00\x00\x00'), (0x62ea8a, b'\xbb\x8a\x00\x00\x00')):
        q.mu.mem_write(adr_, reg_ + b'\xe9' + struct.pack('<i', STOP - (adr_ + 10)))
    pl_ = q.h.alloc(16); p4_ = q.h.alloc(16); arr_ = q.h.alloc(16); q.w(pl_ + 4, p4_); q.w(arr_, pl_); q.w(0xd6d42c, 0); q.w(0xd6da34, 1); q.w(0xd6da30, arr_)
    sp_ = STACK + 0x80000; q.mu.mem_write(sp_, struct.pack('<3I', 0x11, 0x22, ra)); q.mu.reg_write(UC_X86_REG_ESP, sp_); q.mu.reg_write(UC_X86_REG_ESI, u); q.mu.reg_write(UC_X86_REG_EDI, q.hero if h is None else h); q.mu.reg_write(UC_X86_REG_EAX, 0); q.mu.reg_write(UC_X86_REG_EBX, 0); n0 = len(q.butikk)
    q.mu.emu_start(TALEK, STOP, count=400000)
    return q.mu.reg_read(UC_X86_REG_EAX), q.mu.reg_read(UC_X86_REG_EBX), q.mu.reg_read(UC_X86_REG_ECX), q.mu.reg_read(UC_X86_REG_ESP) - sp_, q.mu.reg_read(UC_X86_REG_ESI), q.butikk[n0:], p4_
sl16.w(0xddbf90, o16b); sl16.tast[0x20] = 0x8000; r16i = tale16(sl16, o16, ra=0x65740a)
check('samtale (29.12): space trykket, men spillets valgte mål [0xddbf90] er en annen enhet (ingen interact-ikon på handleren) -> åpnes ikke, går videre som før', r16i[1] == 0x8a and r16i[5] == [], str(r16i[:6]))
sl16.tast[0x20] = 0; tale16(sl16, o16, ra=0x65740a); sl16.w(0xddbf90, 0); sl16.tast[0x20] = 0x8000; r16j = tale16(sl16, o16, ra=0x65740a)
check('samtale (29.12): space trykket uten noe valgt mål ([0xddbf90] = 0) -> åpnes ikke', r16j[1] == 0x8a and r16j[5] == [], str(r16j[:6]))
sl16.tast[0x20] = 0; tale16(sl16, o16, ra=0x65740a)
sl16.w(0xddbf90, o16); sl16.tast[0x20] = 0x8000; r16 = tale16(sl16, o16, ra=0x65740a)
check('samtale (24f): space trykket mens handleren er i siktet -> handelsvinduet åpnes (0x85fa50([spiller+4], 0, handleren)), retur 1 via 0x62ea9a, stakk og esi urørt', r16[0] == 0x9a and r16[3] == 0 and r16[4] == o16 and r16[5] == [('dialog', r16[6], 0, o16)], str(r16[:6]))
sl16.w(o16 + 0x3f4, 0x5678); r16h = tale16(sl16, o16, ra=0x65740a)
check('samtale (24f): space fortsatt holdt nede -> åpnes ikke på nytt, går videre som før', r16h[1] == 0x8a and r16h[2] == 0x5678 and r16h[5] == [], str(r16h[:6]))
sl16.tast[0x20] = 0; r16s = tale16(sl16, o16, ra=0x65740a)
check('samtale (24f): uten space -> bare markørsjekken som før', r16s[1] == 0x8a and r16s[5] == [], str(r16s[:6]))
sl16.tast[0x20] = 0x8000; r16k = tale16(sl16, o16, ra=0x65740a, h=o16b)
check('samtale (24f): en annen enhet enn helten ser på handleren -> åpnes ikke', r16k[1] == 0x8a and r16k[5] == [], str(r16k[:6]))
sl16.tast[0x20] = 0; tale16(sl16, o16, ra=0x65740a); sl16.tast[0x20] = 0x8000; r16c = tale16(sl16, o16, ra=0x65740a)
check('samtale (24f): nytt trykk innen 1 s -> åpnes ikke', r16c[1] == 0x8a and r16c[5] == [], str(r16c[:6]))
sl16.t += 1500; sl16.tast[0x20] = 0; tale16(sl16, o16, ra=0x65740a); sl16.tast[0x20] = 0x8000; r16n = tale16(sl16, o16, ra=0x64dead)
check('samtale (24f): nytt trykk etter 1 s -> åpnes igjen', r16n[0] == 0x9a and len(r16n[5]) == 1, str(r16n[:6]))
sl16.tast[0x20] = 0
vl16 = sl16.mu.mem_read(CDATA + CS['dvl'], 48); print('vendorlogg', struct.unpack('<10i2I', vl16))
check('vendor-logg: handleren laget, butikk finnes, åpnet 2 ganger', struct.unpack('<10i2I', vl16)[1] >= 1 and struct.unpack('<10i2I', vl16)[2] == 1 and struct.unpack('<10i2I', vl16)[8] == 2)
sl16.w(o16b + 0x3f4, 0x1234); r16b = tale16(sl16, o16b)
check('samtale (24c): annen samtaleenhet -> som før (ecx = unit+0x3f4, videre ved 0x62ea8a), ingen dialog', r16b[1] == 0x8a and r16b[2] == 0x1234 and r16b[3] == 0 and r16b[5] == [], str(r16b[:6]))
# 30.12: handlere fra skip.ini [butikker]/[butikkN] (vend2) og samtale for dem
INI16 = {('butikker', 'antall'): '2', ('butikk1', 'klasse'): 'SHOPKEEPER_01', ('butikk1', 'type'): '11', ('butikk1', 'antall'): '2', ('butikk1', '1'): 'WP_SWORD_5', ('butikk1', '2'): 'AR_QUIVER_36:5',
         ('butikk2', 'klasse'): 'RC_GUN_DEALER', ('butikk2', 'type'): '51', ('butikk2', 'antall'): '1', ('butikk2', '1'): 'WP_BOW_01-WP_MUSKET_01:2'}
_S16 = lambda i: rdu(sl16.mu, sl16.mu.reg_read(UC_X86_REG_ESP) + 4 + 4 * i)
def nat16(n, cb):
    a_ = sl16.h.alloc(16, b'\x90' + (b'\xc2' + struct.pack('<H', n) if n else b'\xc3')); sl16.mu.hook_add(4, lambda *_: cb(), None, a_, a_); return a_
def gpi16():
    v_ = INI16.get((cstr(sl16.mu, _S16(0)).decode(), cstr(sl16.mu, _S16(1)).decode())); sl16.mu.reg_write(UC_X86_REG_EAX, int(v_) if v_ is not None else _S16(2))
def gps16():
    v_ = INI16.get((cstr(sl16.mu, _S16(0)).decode(), cstr(sl16.mu, _S16(1)).decode())); v_ = (v_.encode() if v_ is not None else cstr(sl16.mu, _S16(2)))[:_S16(4) - 1]
    sl16.mu.mem_write(_S16(3), v_ + b'\0'); sl16.mu.reg_write(UC_X86_REG_EAX, len(v_))
g16a, g16b = nat16(16, gpi16), nat16(24, gps16)
gmh16, gpa16 = rdu(sl16.mu, GMH), rdu(sl16.mu, GPA)
sl16.w(GMH, nat16(4, lambda: sl16.mu.reg_write(UC_X86_REG_EAX, 0x77))); sl16.w(GPA, nat16(8, lambda: sl16.mu.reg_write(UC_X86_REG_EAX, {b'GetPrivateProfileIntA': g16a, b'GetPrivateProfileStringA': g16b}.get(cstr(sl16.mu, _S16(1)), 0))))
sl16.klasseid = 1
oS, dS, bS = create16(sl16, b'SHOPKEEPER_01'); oG, dG, bG = create16(sl16, b'RC_GUN_DEALER'); oC, dC, bC = create16(sl16, b'CITIZEN_10_1')
check('butikk (30.12): SHOPKEEPER_01 fra [butikk1] får butikktype 11, varene WP_SWORD_5 x1 og AR_QUIVER_36 x5, pris på nytt, åpnes, samtaleenhet', bS == [('lag', oS, 11, 1, 1), ('vare', oS, 'WP_SWORD_5', 0, 1), ('vare', oS, 'AR_QUIVER_36', 0, 5), ('pris', rdu(sl16.mu, oS + 0x198), 1), ('apne', oS, 1), ('samtale', oS, 0)], str(bS))
check('butikk (30.12): RC_GUN_DEALER fra [butikk2] får butikktype 51 og 2 musketter; CITIZEN_10_1 (ikke i lista) får ingen butikk', bG[:2] == [('lag', oG, 51, 1, 1), ('vare', oG, 'WP_BOW_01-WP_MUSKET_01', 0, 2)] and len(bG) == 5 and bC == [], str((bG, bC)))
sl16.t += 1500; sl16.w(0xddbf90, oS); sl16.tast[0x20] = 0; tale16(sl16, oS, ra=0x65740a); sl16.tast[0x20] = 0x8000; rS = tale16(sl16, oS, ra=0x65740a)
check('samtale (30.12): space mot SHOPKEEPER_01 (butikk, uten eget samtaleobjekt) åpner handelsvinduet', rS[0] == 0x9a and rS[5] == [('dialog', rS[6], 0, oS)], str(rS[:6]))
sl16.t += 1500; sl16.w(oS + 0x3f4, 0x4444); sl16.tast[0x20] = 0; tale16(sl16, oS, ra=0x65740a); sl16.tast[0x20] = 0x8000; rQ = tale16(sl16, oS, ra=0x65740a)
check('samtale (30.12): har enheten spillets eget samtaleobjekt (+0x3f4), går den videre som før', rQ[1] == 0x8a and rQ[2] == 0x4444 and rQ[5] == [], str(rQ[:6]))
sl16.tast[0x20] = 0; sl16.w(GMH, gmh16); sl16.w(GPA, gpa16); sl16.klasseid = 0
# 25: kanonkuler brukes (3 per bredside, pakke = 100)
def fjern25(q):
    if getattr(q, 'fj25', 0): return
    f_ = q.h.alloc(16, b'\x90\xc2\x0c\x00'); q.fj25 = 1
    q.mu.hook_add(4, lambda *_: q.butikk.append(('fjern', q.mu.reg_read(UC_X86_REG_ECX)) + struct.unpack('<3I', q.mu.mem_read(q.mu.reg_read(UC_X86_REG_ESP) + 4, 12))), None, f_, f_)
    q.mu.mem_write(0x6481b0, b'\xe9' + struct.pack('<i', f_ - (0x6481b0 + 5)))
def kule25(q, side=1):
    fjern25(q)
    sp_ = STACK + 0x80000; q.mu.mem_write(sp_, struct.pack('<2I', STOP, side & 0xffffffff)); q.mu.reg_write(UC_X86_REG_ESP, sp_); n0 = len(q.butikk)
    q.mu.emu_start(CS['c_kuler'], STOP, count=200000); return q.mu.reg_read(UC_X86_REG_EAX), q.butikk[n0:]
def inv25(q, par):
    l_ = q.h.alloc(0x2c * 4); q.w(q.hero + 0xa2c, l_); q.w(q.hero + 0xa30, len(par))
    for i_, (id_, n_) in enumerate(par): q.w(l_ + i_ * 0x2c + 4, id_); q.mu.mem_write(l_ + i_ * 0x2c + 0x18, struct.pack('<H', (n_ ^ 0x6a39) & 0xffff))
    return l_
q25 = alene(); r25 = kule25(q25)
check('kuler (25): uten RC_CANNONBALL-klassen (vendor-pakka mangler) -> salven går som før, ingenting fjernes', r25 == (1, []), str(r25))
q25 = alene(); q25.kuleid = 900; inv25(q25, [(77, 4), (900, 2)]); r25 = kule25(q25)
check('kuler (25): tomt magasin + 2 pakker -> én pakke tas (hero->0x6481b0(900, -1, 1)), salven går', r25 == (1, [('fjern', q25.hero, 900, 0xffffffff, 1)]), str(r25))
rr25 = [kule25(q25) for _ in range(32)]
check('kuler (25): 100 kuler = 33 salver; de 32 neste bruker magasinet uten nye pakker', all(x == (1, []) for x in rr25), str(rr25[:3]))
r25 = kule25(q25)
check('kuler (25): 1 kule igjen -> neste pakke tas', r25[0] == 1 and len(r25[1]) == 1, str(r25))
q25 = alene(); q25.kuleid = 900; inv25(q25, [(900, 0), (77, 9)]); r25 = kule25(q25)
check('kuler (25): ingen pakker -> ingen salve (0), ingenting fjernes', r25 == (0, []), str(r25))
q25 = alene(); q25.kuleid = 900; q25.w(q25.hero + 0xa2c, 0); r25 = kule25(q25)
check('kuler (25): tomt inventar (liste 0) -> ingen salve, ingen krasj', r25 == (0, []), str(r25))
check('kuler (25): pekeren FKULE (FCODE+25) = c_kuler, og skudd kaller den (ff 15)', struct.unpack_from('<I', new, off(FKULE))[0] == CS['c_kuler'] and (b'\xff\x15' + struct.pack('<I', FKULE)) in bytes(new))
check('bare de to krokene, ny kode, konstanter og strenger endret', set(diff) <= allowed, '%d byte' % len(diff))
print('resultat: %d/%d PASS' % (sum(res), len(res)))
if not all(res): sys.exit('STOPP')
open(OUT, 'xb').write(new); print('ut', OUT, sha(bytes(new)))
