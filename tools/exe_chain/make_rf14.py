"""Hurtigild (rapid fire): Multi Arrow (skill 46 = 0x2e) with a musket in hand. On top of TwoWorlds2_RCMusket_AIM10.exe.
RF  (replaces the frame chain's call MAIM at 0xe992a3; esi=hero, edi=SM, inside pushad): with a musket in the hero's
    slot 0, a Multi Arrow selection (hero byte +0x202 == 0x2e) is taken away at once; if the skill is not cooling it
    starts the rapid fire for RFDUR[level] ms (level of skill 46, 1..10). Cooldown RF_COOL from the start; the skill bar
    shows it (cooldown word hero+0x1032+0x2e*2 = seconds left, like Broadside). Then jmp MAIM.
RFLD (replaces MAIM's 'cmp dword [ebx+0x70],0x3f7d70a4' at 0xe9ed8f = 'is the musket loaded', sneak-aim held):
    while rapid fire runs: in the shot state (854) the time is noted; otherwise, once RF_DELAY ms have passed since the
    shot state, the draw value is set to 1.0 (loaded: the next click shoots, no loading animation); inside the delay a
    click is dropped (no loading request). Ends with the original cmp, so MAIM's flags/branches are unchanged."""
import struct, hashlib, sys, pefile, keystone
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import *
IN = '/home/claude/ab/aim10/out/TwoWorlds2_RCMusket_AIM10.exe'
OUT = '/home/claude/ab/rf/out/TwoWorlds2_RCMusket_RF14.exe'
res = []
def check(n, ok): res.append(ok); print('PASS' if ok else 'FAIL', n)
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); pe = pefile.PE(IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - IB)
check('input = AIM10 (a7532ab6...)', sha(bytes(data)).startswith('a7532ab66ac0ecd3'))
HERO_PTR, SLOT_FN, LVL_FN, NOW = 0xdd4b6c, 0x507b40, 0x4b2fe0, 0xc7c234
MAIM, CALLSITE, CMPSITE = 0xe9ed00, 0xe992a3, 0xe9ed8f
G_CLICK = 0xe9d848 + 5
SK = 0x2e; CDW = 0x1032 + SK * 2; MUSKMARK = 10
RF_COOL, RF_DELAY = 30000, 250
LVMAX, DMIN, DMAX = 10, 5000, 15000
BASE = 0xf0f000; RF = BASE; RFLD = BASE + 0x200; V = BASE + 0x300
G_ON, G_CW, G_END, G_COOL, G_LAST = V, V + 1, V + 4, V + 8, V + 12
G_VSN, G_SHOT, G_VT, G_SLOTP = V + 16, V + 17, V + 20, V + 24
SNKS, CMDS, XCS = 0xe9ed7b, 0xe9fc38, None; G_SNKIN, G_MUSK = 0xe9d849, 0xe9d848
HLP = BASE + 0xfc0; VHOLD = 1500
BOMB = BASE + 0x800; G_BSAVE = V + 28
G_BSHOT = V + 0x31   # set by the skill shot: the click-aim ends as soon as the shot animation is over
G_BPEND, G_BT, BLD, BFIRE, VK, BTIMEOUT = V + 0x30, V + 0x34, BASE + 0xe00, BASE + 0xe80, BASE + 0xf00, 1200   # skill shot through the shot animation   # Fire/Frozen Arrow with a musket: immediate shot (step 1 of the bombs)
RFDUR = V + 0x40
check('area 0xf0f000..0xf0f400 free', not any(data[off(BASE):off(BASE + 0x400)]))
check('call MAIM at 0xe992a3', data[off(CALLSITE)] == 0xe8 and CALLSITE + 5 + struct.unpack_from('<i', data, off(CALLSITE) + 1)[0] == MAIM)
check('MAIM loaded-check cmp at 0xe9ed8f', bytes(data[off(CMPSITE):off(CMPSITE) + 9]) == bytes.fromhex('817b70a4707d3f') + data[off(CMPSITE)+7:off(CMPSITE)+9] and data[off(CMPSITE)+7] == 0x73)
dur = [DMIN + round((max(l, 1) - 1) * (DMAX - DMIN) / (LVMAX - 1)) for l in range(LVMAX + 1)]
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
asm_rf = f"""
  cmp esi, dword ptr [{HERO_PTR:#x}]
  jne go
  push 0
  mov ecx, esi
  call {SLOT_FN:#x}
  test eax, eax
  je nomusk
  mov dword ptr [{G_SLOTP:#x}], eax
  mov eax, dword ptr [eax+0x10]
  test eax, eax
  je nomusk
  cmp byte ptr [eax+0x97], {MUSKMARK}
  jne nomusk
  call dword ptr [{NOW:#x}]
  mov ebx, eax
  cmp byte ptr [{G_ON:#x}], 0
  jne on_chk
  call {VK:#x}
  jmp cd
on_chk:
  cmp eax, dword ptr [{G_END:#x}]
  jb on_run
  mov byte ptr [{G_ON:#x}], 0
  mov byte ptr [{G_VSN:#x}], 0
  mov ecx, dword ptr [{G_SLOTP:#x}]
  mov dword ptr [ecx+0x70], 0
  jmp cd
on_run:
  cmp byte ptr [{G_CLICK:#x}], 0
  jne vt
  cmp dword ptr [esi+0xd0], 854
  jne vchk
vt:
  cmp byte ptr [{G_SNKIN:#x}], 0
  jne cd
  mov byte ptr [{G_VSN:#x}], 1
  mov dword ptr [{G_VT:#x}], ebx
  jmp cd
vchk:
  cmp byte ptr [{G_VSN:#x}], 0
  je cd
  mov eax, ebx
  sub eax, dword ptr [{G_VT:#x}]
  cmp eax, {VHOLD}
  jb cd
  mov byte ptr [{G_VSN:#x}], 0
cd:
  mov eax, ebx
  cmp dword ptr [{G_COOL:#x}], 0
  je cdclr
  sub eax, dword ptr [{G_COOL:#x}]
  cmp eax, {RF_COOL}
  jae cdclr
  mov ecx, {RF_COOL}
  sub ecx, eax
  mov eax, ecx
  xor edx, edx
  mov ecx, 1000
  div ecx
  inc eax
  mov word ptr [esi+{CDW:#x}], ax
  mov byte ptr [{G_CW:#x}], 1
  jmp sel
cdclr:
  cmp byte ptr [{G_CW:#x}], 0
  je sel
  mov word ptr [esi+{CDW:#x}], 0
  mov byte ptr [{G_CW:#x}], 0
sel:
  cmp byte ptr [esi+0x202], 0x32
  je {BOMB:#x}
  cmp byte ptr [esi+0x202], 0x2f
  jb sel2
  cmp byte ptr [esi+0x202], 0x30
  ja sel2
  jmp {BOMB:#x}
sel2:
  cmp byte ptr [esi+0x202], {SK}
  jne go
  mov byte ptr [esi+0x202], 0xff
  cmp dword ptr [{G_COOL:#x}], 0
  je start
  mov eax, ebx
  sub eax, dword ptr [{G_COOL:#x}]
  cmp eax, {RF_COOL}
  jb go
start:
  mov dword ptr [{G_COOL:#x}], ebx
  mov dword ptr [{G_LAST:#x}], 0
  mov byte ptr [{G_SHOT:#x}], 0
  mov ecx, dword ptr [esi+0xa20]
  xor eax, eax
  test ecx, ecx
  je lv
  push {SK}
  call {LVL_FN:#x}
lv:
  cmp eax, {LVMAX}
  jle lv1
  mov eax, {LVMAX}
lv1:
  test eax, eax
  jg lv2
  xor eax, eax
lv2:
  mov eax, dword ptr [{RFDUR:#x}+eax*4]
  add eax, ebx
  mov dword ptr [{G_END:#x}], eax
  mov byte ptr [{G_ON:#x}], 1
  jmp go
nomusk:
  mov byte ptr [{G_VSN:#x}], 0
  cmp byte ptr [{G_CW:#x}], 0
  je go
  mov word ptr [esi+{CDW:#x}], 0
  mov byte ptr [{G_CW:#x}], 0
go:
  jmp {MAIM:#x}
"""
asm_ld = f"""
  cmp byte ptr [{G_BPEND:#x}], 0
  jne {BLD:#x}
  cmp byte ptr [{G_ON:#x}], 0
  je chk
  pushal
  cmp dword ptr [esi+0xd0], 854
  jne ns
  call dword ptr [{NOW:#x}]
  mov dword ptr [{G_LAST:#x}], eax
  cmp byte ptr [{G_SHOT:#x}], 0
  jne done
  mov byte ptr [{G_SHOT:#x}], 1
  mov dword ptr [ebx+0x70], 0x3f800000
  mov edx, dword ptr [ebx+0x10]
  push dword ptr [edx+0xc]
  or byte ptr [edx+0xc], 2
  mov ecx, esi
  call 0x51d3d0
  mov ax, word ptr [esi+0x1fe]
  mov word ptr [esi+0x1fc], ax
  mov ecx, esi
  mov eax, dword ptr [esi]
  call dword ptr [eax+0x1e8]
  mov edx, dword ptr [ebx+0x10]
  pop dword ptr [edx+0xc]
  lea ecx, [esi+0x34c]
  push 0
  call 0x424c40
  mov dword ptr [ebx+0x70], 0
  jmp done
ns:
  mov byte ptr [{G_SHOT:#x}], 0
  cmp dword ptr [ebx+0x70], 0x3f7d70a4
  jae done
  call dword ptr [{NOW:#x}]
  sub eax, dword ptr [{G_LAST:#x}]
  cmp eax, {RF_DELAY}
  jb wait
  mov dword ptr [ebx+0x70], 0x3f800000
  jmp done
wait:
  mov byte ptr [{G_CLICK:#x}], 0
done:
  popal
chk:
  cmp dword ptr [ebx+0x70], 0x3f7d70a4
  ret
"""
asm_h = f"""
snk:
  push eax
  mov al, byte ptr [{G_SNKIN:#x}]
  or al, byte ptr [{G_VSN:#x}]
  test al, al
  pop eax
  ret
cmd:
  push eax
  mov al, byte ptr [{G_SNKIN:#x}]
  or al, byte ptr [{G_ON:#x}]
  test al, al
  pop eax
  ret
"""
asm_b = f"""
  test byte ptr [esi+0xf8], 4
  je b_out
  movzx eax, byte ptr [esi+0x202]
  cmp word ptr [esi+eax*2+0x1032], 0
  jne b_clr
  cmp byte ptr [{G_BPEND:#x}], 0
  jne b_clr
  mov byte ptr [{G_BPEND:#x}], al
  call dword ptr [{NOW:#x}]
  mov dword ptr [{G_BT:#x}], eax
  mov dword ptr [{G_VT:#x}], eax
  mov byte ptr [{G_VSN:#x}], 1
  mov byte ptr [{G_CLICK:#x}], 1
  mov ecx, dword ptr [{G_SLOTP:#x}]
  mov dword ptr [ecx+0x70], 0x3f800000
b_clr:
  mov byte ptr [esi+0x202], 0xff
b_out:
  jmp {MAIM:#x}
"""
asm_bfire = f"""
  pushal
  mov al, byte ptr [{G_BPEND:#x}]
  mov byte ptr [esi+0x202], al
  mov byte ptr [{G_BPEND:#x}], 0
  mov byte ptr [{G_BSHOT:#x}], 1
  mov ecx, dword ptr [{G_SLOTP:#x}]
  mov dword ptr [ecx+0x70], 0x3f800000
  mov edx, dword ptr [ecx+0x10]
  push dword ptr [edx+0xc]
  or byte ptr [edx+0xc], 2
  mov ecx, esi
  call 0x51d3d0
  mov ax, word ptr [esi+0x1fe]
  mov word ptr [esi+0x1fc], ax
  mov ecx, esi
  mov eax, dword ptr [esi]
  call dword ptr [eax+0x1e8]
  mov edx, dword ptr [{G_SLOTP:#x}]
  mov edx, dword ptr [edx+0x10]
  pop dword ptr [edx+0xc]
  lea ecx, [esi+0x34c]
  push 0
  call 0x424c40
  mov ecx, dword ptr [{G_SLOTP:#x}]
  mov dword ptr [ecx+0x70], 0
  mov byte ptr [esi+0x202], 0xff
  popal
  ret
"""
asm_bld = f"""
  pushal
  cmp dword ptr [esi+0xd0], 854
  jne l_ns
  call {BFIRE:#x}
  jmp l_done
l_ns:
  mov dword ptr [ebx+0x70], 0x3f800000
l_done:
  popal
  cmp dword ptr [ebx+0x70], 0x3f7d70a4
  ret
"""
asm_vk = f"""
  cmp byte ptr [{G_BPEND:#x}], 0
  je k_vsn
  mov eax, ebx
  sub eax, dword ptr [{G_BT:#x}]
  cmp eax, {BTIMEOUT}
  jb k_keep
  call {BFIRE:#x}
k_keep:
  mov dword ptr [{G_VT:#x}], ebx
  ret
k_vsn:
  cmp byte ptr [{G_VSN:#x}], 0
  je k_r
  cmp dword ptr [esi+0xd0], 854
  jne k_age
  mov dword ptr [{G_VT:#x}], ebx
  ret
k_age:
  cmp byte ptr [{G_BSHOT:#x}], 0
  je k_age2
  mov byte ptr [{G_BSHOT:#x}], 0
  mov byte ptr [{G_VSN:#x}], 0
  ret
k_age2:
  mov eax, ebx
  sub eax, dword ptr [{G_VT:#x}]
  cmp eax, {VHOLD}
  jb k_r
  mov byte ptr [{G_VSN:#x}], 0
k_r:
  ret
"""

