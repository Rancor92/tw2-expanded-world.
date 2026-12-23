"""Candidate 4 (upper-body aim, TW2's own 5 head/spine bones) for RC-style flintlock arm aiming (separate files, nothing is installed).
 exe : TwoWorlds2_RCMusket_AIM.exe  = installed TwoWorlds2_RCMusket.exe + 9-byte hook at 0x7c21ae + cave at 0xf0e000
 data: ZZ_RCMusket_aim10.wd          = installed HERO.act with def 2 = RC def 5 (up), def 3 = RC def 10 (down), all 3 axes,
                                      same 6 bones in the same order, head="2" on the 6 STATE_MOD_Pistol* actions
Cave (runs once per bone in TW2's scaler loop 0x7c21a0..0x7c2570):
 - bone 0: if out-list count != current set count -> empty the list (POD) and leave the loop (0x7c2576); the engine
   refills it from the current set next frame (0x7c20f7). Never triggers in vanilla (always set 1).
 - head != 2: original instructions, back to 0x7c21b7.
 - head == 2: w = asin(camera forward.z [0xdd701c]) * 0.6369426 (TW2's own normalisation, 0xca4930);
   set = w >= 0 ? def 2 : def 3; out.xyz = w * set.xyz (all three axes, as RC 0x986e85); next bone (0x7c2561)."""
import sys, os, re, struct, hashlib, difflib, xml.dom.minidom, math
from decimal import Decimal
import pefile, keystone, capstone, unicorn
from unicorn import x86_const as U
sys.path.insert(0, '/home/claude/tw2-expanded-world._')
from twx import wd
wd._TAB = open('/home/claude/wdkey.bin', 'rb').read()
OUT = '/home/claude/ab/aim10/out'; os.makedirs(OUT, exist_ok=True)
EXE_IN = '/home/claude/ab/phxwake/input_TwoWorlds2_RCMusket.exe'
SRC_WD = '/mnt/user-data/uploads/E:--SteamLibrary--steamapps--common--Two Worlds II/WDFiles/Mods/ZZ_RCMusket.wd'
RC_ACT = '/home/claude/rc/x_update0/ActionSets/HERO.act'
BINDPOSE = '/home/claude/x/all_Startup/models/mocap/bindpose.chm'
sha = lambda b: hashlib.sha256(b).hexdigest()
res = []
def check(name, cond):
    res.append((name, bool(cond))); print(('PASS ' if cond else 'FAIL ') + name)

# ================= data: HERO.act =================
src = wd.Archive(SRC_WD); act0 = src.read('ActionSets\\HERO.act'); a = act0.decode('latin1')
check('input HERO.act = installed ZZ_RCMusket.wd HERO.act (2a5e71a3...)', sha(act0).startswith('2a5e71a352d52628'))
def defs(t):
    d = {}
    for m in re.finditer(r'<SCALLER def="(\d+)" name="([^"]+)"([^>]*)/>', t):
        d.setdefault(int(m.group(1)), {})[m.group(2)] = {k: float(v) for k, v in re.findall(r'axis([XYZ])="([-\d.]+)"', m.group(3))}
    return d
rc = defs(open(RC_ACT, encoding='latin1').read()); tw = defs(a)
TW1 = [m.group(1) for m in re.finditer(r'<SCALLER def="1" name="([^"]+)"', a)]
EXTRA = []
BONES = TW1                              # def 1 and def 2: exactly TW2's own 5 head/spine bones (no new bones)
AX = {'X': -18.0, 'Z': -24.0}   # RC's own spine axis mix for this side-stance (def5 Spine1 X-15/Z-17.3, def10 Spine2/3 ~0.6:0.8), 30 deg per bone
PITCH = {'Spine': AX, 'Spine1': AX, 'Spine2': AX}   # upper body bends with the camera: 3 x 30 = 90 deg at w=1
check('TW2 def 1 = Neck, Head, Spine1, Spine2, Spine', TW1 == ['Neck', 'Head', 'Spine1', 'Spine2', 'Spine'])
PISTOL = ['STATE_MOD_PistolArmed', 'STATE_MOD_PistolShoot', 'STATE_MOD_PistolWalkFwd', 'STATE_MOD_PistolWalkBack',
          'STATE_MOD_PistolWalkLeft', 'STATE_MOD_PistolWalkRight']
