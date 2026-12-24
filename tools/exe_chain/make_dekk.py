"""DEKK: egen kokt kollisjonsaktør (kinematisk trianglemesh) for RC-skonnerten når den står parkert.
Bygger på ..._RF14_exit40_park.exe (sha 43c01c5f...). Lager en NY exe; inn-fila røres ikke.

Spor 1, revidert livssyklus (doc rc-skonnert-fase3-dekk):
  - Dekket er bare aktivt mens skipet er parkert (ingen fører) og skroget er frosset (0x7e).
  - Alle DEKK-rutiner kaller TW2s egen vakt 0x414050 først: da pågår ingen PhysX-simulering mens posen leses/skrives.
  - Dekket slås på (clearActorFlag 1) som siste steg, etter at posen er kopiert fra skroget.
Kroker (alle kallerstatninger):
  H1  0x7aaa0d  SetDriver: dekk AV + skrogformer tilbake (før original frys)
  H3  0x7ab227  vt[12] (kaster fører): samme som H1
  H2  0x7abd38  tick ved teller 0 (erstatter PARK): fører -> dekk AV + original 0x7079c0(0);
                ingen fører + RC-skrog -> kollisjon PÅ, frys, PARK_ON; ellers gammel PARK (0xf10000)
  H4  vt[67] 0xca4488 (teleport 0x70bbe0): etter originalen synkroniseres dekkets pose på nytt
  R   0x5c7a8a  0x5c7a80 (frigjøring av skrogaktører): dekket frigjøres først, innslaget slettes
  G1  0x707a46  clearBodyFlag(0x7e) i 0x7079c0   } hoppes over for et parkert RC-skrog med dekk på
  G2  0x70977b  clearBodyFlag(0x7e) i 0x7096a0   }
  G3  0x4fde47  clearBodyFlag(0x7e) i 0x4fdd40   }
  GS  0x7097db / 0x70984f  shape->setGroup(3/2) i 0x7096a0: for parkert skrog huskes gruppen, 14 beholdes
  V   0x7abd4d  hver tick: avviker skrogposen fra lagret pose -> dekk AV (fail-closed for antakelse A1)
Feiler noe (ingen SDK, createTriangleMesh/createActor = NULL, full tabell, feil formantall, ikke frosset), lages
ikke noe dekk og skroget beholder dagens exit40_park-oppførsel.
usage: make_dekk.py <exit40_park inn> <dekk_mesh.bin> <ut>"""
import struct, hashlib, sys, pefile, keystone
IN, MESH, OUT = sys.argv[1:4]
DIAG = len(sys.argv) > 4 and sys.argv[4] == 'logg'     # diagnosevariant: skriver dekk_logg.txt i spillmappa
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); orig = bytes(data); mesh = open(MESH, 'rb').read()
pe = pefile.PE(IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - IB)
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('PASS' if ok else 'FAIL', n, info)

# ---- adresser --------------------------------------------------------------------------------------------------
S = 0xf1c000                                     # ny seksjon .dekk rett etter .reloc
MESH_PTR, MESH_FAIL, STREAM_POS = S + 0x1800, S + 0x1804, S + 0x1808
TMPPOSE, TAG, STREAM_OBJ, STREAM_VT = S + 0x1840, S + 0x1880, S + 0x1890, S + 0x18a0
SHAPE_VT, SHAPEPTRS, ACTORDESC, BODYDESC, SHAPEDESC = S + 0x1900, S + 0x1940, S + 0x1980, S + 0x1a00, S + 0x1a90
ABSMASK, EPS_T, EPS_R = S + 0x1b10, S + 0x1b20, S + 0x1b24
TABLE, NENT, ESZ = S + 0x2000, 8, 0x200
MESHDATA, LEN = S + 0x3000, len(mesh)
NSHAPES, MAXG = 148, 160
F_414050, F_7079C0, F_PARK, F_TELE, SDKP = 0x414050, 0x7079c0, 0xf10000, 0x70bbe0, 0xe25440
VT_SLOT = 0xca4488
LOGN, LOGBUF, LOGNAME, HEXCH, LOGW = S + 0x1b40, S + 0x1b50, S + 0x1b80, S + 0x1ba0, S + 0x1b44
IAT_CREATEFILE, IAT_WRITEFILE, IAT_CLOSE, IAT_TICK = 0xc7c230, 0xc7c178, 0xc7c204, 0xc7c234
def LG(code, src):
    if not DIAG: return ''
    return 'pushfd\npushad\npush %s\npush %#x\ncall dlog\nadd esp, 8\npopad\npopfd\n' % (src, code)