cb = bytes(ks.asm(asm_b, BOMB)[0]); cbf = bytes(ks.asm(asm_bfire, BFIRE)[0]); cbl = bytes(ks.asm(asm_bld, BLD)[0]); cvk = bytes(ks.asm(asm_vk, VK)[0])
assert len(cb) < 0x100 and len(cbl) < 0x80 and len(cbf) < 0x80 and len(cvk) < 0xc0, (len(cb), len(cbl), len(cbf), len(cvk))
c1 = bytes(ks.asm(asm_rf, RF)[0]); c2 = bytes(ks.asm(asm_ld, RFLD)[0]); c3 = bytes(ks.asm(asm_h, HLP)[0]); CMDHLP = HLP + 16
assert c3[16] == 0x50 and len(c3) == 32
check('code sizes (%d, %d) fit' % (len(c1), len(c2)), len(c1) < 0x200 and len(c2) < 0x100)
data[off(RF):off(RF) + len(c1)] = c1; data[off(BOMB):off(BOMB) + len(cb)] = cb; data[off(BFIRE):off(BFIRE) + len(cbf)] = cbf; data[off(BLD):off(BLD) + len(cbl)] = cbl; data[off(VK):off(VK) + len(cvk)] = cvk; data[off(HLP):off(HLP) + len(c3)] = c3; data[off(RFLD):off(RFLD) + len(c2)] = c2
data[off(V):off(V) + 0x40] = b'\0' * 0x40
data[off(RFDUR):off(RFDUR) + 4 * (LVMAX + 1)] = struct.pack('<%dI' % (LVMAX + 1), *dur)
struct.pack_into('<i', data, off(CALLSITE) + 1, RF - (CALLSITE + 5))
check('MAIM sneak check at 0xe9ed7b and command-hook sneak check at 0xe9fc38', all(bytes(data[off(a):off(a)+7]) == b'\x80\x3d' + struct.pack('<I', G_SNKIN) + b'\0' for a in (SNKS, CMDS)))
XPAT = b'\x80\x3d' + struct.pack('<I', G_SNKIN) + b'\0'
xs = [0xe99600 + k for k in range(0x80) if bytes(data[off(0xe99600) + k:off(0xe99600) + k + 7]) == XPAT]
check('crosshair check (XCHK 0xe99600): one sneak test, after the musket test', len(xs) == 1 and bytes(data[off(xs[0]) - 9:off(xs[0]) - 2]) == b'\x80\x3d' + struct.pack('<I', G_MUSK) + b'\0')
XCS = xs[0]
for a, t in ((SNKS, HLP), (CMDS, CMDHLP)): data[off(a):off(a) + 7] = bytes(ks.asm(f'call {t:#x}', a)[0]) + b'\x90\x90'
data[off(XCS):off(XCS) + 7] = b'\x85\xe4' + b'\x90' * 5   # test esp, esp (ZF=0): crosshair whenever a musket is drawn (G_MUSK, tested just before)
hk = bytes(ks.asm(f'call {RFLD:#x}', CMPSITE)[0]) + b'\x90\x90'
data[off(CMPSITE):off(CMPSITE) + 7] = hk
# Powder Keg icon (22.12): Multi Arrow's skill icon files are redirected to the mod's own. The musket exe's redirect
# table (0xe9e200, 5 entries) has other data right after its end mark, so it is copied to our area with the 4 new
# entries and the redirect code's 'mov esi, 0xe9e200' (0xe9e00b, the only reference) points at the copy.
RTAB, RTAB2, PKSTR = 0xe9e200, BASE + 0x700, BASE + 0x400
check('redirect code loads the table at 0xe9e00b (only reference)', bytes(data[off(0xe9e00b):off(0xe9e00b) + 5]) == b'\xbe' + struct.pack('<I', RTAB) and bytes(data).count(struct.pack('<I', RTAB)) == 1)
old = []
p = RTAB
while struct.unpack_from('<I', data, off(p))[0]: old.append(bytes(data[off(p):off(p) + 12])); p += 12
check('old table has 5 entries', len(old) == 5)
_in = open(IN, 'rb').read(); check('areas 0xf0f400..0xf0f900 free in the input exe', not any(_in[off(PKSTR):off(BASE + 0x900)]))
sp = PKSTR; new = []
for v in ('Small', 'Small_Inactive', 'Small_ActiveInactive', 'Dialog'):
    pr = []
    for txt in (rf'Particles\Interface\Skills\{v}\Skill_MultiArrows.prt', rf'Particles\MOD\Skills\{v}\Skill_PowderKeg.prt'):
        b = txt.encode() + b'\0'; data[off(sp):off(sp) + len(b)] = b; pr.append(sp); sp += len(b)
    new.append(struct.pack('<III', pr[0], pr[1], 0))