old2 = re.findall(r'[ \t]*<SCALLER def="2" [^>]*/>\r\n', a)
check('TW2 def 2 = 1 Head line, unused (no hero action head 2)', len(old2) == 1 and 'head="2"' not in a)
def fmt(n, b, ax): return f'        <SCALLER def="{n}" name="{b}"' + ''.join(f' axis{k}="{ax.get(k, 0.0):.2f}"' for k in 'XYZ') + ' />\r\n'
a2 = a.replace(old2[0], ''.join(fmt(2, b, PITCH.get(b, {})) for b in BONES), 1)
for st in PISTOL:
    m = re.search(r'<ACTION stateNodeId="%s"[^>]*>.*?</ACTION>' % st, a2, re.S); blk = m.group(0)
    if '<SCALLERS headUp="5" headDown="10" />' in blk: nb = blk.replace('<SCALLERS headUp="5" headDown="10" />', '<SCALLERS head="2" />')
    else:
        assert '<SCALLERS' not in blk; nb = blk.replace('\r\n    </ACTION>', '\r\n        <SCALLERS head="2" />\r\n    </ACTION>')
    a2 = a2[:m.start()] + nb + a2[m.end():]
act2 = a2.encode('latin1')
d2 = defs(a2)
order = lambda n: [m.group(1) for m in re.finditer(r'<SCALLER def="%d" name="([^"]+)"' % n, a2)]
check('def 1 and def 2: the same 5 bones in the same order (TW2\'s own)', order(1) == order(2) == BONES)
check('def 1 byte-identical to TW2 (no new bones)', d2[1] == tw[1] and re.findall(r'<SCALLER def="1"[^>]*>', a2) == re.findall(r'<SCALLER def="1"[^>]*>', a))
check('def 2 = Spine/Spine1/Spine2 X=-18, Z=-24 (RC side-stance axis mix), all else 0', all(d2[2][b] == {'X': PITCH.get(b, {}).get('X', 0.0), 'Y': 0.0, 'Z': PITCH.get(b, {}).get('Z', 0.0)} for b in BONES))
check('defs 3, 4 (engine leg IK) unchanged; only defs 1..4', d2[3] == tw[3] and d2[4] == tw[4] and set(d2) == {1, 2, 3, 4})
DOWN = [d2[2][b][k] for b in BONES for k in 'XYZ']   # down = same values (mirrored by the sign of w)
bp = set(s.decode() for s in re.findall(rb'\x04\x00\x00\x00Name([A-Za-z][A-Za-z0-9_]{0,40})\x01', open(BINDPOSE, 'rb').read()))
check('all 5 bones exist in TW2 bindpose.chm', set(BONES) <= bp)
h2 = re.findall(r'<ACTION stateNodeId="([^"]+)"(?:(?!</ACTION>).)*?<SCALLERS head="2"', a2, re.S)
check('head="2" only on the 6 flintlock actions; head="1" x102 unchanged; no headUp/headDown',
      sorted(h2) == sorted(PISTOL) and a2.count('head="2"') == 6 and a2.count('head="1"') == 102 and 'headUp' not in a2)
acts = lambda t: dict((m.group(1), m.group(0)) for m in re.finditer(r'<ACTION stateNodeId="([^"]+)".*?</ACTION>', t, re.S))
A0, A1 = acts(a), acts(a2)
check('all non-flintlock actions byte-identical', list(A0) == list(A1) and all(A0[k] == A1[k] for k in A0 if k not in PISTOL))
try: xml.dom.minidom.parseString(a2.replace('encoding="Windows-1250"', '').encode('latin1')); ok = True
except Exception as e: print(e); ok = False
check('XML well-formed', ok)
diff = list(difflib.unified_diff(a.splitlines(), a2.splitlines(), 'installed/HERO.act', 'aim10/HERO.act', n=0, lineterm=''))
open(f'{OUT}/HERO.act.diff', 'w').write('\n'.join(diff) + '\n'); open(f'{OUT}/HERO.act', 'wb').write(act2)
WD = f'{OUT}/ZZ_RCMusket_aim10.wd'; wd.pack([('ActionSets\\HERO.act', act2)], WD)
r = wd.Archive(WD); check('ZZ_RCMusket_aim10.wd: one file, reads back identical', r.names() == ['ActionSets\\HERO.act'] and r.read('ActionSets\\HERO.act') == act2)

