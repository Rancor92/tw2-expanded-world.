"""Recipe: TW2 2.0 HD exe add-on - flintlock quick-shot from the dagger slot (slot 9).
Apply on top of patch_recoil.py output.

1. Per-frame hook on the unit's state-machine update (call 0x89bc80 at 0x53a034;
   ecx = state machine, esi = unit), so it runs before the transitions are evaluated:
   - res1 (state-machine variable 63, SM instance +0x14c) = 1 when the item in slot 9
     is a dagger-type weapon (+0x93 == 1) with a non-zero recoil byte (+0x97) = our flintlock.
   - if res2 (variable 62, set by hero.smt when the shot transition fires) is non-zero: clear it and
     call CHero::Fire (vtable +0x1e8) with the slot redirect active.
2. Slot redirect: while G_SLOT != 0, a lookup of slot 0 (0x507b40) returns slot G_SLOT.
3. Base fire's bow-type check (0x51d752) passes while G_SLOT != 0.
"""
import sys,hashlib,struct,pefile,keystone,capstone
SRC,DST=sys.argv[1],sys.argv[2]
pe=pefile.PE(SRC); ib=pe.OPTIONAL_HEADER.ImageBase
data=bytearray(open(SRC,'rb').read())
def off(va): return pe.get_offset_from_rva(va-ib)
text=[s for s in pe.sections if s.Name.startswith(b'.text')][0]
dsec=[s for s in pe.sections if s.Name.startswith(b'.data')][0]
assert text.Misc_VirtualSize==0x87a0d2 and dsec.Misc_VirtualSize==0xe9abc,'unexpected exe version (sections)'
CAVE=ib+text.VirtualAddress+0x87a0d4          # free tail of .text (302 bytes, zero in file)
G_SLOT=ib+dsec.VirtualAddress+0xe9ae0          # free tail of .data (bss)
TCHK2_SITE=0x50f34f; XHAIR_FN=0x4f1db0; XHAIR2_FN=0x4f1df0; DRAW1=0x459bee; DRAW2=0x45a3f7; CAVE2=0x67f8e8; CAVE3=0x7cc3a4; DUMPT_ADDR=0xe99200; XCHK_ADDR=0xe99600; CAVE4=0xb40eac; CAVE6=0x465f9c; CAVE7=0x4b5ec2; CAVE8=0x432156; CAVE9=0x5c3656; CAVE10=0x44b6ab; CLR=0xa74cf2; DRYCUE=0x62c6ef; DRYSTR=0x7520b0; PLAYP=0xb1660f; CUE2=0xa026bb; CUE3=0x736c5c; FLASH=0xaa3f4f; STRS=0xb85918; G_FLASH=0xe56af0; FLASH_MS=700; ANIM_MS=1400; G_COOL=0xe56aec; COOL_MS=3000; G_LASTYAW=0xe56ae8; SHOOTAIM=0x33; HERO_PTR=0xdd4b6c; ARM_STATE=799; ARMCHK2=0x4dc89a; PISTOL_BASE=794; PISTOL_MASK=0xF9; FRAME_SITE=0x53a034; FRAME_SITE2=0x53c217; SLOT_FN=0x507b40; TCHK_SITE=0x51d752
for fs in (FRAME_SITE,FRAME_SITE2): assert data[off(fs):off(fs)+5]==b'\xe8'+struct.pack('<i',0x89bc80-(fs+5)),hex(fs)
assert data[off(SLOT_FN):off(SLOT_FN)+5]==bytes.fromhex('53565 78bf9'.replace(' ',''))
assert data[off(TCHK_SITE):off(TCHK_SITE)+9]==bytes.fromhex('80b893000000057542')
assert data[off(TCHK2_SITE):off(TCHK2_SITE)+7]==bytes.fromhex('80b99300000005')
assert data[off(XHAIR_FN):off(XHAIR_FN)+6]==bytes.fromhex('8b0d6c4bdd00')
assert data[off(XHAIR2_FN):off(XHAIR2_FN)+6]==bytes.fromhex('8b0d6c4bdd00')
assert data[off(DRAW1):off(DRAW1)+6]==bytes.fromhex('8b3d9c54dd00') and data[off(DRAW2):off(DRAW2)+6]==bytes.fromhex('8b359c54dd00')
assert data[off(CAVE2)-5:off(CAVE2)+0x45]==b'\xcc'*0x4a, 'cave2 not free'
# vars = SM instance +0x50, index k for k<64 (the AI names alias the same 64 slots)
FLAG=0x50+43*4; ATTACK=0x50+4*4   # var 43 'lie' = flintlock in dagger slot (unused by hero.smt)
SHOOT_STATE=800                 # hero.smt STATE_MOD_PistolShoot; unit +0xd0 = current state id
G_FIRED=G_SLOT+4
DIAG=False   # True: write RCMusket\objdump.txt, duellog.bin, shotdump.bin (diagnostics)
G_TPASS=G_SLOT+1   # byte: while set, the fire code's bow-type checks pass (Dueling Pistol shots keep their sword type)
TCHK2_SITE=0x50f34f
ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
asm=f"""
frame:
  pushad
  mov edi, ecx
  test edi, edi
  jz frame_out
  push 9
  mov ecx, esi
  call {SLOT_FN:#x}
  xor edx, edx
  test eax, eax
  jz set_r0
  mov eax, dword ptr [eax+0x10]
  cmp byte ptr [eax+0x93], 1
  jne set_r0
  cmp byte ptr [eax+0x97], 0
  je set_r0
  inc edx
set_r0:
  call {DUMPT_ADDR:#x}
  cvtsi2ss xmm0, edx
  movss dword ptr [edi+{FLAG:#x}], xmm0
  test edx, edx
  jz frame_out
  cmp dword ptr [esi+0xd0], {SHOOT_STATE}
  je in_shoot
  cmp byte ptr [{G_FIRED:#x}], 0
  je frame_out
  mov byte ptr [{G_FIRED:#x}], 0
  mov dword ptr [edi+{ATTACK:#x}], 0
  jmp frame_out
in_shoot:
  mov dword ptr [edi+{ATTACK:#x}], 0
  cmp byte ptr [{G_FIRED:#x}], 0
  jne frame_out
  mov byte ptr [{G_FIRED:#x}], 1
  mov byte ptr [{G_SLOT:#x}], 9
  mov ecx, esi
  mov eax, dword ptr [esi]
  call dword ptr [eax+0x1e8]
  mov byte ptr [{G_SLOT:#x}], 0
  mov dword ptr [edi+{ATTACK:#x}], 0
frame_out:
  popad
  jmp {0x89bc80:#x}
slot:
  cmp byte ptr [{G_SLOT:#x}], 0
  je slot_orig
  cmp dword ptr [esp+4], 0
  jne slot_orig
  movzx eax, byte ptr [{G_SLOT:#x}]
  mov dword ptr [esp+4], eax
slot_orig:
  push ebx
  push esi
  push edi
  mov edi, ecx
  jmp {SLOT_FN+5:#x}
tchk:
  cmp byte ptr [{G_SLOT:#x}], 0
  jne tchk_yes
  cmp byte ptr [{G_TPASS:#x}], 0
  jne tchk_yes
  cmp byte ptr [eax+0x93], 5
  ret
tchk_yes:
  cmp eax, eax
  ret
tchk2:
  cmp byte ptr [{G_SLOT:#x}], 0
  jne tchk2_yes
  cmp byte ptr [{G_TPASS:#x}], 0
  jne tchk2_yes
  cmp byte ptr [ecx+0x93], 5
  ret
tchk2_yes:
  cmp ecx, ecx
  ret
armchk:
  jmp {CAVE8:#x}
xyes:
  mov eax, 1
  ret
xhair:
  call armchk
  jbe xyes
  jmp {XHAIR_FN+6:#x}
xhair2:
  call armchk
  jbe xyes
  jmp {XHAIR2_FN+6:#x}
"""
enc,_=ks.asm(asm,CAVE); code=bytes(enc); assert len(code)<=300,len(code)
# label addresses
lab={}
for ln in asm.splitlines():
    pass
def label_addr(name):
    pre=asm.split(name+':')[0]
    e,_=ks.asm(pre,CAVE); return CAVE+len(bytes(e or b''))
