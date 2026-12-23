"""Parkert frys for RC-skonnerten (kun skip med 148 fysikkformer = RC_SKONNERT_06). Bygger paa ..._RF14_exit40.exe.

Sporet (doc rc-skonnert-fase2b 33):
  CBoat::SetDriver 0x7aa9c0: ved foererbytte teller +0x3e4 = 5 og 0x7079c0(1).
  0x7079c0(f) for hver dynamisk aktoer i obj+0x9c-lista:
     f=1: raiseActorFlag(1 = NX_AF_DISABLE_COLLISION) [vt+0x64], raiseBodyFlag(0x7e = FROZEN_POS_XYZ|FROZEN_ROT_XYZ) [vt+0x164]
     f=0: clearActorFlag(1) [vt+0x68], clearBodyFlag(0x7e) [vt+0x168], wakeUp(1.0) [vt+0x15c]
  Baatens tick 0x7abd00: teller ned; naar den naar 0: 0x7abd38 'push 0 / mov ecx,esi / call 0x7079c0'.
Endring: de 9 bytene paa 0x7abd38 blir 'call PARK' + 4 nop. PARK kaller foerst originalen 0x7079c0(0) (kollisjon PAA,
frys AV, wakeUp), og deretter, bare naar baaten ikke har foerer (+0x17c == 0), for hver dynamisk aktoer med
getNbShapes() [vt+0x4c] == 148: raiseBodyFlag(0x7e) igjen (frosset posisjon/rotasjon, kollisjon fortsatt PAA).
Med foerer, eller med et annet antall former (TW2-baater 19, skonnert 01-05 28), er oppfoerselen uendret. Er vt+0x4c
ikke getNbShapes, blir vakten aldri sann og patchen gjoer ingenting (feiler trygt).
usage: make_parkfrys.py <exit40 inn> <ut>"""
import struct, hashlib, sys, pefile, keystone, capstone
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import *
IN, OUT = sys.argv[1:3]
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); orig = bytes(data)
pe = pefile.PE(IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - IB)
SITE, ORIG_FN, RET_TO, PARK, NSHAPES = 0x7abd38, 0x7079c0, 0x7abd41, 0xf10000, 148
res = []
def check(n, ok, info=''): res.append(ok); print('PASS' if ok else 'FAIL', n, info)
check('inn = exit40 (2ef9d65b...)', sha(orig).startswith('2ef9d65b0d9b72fd'))
site_old = bytes(data[off(SITE):off(SITE) + 9])
check('0x7abd38 = push 0 / mov ecx,esi / call 0x7079c0', site_old[:4] == bytes.fromhex('6a008bce') and site_old[4] == 0xe8
      and SITE + 9 + struct.unpack('<i', site_old[5:9])[0] == ORIG_FN)