# ================= exe =================
data = bytearray(open(EXE_IN, 'rb').read()); pe = pefile.PE(EXE_IN, fast_load=True); IB = pe.OPTIONAL_HEADER.ImageBase
check('input exe = installed TwoWorlds2_RCMusket.exe (1bd07dee...)', sha(bytes(data)).startswith('1bd07dee1187bedd'))
def off(va):
    for s in pe.sections:
        if s.VirtualAddress <= va - IB < s.VirtualAddress + s.SizeOfRawData: return va - IB - s.VirtualAddress + s.PointerToRawData
HOOK, CAVE, CAVE_END = 0x7c21ae, 0xf0e000, 0xf0e300
ORIG = bytes.fromhex('837c243c008944242c0f8420010000')
check('hook site has the original 15 bytes', bytes(data[off(HOOK):off(HOOK) + 15]) == ORIG)
check('cave area 0xf0e000..0xf0e300 is zero, inside .reloc raw data (exec, reloc dir 0)',
      not any(data[off(CAVE):off(CAVE_END)]) and off(CAVE_END) <= 0xa11200 + 0x82e00
      and pe.OPTIONAL_HEADER.DATA_DIRECTORY[5].Size == 0)
D = 0x20 + 0x30          # pushad + 3 xmm saves
TABLE = CAVE + 0x200     # down values: 5 bones x (X,Y,Z) floats, in BONES order
HERO_PTR, G_SA = 0xdd4b6c, 0xe9d84a        # hero unit pointer; musket sneak-aim flag of the installed musket patch
MODE = CAVE + 0x2ec                         # 0 = flintlock (head 2), 1 = musket sneak-aim (head 1, hero, G_SA)
MTAB = CAVE + 0x240                         # musket spine values: 5 bones x (X,Y,Z), used up and down (mirrored by w)
asm = f"""
  mov dword ptr [esp+0x2c], eax
  cmp dword ptr [esp+0x3c], 2
  je fl
  cmp dword ptr [esp+0x3c], 1
  jne zdec
  cmp byte ptr [{G_SA:#x}], 0
  je zdec
  push eax
  mov eax, dword ptr [{HERO_PTR:#x}]
  test eax, eax
  je ms_no
  mov eax, dword ptr [eax+0x3fc]
  add eax, 0x140
  cmp eax, esi
ms_no:
  pop eax
  jne zdec
  mov byte ptr [{MODE:#x}], 1
  jmp common
zdec:
  push eax
  push ecx
  mov eax, dword ptr [esi+0x10]
  sub eax, dword ptr [esi+0xc]
  mov ecx, dword ptr [esp+0x1c]
  add ecx, 0x38
  cmp eax, ecx
  jb zskip
  mov eax, dword ptr [esi+0xc]
  add eax, dword ptr [esp+0x1c]
  fld dword ptr [eax+0x20]
  fmul dword ptr [{CAVE + 0x2fc:#x}]
  fstp dword ptr [eax+0x20]
  cmp ebx, 2
  jb zskip
  mov ecx, dword ptr [{HERO_PTR:#x}]
  test ecx, ecx
  je zskip
  mov ecx, dword ptr [ecx+0x3fc]
  add ecx, 0x140
  cmp ecx, esi
  jne zskip
  fld dword ptr [eax+0x18]
  fmul dword ptr [{CAVE + 0x2fc:#x}]
  fstp dword ptr [eax+0x18]
  fld dword ptr [eax+0x1c]
  fmul dword ptr [{CAVE + 0x2fc:#x}]
  fstp dword ptr [eax+0x1c]
zskip:
  pop ecx
  pop eax
  cmp dword ptr [esp+0x3c], 0
  jmp 0x7c21b7
fl:
  mov byte ptr [{MODE:#x}], 0
common:
  pushal
  sub esp, 0x30
  movups xmmword ptr [esp], xmm0
  movups xmmword ptr [esp+0x10], xmm1
  movups xmmword ptr [esp+0x20], xmm2
  mov edx, dword ptr [esp+{0x20 + D:#x}]
  imul edx, edx, 0x38
  cmp edx, 0x118
  jne done
  lea ecx, [edi+0x84]
  cmp byte ptr [{MODE:#x}], 0
  jne cnt_ok
  mov eax, dword ptr [ecx+0x10]
  sub eax, dword ptr [ecx+0xc]
  cmp eax, 0x118
  jne done
cnt_ok:
  mov eax, dword ptr [esi+0x10]
  sub eax, dword ptr [esi+0xc]
  mov edx, dword ptr [esp+{0x14 + D:#x}]
  add edx, 0x38
  cmp eax, edx
  jb done
  movss xmm0, dword ptr [0xdd701c]
  movaps xmm1, xmm0
  mulss xmm1, xmm1
  movss xmm2, dword ptr [0xc7ea80]
  subss xmm2, xmm1
  xorps xmm1, xmm1
  maxss xmm2, xmm1
  sqrtss xmm2, xmm2
  movss dword ptr [{CAVE + 0x2f0:#x}], xmm0
  movss dword ptr [{CAVE + 0x2f4:#x}], xmm2
  fld dword ptr [{CAVE + 0x2f0:#x}]
  fld dword ptr [{CAVE + 0x2f4:#x}]
  fpatan
  fmul dword ptr [0xca4930]
  fstp dword ptr [{CAVE + 0x2f8:#x}]
  movss xmm0, dword ptr [{CAVE + 0x2f8:#x}]
  lea edx, [ebx+ebx*2]
  cmp byte ptr [{MODE:#x}], 0
  je flint
  lea edx, [edx*4+{MTAB - 0x18:#x}]
  jmp mul
flint:
  comiss xmm0, xmm1
  jae up
  lea edx, [edx*4+{TABLE - 0x18:#x}]
  jmp mul
up:
  mov edx, dword ptr [ecx+0xc]
  add edx, dword ptr [esp+{0x14 + D:#x}]
mul:
  mov eax, dword ptr [esi+0xc]
  add eax, dword ptr [esp+{0x14 + D:#x}]
  movss xmm1, dword ptr [edx+0x18]
  mulss xmm1, xmm0
  movss dword ptr [eax+0x18], xmm1
  movss xmm1, dword ptr [edx+0x1c]
  mulss xmm1, xmm0
  movss dword ptr [eax+0x1c], xmm1
  movss xmm1, dword ptr [edx+0x20]
  mulss xmm1, xmm0
  movss dword ptr [eax+0x20], xmm1
done:
  movups xmm0, xmmword ptr [esp]
  movups xmm1, xmmword ptr [esp+0x10]
  movups xmm2, xmmword ptr [esp+0x20]
  add esp, 0x30
  popal
  jmp 0x7c2561
"""
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
code = bytes(ks.asm(asm, CAVE)[0]); hook = bytes(ks.asm(f'jmp {CAVE:#x}', HOOK)[0]) + b'\x90' * 4
check('cave fits before its tables (%d bytes < 0x200)' % len(code), len(code) < 0x200 and len(hook) == 9)
data[off(CAVE):off(CAVE) + len(code)] = code
tab = struct.pack('<15f', *DOWN); data[off(TABLE):off(TABLE) + len(tab)] = tab
ZDECAY = 0.85; data[off(CAVE + 0x2fc):off(CAVE + 0x2fc) + 4] = struct.pack('<f', ZDECAY)   # head != 2: the Z left by the flintlock fades out
# musket sneak-aim: pitch axis (model X) expressed in each spine bone's own axes in the FIGHT7_TIGHTENED pose
# (DLC_PIRATES_PC.wd), scaled to 30 deg like the flintlock. Same method gives (-20,..,-22) for PISTOL_IDLE = approved (-18,0,-24).
MUSK = [0.0, 0.0, 0.0,  0.0, 0.0, 0.0,  -20.8, 2.4, 21.5,  -17.8, 6.6, 23.2,  -23.7, -0.4, 18.4]   # Neck, Head, Spine1, Spine2, Spine (row-vector matrices transposed; same method gives Spine2 (-18.0,-0.7,-24.0) for PISTOL_IDLE)
mtab = struct.pack('<15f', *MUSK); data[off(MTAB):off(MTAB) + len(mtab)] = mtab
data[off(HOOK):off(HOOK) + 9] = hook
EXE = f'{OUT}/TwoWorlds2_RCMusket_AIM10.exe'; open(EXE, 'wb').write(data)
orig = open(EXE_IN, 'rb').read()
chg = [i for i in range(len(orig)) if orig[i] != data[i]]
check('exe diff only at hook (9 B), cave code, down table, musket table, Z factor', all(off(HOOK) <= i < off(HOOK) + 9 or off(CAVE) <= i < off(CAVE) + len(code) or off(TABLE) <= i < off(TABLE) + 60 or off(MTAB) <= i < off(MTAB) + 60 or off(CAVE + 0x2fc) <= i < off(CAVE + 0x300) for i in chg))
check('je 0x7c22dd at 0x7c21b7 kept', bytes(data[off(0x7c21b7):off(0x7c21b7) + 6]) == ORIG[9:])
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
dis = list(md.disasm(code, CAVE)); tg = [int(i.op_str, 16) for i in dis if i.mnemonic.startswith('j')]
check('cave jump targets: inside cave or 0x7c21b7 / 0x7c2561 only (never leaves the loop early, never touches the list size)',
      all(CAVE <= t < CAVE + len(code) or t in (0x7c21b7, 0x7c2561, 0x7c2576) for t in tg) and {0x7c21b7, 0x7c2561} <= set(tg) and 0x7c2576 not in tg)
