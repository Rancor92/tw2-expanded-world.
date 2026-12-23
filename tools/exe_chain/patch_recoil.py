"""Recipe: TW2 2.0 HD exe add-on - camera recoil on normal ranged shots.
Hooks CHero::Fire (0x652a00): after the base fire call, if the equipped bow/crossbow
has a recoil byte (param struct +0x97, i.e. byte 3 of weapon field 65) and is NOT in
auto-fire mode (+0x94 bit 8), queue camera recoil via the engine's own AddRecoil (0x468f20)."""
import sys,hashlib,struct,pefile,keystone,capstone
SRC,DST=sys.argv[1],sys.argv[2]
EXPECT_SHA1=None
pe=pefile.PE(SRC); ib=pe.OPTIONAL_HEADER.ImageBase
data=bytearray(open(SRC,'rb').read())
def off(va): return pe.get_offset_from_rva(va-ib)
HOOK=0x652a04; CAVE=0x856d40
assert data[off(HOOK):off(HOOK)+5]==bytes.fromhex('e8a7acecff'),'unexpected exe version (hook site)'
assert data[off(CAVE)-8:off(CAVE)+56]==b'\xcc'*64,'unexpected exe version (cave)'
ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
asm=f"""
  call {0x51d6b0:#x}
  push eax
  push 0
  mov ecx, esi
  call {0x507b40:#x}
  test eax, eax
  jz done
  mov eax, dword ptr [eax+0x10]
  test byte ptr [eax+0x94], 8
  jnz done
  movzx ecx, byte ptr [eax+0x97]
  test ecx, ecx
  jz done
  push ecx
  call {0x468f20:#x}
  add esp, 4
done:
  pop eax
  ret
"""
code,_=ks.asm(asm,CAVE); code=bytes(code); assert len(code)<=56,len(code)
data[off(CAVE):off(CAVE)+len(code)]=code
hook=b'\xe8'+struct.pack('<i',CAVE-(HOOK+5))
data[off(HOOK):off(HOOK)+5]=hook
open(DST,'wb').write(data)
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for i in md.disasm(hook,HOOK): print(hex(i.address),i.mnemonic,i.op_str)
for i in md.disasm(code,CAVE): print(hex(i.address),i.mnemonic,i.op_str)
print('sha1',hashlib.sha1(data).hexdigest())