# ---- forhåndssjekk av inn-fil og patchsteder -------------------------------------------------------------------
check('inn = exit40_park (43c01c5f...)', sha(orig).startswith('43c01c5f80b1c213'))
def at(v, n): return bytes(data[off(v):off(v) + n])
rel = lambda src, dst: struct.pack('<i', dst - (src + 5))
check('H1 0x7aaa0d = call 0x7079c0', at(0x7aaa0d, 5) == b'\xe8' + rel(0x7aaa0d, F_7079C0))
check('H3 0x7ab227 = call 0x7079c0', at(0x7ab227, 5) == b'\xe8' + rel(0x7ab227, F_7079C0))
check('H2 0x7abd38 = call PARK + 4 nop', at(0x7abd38, 9) == b'\xe8' + rel(0x7abd38, F_PARK) + b'\x90' * 4)
check('R 0x5c7a8a = call 0x414050', at(0x5c7a8a, 5) == b'\xe8' + rel(0x5c7a8a, F_414050))
check('G1 0x707a46 = mov edx,[esi]; mov eax,[edx+0x168]; push 7e; mov ecx,esi; call eax', at(0x707a46, 14) == bytes.fromhex('8b168b82680100006a7e8bceffd0'))
check('G2 0x70977b = mov edx,[eax+0x168]; jmp 0x709789', at(0x70977b, 8) == bytes.fromhex('8b9068010000eb06'))
check('G2 0x709789 = push 7e; mov ecx,esi; call edx', at(0x709789, 6) == bytes.fromhex('6a7e8bceffd2'))
check('GS 0x7097db = mov edx,[eax]; mov ecx,eax; mov eax,[edx+8]; push 3; call eax', at(0x7097db, 11) == bytes.fromhex('8b108bc88b42086a03ffd0'))
check('GS 0x70984f = ... push 2; call eax', at(0x70984f, 11) == bytes.fromhex('8b108bc88b42086a02ffd0'))
check('G3 0x4fde47 = mov edx,[esi]; mov eax,[edx+0x168]; push 7e; jmp 0x4fde65', at(0x4fde47, 12) == bytes.fromhex('8b168b82680100006a7eeb12'))
check('G3 0x4fde65 = mov ecx,esi; call eax; inc edi', at(0x4fde65, 5) == bytes.fromhex('8bceffd047'))
check('V 0x7abd4d = mov eax,[esi+0x168]', at(0x7abd4d, 6) == bytes.fromhex('8b8668010000'))
check('vt[67] 0xca4488 = 0x70bbe0', struct.unpack('<I', at(VT_SLOT, 4))[0] == F_TELE)
last = pe.sections[-1]
check('siste seksjon er .reloc og slutter før 0xf1c000', last.Name.startswith(b'.reloc') and IB + last.VirtualAddress + last.Misc_VirtualSize <= S)
hdr = pe.sections[-1].get_file_offset() + 40
check('plass til ett seksjonshode til', hdr + 40 <= pe.OPTIONAL_HEADER.SizeOfHeaders and not any(data[hdr:hdr + 40]))
check('fila slutter ved siste seksjons rådata', len(data) == last.PointerToRawData + last.SizeOfRawData)
check('kokt mesh starter med NXS\\x01MESH', mesh[:8] == b'NXS\x01MESH')

