r"""Raven's Cry (VCR_Steam.exe) krasjfiks (Rancor 28.12: «spiller crasher ofte … ikke noe vi har gjort»).
Tre dumper (23.12, 27.12 22:06 og 23:41) krasjer alle i VCR_Steam.exe+0x81064 (APIDX10\D3DTexture.cpp, teksturopplasting):
  0x48105b mov eax,[esi+0x48]  ; ID3D10-teksturen
  0x48105e mov ecx,[esi+0xa4]  ; delressurs
  0x481064 mov edx,[eax]       ; eax = 0 -> lesefeil på 0
  ... eax->vt+0x28 (Map, WRITE_DISCARD) ... kopi ... vt+0x2c (Unmap) ... [esi+0xa4] = -1
1) Large Address Aware (FILE_HEADER.Characteristics |= 0x20): 4 GB i stedet for 2 GB for et 32-bit spill på 64-bit Windows.
2) Vakt: 0x48105b (9 byte) -> jmp hule; hula: mov eax,[esi+0x48]; test eax,eax; jz hopp; mov ecx,[esi+0xa4]; jmp 0x481064;
   hopp: mov dword [esi+0xa4],-1; pop esi; add esp,0xc; ret  (samme utgang som funksjonen, før ebx/ebp/edi er lagret).
usage: make_vcr_fix.py <VCR_Steam.exe> <ut.exe>"""
import sys, os, struct, pefile, hashlib
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
SRC, OUT = sys.argv[1:3]; assert not os.path.exists(OUT)
d = bytearray(open(SRC, 'rb').read()); p = pefile.PE(data=bytes(d)); IB = p.OPTIONAL_HEADER.ImageBase
assert hashlib.sha256(d).hexdigest().startswith('c1384da8650261ca'), 'ukjent exe'
T = p.sections[0]; off = lambda va: va - IB - T.VirtualAddress + T.PointerToRawData
H = 0x48105b; assert bytes(d[off(H):off(H) + 9]) == bytes.fromhex('8b46488b8ea4000000'), d[off(H):off(H) + 9].hex()
# hule: første løp av minst 48 int3 i .text (0x435669: 55 byte)
raw = bytes(d[T.PointerToRawData:T.PointerToRawData + T.SizeOfRawData]); cave = None
for fill in (b'\xcc' * 64,):
    i = raw.find(fill[:48])
    if 0 <= i < T.Misc_VirtualSize - 64: cave = IB + T.VirtualAddress + i + 8; break
assert cave
rel = lambda src, dst: struct.pack('<i', dst - (src + 5))
c = bytearray(); c += b'\x8b\x46\x48'                    # mov eax,[esi+0x48]
c += b'\x85\xc0'                                         # test eax,eax
c += b'\x74\x0b'                                         # jz +11 -> hopp
c += b'\x8b\x8e\xa4\x00\x00\x00'                         # mov ecx,[esi+0xa4]
a = cave + len(c); c += b'\xe9' + rel(a, 0x481064)       # jmp 0x481064
assert len(c) == 3 + 2 + 2 + 6 + 5
c += b'\xc7\x86\xa4\x00\x00\x00\xff\xff\xff\xff'         # hopp: mov dword [esi+0xa4],-1
c += b'\x5e\x83\xc4\x0c\xc3'                             # pop esi; add esp,0xc; ret
d[off(cave):off(cave) + len(c)] = c
d[off(H):off(H) + 9] = b'\xe9' + rel(H, cave) + b'\x90' * 4
pe_off = struct.unpack_from('<I', d, 0x3c)[0]; ch = pe_off + 4 + 18
old = struct.unpack_from('<H', d, ch)[0]; struct.pack_into('<H', d, ch, old | 0x20)
open(OUT, 'wb').write(d)
q = pefile.PE(OUT); md = Cs(CS_ARCH_X86, CS_MODE_32); img = q.get_memory_mapped_image()
print('LAA', bool(q.FILE_HEADER.Characteristics & 0x20), 'hule', hex(cave))
for k in md.disasm(img[H - IB:H - IB + 9], H): print(' ', hex(k.address), k.mnemonic, k.op_str)
for k in md.disasm(img[cave - IB:cave - IB + len(c)], cave): print(' ', hex(k.address), k.mnemonic, k.op_str)
diff = [i for i in range(len(d)) if d[i] != open(SRC, 'rb').read()[i]] if False else None
print(OUT, hashlib.sha256(d).hexdigest())