A_FRAME,A_SLOT,A_TCHK,A_TCHK2,A_XHAIR,A_XHAIR2=label_addr('frame'),label_addr('slot'),label_addr('tchk'),label_addr('tchk2'),label_addr('xhair'),label_addr('xhair2')
data[off(CAVE):off(CAVE)+len(code)]=code
for fs in (FRAME_SITE,FRAME_SITE2): data[off(fs):off(fs)+5]=b'\xe8'+struct.pack('<i',A_FRAME-(fs+5))
data[off(SLOT_FN):off(SLOT_FN)+5]=b'\xe9'+struct.pack('<i',A_SLOT-(SLOT_FN+5))
data[off(TCHK_SITE):off(TCHK_SITE)+7]=b'\xe8'+struct.pack('<i',A_TCHK-(TCHK_SITE+5))+b'\x90\x90'
data[off(TCHK2_SITE):off(TCHK2_SITE)+7]=b'\xe8'+struct.pack('<i',A_TCHK2-(TCHK2_SITE+5))+b'\x90\x90'
# crosshair: 'hero ready to shoot' also true in the pistol stance / shot
data[off(XHAIR_FN):off(XHAIR_FN)+6]=b'\xe9'+struct.pack('<i',A_XHAIR-(XHAIR_FN+5))+b'\x90'
data[off(XHAIR2_FN):off(XHAIR2_FN)+6]=b'\xe9'+struct.pack('<i',A_XHAIR2-(XHAIR2_FN+5))+b'\x90'
# 2nd cave (int3 padding at 0x67f8e3): force the centre cursor to ShootAim while the hero is in the pistol stance
A_ARMCHK=label_addr('armchk')
asm2=f'''
d1:
  mov edi, dword ptr [0xdd549c]
  call {A_ARMCHK:#x}
  ja d1_out
  mov edi, {SHOOTAIM}
d1_out:
  jmp {DRAW1+6:#x}
d2:
  mov esi, dword ptr [0xdd549c]
  push ecx
  call {A_ARMCHK:#x}
  pop ecx
  ja d2_out
  mov esi, {SHOOTAIM}
d2_out:
  jmp {DRAW2+6:#x}
'''
enc2,_=ks.asm(asm2,CAVE2); code2=bytes(enc2); assert len(code2)<=0x40,len(code2)
A_D1=CAVE2; A_D2=CAVE2+len(bytes(ks.asm(asm2.split('d2:')[0],CAVE2)[0]))
data[off(CAVE2):off(CAVE2)+len(code2)]=code2
data[off(DRAW1):off(DRAW1)+6]=b'\xe9'+struct.pack('<i',A_D1-(DRAW1+5))+b'\x90'
data[off(DRAW2):off(DRAW2)+6]=b'\xe9'+struct.pack('<i',A_D2-(DRAW2+5))+b'\x90'
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code2,CAVE2): print(hex(i.address),i.mnemonic,i.op_str)
# 3rd cave (int3 padding at 0x7cc3a0): in the pistol stance / shot, turn the hero's world matrix (unit+0x28)
# to the camera yaw (0xdd7088) with the engine's own rotate-keeping-position helper 0x461c60(yaw, 0, 0, matrix*)
assert data[off(CAVE3)-4:off(CAVE3)+0x3a]==b'\xcc'*0x3e, 'cave3 not free'
# walking pistol states: only the yaw (setting the whole matrix every frame stops the walk movement)
asm3=f'''
  test edx, edx
  jz c3_r
  cmp esi, dword ptr [{HERO_PTR:#x}]
  jne c3_r
  call {CAVE7:#x}
  push ecx
  call {ARMCHK2:#x}
  pop ecx
  ja c3_r
  mov eax, dword ptr [esi+0xd0]
  sub eax, {ARM_STATE}
  cmp eax, 1
  jbe {CAVE4:#x}
  jmp {CAVE6:#x}
c3_r:
  ret
'''
# 5th cave (int3 padding at 0xd4c896): 'is the hero in one of the pistol states' -> flags for jbe (yes) / ja (no)
assert data[off(ARMCHK2)-4:off(ARMCHK2)+0x34]==b'\xcc'*0x38, 'cave5 not free'
asm5=f'''
  mov ecx, dword ptr [{HERO_PTR:#x}]
  jecxz c5_no
  mov eax, dword ptr [ecx+0xd0]
  sub eax, {PISTOL_BASE}
  cmp eax, 7
  ja c5_no
  push edx
  mov edx, {PISTOL_MASK:#x}
  bt edx, eax
  pop edx
  jnc c5_no
  cmp eax, eax
  ret
c5_no:
  or eax, -1
  cmp eax, 0
  ret
'''
enc5,_=ks.asm(asm5,ARMCHK2); code5=bytes(enc5); assert len(code5)<=0x30,len(code5)
data[off(ARMCHK2):off(ARMCHK2)+len(code5)]=code5
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code5,ARMCHK2): print(hex(i.address),i.mnemonic,i.op_str)
# 7th cave (int3 padding at 0x4b5ec2): cooldown between pistol shots. While the shot plays it is held at COOL_MS,
# G_COOL = GetTickCount() when a shot is fired (first frame of the shot state while ready); afterwards the flintlock flag ('lie') stays 1 (cooling)
# until COOL_MS have passed, then 2 (ready). hero.smt only allows a shot at lie>1, and cave9 stops the bullet if the state is entered anyway; no crosshair while cooling.
assert data[off(CAVE7)-0:off(CAVE7)+0x2e]==b'\xcc'*0x2e, 'cave7 not free'
asm7=f"""
  push edx
  call dword ptr [0xc7c234]
  pop edx
  mov ecx, eax
  sub ecx, dword ptr [{G_COOL:#x}]
  cmp ecx, {COOL_MS}
  jb {CAVE9:#x}
  test byte ptr [{G_COOL:#x}], 1
  jne {CUE2:#x}
  jmp {CAVE10:#x}
"""
# cave10: ready -> 'lie'=2; the first frame of a real shot (not yet fired) starts the cooldown
assert data[off(CAVE10)-3:off(CAVE10)+0x25]==b'\xcc'*0x28, 'cave10 not free'
asm10=f"""
  inc edx
  cmp word ptr [esi+0xd0], {SHOOT_STATE}
  jne c10_r
  cmp byte ptr [{G_FIRED:#x}], 0
  jne c10_r
  or eax, 1
  mov dword ptr [{G_COOL:#x}], eax
c10_r:
  ret
"""
enc10,_=ks.asm(asm10,CAVE10); code10=bytes(enc10); assert len(code10)<=0x25
data[off(CAVE10):off(CAVE10)+len(code10)]=code10
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code10,CAVE10): print(hex(i.address),i.mnemonic,i.op_str)
# cave9: still cooling -> 'lie' stays 1, except during the real shot's animation (ANIM_MS after it): there 2.
# Every shot state while cooling is marked fired (no bullet, also when re-entered right after the shot); outside
# the shot's ANIM_MS it is a dry fire (engine ignores the attack condition) and
# hero.smt leaves it at once (lie<2). Never set 'lie'/'work' to 0 in the stance: the engine holsters the weapon.
# the attack input is cleared there too, or a press during the cooldown fires when it ends
assert data[off(CAVE9)-3:off(CAVE9)+0x2a]==b'\xcc'*0x2d, 'cave9 not free'
asm9=f"""
  cmp word ptr [esi+0xd0], {SHOOT_STATE}
  jne {CLR:#x}
  bts dword ptr [{G_FIRED:#x}], 0
  jnc {DRYCUE:#x}
c9_back:
  cmp ch, 5
  ja {CLR:#x}
  inc edx
  ret
"""
enc9,_=ks.asm(asm9,CAVE9); code9=bytes(enc9); assert len(code9)<=0x2a
data[off(CAVE9):off(CAVE9)+len(code9)]=code9
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code9,CAVE9): print(hex(i.address),i.mnemonic,i.op_str)
# cave8: crosshair check = pistol stance AND not cooling down (the SM's own 'lie' var == 2.0 -> no crosshair).
# Also a live indicator: if the crosshair vanishes after a shot, the SM really sees lie=2.
assert data[off(CAVE8)-3:off(CAVE8)+0x2a]==b'\xcc'*0x2d, 'cave8 not free'
asm8=f"""
  call {ARMCHK2:#x}
  ja {XCHK_ADDR:#x}
  mov ecx, dword ptr [ecx+0x3f8]
  cmp dword ptr [ecx+{FLAG:#x}], 0x3f800000
  jne c8_ok
  or eax, -1
  cmp eax, 0
c8_r:
  ret
c8_ok:
  cmp eax, eax
  ret
"""
enc8,_=ks.asm(asm8,CAVE8); code8=bytes(enc8); assert len(code8)<=0x2a,len(code8)
data[off(CAVE8):off(CAVE8)+len(code8)]=code8
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code8,CAVE8): print(hex(i.address),i.mnemonic,i.op_str)
# ready cue: when the cooldown after a real shot ends, play RCMusket\ready.wav (winmm PlaySoundA, async,
# looked up with GetModuleHandleA/GetProcAddress) and flash the crosshair for FLASH_MS, also outside the stance.
WINMM=STRS; PSNAME=STRS+10; WAVPATH=STRS+21
strs=b'winmm.dll\0PlaySoundA\0RCMusket\\ready.wav\0'
assert data[off(STRS)-1:off(STRS)+len(strs)]==b'\xcc'*(len(strs)+1), 'strs cave not free'
data[off(STRS):off(STRS)+len(strs)]=strs
for cv,n in ((CUE2,0x25),(CUE3,0x24),(FLASH,0x21)):
    assert data[off(cv)-2:off(cv)+n]==b'\xcc'*(n+2), hex(cv)
asmc2=f"""
  and byte ptr [{G_COOL:#x}], 0xfe
  mov dword ptr [{G_FLASH:#x}], eax
  push {CAVE10:#x}
  pushad
  push {WAVPATH:#x}
  jmp {PLAYP:#x}
"""
asmp=f"""
  pop eax
  push 0x20003
  push 0
  push eax
  push {PSNAME:#x}
  jmp {CUE3:#x}
"""
asmc3=f"""
  push {WINMM:#x}
  call dword ptr [0xc7c2a8]
  push eax
  call dword ptr [0xc7c2a4]
  test eax, eax
  je c3_skip
  call eax
  jmp c3_done
c3_skip:
  add esp, 12
c3_done:
  popad
  ret
"""
asmf=f"""
  push edx
  call dword ptr [0xc7c234]
  pop edx
  sub eax, dword ptr [{G_FLASH:#x}]
  cmp eax, {FLASH_MS}
  jae f_no
  cmp eax, eax
  ret
f_no:
  or eax, -1
  cmp eax, 0
  ret
"""
assert data[off(PLAYP)-2:off(PLAYP)+0x21]==b'\xcc'*0x23
for a_,cv,n in ((asmc2,CUE2,0x25),(asmc3,CUE3,0x24),(asmf,FLASH,0x21),(asmp,PLAYP,0x21)):
    enc,_=ks.asm(a_,cv); c=bytes(enc); assert len(c)<=n,(hex(cv),len(c))
    data[off(cv):off(cv)+len(c)]=c
    for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(c,cv): print(hex(i.address),i.mnemonic,i.op_str)
# dry fire (shot state entered while cooling, first frame): click RCMusket\dry.wav through CUE3, then back into cave9;
# CLR: in the stance while cooling the attack input is cleared (or a press fires when the cooldown ends)
A_BACK=CAVE9+len(bytes(ks.asm(asm9.split('c9_back:')[0],CAVE9)[0]))
dstr=b'RCMusket\\dry.wav\0'
assert data[off(DRYSTR)-2:off(DRYSTR)+len(dstr)]==b'\xcc'*(len(dstr)+2); data[off(DRYSTR):off(DRYSTR)+len(dstr)]=dstr
asmd=f"""
  push {A_BACK:#x}
  pushad
  push {DRYSTR:#x}
  jmp {PLAYP:#x}
"""
asmclr=f"""
  call {ARMCHK2:#x}
  ja clr_r
  and dword ptr [edi+{ATTACK:#x}], 0
clr_r:
  ret
"""
for a_,cv,n in ((asmd,DRYCUE,0x21),(asmclr,CLR,0x1e)):
    assert data[off(cv)-2:off(cv)+n]==b'\xcc'*(n+2), hex(cv)
    enc,_=ks.asm(a_,cv); c=bytes(enc); assert len(c)<=n,(hex(cv),len(c))
    data[off(cv):off(cv)+len(c)]=c
    for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(c,cv): print(hex(i.address),i.mnemonic,i.op_str)