# ---- kode -------------------------------------------------------------------------------------------------------
DIAGCODE = f"""
diag_hull:                  ; (båt): logger hvorfor find_hull eventuelt sier nei
    push esi
    push edi
    push ebx
    mov esi, dword ptr [esp+16]
{LG(0x11, 'dword ptr [esi+0x9c]')}
    mov edi, dword ptr [esi+0x9c]
    test edi, edi
    jz dh_end
    movzx eax, byte ptr [edi+0x78]
{LG(0x12, 'eax')}
    mov eax, dword ptr [edi+0x50]
    sub eax, dword ptr [edi+0x4c]
{LG(0x13, 'eax')}
    test byte ptr [edi+0x78], 0xc
    jz dh_end
    mov ebx, dword ptr [edi+0x4c]
dh_l:
    cmp ebx, dword ptr [edi+0x50]
    jae dh_end
    mov eax, dword ptr [ebx]
    test eax, eax
    jz dh_n
    mov eax, dword ptr [eax]
{LG(0x14, 'eax')}
    test eax, eax
    jz dh_n
    push eax
    mov ecx, eax
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x74]
    movzx eax, al
{LG(0x15, 'eax')}
    pop ecx
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
{LG(0x16, 'eax')}
dh_n:
    add ebx, 4
    jmp dh_l
dh_end:
    pop ebx
    pop edi
    pop esi
    ret

dlog:                       ; (kode, verdi): legger "DEKK kode verdi tick" til dekk_logg.txt (høyst 4000 linjer)
    cmp dword ptr [{LOGN:#x}], 4000
    jae dl_r0
    inc dword ptr [{LOGN:#x}]
    push ebx
    push esi
    push edi
    mov edi, {LOGBUF:#x}
    mov dword ptr [edi], 0x4b4b4544
    mov byte ptr [edi+4], 0x20
    add edi, 5
    mov eax, dword ptr [esp+16]
    call dl_hex
    mov byte ptr [edi], 0x20
    inc edi
    mov eax, dword ptr [esp+20]
    call dl_hex
    mov byte ptr [edi], 0x20
    inc edi
    call dword ptr [{IAT_TICK:#x}]
    call dl_hex
    mov word ptr [edi], 0x0a0d
    push 0
    push 0x80
    push 4
    push 0
    push 3
    push 4
    push {LOGNAME:#x}
    call dword ptr [{IAT_CREATEFILE:#x}]
    cmp eax, -1
    je dl_r
    mov ebx, eax
    push 0
    push {LOGW:#x}
    push 33
    push {LOGBUF:#x}
    push ebx
    call dword ptr [{IAT_WRITEFILE:#x}]
    push ebx
    call dword ptr [{IAT_CLOSE:#x}]
dl_r:
    pop edi
    pop esi
    pop ebx
dl_r0:
    ret
dl_hex:                     ; eax -> 8 hex-tegn på [edi], edi += 8
    mov ecx, 8
dlh_l:
    rol eax, 4
    mov edx, eax
    and edx, 0xf
    mov dl, byte ptr [edx+{HEXCH:#x}]
    mov byte ptr [edi], dl
    inc edi
    dec ecx
    jnz dlh_l
    ret
""" if DIAG else ""
GCJ = "    jmp gc_r\n" if DIAG else ""
DH = ("push esi\ncall diag_hull\nadd esp, 4\n") if DIAG else ""
ASM = f"""
h1:                         ; ecx = båt, [esp+4] = 1 (til 0x7079c0)
    pushad
    push ecx
    call av_core
    add esp, 4
    popad
    jmp {F_7079C0:#x}

h2:                         ; esi = båt (kalt fra 0x7abd38, skal returnere til 0x7abd41)
{LG(0x0f, 'dword ptr [esi+0x17c]')}    cmp dword ptr [esi+0x17c], 0
    je h2_park
    pushad
    push esi
    call av_core
    add esp, 4
    popad
    push 0
    mov ecx, esi
    call {F_7079C0:#x}
    ret
h2_park:
    pushad
{DH}    push esi
    call find_hull
    add esp, 4
{LG(0x17, 'eax')}    test eax, eax
    jnz h2_rc
    popad
    jmp {F_PARK:#x}
h2_rc:
    mov edi, eax
    push 1
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x68]
    push 0x7e
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x164]
    push edi
    push esi
    call park_on
    add esp, 8
    popad
    ret

r_stub:                     ; esi = fysikkobjekt (0x5c7a80)
    call {F_414050:#x}
    pushad
    push esi
    call r_core
    add esp, 4
    popad
    ret

g_clear:                    ; esi = aktør; erstatter clearBodyFlag(0x7e)
    pushad
    push esi
    call is_parked
    add esp, 4
    test eax, eax
    jnz gc_skip
    push 0x7e
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x168]
{GCJ}gc_skip:
{LG(0x60, 'esi')}gc_r:
    popad
    ret

gset:                       ; [esp+4] = gruppe, eax = form, esi = aktør; erstatter shape->setGroup(g)
    pushad
    mov ebx, dword ptr [esp+36]
    push esi
    call is_parked
    add esp, 4
    test eax, eax
    jz gs_set
    mov dword ptr [eax+0x10], ebx
    jmp gs_r
gs_set:
    mov ecx, dword ptr [esp+28]
    push ebx
    mov eax, dword ptr [ecx]
    call dword ptr [eax+8]
gs_r:
    popad
    ret 4

v_stub:                     ; esi = båt; erstatter mov eax,[esi+0x168] - alt bevares
    pushfd
    pushad
    sub esp, 128
    movdqu xmmword ptr [esp], xmm0
    movdqu xmmword ptr [esp+16], xmm1
    movdqu xmmword ptr [esp+32], xmm2
    movdqu xmmword ptr [esp+48], xmm3
    movdqu xmmword ptr [esp+64], xmm4
    movdqu xmmword ptr [esp+80], xmm5
    movdqu xmmword ptr [esp+96], xmm6
    movdqu xmmword ptr [esp+112], xmm7
    push esi
    call v_core
    add esp, 4
    movdqu xmm0, xmmword ptr [esp]
    movdqu xmm1, xmmword ptr [esp+16]
    movdqu xmm2, xmmword ptr [esp+32]
    movdqu xmm3, xmmword ptr [esp+48]
    movdqu xmm4, xmmword ptr [esp+64]
    movdqu xmm5, xmmword ptr [esp+80]
    movdqu xmm6, xmmword ptr [esp+96]
    movdqu xmm7, xmmword ptr [esp+112]
    add esp, 128
    popad
    popfd
    mov eax, dword ptr [esi+0x168]
    ret

h4_stub:                    ; thiscall, 3 arg (som 0x70bbe0)
    push esi
    mov esi, ecx
    push dword ptr [esp+16]
    push dword ptr [esp+16]
    push dword ptr [esp+16]
    mov ecx, esi
    call {F_TELE:#x}
    push eax
    pushad
    push esi
    call h4_core
    add esp, 4
    popad
    pop eax
    pop esi
    ret 0xc

; ---------------- kjerne (cdecl, bevarer ebx/esi/edi/ebp) ----------------
find_hull_any:              ; (båt) -> skrogaktør med {NSHAPES} former, dynamisk eller statisk
    mov eax, dword ptr [esp+4]
    mov eax, dword ptr [eax+0x9c]
    test eax, eax
    jz fa0
    test byte ptr [eax+0x78], 0xc
    jz fa0
    mov ecx, dword ptr [eax+0x50]
    sub ecx, dword ptr [eax+0x4c]
    cmp ecx, 4
    jne fa0
    mov eax, dword ptr [eax+0x4c]
    mov eax, dword ptr [eax]
    test eax, eax
    jz fa0
    mov eax, dword ptr [eax]
    test eax, eax
    jz fa0
    push esi
    mov esi, eax
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
    cmp eax, {NSHAPES}
    jne fa1
    mov eax, esi
    pop esi
    ret
fa1:
    pop esi
fa0:
    xor eax, eax
    ret

find_hull:                  ; (båt) -> skrogaktør: 1 aktør, dynamisk, {NSHAPES} former
    mov eax, dword ptr [esp+4]
    mov eax, dword ptr [eax+0x9c]
    test eax, eax
    jz fh0
    test byte ptr [eax+0x78], 0xc
    jz fh0
    mov ecx, dword ptr [eax+0x50]
    sub ecx, dword ptr [eax+0x4c]
    cmp ecx, 4
    jne fh0
    mov eax, dword ptr [eax+0x4c]
    mov eax, dword ptr [eax]
    test eax, eax
    jz fh0
    mov eax, dword ptr [eax]
    test eax, eax
    jz fh0
    push esi
    mov esi, eax
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x74]
    test al, al
    jz fh1
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
    cmp eax, {NSHAPES}
    jne fh1
    mov eax, esi
    pop esi
    ret
fh1:
    pop esi
fh0:
    xor eax, eax
    ret

entry_find:                 ; (fysobj) -> innslag eller 0
    mov edx, dword ptr [esp+4]
    test edx, edx
    jz ef0
    mov eax, {TABLE:#x}
    mov ecx, {NENT}
ef_l:
    cmp dword ptr [eax], edx
    je ef_r
    add eax, {ESZ:#x}
    dec ecx
    jnz ef_l
ef0:
    xor eax, eax
ef_r:
    ret

entry_alloc:                ; (fysobj) -> innslag (nytt eller eksisterende) eller 0 (full tabell)
    push dword ptr [esp+4]
    call entry_find
    add esp, 4
    test eax, eax
    jnz ea_r
    mov eax, {TABLE:#x}
    mov ecx, {NENT}
ea_l:
    cmp dword ptr [eax], 0
    je ea_new
    add eax, {ESZ:#x}
    dec ecx
    jnz ea_l
    xor eax, eax
    ret
ea_new:
    mov edx, dword ptr [esp+4]
    mov dword ptr [eax], edx
    mov dword ptr [eax+4], 0
    mov dword ptr [eax+8], 0
    mov dword ptr [eax+0xc], 0
    mov dword ptr [eax+0x10], -1
    mov dword ptr [eax+0x14], 0
ea_r:
    ret

deck_verify:                ; (innslag, skrog) -> 1 hvis dekket finnes i skrogets scene og har navnemerket
    push ebx
    push esi
    push edi
    mov esi, dword ptr [esp+16]
    mov ebx, dword ptr [esi+8]
    test ebx, ebx
    jz dv0
    mov ecx, dword ptr [esp+20]
    test ecx, ecx
    jz dv0
    mov eax, dword ptr [ecx]
    call dword ptr [eax+4]
    test eax, eax
    jz dv0
    mov edi, eax
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xfc]
    push eax
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x100]
    pop ecx
    test eax, eax
    jz dv0
dv_l:
    test ecx, ecx
    jz dv0
    cmp dword ptr [eax], ebx
    je dv_f
    add eax, 4
    dec ecx
    jmp dv_l
dv_f:
    mov ecx, ebx
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x10]
    cmp eax, {TAG:#x}
    jne dv0
    mov eax, 1
    jmp dv_r
dv0:
    xor eax, eax
dv_r:
    pop edi
    pop esi
    pop ebx
    ret

groups_restore:             ; (innslag, skrog): formgruppene tilbake (ventende gruppe fra 0x7096a0 vinner)
    push ebx
    push esi
    push edi
    push ebp
    mov esi, dword ptr [esp+20]
    test dword ptr [esi+0xc], 2
    jz gr_r
    mov ebp, dword ptr [esp+24]
    test ebp, ebp
    jz gr_clr
    mov ecx, ebp
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
    mov ebx, eax
    cmp ebx, {MAXG}
    jbe gr1
    mov ebx, {MAXG}
gr1:
    mov ecx, ebp
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x50]
    mov ebp, eax
    xor edi, edi
gr_l:
    cmp edi, ebx
    jge gr_clr
    mov ecx, dword ptr [ebp+edi*4]
    test ecx, ecx
    jz gr_n
    mov eax, dword ptr [esi+0x10]
    cmp eax, -1
    jne gr_p
    movzx eax, word ptr [esi+edi*2+0x60]
gr_p:
    push eax
    mov eax, dword ptr [ecx]
    call dword ptr [eax+8]
gr_n:
    inc edi
    jmp gr_l
gr_clr:
    and dword ptr [esi+0xc], -3
    mov dword ptr [esi+0x10], -1
gr_r:
    pop ebp
    pop edi
    pop esi
    pop ebx
    ret

deck_off:                   ; (innslag, skrog): dekket kollisjon AV, formgrupper tilbake
    push esi
    mov esi, dword ptr [esp+8]
    test dword ptr [esi+0xc], 1
    jz do_g
    push dword ptr [esp+12]
    push esi
    call deck_verify
    add esp, 8
    test eax, eax
    jz do_lost
    push 1
    mov ecx, dword ptr [esi+8]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x64]
    jmp do_c
do_lost:
    mov dword ptr [esi+8], 0
do_c:
    and dword ptr [esi+0xc], -2
do_g:
    push dword ptr [esp+12]
    push esi
    call groups_restore
    add esp, 8
    pop esi
    ret

deck_release:               ; (innslag, skrog): frigjør dekket hvis det er bekreftet i scenen
    push esi
    push edi
    mov esi, dword ptr [esp+12]
    mov edi, dword ptr [esp+16]
    push edi
    push esi
    call deck_verify
    add esp, 8
    test eax, eax
    jz dr_c
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+4]
    test eax, eax
    jz dr_c
    push dword ptr [esi+8]
    mov ecx, eax
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x20]
dr_c:
    mov dword ptr [esi+8], 0
    and dword ptr [esi+0xc], -2
    pop edi
    pop esi
    ret

ensure_mesh:                ; -> NxTriangleMesh* (lages én gang fra minnestrømmen) eller 0
    mov eax, dword ptr [{MESH_PTR:#x}]
    test eax, eax
    jnz em_r
    cmp dword ptr [{MESH_FAIL:#x}], 0
    jne em0
    mov ecx, dword ptr [{SDKP:#x}]
{LG(0x28, 'ecx')}    test ecx, ecx
    jz em_f
    mov dword ptr [{STREAM_POS:#x}], 0
    push {STREAM_OBJ:#x}
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x20]
    test eax, eax
    jz em_f
    mov dword ptr [{MESH_PTR:#x}], eax
    ret
em_f:
    mov dword ptr [{MESH_FAIL:#x}], 1
em0:
    xor eax, eax
em_r:
    ret

is_frozen:                  ; (skrog) -> 1 hvis statisk, eller alle seks frys-bitene (0x02..0x40) er satt
    push esi
    push ebx
    mov esi, dword ptr [esp+12]
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x74]
    test al, al
    jz if1
    mov ebx, 2
if_l:
    push ebx
    mov ecx, esi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x16c]
    test al, al
    jz if0
    shl ebx, 1
    cmp ebx, 0x80
    jb if_l
if1:
    mov eax, 1
    jmp if_r
if0:
    xor eax, eax
if_r:
    pop ebx
    pop esi
    ret

park_on:                    ; (båt, skrog)
    push ebx
    push esi
    push edi
    push ebp
    mov ebp, dword ptr [esp+20]
    mov edi, dword ptr [esp+24]
    call {F_414050:#x}
    mov eax, dword ptr [ebp+0x9c]
    push eax
    call entry_alloc
    add esp, 4
    test eax, eax
    jz po_r
    mov esi, eax
{LG(0x20, 'esi')}    cmp dword ptr [esi+4], edi
    je po_same
    push edi
    push esi
    call deck_release
    add esp, 8
    mov dword ptr [esi+4], edi
    mov dword ptr [esi+0xc], 0
    mov dword ptr [esi+0x10], -1
    mov dword ptr [esi+0x14], 0
po_same:
    push edi
    call is_frozen
    add esp, 4
{LG(0x21, 'eax')}    test eax, eax
    jnz po_fr
    push edi
    push esi
    call deck_off
    add esp, 8
    jmp po_r
po_fr:
    cmp dword ptr [esi+8], 0
    je po_mk
    push edi
    push esi
    call deck_verify
    add esp, 8
    test eax, eax
    jnz po_have
    mov dword ptr [esi+8], 0
    and dword ptr [esi+0xc], -2
po_mk:
    cmp dword ptr [esi+0x14], 0
    jne po_r
    call ensure_mesh
{LG(0x22, 'eax')}    test eax, eax
    jz po_r
    mov dword ptr [{SHAPEDESC + 108:#x}], eax
    lea eax, [esi+0x18]
    push eax
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    push esi
    push edi
    lea esi, [esi+0x18]
    mov edi, {ACTORDESC:#x}
    mov ecx, 12
    rep movsd dword ptr es:[edi], dword ptr [esi]
    pop edi
    pop esi
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x58]
    mov word ptr [{ACTORDESC + 60:#x}], ax
    mov eax, dword ptr [edi+4]
    mov dword ptr [{ACTORDESC + 72:#x}], eax
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x50]
    mov ebx, dword ptr [eax]
    test ebx, ebx
    jz po_fail
    mov eax, dword ptr [ebx+4]
    mov dword ptr [{SHAPEDESC + 80:#x}], eax
    mov ecx, ebx
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x50]
    mov word ptr [{SHAPEDESC + 62:#x}], ax
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+4]
    test eax, eax
    jz po_fail
    push {ACTORDESC:#x}
    mov ecx, eax
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x1c]
{LG(0x23, 'eax')}    test eax, eax
    jz po_fail
    mov dword ptr [esi+8], eax
    push {TAG:#x}
    mov ecx, eax
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xc]
    jmp po_have
po_fail:
{LG(0x26, 'esi')}    mov dword ptr [esi+0x14], 1
    jmp po_r
po_have:
    lea eax, [esi+0x18]
    push eax
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    lea eax, [esi+0x18]
    push eax
    mov ecx, dword ptr [esi+8]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x14]
    test dword ptr [esi+0xc], 2
    jnz po_on
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
    mov ebx, eax
    cmp ebx, {MAXG}
    jbe po_g1
    mov ebx, {MAXG}
po_g1:
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x50]
    mov ebp, eax
    push edi
    xor edi, edi
po_gl:
    cmp edi, ebx
    jge po_gd
    mov ecx, dword ptr [ebp+edi*4]
    test ecx, ecx
    jz po_gn
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0xc]
    mov word ptr [esi+edi*2+0x60], ax
    mov ecx, dword ptr [ebp+edi*4]
    push 14
    mov eax, dword ptr [ecx]
    call dword ptr [eax+8]
po_gn:
    inc edi
    jmp po_gl
po_gd:
    pop edi
    or dword ptr [esi+0xc], 2
    mov dword ptr [esi+0x10], -1
po_on:
    push 1
    mov ecx, dword ptr [esi+8]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x68]
    or dword ptr [esi+0xc], 1
{LG(0x25, 'dword ptr [esi+8]')}po_r:
    pop ebp
    pop edi
    pop esi
    pop ebx
    ret

av_core:                    ; (båt): dekk AV + grupper tilbake
    push esi
    push edi
    call {F_414050:#x}
    mov eax, dword ptr [esp+12]
    mov eax, dword ptr [eax+0x9c]
    push eax
    call entry_find
    add esp, 4
    test eax, eax
    jz av_r
    mov esi, eax
{LG(0x30, 'esi')}    push dword ptr [esp+12]
    call find_hull_any
    add esp, 4
    mov edi, eax
    test edi, edi
    jz av_drop
    cmp edi, dword ptr [esi+4]
    jne av_stale
    push edi
    push esi
    call deck_off
    add esp, 8
    jmp av_r
av_stale:
    push edi
    push esi
    call deck_release
    add esp, 8
av_drop:
    mov dword ptr [esi], 0
av_r:
    pop edi
    pop esi
    ret

r_core:                     ; (fysobj): frigjør dekket før TW2 frigjør skroget, slett innslaget
    push esi
    push edi
    mov eax, dword ptr [esp+12]
    push eax
    call entry_find
    add esp, 4
    test eax, eax
    jz rc_r
    mov esi, eax
{LG(0x40, 'esi')}    mov eax, dword ptr [esp+12]
    mov ecx, dword ptr [eax+0x50]
    sub ecx, dword ptr [eax+0x4c]
    cmp ecx, 4
    jb rc_drop
    mov eax, dword ptr [eax+0x4c]
    mov eax, dword ptr [eax]
    test eax, eax
    jz rc_drop
    mov edi, dword ptr [eax]
    test edi, edi
    jz rc_drop
    push edi
    push esi
    call deck_release
    add esp, 8
rc_drop:
    mov dword ptr [esi], 0
    mov dword ptr [esi+4], 0
    mov dword ptr [esi+8], 0
    mov dword ptr [esi+0xc], 0
rc_r:
    pop edi
    pop esi
    ret

is_parked:                  ; (aktør) -> innslag hvis aktøren er et parkert RC-skrog med bekreftet dekk på
    push esi
    push edi
    mov edi, dword ptr [esp+12]
    push ebx
    mov esi, {TABLE:#x}
    mov ebx, {NENT}
ip_l:
    cmp dword ptr [esi], 0
    je ip_n
    cmp dword ptr [esi+4], edi
    jne ip_n
    test dword ptr [esi+0xc], 1
    jz ip_n
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x4c]
    cmp eax, {NSHAPES}
    jne ip_n
    push edi
    push esi
    call deck_verify
    add esp, 8
    test eax, eax
    jz ip_n
    mov eax, esi
    jmp ip_r
ip_n:
    add esi, {ESZ:#x}
    dec ebx
    jnz ip_l
    xor eax, eax
ip_r:
    pop ebx
    pop edi
    pop esi
    ret

v_core:                     ; (båt): skrogpose ulik lagret pose -> dekk AV
    push esi
    push edi
    push ebx
    mov eax, dword ptr [esp+16]
    mov eax, dword ptr [eax+0x9c]
    push eax
    call entry_find
    add esp, 4
    test eax, eax
    jz v_park
    mov esi, eax
    test dword ptr [esi+0xc], 1
    jz v_park
    push dword ptr [esp+16]
    call find_hull_any
    add esp, 4
    mov edi, eax
    test edi, edi
    jz v_drop
    cmp edi, dword ptr [esi+4]
    jne v_off
    push {TMPPOSE:#x}
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    xor ebx, ebx
v_l:
    movss xmm0, dword ptr [ebx*4+{TMPPOSE:#x}]
    subss xmm0, dword ptr [esi+ebx*4+0x18]
    andps xmm0, xmmword ptr [{ABSMASK:#x}]
    cmp ebx, 9
    jb v_rot
    comiss xmm0, dword ptr [{EPS_T:#x}]
    ja v_off
    jmp v_nx
v_rot:
    comiss xmm0, dword ptr [{EPS_R:#x}]
    ja v_off
v_nx:
    inc ebx
    cmp ebx, 12
    jb v_l
    jmp v_r
v_off:
{LG(0x50, 'edi')}    call {F_414050:#x}
    push edi
    push esi
    call deck_off
    add esp, 8
    jmp v_r
v_drop:
    mov dword ptr [esi], 0
    jmp v_r
v_park:                     ; TW2 har bygd skipets fysikk på nytt (eller dekket mangler): lag dekket igjen
    mov eax, dword ptr [esp+16]
    cmp dword ptr [eax+0x17c], 0
    jne v_r
    push eax
    call find_hull_any
    add esp, 4
    test eax, eax
    jz v_r
    mov edi, eax
{LG(0x18, 'edi')}    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x74]
    test al, al
    jz v_pk
    push 1
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x68]
    push 0x7e
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x164]
v_pk:
    push edi
    push dword ptr [esp+20]
    call park_on
    add esp, 8
v_r:
    pop ebx
    pop edi
    pop esi
    ret

h4_core:                    ; (båt): etter teleport - kopier skrogposen til dekket på nytt
    push esi
    push edi
    mov eax, dword ptr [esp+12]
    mov eax, dword ptr [eax+0x9c]
    push eax
    call entry_find
    add esp, 4
    test eax, eax
    jz h4_r
    mov esi, eax
    test dword ptr [esi+0xc], 1
    jz h4_r
    call {F_414050:#x}
    push dword ptr [esp+12]
    call find_hull_any
    add esp, 4
    mov edi, eax
    test edi, edi
    jz h4_r
    cmp edi, dword ptr [esi+4]
    jne h4_off
    push edi
    call is_frozen
    add esp, 4
    test eax, eax
    jz h4_off
    push edi
    push esi
    call deck_verify
    add esp, 8
    test eax, eax
    jz h4_off
    lea eax, [esi+0x18]
    push eax
    mov ecx, edi
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x24]
    lea eax, [esi+0x18]
    push eax
    mov ecx, dword ptr [esi+8]
    mov eax, dword ptr [ecx]
    call dword ptr [eax+0x14]
{LG(0x70, 'edi')}    jmp h4_r
h4_off:
    push edi
    push esi
    call deck_off
    add esp, 8
h4_r:
    pop edi
    pop esi
    ret

{DIAGCODE}
; ---------------- NxStream over den kokte meshen (thiscall, leser fra MESHDATA) ----------------
st_dtor:
    ret 4
st_rb:
    mov eax, dword ptr [{STREAM_POS:#x}]
    lea edx, [eax+1]
    cmp edx, {LEN}
    ja st_ov0
    mov dword ptr [{STREAM_POS:#x}], edx
    movzx eax, byte ptr [eax+{MESHDATA:#x}]
    ret
st_rw:
    mov eax, dword ptr [{STREAM_POS:#x}]
    lea edx, [eax+2]
    cmp edx, {LEN}
    ja st_ov0
    mov dword ptr [{STREAM_POS:#x}], edx
    movzx eax, word ptr [eax+{MESHDATA:#x}]
    ret
st_rd:
    mov eax, dword ptr [{STREAM_POS:#x}]
    lea edx, [eax+4]
    cmp edx, {LEN}
    ja st_ov0
    mov dword ptr [{STREAM_POS:#x}], edx
    mov eax, dword ptr [eax+{MESHDATA:#x}]
    ret
st_ov0:
    mov dword ptr [{STREAM_POS:#x}], {LEN}
    xor eax, eax
    ret
st_rf:
    mov eax, dword ptr [{STREAM_POS:#x}]
    lea edx, [eax+4]
    cmp edx, {LEN}
    ja st_ovf
    mov dword ptr [{STREAM_POS:#x}], edx
    fld dword ptr [eax+{MESHDATA:#x}]
    ret
st_rdb:
    mov eax, dword ptr [{STREAM_POS:#x}]
    lea edx, [eax+8]
    cmp edx, {LEN}
    ja st_ovf
    mov dword ptr [{STREAM_POS:#x}], edx
    fld qword ptr [eax+{MESHDATA:#x}]
    ret
st_ovf:
    mov dword ptr [{STREAM_POS:#x}], {LEN}
    fldz
    ret
st_rbuf:
    push esi
    push edi
    mov eax, dword ptr [{STREAM_POS:#x}]
    mov ecx, dword ptr [esp+16]
    mov edi, dword ptr [esp+12]
    lea edx, [eax+ecx]
    cmp edx, {LEN}
    ja st_rbz
    cmp edx, eax
    jb st_rbz
    lea esi, [eax+{MESHDATA:#x}]
    mov dword ptr [{STREAM_POS:#x}], edx
    rep movsb
    jmp st_rbr
st_rbz:
    mov dword ptr [{STREAM_POS:#x}], {LEN}
    xor eax, eax
    rep stosb
st_rbr:
    pop edi
    pop esi
    ret 8
st_s4:
    mov eax, ecx
    ret 4
st_s8:
    mov eax, ecx
    ret 8

; ---------------- vtabell for vår NxTriangleMeshShapeDesc ----------------
sv_dtor:
    ret 4
sv_def:
    ret
sv_valid:
    mov al, 1
    ret
"""
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
asm_lines = [l.split(';')[0] for l in ASM.splitlines()]
code, _ = ks.asm('\n'.join(asm_lines), S); code = bytes(code)
check('kode < 0x1800 byte', len(code) < 0x1800, '%d byte' % len(code))
# label-adresser: en tabell med .long <label> etter koden gir adressene direkte fra keystone
NAMES = ('h1', 'h2', 'r_stub', 'g_clear', 'gset', 'v_stub', 'h4_stub', 'st_dtor', 'st_rb', 'st_rw', 'st_rd', 'st_rf', 'st_rdb',
         'st_rbuf', 'st_s4', 'st_s8', 'sv_dtor', 'sv_def', 'sv_valid', 'find_hull', 'park_on', 'is_parked', 'av_core', 'r_core',
         'v_core', 'h4_core', 'deck_verify', 'ensure_mesh')