open(f'{OUT}/cave.asm.txt', 'w').write('\n'.join(f'{i.address:#x}: {i.bytes.hex():<24} {i.mnemonic} {i.op_str}' for i in dis) + '\n')

# ================= emulation of the cave =================
def emu(head, camz, n_set2=6, n_out=6, n_cur=6, bone=2, ik=0, as4=-1, legs=(3, 3), gsa=0, hero=True):
    mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_32)
    for base in (0xc7e000, 0xca4000, 0xdd4000, 0xdd7000, 0xddd000, 0xe9d000, 0xf0e000, 0x7c2000, 0x100000, 0x200000, 0x300000):
        mu.mem_map(base, 0x2000 if base not in (0x200000, 0x100000) else 0x10000)
    mu.mem_write(CAVE, code); mu.mem_write(TABLE, tab); mu.mem_write(MTAB, mtab); mu.mem_write(CAVE + 0x2fc, struct.pack('<f', ZDECAY))
    mu.mem_write(G_SA, bytes([gsa])); mu.mem_write(HERO_PTR, struct.pack('<I', 0x300000))
    mu.mem_write(0x300000 + 0x3fc, struct.pack('<I', (0x100800 - 0x140) if hero else 0x123000))
    mu.mem_write(0xc7ea80, struct.pack('<f', 1.0)); mu.mem_write(0xca4930, struct.pack('<f', 0.6369426))
    mu.mem_write(0xdd701c, struct.pack('<f', camz))
    for t in (0x7c21b7, 0x7c2561, 0x7c2576): mu.mem_write(t, b'\xf4')     # hlt = stop markers
    EDI, ESI = 0x100000, 0x100800
    def vec(addr, base, n, fill):
        mu.mem_write(addr + 0xc, struct.pack('<II', base, base + n * 0x38))
        for k in range(n): mu.mem_write(base + k * 0x38, b'\0' * 0x18 + struct.pack('<fff', *fill(k)) + b'\0' * 0x14)
    vec(EDI + 0x84, 0x101000, n_set2, lambda k: (1.0 + k, 10.0 + k, 100.0 + k))      # set 2 = "up"
    vec(ESI, 0x101800, n_out, lambda k: (7.0, 7.0, 7.0))
    vec(EDI + 0xb4, 0x101c00, legs[0], lambda k: (0.5, 0.5, 0.5)); vec(EDI + 0xe4, 0x101e00, legs[1], lambda k: (0.5, 0.5, 0.5))
    mu.mem_write(0xddd20c, struct.pack('<I', ik)); mu.mem_write(EDI + 4, struct.pack('<i', as4))
    SP = 0x208000; frame = bytearray(0x100)
    struct.pack_into('<I', frame, 0x3c, head); struct.pack_into('<I', frame, 0x20, n_cur)
    struct.pack_into('<I', frame, 0x14, bone * 0x38); struct.pack_into('<I', frame, 0x18, bone * 14)
    mu.mem_write(SP, bytes(frame))
    regs = dict(eax=0xabcd0000, ebx=bone, ecx=0x11, edx=0x22, esi=ESI, edi=EDI, ebp=0x33, esp=SP)
    for k, v in regs.items(): mu.reg_write(getattr(U, 'UC_X86_REG_' + k.upper()), v)
    mu.reg_write(U.UC_X86_REG_XMM0, 0x1234); mu.reg_write(U.UC_X86_REG_XMM1, 0x5678); mu.reg_write(U.UC_X86_REG_XMM2, 0x9abc)
    try: mu.emu_start(CAVE, 0x7c3000, count=500)
    except unicorn.UcError: pass
    eip = mu.reg_read(U.UC_X86_REG_EIP)
    if eip - 1 in (0x7c21b7, 0x7c2561, 0x7c2576): eip -= 1          # unicorn stops after the hlt marker
    out = [struct.unpack('<fff', mu.mem_read(0x101800 + k * 0x38 + 0x18, 12)) for k in range(n_out)]
    end = struct.unpack('<I', mu.mem_read(ESI + 0x10, 4))[0]
    kept = all(mu.reg_read(getattr(U, 'UC_X86_REG_' + k.upper())) == v for k, v in regs.items() if k != 'eax') \
        and (mu.reg_read(U.UC_X86_REG_XMM0), mu.reg_read(U.UC_X86_REG_XMM1), mu.reg_read(U.UC_X86_REG_XMM2)) == (0x1234, 0x5678, 0x9abc)
    zf = (mu.reg_read(U.UC_X86_REG_EFLAGS) >> 6) & 1
    slot = struct.unpack('<I', mu.mem_read(SP + 0x2c, 4))[0]
    return eip, out, end, kept, zf, slot