enc7,_=ks.asm(asm7,CAVE7); code7=bytes(enc7); assert len(code7)<=0x2e,len(code7)
data[off(CAVE7):off(CAVE7)+len(code7)]=code7
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code7,CAVE7): print(hex(i.address),i.mnemonic,i.op_str)
# 6th cave (int3 padding at 0x465f99): standing/shooting -> turn every frame; walking -> turn only when the camera
# yaw moved more than ~3.4 degrees since the last turn (each turn costs that frame's walk movement)
assert data[off(CAVE6)-3:off(CAVE6)+0x34]==b'\xcc'*0x37, 'cave6 not free'
def asm6_src(thr): return f'''
  fld dword ptr [0xdd7088]
  fsub dword ptr [{G_LASTYAW:#x}]
  fabs
  fcomp dword ptr [{thr:#x}]
  fnstsw ax
  sahf
  jb c6_r
  mov eax, dword ptr [0xdd7088]
  mov dword ptr [{G_LASTYAW:#x}], eax
  jmp {CAVE4:#x}
c6_r:
  ret
'''
n6=len(bytes(ks.asm(asm6_src(CAVE6+0x40),CAVE6)[0]))
asm6=asm6_src(CAVE6+n6)
enc6,_=ks.asm(asm6,CAVE6); code6=bytes(enc6)+struct.pack('<f',0.06); assert len(code6)<=0x34,len(code6)
data[off(CAVE6):off(CAVE6)+len(code6)]=code6
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code6,CAVE6): print(hex(i.address),i.mnemonic,i.op_str)
# 4th cave (int3 padding at 0xb40ea6): build the turned matrix and set it like the engine's own turning code (0x5112b9)
assert data[off(CAVE4)-6:off(CAVE4)+0x42]==b'\xcc'*0x48, 'cave4 not free'
asm4=f'''
  pushad
  mov ecx, dword ptr [esi+0x398]
  jecxz c4_mat
  mov eax, dword ptr [0xdd7088]
  mov dword ptr [ecx+0x1c], eax
c4_mat:
  sub esp, 0x40
  lea esi, [esi+0x28]
  mov edi, esp
  push 0x10
  pop ecx
  rep movsd dword ptr es:[edi], dword ptr [esi]
  push esp
  push 0
  push 0
  push dword ptr [0xdd7088]
  call 0x461c60
  add esp, 0x10
  push esp
  mov ecx, dword ptr [{HERO_PTR:#x}]
  call 0x510fa0
  add esp, 0x40
  popad
  ret
'''
enc4,_=ks.asm(asm4,CAVE4); code4=bytes(enc4); assert len(code4)<=0x42,len(code4)
data[off(CAVE4):off(CAVE4)+len(code4)]=code4
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code4,CAVE4): print(hex(i.address),i.mnemonic,i.op_str)
enc3,_=ks.asm(asm3,CAVE3); code3=bytes(enc3); assert len(code3)<=0x3a,len(code3)
data[off(CAVE3):off(CAVE3)+len(code3)]=code3
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(code3,CAVE3): print(hex(i.address),i.mnemonic,i.op_str)
# --- code space in .reloc: with the fixed base (no ASLR) the relocation data is never used. The base-reloc
# directory is cleared and the section made executable, so the start of it can hold larger routines.
rsec=[s_ for s_ in pe.sections if s_.Name.startswith(b'.reloc')][0]
RELOC=ib+rsec.VirtualAddress
ddir=pe.OPTIONAL_HEADER.DATA_DIRECTORY[5].get_file_offset()
struct.pack_into('<II',data,ddir,0,0)
chf=rsec.get_file_offset()+36
struct.pack_into('<I',data,chf,(struct.unpack_from('<I',data,chf)[0]|0xe0000020)&~0x02000000)
# Flintlock bullet without ammo: while our flintlock fires (G_SLOT set), the weapon's missile lookup (0x7a7e10,
# normally the own-missile field or the quiver in slot 8) returns MIS_ARROW_35-MIS_BULLET_02, found once by name
# in the object table (entries of 0x13 bytes at [0xd71100], count [0xd71104], [entry]+0xd = name).
G_BULLET=0xe56af4
MISLOOK=0x7a7e10
assert bytes(data[off(MISLOOK):off(MISLOOK)+6])==bytes.fromhex('568bf18b4610'), 'missile lookup changed'
BNAME=RELOC+0x100
bname=b'MIS_ARROW_35-MIS_BULLET_02\0'
G_DFIRE=RELOC+0x510   # set while a Dueling Pistol shot is fired
asmr=f"""
  cmp byte ptr [{G_SLOT:#x}], 0
  jne mr_ours
  cmp byte ptr [{G_DFIRE:#x}], 0
  jne mr_ours
  push esi
  mov esi, ecx
  mov eax, dword ptr [esi+0x10]
  jmp {MISLOOK+6:#x}
mr_ours:
  mov eax, dword ptr [{G_BULLET:#x}]
  test eax, eax
  jne mr_r
  push esi
  push edi
  push ecx
  push edx
  mov esi, 1
mr_loop:
  cmp esi, dword ptr [0xd71104]
  jge mr_nf
  imul eax, esi, 0x13
  add eax, dword ptr [0xd71100]
  mov eax, dword ptr [eax]
  test eax, eax
  je mr_next
  lea edi, [eax+0xd]
  mov edx, {BNAME:#x}
mr_cmp:
  mov cl, byte ptr [edi]
  cmp cl, byte ptr [edx]
  jne mr_next
  test cl, cl
  je mr_found
  inc edi
  inc edx
  jmp mr_cmp
mr_next:
  inc esi
  jmp mr_loop
mr_found:
  mov dword ptr [{G_BULLET:#x}], esi
  mov eax, esi
  jmp mr_out
mr_nf:
  xor eax, eax
mr_out:
  pop edx
  pop ecx
  pop edi
  pop esi
mr_r:
  ret
"""
encr,_=ks.asm(asmr,RELOC); coder=bytes(encr); assert len(coder)<0x100
data[off(RELOC):off(RELOC)+len(coder)]=coder
data[off(BNAME):off(BNAME)+len(bname)]=bname
# --- Dueling Pistols: a sword-type weapon in the right hand with recoil byte DUELMARK. A strike that is cut short by
# the next one (fast combos) still fires: the pending shot goes off at once when the next strike starts. During a strike the hero turns
# to the camera every frame (this overrides the melee auto-target turn), and the crosshair shows in combat states.
# The shot uses the flintlock bullet (G_DFIRE makes the missile lookup return it); the weapon keeps the normal melee
# missile. Melee damage = field 56, ranged damage = field 57 (par). When the hero enters one of the
# hero.smt GROUP_STRIKE states (bitmap below, built from the shipped hero.smt), the shot fires DUEL_MS later: the weapon
# template is briefly given the bow type (5) so the normal shot code runs; it takes the weapon's own missile (bullet).
# Dual wield: a second Dueling Pistol in another weapon slot (left hand) is found in the equipment list; shots
# alternate right/left, the left one fired through the slot redirect (G_SLOT) like the dagger flintlock.
DUEL=RELOC+0x800; BITMAP=RELOC+0x480; DUELMARK=3; DUEL_MS=180; DUEL_DMG=450   # (tmpl+0xc bit 2 = full draw, i.e. 100% power; without it power = hero bow charge = 0) bullet damage for the moment of the shot (fields 56/57 = damage min/max at +0x83)
DLOG=RELOC+0xc00; G_LOGH=RELOC+0x514   # diagnostic log RCMusket\\duellog.bin: records (event, value) as two dwords
G_DSTATE=RELOC+0x500; G_DT=G_DSTATE+4; G_DPEND=G_DSTATE+8; G_LSLOT=G_DSTATE+9; G_DHAND=G_DSTATE+10; G_LTMPL=G_DSTATE+12   # globals in .reloc (made writable)
import re as _re
_smt=open('/home/claude/mod2/root/Machines/hero.smt',encoding='latin1').read()
_ids=[int(x) for x in _re.findall(r'<STATE id="(\d+)" textid="[^"]*" name="[^"]*" group="GROUP_STRIKE(?:_JUMP)?"',_smt)]
# short strikes sit in GROUP_STRIKE_JUMP_BACK (with the dodges): take them by name
_ids+=[int(x) for x in _re.findall(r'<STATE id="(\d+)" textid="[^"]*ShortStrike[^"]*"',_smt)]
assert len(_ids)>50 and max(_ids)<1024
bm=bytearray(128)
for k in _ids: bm[k>>3]|=1<<(k&7)
data[off(BITMAP):off(BITMAP)+128]=bytes(bm)
data[off(G_DSTATE):off(G_DSTATE)+64]=bytes(64)   # G_DSTATE..G_DFIRE start at 0
# strike schedule from HERO.act: every HST_ACTION HSA_STRIKE hotspot of a strike state gives one shot, at 30% into
# its window (30 fps), from the hand of its bone (Left*/Right*). Records: state, ms, hand (0 right, 1 left); sentinel.
_act=open('/home/claude/mod2/root/ActionSets/HERO.act',encoding='latin1').read()
_sid={t:int(i) for i,t in _re.findall(r'<STATE id="(\d+)" textid="([^"]*)"',_smt)}
_recs=[]
for _m in _re.finditer(r'<ACTION stateNodeId="([^"]+)"[^>]*>(.*?)</ACTION>',_act,_re.S):
    _st=_sid.get(_m.group(1))
    if _st is None or _st>=1024 or not (bm[_st>>3]>>(_st&7))&1: continue
    for _h in _re.finditer(r'<HOTSPOT from="([\d.]+)" to="([\d.]+)" type="HST_ACTION" action="HSA_STRIKE[^"]*" bone="([^"]*)"',_m.group(2)):
        f0,f1=float(_h.group(1)),float(_h.group(2))
        _recs.append((_st,int((f0+0.3*(f1-f0))*1000/30),1 if _h.group(3).startswith('Left') else 0))
_recs=sorted(set(_recs))
DTAB=RELOC+0x1000
_tb=b''.join(struct.pack('<III',a,b,c) for a,b,c in _recs)+struct.pack('<III',0xffffffff,0,0)
data[off(DTAB):off(DTAB)+len(_tb)]=_tb
print('duel strike records',len(_recs))
G_DPTR=RELOC+0x530; G_DCOMBAT=RELOC+0x534; G_DITEM=RELOC+0x538; NOTGT=RELOC+0x540; CBITMAP=RELOC+0x580
G_MUSK=RELOC+0x4800+0x48   # byte: musket in the hero's hand (set every hero frame by MAIM): no auto-aim target for its shots
G_SNKIN=G_MUSK+1; G_SA=G_MUSK+2; G_RA=G_MUSK+3; G_FIRE=G_MUSK+4; G_CLICK=G_MUSK+5
XPICK=RELOC+0x6600   # musket: the unit under the crosshair (see XPICK below) instead of TW2's auto-aim target
G_BSTGT=RELOC+0x4800+24   # Broadside: unit the current Broadside shot is aimed at (0 = none); see the Broadside block
asmduel=f"""
  cmp esi, dword ptr [{HERO_PTR:#x}]
  jne du_r
  push 0
  mov ecx, esi
  call {SLOT_FN:#x}
  test eax, eax
  je du_off
  mov dword ptr [{G_DITEM:#x}], eax
  mov ebx, dword ptr [eax+0x10]
  test ebx, ebx
  je du_off
  cmp byte ptr [ebx+0x97], {DUELMARK}
  jne du_off
  mov eax, dword ptr [esi+0xd0]
  xor ecx, ecx
  cmp eax, 1024
  jae du_cb
  bt dword ptr [{CBITMAP:#x}], eax
  setc cl
du_cb:
  mov byte ptr [{G_DCOMBAT:#x}], cl
  cmp eax, 1024
  jae du_chg
  bt dword ptr [{BITMAP:#x}], eax
  jnc du_chg
  call {CAVE4:#x}
du_chg:
  mov eax, dword ptr [esi+0xd0]
  cmp eax, dword ptr [{G_DSTATE:#x}]
  je du_run
  mov dword ptr [{G_DSTATE:#x}], eax
  mov dword ptr [{G_DPTR:#x}], 0
  push eax
  push 3
  call {DLOG:#x}
  mov eax, dword ptr [{G_DSTATE:#x}]
  mov ecx, {DTAB:#x}
du_find:
  mov edx, dword ptr [ecx]
  cmp edx, -1
  je du_r
  cmp edx, eax
  je du_found
  add ecx, 12
  jmp du_find
du_found:
  mov dword ptr [{G_DPTR:#x}], ecx
  call dword ptr [0xc7c234]
  mov dword ptr [{G_DT:#x}], eax
  ret
du_off:
  mov byte ptr [{G_DCOMBAT:#x}], 0
  mov dword ptr [{G_DPTR:#x}], 0
  mov eax, dword ptr [esi+0xd0]
  mov dword ptr [{G_DSTATE:#x}], eax
  ret
du_run:
  mov ecx, dword ptr [{G_DPTR:#x}]
  test ecx, ecx
  je du_r
  mov eax, dword ptr [ecx]
  cmp eax, dword ptr [{G_DSTATE:#x}]
  jne du_stop
  call dword ptr [0xc7c234]
  sub eax, dword ptr [{G_DT:#x}]
  mov ecx, dword ptr [{G_DPTR:#x}]
  cmp eax, dword ptr [ecx+4]
  jb du_r
  mov eax, dword ptr [ecx+8]
  mov byte ptr [{G_DHAND:#x}], al
  add ecx, 12
  mov dword ptr [{G_DPTR:#x}], ecx
  cmp byte ptr [{G_DHAND:#x}], 0
  je du_shoot
  mov byte ptr [{G_LSLOT:#x}], 0
  xor edi, edi
du_lp:
  cmp edi, dword ptr [esi+0x1a4]
  jge du_lend
  mov eax, dword ptr [esi+0x1a0]
  mov ecx, dword ptr [eax+edi*4]
  mov al, byte ptr [ecx+0x1c]
  test al, al
  je du_nx
  cmp al, 9
  je du_nx
  push ecx
  mov edx, dword ptr [ecx]
  call dword ptr [edx+0xc]
  pop ecx
  and eax, 0x10122
  cmp eax, 0x10122
  jne du_nx
  mov edx, dword ptr [ecx+0x10]
  test edx, edx
  je du_nx
  cmp byte ptr [edx+0x97], {DUELMARK}
  jne du_nx
  mov al, byte ptr [ecx+0x1c]
  mov byte ptr [{G_LSLOT:#x}], al
  mov dword ptr [{G_DITEM:#x}], ecx
  mov ebx, edx
  jmp du_lend
du_nx:
  inc edi
  jmp du_lp
du_lend:
  cmp byte ptr [{G_LSLOT:#x}], 0
  je du_r
  mov al, byte ptr [{G_LSLOT:#x}]
  mov byte ptr [{G_SLOT:#x}], al
du_shoot:
  mov byte ptr [{G_TPASS:#x}], 1
  mov byte ptr [{G_DFIRE:#x}], 1
  mov ecx, esi
  mov eax, dword ptr [esi]
  call dword ptr [eax+0x1e8]
  mov byte ptr [{G_DFIRE:#x}], 0
  mov byte ptr [{G_TPASS:#x}], 0
  push eax
  lea ecx, [esi+0x34c]
  push 0
  call 0x424c40
  pop eax
  push eax
  push 2
  call {DLOG:#x}
  mov byte ptr [{G_SLOT:#x}], 0
  ret
du_stop:
  mov dword ptr [{G_DPTR:#x}], 0
du_r:
  ret
"""
# crosshair for Dueling Pistols: cave8 (crosshair check) goes here when the hero is not in the flintlock stance.
# Yes when a Dueling Pistol is in the right hand and the hero is in a combat state (strike, combat move/strafe/jump,
# block); otherwise the flintlock 'ready' flash check. edx must survive (the draw hooks use it).
XCHK=RELOC+0x600; CBITMAP=RELOC+0x580; assert XCHK==XCHK_ADDR
# the draw path only reads flags: G_DCOMBAT is set by the game-thread code (DUEL) each hero frame; the crosshair is also
# shown during a musket sneak-aim (G_MUSK and G_SNKIN, set by MAIM / the command hook)
_cids=[int(x) for x in _re.findall(r'<STATE id="(\d+)" textid="[^"]*" name="[^"]*" group="GROUP_(?:STRIKE|STRIKE_MOVE|STRIKE_STRAFE|STRIKE_JUMP|STRIKE_JUMP_BACK|BLOCK)"',_smt)]
cbm=bytearray(128)
for k in _cids:
    if k<1024: cbm[k>>3]|=1<<(k&7)