full, _ = ks.asm('\n'.join(asm_lines) + '\n' + '\n'.join('.long %s' % n for n in NAMES), S); full = bytes(full)
check('labeltabell følger koden', full[:len(code)] == code and len(full) == len(code) + 4 * len(NAMES))
L = dict(zip(NAMES, struct.unpack('<%dI' % len(NAMES), full[len(code):])))
check('h1 ligger først i seksjonen', L['h1'] == S)

# ---- data ---------------------------------------------------------------------------------------------------------
SEC = bytearray(0x3000 + LEN); SEC[0:len(code)] = code
def put(a, b): SEC[a - S:a - S + len(b)] = b
I4 = lambda *v: struct.pack('<%dI' % len(v), *v); F4 = lambda *v: struct.pack('<%df' % len(v), *v)
ID34 = F4(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)                   # NxMat34: M (rad-major 3x3) + t
put(TAG, b'RC_DEKK\0')
put(STREAM_OBJ, I4(STREAM_VT))
put(STREAM_VT, I4(L['st_dtor'], L['st_rb'], L['st_rw'], L['st_rd'], L['st_rf'], L['st_rdb'], L['st_rbuf'],
                  L['st_s4'], L['st_s4'], L['st_s4'], L['st_s4'], L['st_s8'], L['st_s8']))