W = lambda z: math.asin(z) * 0.6369426
close = lambda u, v: all(abs(x - y) < 1e-4 * max(1, abs(y)) for x, y in zip(u, v))
N = 5
Zd = struct.unpack('<f', struct.pack('<f', 7.0 * struct.unpack('<f', struct.pack('<f', ZDECAY))[0]))[0]   # x87: f32(7 * f32(0.85))
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=N, hero=False); check('NPC head 1 -> original path (0x7c21b7), ZF=0, regs kept, list size unchanged; only this bone Z *= %.2f (X,Y untouched)' % ZDECAY, e[0] == 0x7c21b7 and e[4] == 0 and e[1][2] == (7.0, 7.0, Zd) and all(e[1][k] == (7, 7, 7) for k in range(N) if k != 2) and e[3] and e[5] == 0xabcd0000 and e[2] == 0x101800 + N * 0x38)
e = emu(0, 0.5, n_set2=N, n_out=N, n_cur=N, hero=False); check('NPC head 0 -> original path with ZF=1 (je to fade-out); only this bone Z decays', e[0] == 0x7c21b7 and e[4] == 1 and e[1][2] == (7.0, 7.0, Zd))
e = emu(1, 0.5, n_set2=N, n_out=2, n_cur=N, bone=4); check('head 1, bone index beyond the out list -> no write, original path', e[0] == 0x7c21b7 and all(o == (7, 7, 7) for o in e[1]))
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=N, bone=0); check('head 1, ZF still from cmp head,0 after the Z decay (ZF=0)', e[0] == 0x7c21b7 and e[4] == 0)
e = emu(2, 0.5, n_set2=N, n_out=N, n_cur=N); w = W(0.5)
check('head 2, up (z=+0.5): bone 2 = w*def2.xyz (w=%.4f), others untouched, -> 0x7c2561, regs+xmm kept' % w,
      e[0] == 0x7c2561 and close(e[1][2], (w * 3, w * 12, w * 102)) and all(e[1][k] == (7, 7, 7) for k in range(N) if k != 2) and e[3])