data[off(CBITMAP):off(CBITMAP)+128]=bytes(cbm)
asmx=f"""
  cmp byte ptr [{G_DCOMBAT:#x}], 0
  jne x_yes
  cmp byte ptr [{G_MUSK:#x}], 0
  je x_no
  cmp byte ptr [{G_SNKIN:#x}], 0
  je x_no
x_yes:
  cmp eax, eax
  ret
x_no:
  jmp {FLASH:#x}
"""
encx,_=ks.asm(asmx,XCHK); codex=bytes(encx); assert len(codex)<0x80
data[off(XCHK):off(XCHK)+len(codex)]=codex
LPATH=RELOC+0xbe0; lpath=b'RCMusket\\duellog.bin\0'; data[off(LPATH):off(LPATH)+len(lpath)]=lpath
G_LOGBUF=RELOC+0x518
asmlog=("  ret 8\n" if not DIAG else "")+f"""
  pushad
  mov eax, dword ptr [{G_LOGH:#x}]
  test eax, eax
  jne lg_have
  push 0
  push 0x80
  push 2
  push 0
  push 1
  push 0x40000000
  push {LPATH:#x}
  call dword ptr [0xc7c230]
  mov dword ptr [{G_LOGH:#x}], eax
lg_have:
  cmp eax, -1
  je lg_out
  mov ecx, dword ptr [esp+0x24]
  mov dword ptr [{G_LOGBUF:#x}], ecx
  mov ecx, dword ptr [esp+0x28]
  mov dword ptr [{G_LOGBUF+4:#x}], ecx
  push 0
  push {G_LOGBUF+8:#x}
  push 8
  push {G_LOGBUF:#x}
  push eax
  call dword ptr [0xc7c178]
lg_out:
  popad
  ret 8
"""
# Pistol shots aim along the crosshair: the shot's target lookup (call 0x4f1650 at 0x50f3ce) returns no
# target while a Dueling Pistol fires, so the bullet is not sent at the nearest (locked) enemy. A Broadside shot gets
# its own target here (G_BSTGT, an enemy in the ring) or none.
asmnt=f"""
  cmp byte ptr [{G_DFIRE:#x}], 0
  je nt_m
  mov eax, dword ptr [{G_BSTGT:#x}]
  ret
nt_m:
  cmp byte ptr [{G_MUSK:#x}], 0
  je nt_orig
  jmp {XPICK:#x}
nt_orig:
  jmp 0x4f1650
"""
encn,_=ks.asm(asmnt,NOTGT); coden=bytes(encn); assert len(coden)<0x40
data[off(NOTGT):off(NOTGT)+len(coden)]=coden
assert data[off(0x50f3ce)]==0xe8 and struct.unpack_from('<i',data,off(0x50f3ce)+1)[0]==0x4f1650-(0x50f3ce+5)
struct.pack_into('<i',data,off(0x50f3ce)+1,NOTGT-(0x50f3ce+5))
# --- diagnostic: every shot that creates a missile (call 0x7a8870 at 0x51da66) appends one 0x4a0-byte record to
# RCMusket\shotdump.bin: +0 the 6 call args, +0x20 item 0x100 bytes, +0x120 [item+0x10] 0x100 bytes,
# +0x220 G_SLOT, +0x221 G_DFIRE, +0x230 the new missile object (0x264 bytes). Compares flintlock and pistol shots.
SHOTD=RELOC+0x2000; SBUF=RELOC+0x3000; SPATH=RELOC+0x2f00; S_H=RELOC+0x2f40; S_RET=RELOC+0x2f44
data[off(SPATH):off(SPATH)+0x48]=b'\0'*0x48
sp=b'RCMusket\\shotdump.bin\0'; data[off(SPATH):off(SPATH)+len(sp)]=sp
data[off(SBUF):off(SBUF)+0x4a0]=b'\0'*0x4a0
asms=f"""
  pop dword ptr [{S_RET:#x}]
  pushad
  lea esi, [esp+0x20]
  mov edi, {SBUF:#x}
  mov ecx, 6
  rep movs dword ptr es:[edi], dword ptr [esi]
  mov esi, dword ptr [esp+0x18]
  mov edi, {SBUF+0x20:#x}
  mov ecx, 0x40
  rep movs dword ptr es:[edi], dword ptr [esi]
  mov esi, dword ptr [esp+0x18]
  mov esi, dword ptr [esi+0x10]
  mov edi, {SBUF+0x120:#x}
  mov ecx, 0x40
  rep movs dword ptr es:[edi], dword ptr [esi]
  mov al, byte ptr [{G_SLOT:#x}]
  mov byte ptr [{SBUF+0x220:#x}], al
  mov al, byte ptr [{G_DFIRE:#x}]
  mov byte ptr [{SBUF+0x221:#x}], al
  popad
  call 0x7a8870
  pushad
  test eax, eax
  je sd_w
  mov esi, eax
  mov edi, {SBUF+0x230:#x}
  mov ecx, 0x99
  rep movs dword ptr es:[edi], dword ptr [esi]
sd_w:
  mov eax, dword ptr [{S_H:#x}]
  test eax, eax
  jne sd_have
  push 0
  push 0x80
  push 2
  push 0
  push 1
  push 0x40000000
  push {SPATH:#x}
  call dword ptr [0xc7c230]
  mov dword ptr [{S_H:#x}], eax
sd_have:
  cmp eax, -1
  je sd_out
  push 0
  push {S_H+8:#x}
  push 0x4a0
  push {SBUF:#x}
  push eax
  call dword ptr [0xc7c178]
sd_out:
  popad
  jmp dword ptr [{S_RET:#x}]
"""
encs,_=ks.asm(asms,SHOTD); codes=bytes(encs); assert len(codes)<0xf00
data[off(SHOTD):off(SHOTD)+len(codes)]=codes
assert data[off(0x51da66)]==0xe8 and struct.unpack_from('<i',data,off(0x51da66)+1)[0]==0x7a8870-(0x51da66+5)
SHOTDUMP=False  # RCMusket\\shotdump.bin: one record per missile shot (see above)
if DIAG or SHOTDUMP: struct.pack_into('<i',data,off(0x51da66)+1,SHOTD-(0x51da66+5))
# --- Broadside (musket skill in Poison Arrow's place). Pressing the Poison Arrow key selects the skill (hero byte
# +0x202 = 0x31); with a musket (recoil byte 10) in a musket stance the exe takes the selection away at once, sets SM var
# 'res2' so hero.smt plays the Radial Barrage spin (STATE_MOD_Broadside), and during the spin fires BS_N bullets in a
# ring around the hero (one per time slot, direction = hero-local angle). Own cooldown (BS_COOL_MS); while it runs a
# Poison Arrow selection is cleared when a musket is in hand (and the skill bar shows the skill cooling: the
# hero's cooldown word for skill 0x31 = seconds left, written every frame while a musket is in hand), so the musket never fires a poison shot (bows keep
# their normal Poison Arrow). Bullets are free (no Lead Shot).
# The shots go through the base fire function (0x51d6b0, no camera recoil) with G_DFIRE (bullet, no lock-on target) and
# G_BSIDE (and full draw: the musket item's float +0x70 = 1.0, as after a full charge - 0 during the spin gave 0
# damage, seen in shotdump 21.12 - plus the template's flag 0xc bit 2 = full power): the aim code then takes the NPC path (unit facing, BSTEST); BSVEC turns the shot matrix (rows 0/1 =
# right/forward axes, the missile flies along its forward axis) about the up axis by the slot's angle.
import math
BSIDE=RELOC+0x4000; BSTEST=RELOC+0x4400; BSVEC=RELOC+0x4440
BG=RELOC+0x4800; G_BSACT=BG; G_BSIDE=BG+1; G_BSCOOL=BG+4; G_BST0=BG+8; G_BSK=BG+12; G_BSX=BG+16; G_BSY=BG+20
assert G_BSTGT==BG+24
FILELOG_BS=True   # True: file-lookup log (RCMusket\\filelog.txt), see the file redirects
G_BSCNT=BG+64   # enemies counted at spin start
G_BSCW=BG+60   # byte: the skill bar's Poison Arrow cooldown word is ours (written while a musket is in hand)
G_SK=BG+28; G_SROW=BG+32; G_SY1=BG+36; G_SX0=BG+40; G_SX1=BG+44; G_HX=BG+48; G_HY=BG+52; BS_R2A=BG+56
BSCAN=RELOC+0x4500
BSB=RELOC+0x4880; BSTIME=RELOC+0x4900; BSDIR=RELOC+0x4980
BS_N=8; BS_COOL_MS=20000; BS_DMGX=9   # level-1 values (scaled by skill level below; 21.12: 24 bullets looked like far too many), shared out in turn over the enemies counted when the spin starts
# (G_BSCNT); damage x9 per bullet via template fields 56/57 for the shot (21.12 test: if the damage per enemy drops to
# about a third of the 24-bullet version, this multiplier does nothing)
BS_STATE=783; MUSKMARK=10; RES2=0x50+62*4; BS_T0=430; BS_T1=1500
data[off(BG):off(BG)+0x50]=b'\0'*0x50
BS_R=500   # area radius, world units (the map grid cell is 160)
struct.pack_into('<f',data,off(BS_R2A),float(BS_R*BS_R))
bsb=bytearray(128)
for sid in (846,847,851,852,853,854,860,861,862,863,879): bsb[sid>>3]|=1<<(sid&7)
data[off(BSB):off(BSB)+128]=bytes(bsb)
# skill level scaling (21.12): Poison Arrow (skill 49) level 1..BS_LVMAX (assumed 10; higher counts as max):
# bullets 8 -> 12 and damage multiplier x9 -> x18 (2x per bullet); per bullet count n a time/direction table
# muzzle smoke: TW2's fire code keeps the hero's last missile at hero+0x34c and, on the next shot, stops that one
# (vcall +0x90) before storing the new one, which cut the smoke of the previous bullet in a rapid series (Broadside,
# Dueling Pistol combos). After our own shots the reference is dropped (0x424c40(0) on hero+0x34c), so nothing is stopped.
BS_LVMAX=10; BS_NMIN,BS_NMAX=8,12; BS_DXMIN,BS_DXMAX=9,18
G_BSN=RELOC+0x7100; G_BSDX=RELOC+0x7104; G_BSTB=RELOC+0x7108; G_BSDB=RELOC+0x710c
BSNTAB=RELOC+0x7120; BSDXTAB=RELOC+0x7140; BST2=RELOC+0x7200; BSD2=RELOC+0x7300
data[off(G_BSN):off(G_BSN)+0x10]=b'\0'*0x10
for lv in range(BS_LVMAX+1):
    l=max(lv,1)
    data[off(BSNTAB)+lv]=BS_NMIN+round((l-1)*(BS_NMAX-BS_NMIN)/(BS_LVMAX-1))
    data[off(BSDXTAB)+lv]=BS_DXMIN+round((l-1)*(BS_DXMAX-BS_DXMIN)/(BS_LVMAX-1))
for n in range(BS_NMIN,BS_NMAX+1):
    for k in range(n):
        struct.pack_into('<I',data,off(BST2)+48*(n-BS_NMIN)+4*k,int(BS_T0+(BS_T1-BS_T0)*k/(n-1)))
        a=2*math.pi*k/n
        struct.pack_into('<ff',data,off(BSD2)+96*(n-BS_NMIN)+8*k,math.sin(a),math.cos(a))