put(SHAPE_VT, I4(L['sv_dtor'], L['sv_def'], L['sv_valid'], L['sv_def'], L['sv_def'], L['sv_def'], L['sv_def'], L['sv_def']))
put(SHAPEPTRS, I4(SHAPEDESC))
# NxActorDesc (100 B, 2.8.x; offsets kontrollert mot TW2s egen bygger 0xa124c0: body +48, flags +56)
AD = bytearray(100); AD[0:48] = ID34
AD[48:52] = I4(BODYDESC); AD[52:56] = F4(0.0); AD[56:60] = I4(1)          # body, density 0, flags = NX_AF_DISABLE_COLLISION
AD[76:80] = I4(TAG); AD[84:88] = I4(1)                                    # name, type = NX_ADT_DEFAULT
AD[88:100] = I4(SHAPEPTRS, SHAPEPTRS + 4, SHAPEPTRS + 4)                  # NxArray<NxShapeDesc*> first,last,memEnd
put(ACTORDESC, bytes(AD))
# NxBodyDesc (136 B; mass +60, wakeUpCounter +88, flags +108 kontrollert mot TW2 0xa125eb/0xa12811)
BD = bytearray(136); BD[0:48] = ID34; BD[48:60] = F4(1, 1, 1); BD[60:64] = F4(1.0)
BD[88:92] = F4(0.4); BD[96:100] = F4(0.05); BD[100:104] = F4(-1.0)
BD[108:112] = I4(0x80 | 0x100 | 0x800)                                    # KINEMATIC | VISUALIZATION | ENERGY_SLEEP_TEST
BD[112:120] = F4(-1.0, -1.0); BD[120:124] = I4(4); BD[124:128] = F4(-1.0); BD[132:136] = F4(3.4028234663852886e38)
put(BODYDESC, bytes(BD))
# NxTriangleMeshShapeDesc (120 B): vptr, type 6 (NX_SHAPE_MESH), localPose, flags 0x120008 (TW2s standard), gruppe 0
SD = bytearray(120); SD[0:4] = I4(SHAPE_VT); SD[4:8] = I4(6); SD[8:56] = ID34; SD[56:60] = I4(0x120008)
SD[68:72] = F4(1.0); SD[72:76] = F4(-1.0); SD[76:80] = F4(-1.0)
put(SHAPEDESC, bytes(SD))
put(ABSMASK, I4(0x7fffffff) * 4); put(EPS_T, F4(0.01)); put(EPS_R, F4(1e-4))
put(MESHDATA, mesh)
if DIAG: put(LOGNAME, b'dekk_logg.txt\0'); put(HEXCH, b'0123456789ABCDEF')
for k in range(NENT): put(TABLE + k * ESZ + 0x10, I4(0xffffffff))