for bone in range(N):
    e = emu(2, -0.5, n_set2=N, n_out=N, n_cur=N, bone=bone); dn = DOWN[bone * 3:bone * 3 + 3]
    check('head 2, down (z=-0.5): bone %d (%s) = w*%s (mirrored)' % (bone, BONES[bone], dn), e[0] == 0x7c2561 and close(e[1][bone], tuple(W(-.5) * v for v in dn)))
e = emu(2, 0.0, n_set2=N, n_out=N, n_cur=N); check('head 2, level: weight 0 -> zeros', e[0] == 0x7c2561 and e[1][2] == (0.0, 0.0, 0.0))
e = emu(2, 1.0, n_set2=N, n_out=N, n_cur=N); check('head 2, z=1.0: w=asin(1)*0.6369426, no NaN', close(e[1][2], (W(1.0) * 3, W(1.0) * 12, W(1.0) * 102)) and not any(map(math.isnan, e[1][2])))
e = emu(2, 0.5, n_set2=6, n_out=6, n_cur=6); check('head 2, def 2 not 5 bones -> no write', e[0] == 0x7c2561 and all(o == (7, 7, 7) for o in e[1]))
e = emu(2, 0.5, n_set2=N, n_out=3, n_cur=N, bone=4); check('head 2, bone index beyond the out list -> no write (never past the list)', e[0] == 0x7c2561 and all(o == (7, 7, 7) for o in e[1]))
e = emu(2, 0.5, n_set2=N, n_out=N + 6, n_cur=N, bone=4, ik=2); check('head 2 with leg-IK list (5+3+3): bone 4 written, leg entries untouched, size unchanged', e[0] == 0x7c2561 and close(e[1][4], (W(.5) * 5, W(.5) * 14, W(.5) * 104)) and all(e[1][k] == (7, 7, 7) for k in range(N, N + 6)) and e[2] == 0x101800 + (N + 6) * 0x38)
Zd = struct.unpack('<f', struct.pack('<f', 7.0 * struct.unpack('<f', struct.pack('<f', ZDECAY))[0]))[0]
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=N, gsa=1, bone=2)
check('MUSKET: head 1 + hero ctrl + G_SA=1, up: bone 2 = w*musket table %s -> 0x7c2561, regs kept' % (MUSK[6:9],), e[0] == 0x7c2561 and close(e[1][2], tuple(W(.5) * v for v in MUSK[6:9])) and all(e[1][k] == (7, 7, 7) for k in range(N) if k != 2) and e[3])
e = emu(1, -0.5, n_set2=N, n_out=N, n_cur=N, gsa=1, bone=4)
check('MUSKET: down: bone 4 (Spine) = w*musket table (mirrored, w<0)', e[0] == 0x7c2561 and close(e[1][4], tuple(W(-.5) * v for v in MUSK[12:15])))
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=N, gsa=1, hero=False)
check('MUSKET: G_SA=1 but not the hero controller (NPC) -> original path + Z decay only', e[0] == 0x7c21b7 and e[4] == 0 and e[1][2] == (7.0, 7.0, Zd))
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=N, gsa=0)
check('MUSKET: hero, head 1, G_SA=0 (normal crossbow aim / idle) -> original path, no musket write, spine faded x%.2f' % ZDECAY, e[0] == 0x7c21b7 and e[4] == 0 and e[1][2] == (Zd, Zd, Zd))
e = emu(0, 0.5, n_set2=N, n_out=N, n_cur=N, gsa=1)
check('MUSKET: head 0 even with G_SA=1 -> original path (ZF=1)', e[0] == 0x7c21b7 and e[4] == 1)
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=6, gsa=1)
check('MUSKET: set count not 5 -> no write', e[0] == 0x7c2561 and all(o == (7, 7, 7) for o in e[1]))
e = emu(1, 0.5, n_set2=N, n_out=3, n_cur=N, gsa=1, bone=4)
check('MUSKET: bone beyond the out list -> no write', e[0] == 0x7c2561 and all(o == (7, 7, 7) for o in e[1]))
e = emu(2, 0.5, n_set2=N, n_out=N, n_cur=N, gsa=1)
check('FLINTLOCK unchanged with G_SA=1: head 2 up = w*def2', e[0] == 0x7c2561 and close(e[1][2], (W(.5) * 3, W(.5) * 12, W(.5) * 102)))
Xd = Zd
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=N, gsa=0, bone=3)
check('HERO spine, not aiming (G_SA=0): X,Y,Z all faded x%.2f -> original path' % ZDECAY, e[0] == 0x7c21b7 and e[1][3] == (Xd, Xd, Zd) and e[1][2] == (7.0, 7.0, 7.0))
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=N, gsa=0, bone=1)
check('HERO head bone (idx 1): only Z faded (head-look unchanged)', e[0] == 0x7c21b7 and e[1][1] == (7.0, 7.0, Zd))
e = emu(1, 0.5, n_set2=N, n_out=N, n_cur=N, gsa=0, bone=3, hero=False)
check('NPC spine: only Z faded (as aim7)', e[0] == 0x7c21b7 and e[1][3] == (7.0, 7.0, Zd))
print('exe in ', sha(orig)); print('exe out', sha(bytes(data)), EXE)
print('HERO.act', sha(act2)); print('wd     ', sha(open(WD, 'rb').read()), WD)
print('changed exe bytes', len(chg), 'hook', hook.hex(), 'cave', len(code), 'B')
print('ALL PASS' if all(c for _, c in res) else 'SOME FAILED', f'({sum(c for _, c in res)}/{len(res)})')