assert BST2+48*(BS_NMAX-BS_NMIN+1)<=BSD2 and BSD2+96*(BS_NMAX-BS_NMIN+1)<=RELOC+0x7500
asmbs=f"""
  cmp esi, dword ptr [{HERO_PTR:#x}]
  jne bs_r
  mov eax, dword ptr [{G_BSCOOL:#x}]
  test eax, eax
  je cd_clear
  call dword ptr [0xc7c234]
  sub eax, dword ptr [{G_BSCOOL:#x}]
  cmp eax, {BS_COOL_MS}
  jae cd_clear
  mov ecx, {BS_COOL_MS}
  sub ecx, eax
  push ecx
  push 0
  mov ecx, esi
  call {SLOT_FN:#x}
  pop ecx
  test eax, eax
  je cd_clear
  mov eax, dword ptr [eax+0x10]
  test eax, eax
  je cd_clear
  cmp byte ptr [eax+0x97], {MUSKMARK}
  jne cd_clear
  mov eax, ecx
  xor edx, edx
  mov ecx, 1000
  div ecx
  inc eax
  mov word ptr [esi+{0x1032+0x31*2:#x}], ax
  mov byte ptr [{G_BSCW:#x}], 1
  jmp cd_done
cd_clear:
  cmp byte ptr [{G_BSCW:#x}], 0
  je cd_done
  mov word ptr [esi+{0x1032+0x31*2:#x}], 0
  mov byte ptr [{G_BSCW:#x}], 0
cd_done:
  cmp byte ptr [{G_BSACT:#x}], 0
  jne bs_active
  call dword ptr [0xc7c234]
  mov ecx, eax
  sub ecx, dword ptr [{G_BSCOOL:#x}]
  cmp dword ptr [{G_BSCOOL:#x}], 0
  je bs_ready
  cmp ecx, {BS_COOL_MS}
  setb bl
  jmp bs_chk
bs_ready:
  xor ebx, ebx
bs_chk:
  cmp byte ptr [esi+0x202], 0x31
  jne bs_r
  push 0
  mov ecx, esi
  call {SLOT_FN:#x}
  test eax, eax
  je bs_r
  mov eax, dword ptr [eax+0x10]
  test eax, eax
  je bs_r
  cmp byte ptr [eax+0x97], {MUSKMARK}
  jne bs_r
  test bl, bl
  je bs_go
  mov byte ptr [esi+0x202], 0xff
  ret
bs_go:
  mov eax, dword ptr [esi+0xd0]
  cmp eax, 1024
  jae bs_r
  bt dword ptr [{BSB:#x}], eax
  jnc bs_r
  mov byte ptr [esi+0x202], 0xff
  call dword ptr [0xc7c234]
  mov dword ptr [{G_BSCOOL:#x}], eax
  mov dword ptr [{G_BST0:#x}], eax
  mov dword ptr [{G_BSK:#x}], 0
  mov byte ptr [{G_BSACT:#x}], 1
  mov dword ptr [edi+{RES2:#x}], 0x3f800000
  ret
bs_active:
  call dword ptr [0xc7c234]
  mov edx, eax
  cmp byte ptr [{G_BSACT:#x}], 1
  jne bs_spin
  cmp dword ptr [esi+0xd0], {BS_STATE}
  je bs_entered
  mov ecx, edx
  sub ecx, dword ptr [{G_BST0:#x}]
  cmp ecx, 600
  jb bs_r
  mov byte ptr [{G_BSACT:#x}], 0
  mov dword ptr [edi+{RES2:#x}], 0
  mov dword ptr [{G_BSCOOL:#x}], 0
  ret
bs_entered:
  mov dword ptr [edi+{RES2:#x}], 0
  mov dword ptr [{G_BST0:#x}], edx
  mov byte ptr [{G_BSACT:#x}], 2
  mov ecx, dword ptr [esi+0xa20]
  xor eax, eax
  test ecx, ecx
  je bs_lv
  push 49
  call 0x4b2fe0
bs_lv:
  cmp eax, {BS_LVMAX}
  jle bs_lv1
  mov eax, {BS_LVMAX}
bs_lv1:
  test eax, eax
  jg bs_lv2
  xor eax, eax
bs_lv2:
  movzx ecx, byte ptr [{BSNTAB:#x}+eax]
  mov dword ptr [{G_BSN:#x}], ecx
  movzx edx, byte ptr [{BSDXTAB:#x}+eax]
  mov dword ptr [{G_BSDX:#x}], edx
  sub ecx, {BS_NMIN}
  imul edx, ecx, 48
  add edx, {BST2:#x}
  mov dword ptr [{G_BSTB:#x}], edx
  imul edx, ecx, 96
  add edx, {BSD2:#x}
  mov dword ptr [{G_BSDB:#x}], edx
  xor ebx, ebx
bs_cnt:
  mov ecx, ebx
  call {BSCAN:#x}
  test eax, eax
  je bs_cnt_done
  inc ebx
  cmp ebx, 32
  jb bs_cnt
bs_cnt_done:
  mov dword ptr [{G_BSCNT:#x}], ebx
  ret
bs_spin:
  cmp dword ptr [esi+0xd0], {BS_STATE}
  jne bs_end
  mov ecx, dword ptr [{G_BSK:#x}]
  cmp ecx, dword ptr [{G_BSN:#x}]
  jae bs_r
  mov eax, edx
  sub eax, dword ptr [{G_BST0:#x}]
  mov ebx, dword ptr [{G_BSTB:#x}]
  cmp eax, dword ptr [ebx+ecx*4]
  jb bs_r
  mov ebx, dword ptr [{G_BSDB:#x}]
  mov eax, dword ptr [ebx+ecx*8]
  mov dword ptr [{G_BSX:#x}], eax
  mov eax, dword ptr [ebx+ecx*8+4]
  mov dword ptr [{G_BSY:#x}], eax
  inc dword ptr [{G_BSK:#x}]
  xor eax, eax
  mov ecx, dword ptr [{G_BSCNT:#x}]
  test ecx, ecx
  je bs_t
  mov eax, dword ptr [{G_BSK:#x}]
  dec eax
  xor edx, edx
  div ecx
  mov ecx, edx
  call {BSCAN:#x}
  test eax, eax
  jne bs_t
  xor ecx, ecx
  call {BSCAN:#x}
bs_t:
  mov dword ptr [{G_BSTGT:#x}], eax
  push 0
  mov ecx, esi
  call {SLOT_FN:#x}
  test eax, eax
  je bs_r
  mov edi, eax
  mov ebx, dword ptr [eax+0x10]
  push dword ptr [edi+0x70]
  mov dword ptr [edi+0x70], 0x3f800000
  push dword ptr [ebx+0xc]
  or byte ptr [ebx+0xc], 2
  push dword ptr [ebx+0x83]
  movzx eax, word ptr [ebx+0x83]
  imul eax, dword ptr [{G_BSDX:#x}]
  cmp eax, 0xffff
  jbe bs_d1
  mov eax, 0xffff
bs_d1:
  mov word ptr [ebx+0x83], ax
  movzx eax, word ptr [ebx+0x85]
  imul eax, dword ptr [{G_BSDX:#x}]
  cmp eax, 0xffff
  jbe bs_d2
  mov eax, 0xffff
bs_d2:
  mov word ptr [ebx+0x85], ax
  mov byte ptr [{G_BSIDE:#x}], 1
  mov byte ptr [{G_DFIRE:#x}], 1
  mov ecx, esi
  call 0x51d6b0
  lea ecx, [esi+0x34c]
  push 0
  call 0x424c40
  mov byte ptr [{G_DFIRE:#x}], 0
  mov byte ptr [{G_BSIDE:#x}], 0
  pop dword ptr [ebx+0x83]
  pop dword ptr [ebx+0xc]
  pop dword ptr [edi+0x70]
  mov dword ptr [{G_BSTGT:#x}], 0
  ret
bs_end:
  mov byte ptr [{G_BSACT:#x}], 0
bs_r:
  ret
"""
encb,_=ks.asm(asmbs,BSIDE); codeb=bytes(encb); assert len(codeb)<0x400
data[off(BSIDE):off(BSIDE)+len(codeb)]=codeb
asmbt=f"""
  cmp byte ptr [{G_BSIDE:#x}], 0
  jne bt_npc
  test byte ptr [esi+0xf0], 4
  ret
bt_npc:
  cmp eax, eax
  ret
"""
# BSCAN(ecx=k, esi=hero) -> eax = the k-th enemy within BS_R of the hero (0 if fewer): walks the map's object grid
# (map = 0x580b40(0) on [0xdd4ad4], grid = map+0x70: cells of 160 units, [+0x244]/[+0x248] columns/rows,
# [+0x1f0] row stride, [+0x1f8] cells of 20 bytes, first object at cell+4, next at object+0xe8). Enemy = a unit
# (kind & 0x112 == 0x112) whose current target (0x4ffdb0) is the hero. Scanned again for every shot (no stale pointers).
asmsc=f"""
  push ebx
  push ebp
  push edi
  mov dword ptr [{G_SK:#x}], ecx
  mov ecx, dword ptr [0xdd4ad4]
  test ecx, ecx
  je sc_none
  push 0
  call 0x580b40
  test eax, eax
  je sc_none
  mov ebp, dword ptr [eax+0x70]
  test ebp, ebp
  je sc_none
  cmp dword ptr [ebp+0x360], 0
  je sc_none
  movss xmm0, dword ptr [esi+0x58]
  movss dword ptr [{G_HX:#x}], xmm0
  movss xmm1, dword ptr [esi+0x5c]
  movss dword ptr [{G_HY:#x}], xmm1
  cvttss2si eax, xmm0
  sub eax, {BS_R}
  jns sc_a
  xor eax, eax
sc_a:
  xor edx, edx
  mov ecx, 160
  div ecx
  mov dword ptr [{G_SX0:#x}], eax
  cvttss2si eax, dword ptr [{G_HX:#x}]
  add eax, {BS_R}
  jns sc_b
  xor eax, eax
sc_b:
  xor edx, edx
  mov ecx, 160
  div ecx
  mov ecx, dword ptr [ebp+0x244]
  dec ecx
  cmp eax, ecx
  jle sc_c
  mov eax, ecx
sc_c:
  mov dword ptr [{G_SX1:#x}], eax
  cvttss2si eax, dword ptr [{G_HY:#x}]
  sub eax, {BS_R}
  jns sc_d
  xor eax, eax
sc_d:
  xor edx, edx
  mov ecx, 160
  div ecx
  mov dword ptr [{G_SROW:#x}], eax
  cvttss2si eax, dword ptr [{G_HY:#x}]
  add eax, {BS_R}
  jns sc_e
  xor eax, eax
sc_e:
  xor edx, edx
  mov ecx, 160
  div ecx
  mov ecx, dword ptr [ebp+0x248]
  dec ecx
  cmp eax, ecx
  jle sc_f
  mov eax, ecx
sc_f:
  mov dword ptr [{G_SY1:#x}], eax
sc_row:
  mov eax, dword ptr [{G_SROW:#x}]
  cmp eax, dword ptr [{G_SY1:#x}]
  jg sc_none
  mov ebx, dword ptr [{G_SX0:#x}]
sc_col:
  cmp ebx, dword ptr [{G_SX1:#x}]
  jg sc_nextrow
  mov eax, dword ptr [ebp+0x1f0]
  imul eax, dword ptr [{G_SROW:#x}]
  add eax, ebx
  lea eax, [eax+eax*4]
  mov edx, dword ptr [ebp+0x1f8]
  lea eax, [edx+eax*4]
  mov edi, dword ptr [eax+4]
sc_obj:
  test edi, edi
  je sc_nextcol
  cmp edi, esi
  je sc_next
  mov ecx, edi
  mov eax, dword ptr [edi]
  call dword ptr [eax+0xc]
  and eax, 0x112
  cmp eax, 0x112
  jne sc_next
  movss xmm0, dword ptr [edi+0x58]
  subss xmm0, dword ptr [{G_HX:#x}]
  mulss xmm0, xmm0
  movss xmm1, dword ptr [edi+0x5c]
  subss xmm1, dword ptr [{G_HY:#x}]
  mulss xmm1, xmm1
  addss xmm0, xmm1
  comiss xmm0, dword ptr [{BS_R2A:#x}]
  ja sc_next
  mov ecx, edi
  call 0x4ffdb0
  cmp eax, esi
  jne sc_next
  cmp dword ptr [{G_SK:#x}], 0
  je sc_found
  dec dword ptr [{G_SK:#x}]
sc_next:
  mov edi, dword ptr [edi+0xe8]
  jmp sc_obj
sc_nextcol:
  inc ebx
  jmp sc_col
sc_nextrow:
  inc dword ptr [{G_SROW:#x}]
  jmp sc_row
sc_found:
  mov eax, edi
  jmp sc_out
sc_none:
  xor eax, eax
sc_out:
  pop edi
  pop ebp
  pop ebx
  ret
"""
encsc,_=ks.asm(asmsc,BSCAN); codesc=bytes(encsc); assert len(codesc)<0x300
data[off(BSCAN):off(BSCAN)+len(codesc)]=codesc
# --- Musket aim with the sneak key (TW2's Block/Sneak key, 21.12). MAIM, every hero frame (esi=hero, edi=its SM):
# G_MUSK = musket drawn (slot-0 item is a musket AND the hero is armed, hero+0xf8 bit 4: the slot also holds a
# sheathed musket, and the dagger flintlock's sneak/attack keys must then work as before). While the aim key is held with a musket (G_SNKIN) hero.smt's var 'res2' (62) is
#   0.25  = sneak-aim, musket not loaded (aim pose + zoom + crosshair)    0.28 = attack clicked: load (Tighten)
#   0.375 = sneak-aim, musket loaded (draw value +0x70 >= 0.99)            0.41 = attack clicked: shoot
# The attack command (6) is taken by the command hook during a sneak-aim (G_CLICK on a press) and not passed on; a click
# is dropped once the loading (852) or the shot (854) it asked for has started, and clicks during those are ignored:
# TW2's own attack latch let go on a quick click during the loading and the loaded musket then fired by itself.
#   0.125 = aim key let go while still aiming: back to idle; TW2's attack latch (input bit 8 = 'rangedattack') is
#           cleared so the hold-attack aim does not start by itself
# Leaving a sneak-aim resets the draw value (unloaded). In the aiming states the hero turns to the crosshair
# (CAVE4 standing; in the aiming walks 860-863 CAVE6, which turns only when the camera has turned more than 0.06 rad,
# as in the flintlock walks: setting the matrix every frame stops the walk).
AIMLOG=False
ALOG=RELOC+0x6000; AL_H=RELOC+0x6200; AL_W=RELOC+0x6204; AL_PREV=RELOC+0x6210; AL_BUF=RELOC+0x6240; AL_PATH=RELOC+0x6280
RES2=0x50+62*4; G_SNKIN=G_MUSK+1; G_SA=G_MUSK+2
# the engine refuses sneak in the musket stance (so hero.smt's 'sneak' var stays 0 there): the hero's sneak command
# handler 0x510ad0(cmd) is hooked and its requested state ([cmd+0x58]) kept in G_SNKIN; MAIM turns it into res2
SNKH=RELOC+0x6400
encsk,_=ks.asm(f'''
  push esi
  push edi
  mov edi, dword ptr [esp+0xc]
  cmp ecx, dword ptr [{HERO_PTR:#x}]
  jne sk_go
  xor eax, eax
  cmp dword ptr [edi+0x58], 0
  setne al
  mov byte ptr [{G_SNKIN:#x}], al
sk_go:
  jmp 0x510ad6
''',SNKH); data[off(SNKH):off(SNKH)+len(encsk)]=bytes(encsk)
assert bytes(data[off(0x510ad0):off(0x510ad0)+6])==bytes.fromhex('56578b7c240c'),'sneak handler changed'
encj,_=ks.asm(f'jmp {SNKH:#x}\n nop',0x510ad0); data[off(0x510ad0):off(0x510ad0)+6]=bytes(encj)
# TW2's Block/Sneak key sends the sneak command 46 when no weapon is drawn; with the musket drawn it sends command 18
# (seen in aimlog 21.12; 19 = block with other weapons), [cmd+0x58] = on/off: with a musket in hand 18/19 are taken as the sneak-aim key and not passed on (no block).
# The sneak command (id 46, [cmd+0x58] = on/off) is filtered out before 0x510ad0 in some stances: the hero's command
# dispatcher 0x52e140(cmd) is hooked at its entry as well, before its filter. With AIMLOG every change of the hero's
# command id / parameter is written to aimlog.bin too (record: tick, 0xffff, id, [cmd+0x58], [cmd+0x5c]).
CMDH=RELOC+0x6c00; CL_LAST=RELOC+0x6300; CL_BUF=RELOC+0x6320
data[off(CL_LAST):off(CL_LAST)+0x40]=b'\0'*0x40
assert bytes(data[off(0x52e140):off(0x52e140)+6])==bytes.fromhex('568b74240857'),'dispatcher changed'
asmch=f"""
  push esi
  mov esi, dword ptr [esp+8]
  push edi
  cmp ecx, dword ptr [{HERO_PTR:#x}]
  jne ch_go
  pushad
  mov eax, dword ptr [esi+0x48]
  cmp eax, 46
  jne ch_19
  xor edx, edx
  cmp dword ptr [esi+0x58], 0
  setne dl
  mov byte ptr [{G_SNKIN:#x}], dl
ch_19:
  cmp eax, 6
  jne ch_19a
  cmp byte ptr [{G_MUSK:#x}], 0
  je ch_log
  cmp byte ptr [{G_SNKIN:#x}], 0
  je ch_log
  mov byte ptr [{CL_LAST+9:#x}], 1
  cmp dword ptr [esi+0x58], 0
  je ch_log
  mov byte ptr [{G_CLICK:#x}], 1
  jmp ch_log
ch_19a:
  cmp eax, 19
  je ch_19b
  cmp eax, 18
  jne ch_log
ch_19b:
  cmp byte ptr [{G_MUSK:#x}], 0
  je ch_log
  xor edx, edx
  cmp dword ptr [esi+0x58], 0
  setne dl
  mov byte ptr [{G_SNKIN:#x}], dl
  mov byte ptr [{CL_LAST+9:#x}], 1
ch_log:
  cmp byte ptr [{CL_LAST+8:#x}], 0
  je ch_out
  mov edx, dword ptr [esi+0x58]
  cmp eax, dword ptr [{CL_LAST:#x}]
  jne ch_new
  cmp edx, dword ptr [{CL_LAST+4:#x}]
  je ch_out
ch_new:
  mov dword ptr [{CL_LAST:#x}], eax
  mov dword ptr [{CL_LAST+4:#x}], edx
  mov dword ptr [{CL_BUF+8:#x}], eax
  mov dword ptr [{CL_BUF+12:#x}], edx
  mov eax, dword ptr [esi+0x5c]
  mov dword ptr [{CL_BUF+16:#x}], eax
  mov dword ptr [{CL_BUF+4:#x}], 0xffff
  call dword ptr [0xc7c234]
  mov dword ptr [{CL_BUF:#x}], eax
  mov eax, dword ptr [{AL_H:#x}]
  test eax, eax
  je ch_out
  cmp eax, -1
  je ch_out
  push 0
  push {AL_W:#x}
  push 32
  push {CL_BUF:#x}
  push eax
  call dword ptr [0xc7c178]
ch_out:
  popad
  cmp byte ptr [{CL_LAST+9:#x}], 0
  je ch_go
  mov byte ptr [{CL_LAST+9:#x}], 0
  pop edi
  pop esi
  mov eax, 1
  ret 4
ch_go:
  jmp 0x52e146
"""
# --- XPICK (musket shots, from NOTGT): no auto-aim, the shot goes where the crosshair is. TW2 then raycasts the camera
# ray against the world only (units are not hit by that ray, so a shot at an enemy flies past him to the ground behind).
# XPICK returns the unit closest to the camera ray (camera pos 0xdd7054, forward = row 1 of the camera matrix 0xdd7004),
# within XP_ANG of it (plus XP_C metres) and XP_R metres of the hero, aimed at half its height (like TW2's own aim);
# with a unit the engine aims the shot straight at it, without one the camera-ray path is used. Units are metres.
XP_R=300.0; XP_ANG=3.0; XP_C=0.4
XV=RELOC+0x6900; XP_OBJ=XV; XP_BEST=XV+4; XP_LIM=XV+8; XP_R2=XV+12; XP_C2=XV+16; XP_MINA=XV+20; XP_Z=XV+24
XP_HX=XV+28; XP_HY=XV+32; XP_X0=XV+36; XP_X1=XV+40; XP_ROW=XV+44; XP_Y1=XV+48
import math
struct.pack_into('<IffffffffIIII',data,off(XV),0,0.0,math.tan(math.radians(XP_ANG))**2,XP_R*XP_R,XP_C*XP_C,1.0,0.0,0.0,0.0,0,0,0,0)
XPR=int(XP_R)
asmxp=f"""
  push ebx
  push ebp
  push edi
  mov dword ptr [{XP_OBJ:#x}], 0
  mov eax, dword ptr [{XP_LIM:#x}]
  mov dword ptr [{XP_BEST:#x}], eax
  mov ecx, dword ptr [0xdd4ad4]
  test ecx, ecx
  je xp_out
  push 0
  call 0x580b40
  test eax, eax
  je xp_out
  mov ebp, dword ptr [eax+0x70]
  test ebp, ebp
  je xp_out
  cmp dword ptr [ebp+0x360], 0
  je xp_out
  movss xmm0, dword ptr [esi+0x58]
  movss dword ptr [{XP_HX:#x}], xmm0
  movss xmm1, dword ptr [esi+0x5c]
  movss dword ptr [{XP_HY:#x}], xmm1
  cvttss2si eax, xmm0
  sub eax, {XPR}
  jns xa
  xor eax, eax
xa:
  xor edx, edx
  mov ecx, 160
  div ecx
  mov dword ptr [{XP_X0:#x}], eax
  cvttss2si eax, dword ptr [{XP_HX:#x}]
  add eax, {XPR}
  jns xb
  xor eax, eax
xb:
  xor edx, edx
  mov ecx, 160
  div ecx
  mov ecx, dword ptr [ebp+0x244]
  dec ecx
  cmp eax, ecx
  jle xc
  mov eax, ecx
xc:
  mov dword ptr [{XP_X1:#x}], eax
  cvttss2si eax, dword ptr [{XP_HY:#x}]
  sub eax, {XPR}
  jns xd
  xor eax, eax
xd:
  xor edx, edx
  mov ecx, 160
  div ecx
  mov dword ptr [{XP_ROW:#x}], eax
  cvttss2si eax, dword ptr [{XP_HY:#x}]
  add eax, {XPR}
  jns xe
  xor eax, eax
xe:
  xor edx, edx
  mov ecx, 160
  div ecx
  mov ecx, dword ptr [ebp+0x248]
  dec ecx
  cmp eax, ecx
  jle xf
  mov eax, ecx
xf:
  mov dword ptr [{XP_Y1:#x}], eax
xp_row:
  mov eax, dword ptr [{XP_ROW:#x}]
  cmp eax, dword ptr [{XP_Y1:#x}]
  jg xp_out
  mov ebx, dword ptr [{XP_X0:#x}]
xp_col:
  cmp ebx, dword ptr [{XP_X1:#x}]
  jg xp_nextrow
  mov eax, dword ptr [ebp+0x1f0]
  imul eax, dword ptr [{XP_ROW:#x}]
  add eax, ebx
  lea eax, [eax+eax*4]
  mov edx, dword ptr [ebp+0x1f8]
  lea eax, [edx+eax*4]
  mov edi, dword ptr [eax+4]
xp_obj:
  test edi, edi
  je xp_nextcol
  cmp edi, esi
  je xp_next
  mov ecx, edi
  mov eax, dword ptr [edi]
  call dword ptr [eax+0xc]
  and eax, 0x112
  cmp eax, 0x112
  jne xp_next
  mov ecx, edi
  call 0x46ac10
  fmul dword ptr [0xc7f528]
  fstp dword ptr [{XP_Z:#x}]
  movss xmm0, dword ptr [edi+0x58]
  subss xmm0, dword ptr [0xdd7054]
  movss xmm1, dword ptr [edi+0x5c]
  subss xmm1, dword ptr [0xdd7058]
  movss xmm2, dword ptr [edi+0x60]
  addss xmm2, dword ptr [{XP_Z:#x}]
  subss xmm2, dword ptr [0xdd705c]
  movss xmm3, xmm0
  mulss xmm3, dword ptr [0xdd7014]
  movss xmm4, xmm1
  mulss xmm4, dword ptr [0xdd7018]
  addss xmm3, xmm4
  movss xmm4, xmm2
  mulss xmm4, dword ptr [0xdd701c]
  addss xmm3, xmm4
  comiss xmm3, dword ptr [{XP_MINA:#x}]
  jbe xp_next
  mulss xmm0, xmm0
  mulss xmm1, xmm1
  mulss xmm2, xmm2
  addss xmm0, xmm1
  addss xmm0, xmm2
  comiss xmm0, dword ptr [{XP_R2:#x}]
  ja xp_next
  mulss xmm3, xmm3
  subss xmm0, xmm3
  subss xmm0, dword ptr [{XP_C2:#x}]
  divss xmm0, xmm3
  comiss xmm0, dword ptr [{XP_BEST:#x}]
  jae xp_next
  movss dword ptr [{XP_BEST:#x}], xmm0
  mov dword ptr [{XP_OBJ:#x}], edi
xp_next:
  mov edi, dword ptr [edi+0xe8]
  jmp xp_obj
xp_nextcol:
  inc ebx
  jmp xp_col
xp_nextrow:
  inc dword ptr [{XP_ROW:#x}]
  jmp xp_row
xp_out:
  mov eax, dword ptr [{XP_OBJ:#x}]
  pop edi
  pop ebp
  pop ebx
  ret
"""
encxp,_=ks.asm(asmxp,XPICK); assert len(encxp)<0x300; data[off(XPICK):off(XPICK)+len(encxp)]=bytes(encxp)
# --- no lock-on with a musket in hand: TW2's targeting update 0x4f6180 (called through 0x4f7f70 and 0x4f7f89) picks
# the lock-on target [0xddbf34] (a ref-counted target record); LOCKH runs it as before and then, with a musket in hand,
# drops that target the same way TW2's own clear code 0x4f10e0 does (the hover object [0xddbf90] for looting/talking stays)
LOCKH=RELOC+0x6a00
asmlk=f"""
  call 0x4f6180
  cmp byte ptr [{G_MUSK:#x}], 0
  je lk_r
  push eax
  mov eax, dword ptr [0xddbf34]
  test eax, eax
  je lk_c
  dec dword ptr [eax+4]
  jne lk_c
  mov ecx, eax
  mov edx, dword ptr [eax]
  push 1
  call dword ptr [edx+8]
lk_c:
  mov dword ptr [0xddbf34], 0
  mov dword ptr [0xddbebc], 0
  mov dword ptr [0xddbf00], 0xffffffff
  pop eax
lk_r:
  ret
"""
enclk,_=ks.asm(asmlk,LOCKH); assert len(enclk)<0x80; data[off(LOCKH):off(LOCKH)+len(enclk)]=bytes(enclk)
for a in (0x4f7f70,0x4f7f89):
    assert data[off(a)]==0xe9 and struct.unpack('<i',bytes(data[off(a)+1:off(a)+5]))[0]+a+5==0x4f6180,hex(a)
    e,_=ks.asm(f'jmp {LOCKH:#x}',a); data[off(a):off(a)+5]=bytes(e)
