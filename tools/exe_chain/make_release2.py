"""Release exe 2 for the installer (28.12): runde 29f (skip, fiender, handler, kanonkuler, mannskap; eb152734b82d68f3...) with the same two test-only parts taken out as in make_release.py:
1. the file-lookup log (call FLOG in the redirect code at 0xe9e078 -> 5 nop; nothing writes RCMusket\\filelog.txt)
2. the RC level test redirect Levels\\Map_7_D03.lnd -> Levels\\MOD\\Map_RC_37_B02.lnd (removed from the redirect table
   at 0xf0f700; the RC island is not part of the installer yet).
Everything else is byte-identical to runde 29f. Emulation test of the redirect code on the result."""
import hashlib, struct, sys
import pefile
from unicorn import *
from unicorn.x86_const import *
IN = '/home/claude/ab/release2/in/TwoWorlds2_RCMusket_Skonnert_29f.exe'
OUT = '/home/claude/ab/release2/out/TwoWorlds2_RCMusket.exe'
REDIR, FLOG, CALLAT, RTAB2 = 0xe9e000, 0xe9ea00, 0xe9e078, 0xf0f700
res = []
def check(name, ok): res.append(ok); print(('PASS ' if ok else 'FAIL ') + name)
sha = lambda b: hashlib.sha256(b).hexdigest()
data = bytearray(open(IN, 'rb').read()); orig = bytes(data)
check('input = runde 29f (eb152734b82d68f3...)', sha(orig).startswith('eb152734b82d68f3'))
pe = pefile.PE(data=bytes(data), fast_load=True); ib = pe.OPTIONAL_HEADER.ImageBase
off = lambda v: pe.get_offset_from_rva(v - ib)
cstr = lambda v: bytes(data[off(v):data.index(b'\0', off(v))]).decode()
# 1. log call
o = off(CALLAT)
check('0xe9e078 = call FLOG (0xe9ea00)', data[o] == 0xe8 and CALLAT + 5 + struct.unpack_from('<i', data, o + 1)[0] == FLOG)
data[o:o + 5] = b'\x90' * 5
# 2. redirect table
ents = []; t = RTAB2
while struct.unpack_from('<I', data, off(t))[0]:
    ents.append(struct.unpack_from('<III', data, off(t))); t += 12
names = [cstr(a) for a, b, f in ents]
check('table: 17 entries, one is the level test', len(ents) == 17 and names.count('Levels\\Map_7_D03.lnd') == 1)
keep = [e for e, n in zip(ents, names) if n != 'Levels\\Map_7_D03.lnd']
tab = b''.join(struct.pack('<III', *e) for e in keep) + b'\0' * 24
data[off(RTAB2):off(RTAB2) + len(tab)] = tab
check('table pointer at 0xe9e00c = 0xf0f700', struct.unpack_from('<I', data, off(0xe9e00c))[0] == RTAB2)
check('no entry needs the weapon check (flag 0)', all(f == 0 for a, b, f in keep))
# diff
chg = [i for i in range(len(data)) if data[i] != orig[i]]
check('only the call and the table changed', all(o <= i < o + 5 or off(RTAB2) <= i < off(RTAB2) + 18 * 12 for i in chg))
# emulation of the redirect code: (path ptr) -> path ptr at the jump to 0xa7b3d6
def redir(path):
    mu = Uc(UC_ARCH_X86, UC_MODE_32)
    for b, sz in ((0xe9e000, 0x1000), (0xf0f000, 0x2000), (0xe99000, 0x1000), (0x100000, 0x10000), (0x300000, 0x1000)):
        mu.mem_map(b, sz)
    for b, sz in ((0xe9e000, 0x1000), (0xf0f000, 0x2000)):
        mu.mem_write(b, bytes(data[off(b):off(b) + sz]))
    mu.mem_write(0xe9ea00, b'\xcc')   # the log must not be called
    mu.mem_write(0x300000, path.encode() + b'\0')
    mu.mem_write(0x10fff0, struct.pack('<II', 0xdead, 0x300000))
    mu.reg_write(UC_X86_REG_ESP, 0x10fff0)
    mu.emu_start(REDIR, 0xa7b3d6, count=20000)
    p = struct.unpack('<I', mu.mem_read(mu.reg_read(UC_X86_REG_ESP) + 0x204 + 4, 4))[0]
    s = bytes(mu.mem_read(p, 120)); return s[:s.index(b'\0')].decode()
check('Skill_FireArrow (Small) -> Skill_FireBomb', redir('Particles\\Interface\\Skills\\Small\\Skill_FireArrow.prt') == 'Particles\\MOD\\Skills\\Small\\Skill_FireBomb.prt')
check('Skill_MultiArrows (Dialog, other case) -> Skill_PowderKeg', redir('particles\\interface\\skills\\dialog\\skill_multiarrows.prt') == 'Particles\\MOD\\Skills\\Dialog\\Skill_PowderKeg.prt')
check('Skill_PoisonArrow (Small_Inactive) -> Skill_Broadside', redir('Particles\\Interface\\Skills\\Small_Inactive\\Skill_PoisonArrow.prt') == 'Particles\\MOD\\Skills\\Small_Inactive\\Skill_Broadside.prt')
check('Skill_FrozenArrow (Small_ActiveInactive) -> Skill_IceBomb', redir('Particles\\Interface\\Skills\\Small_ActiveInactive\\Skill_FrozenArrow.prt') == 'Particles\\MOD\\Skills\\Small_ActiveInactive\\Skill_IceBomb.prt')
check('Levels\\Map_7_D03.lnd -> unchanged (level test gone), no log call', redir('Levels\\Map_7_D03.lnd') == 'Levels\\Map_7_D03.lnd')
check('other file unchanged', redir('Models\\MOD\\EQ\\MISSILE\\MOD_MI_BULLET_01.vdf') == 'Models\\MOD\\EQ\\MISSILE\\MOD_MI_BULLET_01.vdf')
import os; os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'wb').write(data)
print('exe out', sha(bytes(data)), OUT)
print('ALL PASS (%d/%d)' % (sum(res), len(res)) if all(res) else 'SOME FAILED (%d/%d)' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