BSTR = BASE + 0xa00; sp2 = BSTR
check('bomb string + code area 0xf0fa00..0xf10000 free in the input exe', not any(_in[off(BSTR):off(BASE + 0x1000)]))
for arrow, bomb_ in (('FireArrow', 'FireBomb'), ('FrozenArrow', 'IceBomb')):
    for v in ('Small', 'Small_Inactive', 'Small_ActiveInactive', 'Dialog'):
        pr = []
        for txt in (rf'Particles\Interface\Skills\{v}\Skill_{arrow}.prt', rf'Particles\MOD\Skills\{v}\Skill_{bomb_}.prt'):
            b = txt.encode() + b'\0'; data[off(sp2):off(sp2) + len(b)] = b; pr.append(sp2); sp2 += len(b)
        new.append(struct.pack('<III', pr[0], pr[1], 0))
check('bomb strings fit (%d B)' % (sp2 - BSTR), sp2 < BASE + 0xe00)
tab = b''.join(old + new) + b'\0' * 12
check('strings (%d B) and table (%d B) fit' % (sp - PKSTR, len(tab)), sp < RTAB2 and len(tab) <= 0x100)
data[off(RTAB2):off(RTAB2) + len(tab)] = tab
struct.pack_into('<I', data, off(0xe9e00c), RTAB2)
orig = open(IN, 'rb').read()
chg = [i for i in range(len(orig)) if orig[i] != data[i]]
check('diff only: call target, 3 sneak tests, cmp site, our code/vars/strings/table, table pointer',
      all(off(CALLSITE) + 1 <= i < off(CALLSITE) + 5 or off(CMPSITE) <= i < off(CMPSITE) + 7 or off(SNKS) <= i < off(SNKS) + 7 or off(CMDS) <= i < off(CMDS) + 7 or off(XCS) <= i < off(XCS) + 7 or off(BASE) <= i < off(BASE + 0x1000) or off(0xe9e00c) <= i < off(0xe9e00c) + 4 for i in chg))