# --- zoom in a musket sneak-aim: the bow camera (0x4392f0) takes TW2's Sniper Mode flag from 0x62d850 (hero+0xc48 bit 9)
# at 0x4397a3 and then uses cam.sniperbow.tighten.* while the bow is drawn (the draw value, held at 1.0 in a sneak-aim).
# With a musket in hand SNIPC answers 'sniper' exactly while the sneak-aim key is held, so X (Sniper Mode: skill bar) never
# zooms a musket; bows keep TW2's own Sniper Mode camera.
SNIPC=RELOC+0x6a80
encsn,_=ks.asm(f"""
  cmp byte ptr [{G_MUSK:#x}], 0
  je sn_o
  movzx eax, byte ptr [{G_SNKIN:#x}]
  ret
sn_o:
  jmp 0x62d850
""",SNIPC); data[off(SNIPC):off(SNIPC)+len(encsn)]=bytes(encsn)
assert data[off(0x4397a3)]==0xe8 and struct.unpack('<i',bytes(data[off(0x4397a3)+1:off(0x4397a3)+5]))[0]+0x4397a8==0x62d850
e,_=ks.asm(f'call {SNIPC:#x}',0x4397a3); data[off(0x4397a3):off(0x4397a3)+5]=bytes(e)
# the bow camera's draw progress (0x4397c6: [ebp+0x15c] = item draw value) is 1.0 during a musket sneak-aim, so the zoom
# is there before the musket is loaded
CAMP=RELOC+0x6ac0
encca,_=ks.asm(f"""
  push eax
  mov eax, dword ptr [esi+0x70]
  cmp byte ptr [{G_MUSK:#x}], 0
  je cp_w
  cmp byte ptr [{G_SNKIN:#x}], 0
  je cp_w
  mov eax, 0x3f800000
cp_w:
  mov dword ptr [ebp+0x15c], eax
  pop eax
  ret
""",CAMP); data[off(CAMP):off(CAMP)+len(encca)]=bytes(encca)
assert bytes(data[off(0x4397c6):off(0x4397c6)+9])==bytes.fromhex('d94670d99d5c010000')
e,_=ks.asm(f'call {CAMP:#x}',0x4397c6); data[off(0x4397c6):off(0x4397c6)+9]=bytes(e)+b'\x90'*4
encch,_=ks.asm(asmch,CMDH); assert len(encch)<0x200; data[off(CMDH):off(CMDH)+len(encch)]=bytes(encch)
if AIMLOG: data[off(CL_LAST+8)]=1
encj,_=ks.asm(f'jmp {CMDH:#x}\n nop',0x52e140); data[off(0x52e140):off(0x52e140)+6]=bytes(encj)
MAIM=RELOC+0x5d00; AIMB=RELOC+0x5f00; SNEAKV=0x50+12*4; RES1=0x50+63*4
aimb=bytearray(128)
for sid in (852,853,854,860,861,862,863): aimb[sid>>3]|=1<<(sid&7)
data[off(AIMB):off(AIMB)+128]=bytes(aimb)
asmma=f"""
  cmp esi, dword ptr [{HERO_PTR:#x}]
  jne ma_r
  xor ebx, ebx
  call {ALOG:#x}
  push 0
  mov ecx, esi
  call {SLOT_FN:#x}
  test eax, eax
  je ma_off
  mov ebx, eax
  mov eax, dword ptr [eax+0x10]
  test eax, eax
  je ma_off
  cmp byte ptr [eax+0x97], {MUSKMARK}
  jne ma_off
  test byte ptr [esi+0xf8], 4
  je ma_off
  mov byte ptr [{G_MUSK:#x}], 1
  mov eax, dword ptr [esi+0xd0]
  xor ecx, ecx
  cmp eax, 1024
  jae ma_st
  bt dword ptr [{AIMB:#x}], eax
  setc cl
ma_st:
  cmp dword ptr [edi+{RES2:#x}], 0x3f000000
  jae ma_aim
  cmp byte ptr [{G_SNKIN:#x}], 0
  je ma_ns
  mov byte ptr [{G_SA:#x}], 1
  cmp dword ptr [ebx+0x70], 0x3f7d70a4
  jae ma_ld
  mov dword ptr [edi+{RES2:#x}], 0x3e800000
  cmp dword ptr [esi+0xd0], 852
  je ma_c0
  cmp dword ptr [esi+0xd0], 854
  je ma_c0
  cmp byte ptr [{G_CLICK:#x}], 0
  je ma_aim
  mov dword ptr [edi+{RES2:#x}], 0x3e8f5c29
  jmp ma_aim
ma_ld:
  mov dword ptr [edi+{RES2:#x}], 0x3ec00000
  cmp dword ptr [esi+0xd0], 854
  je ma_c0
  cmp byte ptr [{G_CLICK:#x}], 0
  je ma_aim
  mov dword ptr [edi+{RES2:#x}], 0x3ed1eb85
  jmp ma_aim
ma_c0:
  mov byte ptr [{G_CLICK:#x}], 0
  jmp ma_aim
ma_ns:
  test cl, cl
  je ma_clr
  cmp byte ptr [{G_SA:#x}], 0
  je ma_aim
  mov dword ptr [edi+{RES2:#x}], 0x3e000000
  mov byte ptr [{G_CLICK:#x}], 0
  push ecx
  lea ecx, [esi+0x7f0]
  push 8
  call 0x84c030
  pop ecx
  jmp ma_aim
ma_clr:
  mov dword ptr [edi+{RES2:#x}], 0
  mov byte ptr [{G_CLICK:#x}], 0
  cmp byte ptr [{G_SA:#x}], 0
  je ma_aim
  mov byte ptr [{G_SA:#x}], 0
  mov dword ptr [ebx+0x70], 0
ma_aim:
  test cl, cl
  je ma_r
  mov eax, dword ptr [esi+0xd0]
  cmp eax, 860
  jb ma_turn
  cmp eax, 863
  ja ma_turn
  call {CAVE6:#x}
  jmp ma_turned
ma_turn:
  call {CAVE4:#x}
ma_turned:
  ret
ma_off:
  mov byte ptr [{G_MUSK:#x}], 0
  mov byte ptr [{G_SA:#x}], 0
  mov byte ptr [{G_SNKIN:#x}], 0
  cmp dword ptr [edi+{RES2:#x}], 0x3f000000
  jae ma_r
  mov dword ptr [edi+{RES2:#x}], 0
ma_r:
  ret
"""
# aim log (diagnostic, AIMLOG=True): every hero frame (any weapon), one 32-byte record to RCMusket\aimlog.bin each time the
# hero's state or the SM vars sneak/rangedattack/attack/res1/res2 change: tick, state, sneak, rangedattack, attack,
# G_SNKIN, res2, and var 'lie' (flintlock in the dagger slot; the last field is unused by MAIM's own call)
data[off(AL_H):off(AL_H)+0xc0]=b'\0'*0xc0
ap=b'RCMusket\\aimlog.bin\0'; data[off(AL_PATH):off(AL_PATH)+len(ap)]=ap
asmal=f"""
  pushad
  mov eax, dword ptr [esi+0xd0]
  mov dword ptr [{AL_BUF+4:#x}], eax
  mov eax, dword ptr [edi+{SNEAKV:#x}]
  mov dword ptr [{AL_BUF+8:#x}], eax
  mov eax, dword ptr [edi+0x5c]
  mov dword ptr [{AL_BUF+12:#x}], eax
  mov eax, dword ptr [edi+0x60]
  mov dword ptr [{AL_BUF+16:#x}], eax
  movzx eax, byte ptr [{G_SNKIN:#x}]
  mov dword ptr [{AL_BUF+20:#x}], eax
  mov eax, dword ptr [edi+{RES2:#x}]
  mov dword ptr [{AL_BUF+24:#x}], eax
  mov eax, dword ptr [edi+{FLAG:#x}]
  test ebx, ebx
  je al_nd
  mov eax, dword ptr [ebx+0x70]
al_nd:
  mov dword ptr [{AL_BUF+28:#x}], eax
  mov esi, {AL_BUF+4:#x}
  mov edi, {AL_PREV:#x}
  mov ecx, 6
  repe cmps dword ptr [esi], dword ptr es:[edi]
  je al_out
  mov esi, {AL_BUF+4:#x}
  mov edi, {AL_PREV:#x}
  mov ecx, 6
  rep movs dword ptr es:[edi], dword ptr [esi]
  call dword ptr [0xc7c234]
  mov dword ptr [{AL_BUF:#x}], eax
  mov eax, dword ptr [{AL_H:#x}]
  test eax, eax
  jne al_have
  push 0
  push 0x80
  push 2
  push 0
  push 1
  push 0x40000000
  push {AL_PATH:#x}
  call dword ptr [0xc7c230]
  mov dword ptr [{AL_H:#x}], eax
al_have:
  cmp eax, -1
  je al_out
  push 0
  push {AL_W:#x}
  push 32
  push {AL_BUF:#x}
  push eax
  call dword ptr [0xc7c178]
al_out:
  popad
  ret
"""
if AIMLOG:
    encal,_=ks.asm(asmal,ALOG); assert len(encal)<0x200; data[off(ALOG):off(ALOG)+len(encal)]=bytes(encal)