# ---- patcher ------------------------------------------------------------------------------------------------------
P = {}
def call5(src, dst): return b'\xe8' + rel(src, dst)
P[0x7aaa0d] = call5(0x7aaa0d, L['h1'])
P[0x7ab227] = call5(0x7ab227, L['h1'])
P[0x7abd38] = call5(0x7abd38, L['h2']) + b'\x90' * 4
P[0x5c7a8a] = call5(0x5c7a8a, L['r_stub'])
P[0x707a46] = call5(0x707a46, L['g_clear']) + b'\x90' * 9
P[0x70977b] = call5(0x70977b, L['g_clear']) + b'\xeb' + bytes([0x70978f - 0x709782]) + b'\x90'
P[0x7097db] = b'\x6a\x03' + call5(0x7097dd, L['gset']) + b'\x90' * 4
P[0x70984f] = b'\x6a\x02' + call5(0x709851, L['gset']) + b'\x90' * 4
P[0x4fde47] = call5(0x4fde47, L['g_clear']) + b'\xeb' + bytes([0x4fde69 - 0x4fde4e]) + b'\x90' * 5
P[0x7abd4d] = call5(0x7abd4d, L['v_stub']) + b'\x90'
P[VT_SLOT] = I4(L['h4_stub'])
LENS = {0x7aaa0d: 5, 0x7ab227: 5, 0x7abd38: 9, 0x5c7a8a: 5, 0x707a46: 14, 0x70977b: 8, 0x7097db: 11, 0x70984f: 11,
        0x4fde47: 12, 0x7abd4d: 6, VT_SLOT: 4}