# ---- emulation
def emu(code_at, regs, mem, now, stop_at):
    mu = Uc(UC_ARCH_X86, UC_MODE_32)
    for b in (0x7000, 0xc7c000, 0xdd4000, 0xe99000, 0xe9d000, 0xe9e000, 0xf0f000, 0x100000, 0x200000, 0x300000, 0x500000, 0x4b2000, 0x507000, 0x424000, 0x51d000):
        mu.mem_map(b, 0x1000 if b not in (0x100000, 0x200000) else 0x10000)
    mu.mem_write(RF, c1); mu.mem_write(BFIRE, cbf); mu.mem_write(BLD, cbl); mu.mem_write(VK, cvk); mu.mem_write(BOMB, cb); mu.mem_write(RFLD, c2); mu.mem_write(HLP, c3); mu.mem_write(V, bytes(data[off(V):off(V) + 0x100]))
    mu.mem_write(NOW, struct.pack('<I', 0x500000)); mu.mem_write(0x500000, b'\xb8' + struct.pack('<I', now) + b'\xc3')   # mov eax,now; ret
    mu.mem_write(0x51d3d0, b'\xff\x05' + struct.pack('<I', 0x300f2c) + b'\xc3')   # stub: shot preparation, counts calls
    mu.mem_write(SLOT_FN, b'\xa1' + struct.pack('<I', 0x300f00) + b'\xc2\x04\x00')   # mov eax,[0x300f00]; ret 4
    mu.mem_write(LVL_FN, b'\xa1' + struct.pack('<I', 0x300f04) + b'\xc2\x04\x00')
    for a, v in mem.items(): mu.mem_write(a, v)
    mu.mem_write(0x10fff0, struct.pack('<I', stop_at))
    mu.reg_write(UC_X86_REG_ESP, 0x10fff0)
    for r, v in regs.items(): mu.reg_write(r, v)
    mu.emu_start(code_at, stop_at, count=2000)
    return mu