check('etterfoelgende 0x7abd41 = mov eax,1', bytes(data[off(RET_TO):off(RET_TO) + 5]) == bytes.fromhex('b801000000'))
check('PARK-omraadet 0xf10000..+0x100 er ledig (nuller)', not any(data[off(PARK):off(PARK) + 0x100]))
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
ASM = f"""
    push 0
    mov ecx, esi
    call {ORIG_FN:#x}
    cmp dword ptr [esi+0x17c], 0
    jne done
    push ebx
    push edi
    push ebp
    mov ebp, dword ptr [esi+0x9c]
    test ebp, ebp
    je out
    test byte ptr [ebp+0x78], 0xc
    je out
    mov ebx, dword ptr [ebp+0x50]
    sub ebx, dword ptr [ebp+0x4c]
    sar ebx, 2
    xor edi, edi
lp:
    cmp edi, ebx
    jge out
    mov eax, dword ptr [ebp+0x4c]
    mov eax, dword ptr [eax+edi*4]
    test eax, eax
    je nx
    mov eax, dword ptr [eax]
    test eax, eax
    je nx
    push eax
    mov ecx, eax
    mov edx, dword ptr [ecx]
    call dword ptr [edx+0x74]
    pop ecx
    test al, al
    je nx
    push ecx
    mov edx, dword ptr [ecx]
    call dword ptr [edx+0x4c]
    pop ecx
    cmp eax, {NSHAPES}
    jne nx
    mov edx, dword ptr [ecx]
    push 0x7e
    call dword ptr [edx+0x164]
nx:
    inc edi
    jmp lp
out:
    pop ebp
    pop edi
    pop ebx
done:
    ret
"""
code, _ = ks.asm(ASM, PARK); code = bytes(code)
check('PARK < 0x100 byte', len(code) < 0x100, '%d byte' % len(code))
site_new = b'\xe8' + struct.pack('<i', PARK - (SITE + 5)) + b'\x90' * 4
# --- emulering av PARK med falske objekter: logg kall til 0x7079c0 og aktoerens metoder
def emulate(driver, nshapes, dynamic=1, flagbyte=0xc):
    mu = Uc(UC_ARCH_X86, UC_MODE_32)
    mu.mem_map(0x7000000 & ~0xfff, 0x1000)  # (ubrukt)
    mu.mem_map(0x700000, 0x200000); mu.mem_map(0xf10000, 0x1000); mu.mem_map(0x100000, 0x100000); mu.mem_map(0x300000, 0x10000)
    mu.mem_write(PARK, code)
    STUB = 0x300000; calls = []
    stubs = {ORIG_FN: ('orig', 4), STUB + 0x10: ('isDynamic', 0), STUB + 0x20: ('getNbShapes', 0), STUB + 0x30: ('raiseBodyFlag', 4)}
    for a, (_, n) in stubs.items():
        mu.mem_write(a, (b'\xc2' + struct.pack('<H', n)) if n else b'\xc3')
    boat, phys, arr, wrap, actor, vt = 0x100000, 0x101000, 0x102000, 0x103000, 0x104000, 0x105000
    mu.mem_write(boat + 0x17c, struct.pack('<I', driver)); mu.mem_write(boat + 0x9c, struct.pack('<I', phys))
    mu.mem_write(phys + 0x78, bytes([flagbyte])); mu.mem_write(phys + 0x4c, struct.pack('<II', arr, arr + 4))
    mu.mem_write(arr, struct.pack('<I', wrap)); mu.mem_write(wrap, struct.pack('<I', actor)); mu.mem_write(actor, struct.pack('<I', vt))
    mu.mem_write(vt + 0x74, struct.pack('<I', STUB + 0x10)); mu.mem_write(vt + 0x4c, struct.pack('<I', STUB + 0x20)); mu.mem_write(vt + 0x164, struct.pack('<I', STUB + 0x30))
    def hook(uc, addr, size, _):
        if addr in stubs:
            nm = stubs[addr][0]; sp = uc.reg_read(UC_X86_REG_ESP)
            arg = struct.unpack('<I', uc.mem_read(sp + 4, 4))[0] if stubs[addr][1] else None
            calls.append((nm, arg, uc.reg_read(UC_X86_REG_ECX)))
            if nm == 'isDynamic': uc.reg_write(UC_X86_REG_EAX, dynamic)
            if nm == 'getNbShapes': uc.reg_write(UC_X86_REG_EAX, nshapes)
    mu.hook_add(UC_HOOK_CODE, hook)
    regs = dict(esi=boat, ebx=0x11111111, edi=0x22222222, ebp=0x33333333)
    for r, v in regs.items(): mu.reg_write(getattr(sys.modules[__name__], 'UC_X86_REG_' + r.upper()), v)
    sp = 0x1f0000; mu.reg_write(UC_X86_REG_ESP, sp); mu.mem_write(sp, struct.pack('<I', 0xdead0000))
    mu.mem_map(0xdead0000, 0x1000); mu.mem_write(0xdead0000, b'\xf4')
    try: mu.emu_start(PARK, 0xdead0000, count=2000)
    except Exception as e: return None, str(e)
    ok_regs = all(mu.reg_read(getattr(sys.modules[__name__], 'UC_X86_REG_' + r.upper())) == v for r, v in regs.items())
    ok_sp = mu.reg_read(UC_X86_REG_ESP) == sp + 4
    return calls, (ok_regs, ok_sp)
for lab, args, want in [('uten foerer, 148 former', (0, 148), [('orig', 0, 0x100000), ('isDynamic', None, 0x104000), ('getNbShapes', None, 0x104000), ('raiseBodyFlag', 0x7e, 0x104000)]),
                        ('uten foerer, 19 former (TW2-baat)', (0, 19), [('orig', 0, 0x100000), ('isDynamic', None, 0x104000), ('getNbShapes', None, 0x104000)]),
                        ('uten foerer, 28 former (skonnert 01-05)', (0, 28), [('orig', 0, 0x100000), ('isDynamic', None, 0x104000), ('getNbShapes', None, 0x104000)]),
                        ('med foerer, 148 former', (0x5555, 148), [('orig', 0, 0x100000)]),
                        ('uten foerer, 148 former, ikke dynamisk', (0, 148, 0), [('orig', 0, 0x100000), ('isDynamic', None, 0x104000)]),
                        ('uten foerer, flagg +0x78 mangler 0xc', (0, 148, 1, 0x1), [('orig', 0, 0x100000)])]:
    calls, st = emulate(*args)
    check('emulering: ' + lab, calls == want and st == (True, True), str(calls) + ' regs/esp ' + str(st))
if not all(res): sys.exit('STOPP')
data[off(SITE):off(SITE) + 9] = site_new
data[off(PARK):off(PARK) + len(code)] = code
diff = [i for i in range(len(orig)) if orig[i] != data[i]]
expect = set(range(off(SITE), off(SITE) + 9)) | set(range(off(PARK), off(PARK) + len(code)))
check('bare 0x7abd38 (9 byte) og PARK endret', set(diff) <= expect and len(orig) == len(data), '%d byte endret' % len(diff))
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
print('--- assembly-diff 0x7abd38')
for i in md.disasm(site_old, SITE): print('  - %#x %s %s' % (i.address, i.mnemonic, i.op_str))
for i in md.disasm(site_new, SITE): print('  + %#x %s %s' % (i.address, i.mnemonic, i.op_str))
print('--- PARK %#x (%d byte)' % (PARK, len(code)))
for i in md.disasm(code, PARK): print('  + %#x %s %s' % (i.address, i.mnemonic, i.op_str))
if not all(res): sys.exit('STOPP')
open(OUT, 'xb').write(data)
print('ut', OUT, sha(bytes(data)))
