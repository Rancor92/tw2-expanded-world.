"""Emulerer vakten i den fiksede VCR_Steam.exe: med tekstur = 0 skal funksjonen 0x481020 returnere rent (ingen lesing av 0);
med tekstur satt skal den gå videre til 0x481064 med eax = teksturen og ecx = [esi+0xa4]."""
import sys, struct, pefile
from unicorn import *
from unicorn.x86_const import *
p = pefile.PE(sys.argv[1]); IB = p.OPTIONAL_HEADER.ImageBase; img = p.get_memory_mapped_image()
res = []
def run(tex):
    mu = Uc(UC_ARCH_X86, UC_MODE_32); mu.mem_map(IB, (len(img) + 0xfff) & ~0xfff); mu.mem_write(IB, img)
    mu.mem_map(0x10000000, 0x100000); mu.mem_map(0x20000000, 0x10000)
    obj = 0x10000000; mu.mem_write(obj + 0x10, struct.pack('<I', 0x100)); mu.mem_write(obj + 0x48, struct.pack('<I', tex)); mu.mem_write(obj + 0xa4, struct.pack('<I', 3))
    sp = 0x20008000; mu.mem_write(sp, struct.pack('<I', 0x20000000)); mu.mem_write(0x20000000, b'\xf4')
    mu.reg_write(UC_X86_REG_ESP, sp); mu.reg_write(UC_X86_REG_ECX, obj)
    stop = 0x481064 if tex else 0x20000000
    mu.emu_start(0x481020, stop, count=200)
    return mu.reg_read(UC_X86_REG_EIP), mu.reg_read(UC_X86_REG_ESP) - sp, mu.reg_read(UC_X86_REG_EAX), mu.reg_read(UC_X86_REG_ECX), struct.unpack('<i', mu.mem_read(obj + 0xa4, 4))[0]
r0 = run(0); r1 = run(0x10001000)
ok0 = r0[0] == 0x20000000 and r0[1] == 4 and r0[4] == -1
ok1 = r1[0] == 0x481064 and r1[2] == 0x10001000 and r1[3] == 3
print('PASS' if ok0 else 'FAIL', 'tekstur 0: returnerer rent (stakk +4 = ret), [esi+0xa4] = -1', r0)
print('PASS' if ok1 else 'FAIL', 'tekstur satt: videre til 0x481064 med eax = tekstur, ecx = delressurs', r1)
print('resultat:', '2/2 PASS' if ok0 and ok1 else 'FEIL')