HERO = 0x200000; ITEM = 0x300800; SLOT = 0x300400
def hero_mem(sel=0xff, musk=True, lvl=1):
    m = {HERO_PTR: struct.pack('<I', HERO), HERO + 0x202: bytes([sel]), HERO + 0xa20: struct.pack('<I', 0x123),
         0x300f00: struct.pack('<I', SLOT if musk else 0), SLOT + 0x10: struct.pack('<I', ITEM), ITEM + 0x97: bytes([MUSKMARK]),
         0x300f04: struct.pack('<i', lvl)}
    return m
rd = lambda mu, a, n=4: struct.unpack('<I', mu.mem_read(a, n))[0] if n == 4 else mu.mem_read(a, n)[0]
mu = emu(RF, {UC_X86_REG_ESI: HERO}, hero_mem(sel=SK, lvl=1), 100000, MAIM)
check('RF: musket + Multi Arrow, level 1 -> started, 5 s, selection cleared, ends at MAIM', rd(mu, G_ON, 1) == 1 and rd(mu, G_END) == 105000 and rd(mu, G_COOL) == 100000 and rd(mu, HERO + 0x202, 1) == 0xff and mu.reg_read(UC_X86_REG_EIP) == MAIM)
mu = emu(RF, {UC_X86_REG_ESI: HERO}, hero_mem(sel=SK, lvl=10), 100000, MAIM)
check('RF: level 10 -> 15 s', rd(mu, G_END) == 115000)
mu = emu(RF, {UC_X86_REG_ESI: HERO}, hero_mem(sel=SK, lvl=99), 100000, MAIM)
check('RF: level above 10 counts as 10', rd(mu, G_END) == 115000)
m = hero_mem(sel=SK); m[G_COOL] = struct.pack('<I', 90000); m[G_END] = struct.pack('<I', 95000)
mu = emu(RF, {UC_X86_REG_ESI: HERO}, m, 100000, MAIM)
check('RF: cooling (10 s of 30 gone) -> no restart, selection cleared, bar shows 20 s', rd(mu, G_END) == 95000 and rd(mu, HERO + 0x202, 1) == 0xff and struct.unpack('<H', mu.mem_read(HERO + CDW, 2))[0] == 21 and rd(mu, G_CW, 1) == 1)
m = hero_mem(sel=SK); m[G_COOL] = struct.pack('<I', 60000)
mu = emu(RF, {UC_X86_REG_ESI: HERO}, m, 100000, MAIM)
check('RF: cooldown over -> restart', rd(mu, G_ON, 1) == 1 and rd(mu, G_COOL) == 100000)
mu = emu(RF, {UC_X86_REG_ESI: HERO}, hero_mem(sel=SK, musk=False), 100000, MAIM)
check('RF: no musket (bow) -> Multi Arrow selection kept, nothing started', rd(mu, HERO + 0x202, 1) == SK and rd(mu, G_ON, 1) == 0)
mu = emu(RF, {UC_X86_REG_ESI: 0x123000}, hero_mem(sel=SK), 100000, MAIM)
check('RF: not the hero -> straight to MAIM', rd(mu, G_ON, 1) == 0 and mu.reg_read(UC_X86_REG_EIP) == MAIM)
m = hero_mem(musk=False); m[G_CW] = b'\1'; m[HERO + CDW] = b'\x07\x00'
mu = emu(RF, {UC_X86_REG_ESI: HERO}, m, 100000, MAIM)
check('RF: musket put away -> our cooldown word cleared', struct.unpack('<H', mu.mem_read(HERO + CDW, 2))[0] == 0 and rd(mu, G_CW, 1) == 0)
SLOTE = 0x300a00; VT = 0x300c00; FIRE = 0x4b2800
def ld(on, state, draw, last, now=100000, click=1, shot=0):
    m = {G_ON: bytes([on]), G_LAST: struct.pack('<I', last), G_SHOT: bytes([shot]), HERO + 0xd0: struct.pack('<I', state),
         SLOTE + 0x70: struct.pack('<I', draw), G_CLICK: bytes([click]), HERO: struct.pack('<I', VT), VT + 0x1e8: struct.pack('<I', FIRE),
         SLOTE + 0x10: struct.pack('<I', 0x300d00), 0x300d0c: struct.pack('<I', 0x10),
         FIRE: b'\x8b\x15' + struct.pack('<I', SLOTE + 0x70) + b'\x89\x15' + struct.pack('<I', 0x300f10) + b'\x8b\x15' + struct.pack('<I', 0x300d0c) + b'\x89\x15' + struct.pack('<I', 0x300f24) + b'\xff\x05' + struct.pack('<I', 0x300f14) + b'\xc3',
         0x424c40: b'\xff\x05' + struct.pack('<I', 0x300f18) + b'\xc2\x04\x00'}
    mu = emu(RFLD, {UC_X86_REG_ESI: HERO, UC_X86_REG_EBX: SLOTE, UC_X86_REG_EAX: 0x11, UC_X86_REG_ECX: 0x22, UC_X86_REG_EDX: 0x33, UC_X86_REG_EDI: 0x44}, m, now, 0x7777)
    regs_ok = tuple(mu.reg_read(r) for r in (UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EDI, UC_X86_REG_ESP)) == (0x11, 0x22, 0x33, 0x44, 0x10fff4)
    return mu, regs_ok, mu.reg_read(UC_X86_REG_EFLAGS) & 1