else:
    data[off(ALOG)]=0xc3
encma,_=ks.asm(asmma,MAIM); assert len(encma)<0x200; data[off(MAIM):off(MAIM)+len(encma)]=bytes(encma)
# (the Sniper Mode camera is set in the mod's autoexecGameZZ_RCMusket.con; the game's own .con files override exe defaults)
encbt,_=ks.asm(asmbt,BSTEST); data[off(BSTEST):off(BSTEST)+len(encbt)]=bytes(encbt); assert len(encbt)<0x40
asmbv=f"""
  cmp byte ptr [{G_BSIDE:#x}], 0
  je bv_go
  mov eax, dword ptr [esp+4]
  movss xmm6, dword ptr [{G_BSX:#x}]
  shufps xmm6, xmm6, 0
  movss xmm7, dword ptr [{G_BSY:#x}]
  shufps xmm7, xmm7, 0
  movups xmm2, xmmword ptr [eax]
  movups xmm3, xmmword ptr [eax+0x10]
  movaps xmm4, xmm2
  mulps xmm4, xmm6
  movaps xmm5, xmm3
  mulps xmm5, xmm7
  addps xmm5, xmm4
  mulps xmm2, xmm7
  mulps xmm3, xmm6
  subps xmm2, xmm3
  movups xmmword ptr [eax], xmm2
  movups xmmword ptr [eax+0x10], xmm5
bv_go:
  jmp 0x431f40
"""
encbv,_=ks.asm(asmbv,BSVEC); data[off(BSVEC):off(BSVEC)+len(encbv)]=bytes(encbv); assert len(encbv)<0x80
assert data[off(0x50f451):off(0x50f451)+7]==bytes.fromhex('f686f000000004')
data[off(0x50f451):off(0x50f451)+7]=b'\xe8'+struct.pack('<i',BSTEST-(0x50f451+5))+b'\x90\x90'
assert data[off(0x50f6d3)]==0xe8 and struct.unpack_from('<i',data,off(0x50f6d3)+1)[0]==0x431f40-(0x50f6d3+5)
struct.pack_into('<i',data,off(0x50f6d3)+1,BSVEC-(0x50f6d3+5))
# --- File redirects: the archive lookup (0xa7b3d0(path, &entry), used by every file open/exists check) swaps a path
# for another before looking it up (case-insensitive, whole path). Used where the game's own file sits in an archive
# the Mods wd does not override (Graphics.wd): the mod ships the file under a new path instead.
REDIR=RELOC+0x5000; RTAB=RELOC+0x5200; RSTR=RELOC+0x5300
FILELOG=FILELOG_BS; FLOG=RELOC+0x5a00
# flag 1 = only while the hero holds a musket. Not used for the skill icons: the game keeps a loaded icon file for the
# rest of the session under the path it asked for, so the first load decides (tested 21.12: a per-weapon icon is not
# possible this way). The Broadside icon is shown for the skill always.
REDIRS=[(rf'Particles\Interface\Skills\{v}\Skill_PoisonArrow.prt', rf'Particles\MOD\Skills\{v}\Skill_Broadside.prt', 0)
        for v in ('Small','Small_Inactive','Small_ActiveInactive','Dialog')]
