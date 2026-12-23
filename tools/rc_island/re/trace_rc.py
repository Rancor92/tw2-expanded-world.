"""Trace TW2's level reader (0x5a4c20) on a .lnd file. usage: trace_tw2.py file.lnd [out.txt]"""
import sys, struct
sys.path.insert(0, '/home/claude/re')
from emu import Emu
from unicorn.x86_const import *

data = open(sys.argv[1], 'rb').read()
pos = [0]
log = []

def h_read(e):
    buf, n = e.arg(0), e.arg(1)
    ra = e.u32(e.mu.reg_read(UC_X86_REG_ESP))
    chunk = data[pos[0]:pos[0] + n]
    if len(chunk) < n:
        raise RuntimeError('read past end: pos %x n %d from %x' % (pos[0], n, ra))
    e.mu.mem_write(buf, chunk)
    log.append((pos[0], n, ra))
    pos[0] += n
    e.ret(n, 8)

def h_seek(e):
    n = e.arg(0); ra = e.u32(e.mu.reg_read(UC_X86_REG_ESP))
    log.append((pos[0], -n, ra)); pos[0] += n
    e.ret(0, 4)

def h_alloc(e):
    e.ret(e.alloc(e.arg(0)))

def h_free(e):
    e.ret(0)

hooks = {0x411d40: h_read, 0x411d60: h_seek, 0x406880: h_alloc, 0x406930: h_free}
extra = {}
ARG2, ARG3 = int(__import__("os").environ.get("A2","1")), int(__import__("os").environ.get("A3","1"))
if __name__ == '__main__':
    e = Emu('/home/claude/rc/game.exe', hooks)
    for a, f in extra.items(): hooks[a] = f
    stream = e.alloc(0x200); vb = e.alloc(0x100)
    retstub = e.alloc(16); e.mu.mem_write(retstub, b'\xc3')
    svt = e.alloc(0x100); e.mu.mem_write(svt, struct.pack('<64I', *([retstub] * 64)))
    e.mu.mem_write(stream, struct.pack('<I', svt))
    e.mu.mem_write(stream + 0x50, struct.pack('<I', vb))
    es = e.alloc(0x40); e.mu.mem_write(es, b'\x00' + struct.pack('<I', 0x10000))   # engine's shared empty string
    pass  # (e.mu.mem_write(EMPTYSTR, struct.pack('<I', es))
    lvl = e.alloc(0x9fc)
    e.call(0x777da0, [], ecx=lvl)
    print('ctor ok')
    try:
        e.call(0x77c280, [stream, ARG2, ARG3, 0, 0, 0], ecx=lvl)
        print('parse returned, pos %x of %x' % (pos[0], len(data)))
    except Exception as ex:
        esp=e.mu.reg_read(UC_X86_REG_ESP)
        st=[e.u32(esp+4*i) for i in range(40)]
        print('stack', ' '.join('%x'%x for x in st if 0x401000<=x<0xc00000))
        print('regs', {r:hex(e.mu.reg_read(getattr(__import__('unicorn.x86_const',fromlist=['x']),'UC_X86_REG_'+r))) for r in ('EAX','EBX','ECX','EDX','ESI','EDI','EBP')})
        print('STOPPED:', ex, 'eip %x' % e.mu.reg_read(UC_X86_REG_EIP), 'pos %x of %x' % (pos[0], len(data)))
    out = open(sys.argv[2] if len(sys.argv) > 2 else '/tmp/trace.txt', 'w')
    for p, n, ra in log:
        out.write('%08x %7d %08x\n' % (p, n, ra))
    print(len(log), 'reads')