mu, ok, cf = ld(0, 853, 0, 0)
check('RFLD off: draw untouched, CF=1 (MAIM unloaded path), click kept, regs kept', rd(mu, SLOTE + 0x70) == 0 and cf == 1 and ok and rd(mu, G_CLICK, 1) == 1)
mu, ok, cf = ld(1, 853, 0, 0)
check('RFLD on, aim pose, delay passed -> loaded 1.0, CF=0 (click shoots), regs kept', rd(mu, SLOTE + 0x70) == 0x3f800000 and cf == 0 and ok)
mu, ok, cf = ld(1, 853, 0, 99900)
check('RFLD on, 100 ms after the shot -> not loaded, click dropped (no loading)', rd(mu, SLOTE + 0x70) == 0 and cf == 1 and rd(mu, G_CLICK, 1) == 0 and ok)
mu, ok, cf = ld(1, 854, 0x3f800000, 0)
check('RFLD on, first frame of the shot (854) -> shot prepared (0x51d3d0), CHero::Fire once with draw 1.0 and full power (template +0xc bit 2, restored after), smoke ref dropped, unloaded after, time noted, regs/stack kept',
      rd(mu, 0x300f2c) == 1 and rd(mu, 0x300f24) == 0x12 and rd(mu, 0x300d0c) == 0x10 and rd(mu, 0x300f14) == 1 and rd(mu, 0x300f10) == 0x3f800000 and rd(mu, 0x300f18) == 1 and rd(mu, SLOTE + 0x70) == 0 and rd(mu, G_SHOT, 1) == 1 and rd(mu, G_LAST) == 100000 and ok)
mu, ok, cf = ld(1, 854, 0, 0, shot=1)
check('RFLD on, later frames of the same shot -> no second Fire', rd(mu, 0x300f14) == 0 and rd(mu, G_LAST) == 100000 and ok)
mu, ok, cf = ld(1, 853, 0, 0, shot=1)
check('RFLD on, back in the aim pose -> shot flag reset', rd(mu, G_SHOT, 1) == 0)
mu, ok, cf = ld(1, 853, 0x3f800000, 99990)
check('RFLD on, already loaded -> unchanged, CF=0, click kept', rd(mu, SLOTE + 0x70) == 0x3f800000 and cf == 0 and rd(mu, G_CLICK, 1) == 1)
# RF: expiry and the click-aim outside sneak
def rf(now, **kw):
    m = hero_mem(); m[SLOT + 0x70] = struct.pack('<I', kw.get('draw', 0x3f800000))
    for k, v in kw.items():
        if k in ('on', 'vsn', 'snk', 'click'): m[{'on': G_ON, 'vsn': G_VSN, 'snk': G_SNKIN, 'click': G_CLICK}[k]] = bytes([v])
    m[G_END] = struct.pack('<I', kw.get('end', 200000)); m[G_VT] = struct.pack('<I', kw.get('vt', 0)); m[HERO + 0xd0] = struct.pack('<I', kw.get('state', 851))
    return emu(RF, {UC_X86_REG_ESI: HERO, UC_X86_REG_EDI: 0x4444}, m, now, MAIM)
mu = rf(100000, on=1, end=99000, vsn=1)
check('RF: time over -> rapid fire off, click-aim off, musket unloaded', rd(mu, G_ON, 1) == 0 and rd(mu, G_VSN, 1) == 0 and rd(mu, SLOT + 0x70) == 0 and mu.reg_read(UC_X86_REG_EDI) == 0x4444)
mu = rf(100000, on=1, click=1)
check('RF: running, click without sneak -> click-aim on (time noted)', rd(mu, G_VSN, 1) == 1 and rd(mu, G_VT) == 100000)
mu = rf(100000, on=1, click=1, snk=1)
check('RF: running, click with sneak held -> normal sneak-aim (no click-aim)', rd(mu, G_VSN, 1) == 0)
mu = rf(100000, on=1, vsn=1, vt=99000)
check('RF: click-aim, 1 s idle -> stays', rd(mu, G_VSN, 1) == 1)
mu = rf(100000, on=1, vsn=1, vt=98000)
check('RF: click-aim, 2 s without a click -> ends', rd(mu, G_VSN, 1) == 0)
mu = rf(100000, on=1, vsn=1, vt=98000, state=854)
check('RF: click-aim kept while a shot plays', rd(mu, G_VSN, 1) == 1 and rd(mu, G_VT) == 100000)
mu = rf(100000, on=0, click=1)
check('RF: not running -> click does nothing here (TW2 as before)', rd(mu, G_VSN, 1) == 0)
def bomb(sel, armed=True, cd=0, pend=0):
    m = hero_mem(sel=sel); m[SLOT + 0x70] = struct.pack('<I', 0); m[HERO + 0xf8] = bytes([4 if armed else 0])
    m[HERO + 0x1032 + (sel if sel < 0x80 else 0) * 2] = struct.pack('<H', cd); m[G_BPEND] = bytes([pend]); m[G_BT] = struct.pack('<I', 99900)
    m[0x424c40] = b'\xc2\x04\x00'
    m[HERO] = struct.pack('<I', VT); m[VT + 0x1e8] = struct.pack('<I', FIRE); m[FIRE] = b'\xff\x05' + struct.pack('<I', 0x300f14) + b'\xc3'
    return emu(RF, {UC_X86_REG_ESI: HERO, UC_X86_REG_EDI: 0x4444}, m, 100000, MAIM)