for a, b in P.items(): assert len(b) == LENS[a], hex(a)

def build():
    out = bytearray(data)
    for a, b in P.items(): out[off(a):off(a) + len(b)] = b
    # nytt seksjonshode
    vsize = len(SEC); rawsize = (vsize + 0x1ff) & ~0x1ff
    rawptr = len(out)
    h = struct.pack('<8sIIIIIIHHI', b'.dekk\0\0\0', vsize, S - IB, rawsize, rawptr, 0, 0, 0, 0, 0xE0000060)
    out[hdr:hdr + 40] = h
    nsec_off = pe.DOS_HEADER.e_lfanew + 6
    out[nsec_off:nsec_off + 2] = struct.pack('<H', len(pe.sections) + 1)
    soi_off = pe.OPTIONAL_HEADER.get_file_offset() + 56
    out[soi_off:soi_off + 4] = struct.pack('<I', ((S - IB) + vsize + 0xfff) & ~0xfff)
    out += bytes(SEC) + b'\0' * (rawsize - vsize)
    return out

if __name__ == '__main__':
    if not all(res): sys.exit('STOPP: forhåndssjekk')
    new = build()
    import dekk_emu                                                     # emulering av alle scenarier (eget skript)
    ok = dekk_emu.run(bytes(new), L, dict(S=S, TABLE=TABLE, ESZ=ESZ, NENT=NENT, MESHDATA=MESHDATA, LEN=LEN, TAG=TAG,
                                          STREAM_OBJ=STREAM_OBJ, STREAM_POS=STREAM_POS, MESH_PTR=MESH_PTR, MESH_FAIL=MESH_FAIL,
                                          ACTORDESC=ACTORDESC, BODYDESC=BODYDESC, SHAPEDESC=SHAPEDESC, SHAPE_VT=SHAPE_VT, mesh=mesh, DIAG=DIAG))
    check('emulering: alle scenarier', ok)
    # bare forventede bytes endret
    diff = [i for i in range(len(orig)) if orig[i] != new[i]]
    allowed = set()
    for a, n in LENS.items(): allowed |= set(range(off(a), off(a) + n))
    allowed |= set(range(hdr, hdr + 40)) | set(range(pe.DOS_HEADER.e_lfanew + 6, pe.DOS_HEADER.e_lfanew + 8))
    soi = pe.OPTIONAL_HEADER.get_file_offset() + 56; allowed |= set(range(soi, soi + 4))
    check('bare patchstedene, seksjonshodet, antall seksjoner og SizeOfImage er endret i den gamle delen', set(diff) <= allowed, '%d byte' % len(diff))
    pe2 = pefile.PE(data=bytes(new))
    sec = pe2.sections[-1]
    check('ny seksjon .dekk leses av pefile', sec.Name.startswith(b'.dekk') and IB + sec.VirtualAddress == S and pe2.OPTIONAL_HEADER.SizeOfImage >= S - IB + sec.Misc_VirtualSize)
    check('mesh i seksjonen = dekk_mesh.bin', pe2.get_data(MESHDATA - IB, LEN) == mesh)
    if not all(res): sys.exit('STOPP')
    open(OUT, 'xb').write(new)
    print('ut', OUT, sha(bytes(new)))