# RC level test (21.12): an existing PotFF sector is served from the mod's own converted RC island
REDIRS+=[(r'Levels\Map_7_D03.lnd', r'Levels\MOD\Map_RC_37_B02.lnd', 0)]
sp=RSTR; tab=b''
for a,b,fl in REDIRS:
    pa=sp; data[off(sp):off(sp)+len(a)+1]=a.encode()+b'\0'; sp+=len(a)+1
    pb=sp; data[off(sp):off(sp)+len(b)+1]=b.encode()+b'\0'; sp+=len(b)+1
    tab+=struct.pack('<III',pa,pb,fl)
tab+=b'\0'*12; assert len(tab)<=0x100 and sp<RELOC+0x5800
data[off(RTAB):off(RTAB)+len(tab)]=tab
asmr=f"""
  push esi
  push edi
  push ebx
  mov ebx, dword ptr [esp+0x10]
  test ebx, ebx
  je rd_done
  mov esi, {RTAB:#x}
rd_next:
  mov edi, dword ptr [esi]
  test edi, edi
  je rd_done
  mov ecx, ebx
  mov edx, edi
rd_cmp:
  mov al, byte ptr [ecx]
  mov ah, byte ptr [edx]
  cmp al, 0x41
  jb rd_a
  cmp al, 0x5a
  ja rd_a
  or al, 0x20
rd_a:
  cmp ah, 0x41
  jb rd_b
  cmp ah, 0x5a
  ja rd_b
  or ah, 0x20
rd_b:
  cmp al, ah
  jne rd_no
  test al, al
  je rd_hit
  inc ecx
  inc edx
  jmp rd_cmp
rd_no:
  add esi, 12
  jmp rd_next
rd_hit:
  cmp dword ptr [esi+8], 0
  je rd_take
  mov ecx, dword ptr [{HERO_PTR:#x}]
  test ecx, ecx
  je rd_done
  push 0
  call {SLOT_FN:#x}
  test eax, eax
  je rd_done
  mov eax, dword ptr [eax+0x10]
  test eax, eax
  je rd_done
  cmp byte ptr [eax+0x97], {MUSKMARK}
  jne rd_done
rd_take:
  mov eax, dword ptr [esi+4]
  mov dword ptr [esp+0x10], eax
rd_done:
  {"call "+hex(FLOG) if FILELOG else ""}
  pop ebx
  pop edi
  pop esi
  sub esp, 0x204
  jmp 0xa7b3d6
"""
# diagnostic: FILELOG=True appends every looked-up path (after any redirect) to RCMusket\\filelog.txt
FILELOG=FILELOG_BS; FLOG=RELOC+0x5a00; G_FLH=RELOC+0x5900; FLPATH=RELOC+0x5910
data[off(G_FLH):off(G_FLH)+0x40]=b'\0'*0x40; data[off(FLPATH):off(FLPATH)+21]=b'RCMusket\\filelog.txt\0'
asmfl=f"""
  pushad
  mov ebx, dword ptr [esp+0x34]
  test ebx, ebx
  je fl_out
  mov eax, dword ptr [{G_FLH:#x}]
  test eax, eax
  jne fl_have
  push 0
  push 0x80
  push 2
  push 0
  push 3
  push 0x40000000
  push {FLPATH:#x}
  call dword ptr [0xc7c230]
  mov dword ptr [{G_FLH:#x}], eax
fl_have:
  cmp eax, -1
  je fl_out
  mov ecx, ebx
fl_len:
  cmp byte ptr [ecx], 0
  je fl_l2
  inc ecx
  jmp fl_len
fl_l2:
  sub ecx, ebx
  mov dword ptr [{G_FLH+12:#x}], 0x0a0d
  push 0
  push {G_FLH+8:#x}
  push ecx
  push ebx
  push eax
  call dword ptr [0xc7c178]
  push 0
  push {G_FLH+8:#x}
  push 2
  push {G_FLH+12:#x}
  push dword ptr [{G_FLH:#x}]
  call dword ptr [0xc7c178]
fl_out:
  popad
  ret
"""
encfl,_=ks.asm(asmfl,FLOG); assert len(encfl)<0x100; data[off(FLOG):off(FLOG)+len(encfl)]=bytes(encfl)
# FLMARK(str) (cdecl, one arg): the same log line for a marker string; markers for the weapon-change refresh
FLMARK=RELOC+0x5b00; MK0=RELOC+0x5c00; MK1=RELOC+0x5c20
data[off(MK0):off(MK0)+32]=b'#### weapon now: other\0'.ljust(32,b'\0'); data[off(MK1):off(MK1)+32]=b'#### weapon now: MUSKET\0'.ljust(32,b'\0')
encfm,_=ks.asm(asmfl.replace('[esp+0x34]','[esp+0x24]'),FLMARK); assert len(encfm)<0x100; data[off(FLMARK):off(FLMARK)+len(encfm)]=bytes(encfm)
encr,_=ks.asm(asmr,REDIR); coder=bytes(encr); assert len(coder)<0x200
data[off(REDIR):off(REDIR)+len(coder)]=coder
assert data[off(0xa7b3d0):off(0xa7b3d0)+6]==bytes.fromhex('81ec04020000')
data[off(0xa7b3d0):off(0xa7b3d0)+6]=b'\xe9'+struct.pack('<i',REDIR-(0xa7b3d0+5))+b'\x90'
encl,_=ks.asm(asmlog,DLOG); codel=bytes(encl); data[off(DLOG):off(DLOG)+len(codel)]=codel
encdu,_=ks.asm(asmduel,DUEL); codedu=bytes(encdu); assert len(codedu)<0x3e0, len(codedu); print("duel bytes",len(codedu))
data[off(DUEL):off(DUEL)+len(codedu)]=codedu
# --- diagnostic: once per session, the first time the flintlock frame code runs, write every object name in the
# object table to RCMusket\objdump.txt (to see which of our par objects the game registered, and under what name).
G_DUMP=0xe56af8
DUMPT=RELOC+0x200; assert DUMPT==DUMPT_ADDR; DPATH=RELOC+0x1e0
dpath=b'RCMusket\\objdump.txt\0'; data[off(DPATH):off(DPATH)+len(dpath)]=dpath
CRLF=RELOC+0x1f8; data[off(CRLF):off(CRLF)+2]=b'\r\n'
NUMW=0xe56afc
asmdump=f"""
  cmp byte ptr [{G_DUMP:#x}], {0 if DIAG else 0x7f}
  jne dt_go
  mov byte ptr [{G_DUMP:#x}], 1
  pushad
  push 0
  push 0x80
  push 2
  push 0
  push 0
  push 0x40000000
  push {DPATH:#x}
  call dword ptr [0xc7c230]
  cmp eax, -1
  je dt_out
  mov ebx, eax
  mov esi, 1
dt_loop:
  cmp esi, dword ptr [0xd71104]
  jge dt_done
  imul edi, esi, 0x13
  add edi, dword ptr [0xd71100]
  mov edi, dword ptr [edi]
  test edi, edi
  je dt_next
  lea edi, [edi+0xd]
  mov ecx, edi
dt_len:
  cmp byte ptr [ecx], 0
  je dt_lend
  inc ecx
  jmp dt_len
dt_lend:
  sub ecx, edi
  push 0
  push {NUMW:#x}
  push ecx
  push edi
  push ebx
  call dword ptr [0xc7c178]
  push 0
  push {NUMW:#x}
  push 2
  push {CRLF:#x}
  push ebx
  call dword ptr [0xc7c178]
dt_next:
  inc esi
  jmp dt_loop
dt_done:
  push ebx
  call dword ptr [0xc7c204]
dt_out:
  popad
dt_go:
  pushad
  call {DUEL:#x}
  popad
  pushad
  call {BSIDE:#x}
  popad
  pushad
  call {MAIM:#x}
  popad
  jmp {CAVE3:#x}
"""
encd,_=ks.asm(asmdump,DUMPT); coded=bytes(encd); assert len(coded)<0x100
data[off(DUMPT):off(DUMPT)+len(coded)]=coded
encj,_=ks.asm(f"jmp {RELOC:#x}\n nop",MISLOOK); data[off(MISLOOK):off(MISLOOK)+6]=bytes(encj)
for i in capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(coder,RELOC): print(hex(i.address),i.mnemonic,i.op_str)
# grow section virtual sizes to cover the cave and the variable (same pages, nothing moves)
struct.pack_into('<I',data,text.get_file_offset()+8,0x87a200)
struct.pack_into('<I',data,dsec.get_file_offset()+8,0xe9b00)   # covers G_SLOT/G_FIRED/G_LASTYAW
# our cave uses absolute addresses without relocation entries: load at the fixed base
dc=pe.OPTIONAL_HEADER.get_file_offset()+0x46
struct.pack_into('<H',data,dc,struct.unpack_from('<H',data,dc)[0]&~0x40)
open(DST,'wb').write(data)
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
print('frame',hex(A_FRAME),'slot',hex(A_SLOT),'tchk',hex(A_TCHK),'g_slot',hex(G_SLOT),'len',len(code))
for i in md.disasm(code,CAVE): print(hex(i.address),i.mnemonic,i.op_str)
for s in (FRAME_SITE,FRAME_SITE2,SLOT_FN,TCHK_SITE,TCHK2_SITE,XHAIR_FN,XHAIR2_FN,DRAW1,DRAW2):
    for i in md.disasm(bytes(data[off(s):off(s)+9]),s): print(hex(i.address),i.mnemonic,i.op_str)
print('sha1',hashlib.sha1(data).hexdigest())