for sid, nm in ((0x2f, 'Fire'), (0x30, 'Ice'), (0x32, 'Distraction')):
    mu = bomb(sid)
    check('%s skill + musket drawn -> no shot yet: pending=%#x, click-aim on, click queued, musket loaded, selection cleared, ends at MAIM (edi kept)' % (nm, sid),
          rd(mu, 0x300f14) == 0 and rd(mu, G_BPEND, 1) == sid and rd(mu, G_VSN, 1) == 1 and rd(mu, G_CLICK, 1) == 1 and rd(mu, G_BT) == 100000
          and rd(mu, SLOT + 0x70) == 0x3f800000 and rd(mu, HERO + 0x202, 1) == 0xff and mu.reg_read(UC_X86_REG_EIP) == MAIM and mu.reg_read(UC_X86_REG_EDI) == 0x4444)
mu = bomb(0x2f, cd=12)
check('cooling -> nothing pending, selection cleared', rd(mu, G_BPEND, 1) == 0 and rd(mu, G_VSN, 1) == 0 and rd(mu, HERO + 0x202, 1) == 0xff)
mu = bomb(0x30, pend=0x2f)
check('a shot already pending -> second press ignored (selection cleared)', rd(mu, G_BPEND, 1) == 0x2f and rd(mu, HERO + 0x202, 1) == 0xff)
mu = bomb(0x2f, armed=False)
check('musket sheathed -> nothing, selection kept for the game', rd(mu, G_BPEND, 1) == 0 and rd(mu, HERO + 0x202, 1) == 0x2f)
mu = bomb(0x2e)
check('Multi Arrow (Powder Keg) not taken by the skill shot', rd(mu, G_BPEND, 1) == 0)
mu = bomb(0x31)
check('Poison Arrow (Broadside) not touched here', rd(mu, G_BPEND, 1) == 0 and rd(mu, HERO + 0x202, 1) == 0x31)
# the shot itself: RFLD (MAIM's loaded check) with a pending skill shot
def bld(state, pend=0x30, draw=0):
    m = {G_BPEND: bytes([pend]), G_ON: b'\0', HERO + 0xd0: struct.pack('<I', state), HERO + 0x202: b'\xff', SLOTE + 0x70: struct.pack('<I', draw),
         G_SLOTP: struct.pack('<I', SLOTE), HERO: struct.pack('<I', VT), VT + 0x1e8: struct.pack('<I', FIRE),
         SLOTE + 0x10: struct.pack('<I', 0x300d00), 0x300d0c: struct.pack('<I', 0x10), HERO + 0x1fc: struct.pack('<HH', 5000, 10000),
         FIRE: b'\x66\xa1' + struct.pack('<I', HERO + 0x1fc) + b'\x66\xa3' + struct.pack('<I', 0x300f30) + b'\xa0' + struct.pack('<I', HERO + 0x202) + b'\xa2' + struct.pack('<I', 0x300f20) + b'\x8b\x15' + struct.pack('<I', SLOTE + 0x70) + b'\x89\x15' + struct.pack('<I', 0x300f10) + b'\x8b\x15' + struct.pack('<I', 0x300d0c) + b'\x89\x15' + struct.pack('<I', 0x300f24) + b'\xff\x05' + struct.pack('<I', 0x300f14) + b'\xc3',
         0x424c40: b'\xff\x05' + struct.pack('<I', 0x300f18) + b'\xc2\x04\x00'}
    mu = emu(RFLD, {UC_X86_REG_ESI: HERO, UC_X86_REG_EBX: SLOTE, UC_X86_REG_EAX: 0x11, UC_X86_REG_ECX: 0x22, UC_X86_REG_EDX: 0x33, UC_X86_REG_EDI: 0x44}, m, 100000, 0x7777)
    ok = tuple(mu.reg_read(r) for r in (UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EDI, UC_X86_REG_ESP)) == (0x11, 0x22, 0x33, 0x44, 0x10fff4)
    return mu, ok, mu.reg_read(UC_X86_REG_EFLAGS) & 1
mu, ok, cf = bld(853)
check('pending, aim pose -> musket kept loaded (CF=0: the queued click shoots), no shot yet, regs kept', rd(mu, 0x300f14) == 0 and rd(mu, SLOTE + 0x70) == 0x3f800000 and cf == 0 and ok)
mu, ok, cf = bld(851)
check('pending, still idle -> loaded too (the click takes the hero into the aim and the shot)', rd(mu, SLOTE + 0x70) == 0x3f800000 and cf == 0 and ok)
mu, ok, cf = bld(854)
check('pending, shot animation starts (854) -> shot prepared (0x51d3d0), full charge (+0x1fc = +0x1fe = 10000 at the shot), CHero::Fire once with the skill selected (Ice), draw 1.0 and full power (restored after), smoke ref dropped, unloaded, pending cleared, selection cleared, regs kept',
      struct.unpack('<H', mu.mem_read(0x300f30, 2))[0] == 10000 and rd(mu, 0x300f2c) == 1 and rd(mu, 0x300f24) == 0x12 and rd(mu, 0x300d0c) == 0x10 and rd(mu, 0x300f14) == 1 and rd(mu, 0x300f20, 1) == 0x30 and rd(mu, 0x300f10) == 0x3f800000 and rd(mu, 0x300f18) == 1 and rd(mu, SLOTE + 0x70) == 0
      and rd(mu, G_BSHOT, 1) == 1 and rd(mu, G_BPEND, 1) == 0 and rd(mu, HERO + 0x202, 1) == 0xff and ok)
mu, ok, cf = bld(854, pend=0x32)
check('Distraction Arrow pending -> fired with the skill selected (0x32), selection cleared', rd(mu, 0x300f14) == 1 and rd(mu, 0x300f20, 1) == 0x32 and rd(mu, HERO + 0x202, 1) == 0xff and ok)
# VK: pending timeout and the click-aim's end without rapid fire
def vk(now, pend=0x2f, bt=99000, vsn=1, vt=99000, state=853):
    m = hero_mem(); m[G_BPEND] = bytes([pend]); m[G_BT] = struct.pack('<I', bt); m[G_VSN] = bytes([vsn]); m[G_VT] = struct.pack('<I', vt); m[G_ON] = b'\0'
    m[HERO + 0xd0] = struct.pack('<I', state); m[G_SLOTP] = struct.pack('<I', SLOT); m[SLOT + 0x70] = struct.pack('<I', 0)
    m[HERO] = struct.pack('<I', VT); m[VT + 0x1e8] = struct.pack('<I', FIRE); m[FIRE] = b'\xa0' + struct.pack('<I', HERO + 0x202) + b'\xa2' + struct.pack('<I', 0x300f20) + b'\xff\x05' + struct.pack('<I', 0x300f14) + b'\xc3'
    m[0x424c40] = b'\xc2\x04\x00'
    return emu(RF, {UC_X86_REG_ESI: HERO, UC_X86_REG_EDI: 0x4444}, m, now, MAIM)
mu = vk(99500)
check('pending 0.5 s -> waits for the animation (no shot), click-aim kept alive', rd(mu, 0x300f14) == 0 and rd(mu, G_BPEND, 1) == 0x2f and rd(mu, G_VT) == 99500)
mu = vk(100300)
check('pending 1.3 s (animation never came) -> fired anyway with the skill (Fire), pending cleared', rd(mu, 0x300f14) == 1 and rd(mu, 0x300f20, 1) == 0x2f and rd(mu, G_BPEND, 1) == 0 and mu.reg_read(UC_X86_REG_EDI) == 0x4444)
mu = vk(100000, pend=0, vt=99000)
check('after the shot, no rapid fire: click-aim kept 1 s', rd(mu, G_VSN, 1) == 1)
mu = vk(101000, pend=0, vt=99000)
check('after the shot, no rapid fire: click-aim ends after 1.5 s (back to idle)', rd(mu, G_VSN, 1) == 0)
mu = vk(100000, pend=0, vt=99900, state=853); 
check('(no skill shot) click-aim ends only after 1.5 s', rd(mu, G_VSN, 1) == 1)
def vk2(state):
    m = hero_mem(); m[G_BPEND] = b'\0'; m[G_VSN] = b'\1'; m[G_VT] = struct.pack('<I', 99950); m[G_BSHOT] = b'\1'; m[G_ON] = b'\0'; m[HERO + 0xd0] = struct.pack('<I', state)
    return emu(RF, {UC_X86_REG_ESI: HERO, UC_X86_REG_EDI: 0x4444}, m, 100000, MAIM)
mu = vk2(854)
check('skill shot playing (854) -> click-aim kept', rd(mu, G_VSN, 1) == 1 and rd(mu, G_BSHOT, 1) == 1)
mu = vk2(853)
check('skill shot animation over -> click-aim ends at once (back to idle), flag cleared', rd(mu, G_VSN, 1) == 0 and rd(mu, G_BSHOT, 1) == 0)
mu = vk(101000, pend=0, vt=99000, state=854)
check('click-aim kept while the shot animation plays', rd(mu, G_VSN, 1) == 1 and rd(mu, G_VT) == 101000)
def hlp(at, snk, vsn, on):
    m = {G_SNKIN: bytes([snk]), G_VSN: bytes([vsn]), G_ON: bytes([on])}
    mu = emu(at, {UC_X86_REG_EAX: 0x1234}, m, 0, 0x7777)
    return (mu.reg_read(UC_X86_REG_EFLAGS) >> 6) & 1, mu.reg_read(UC_X86_REG_EAX)
check('helper MAIM: sneak or click-aim counts as held; eax kept', [hlp(HLP, *a) for a in ((0, 0, 1), (1, 0, 0), (0, 1, 0))] == [(1, 0x1234), (0, 0x1234), (0, 0x1234)])
check('helper command hook: attack taken while sneak held or rapid fire runs', [hlp(CMDHLP, *a)[0] for a in ((0, 1, 0), (1, 0, 0), (0, 0, 1))] == [1, 0, 0])
import os; os.makedirs('/home/claude/ab/rf/out', exist_ok=True); open(OUT, 'wb').write(data)
print('durations ms per level', dur)
print('exe out', sha(bytes(data)), OUT)
_x = bytes(data[off(XCS) - 9:off(XCS) + 9])
check('crosshair check: musket test kept, then test esp,esp + je x_no never taken', _x[:7] == b'\x80\x3d' + struct.pack('<I', G_MUSK) + b'\0' and _x[9:11] == b'\x85\xe4' and _x[16] == 0x74)
print('ALL PASS (%d/%d)' % (sum(res), len(res)) if all(res) else 'SOME FAILED (%d/%d)' % (sum(res), len(res)))
