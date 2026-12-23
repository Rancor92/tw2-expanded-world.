"""Run TW2's sector reader, remember the destination buffer of each big read, then find where in the level
object (and its sub-objects) a pointer to that buffer is stored."""
import sys, struct
sys.path.insert(0,'/home/claude/re')
import trace_tw2 as T
from emu import Emu
data=open(sys.argv[1],'rb').read(); T.data=data
dest=[]
def h_read(e):
    buf,n=e.arg(0),e.arg(1)
    if n>=1024: dest.append((T.pos[0],n,buf,e.u32(e.mu.reg_read(T.UC_X86_REG_ESP))))
    T.h_read(e)
T.hooks[0xa78af0]=h_read
e=Emu('/home/claude/exe/tw2.exe',T.hooks)
stream=e.alloc(0x200); vb=e.alloc(0x100); rs=e.alloc(16); e.mu.mem_write(rs,b'\xc3')
svt=e.alloc(0x100); e.mu.mem_write(svt,struct.pack('<64I',*([rs]*64))); e.mu.mem_write(stream,struct.pack('<I',svt)); e.mu.mem_write(stream+0x50,struct.pack('<I',vb))
es=e.alloc(0x40); e.mu.mem_write(es,b'\x00'+struct.pack('<I',0x10000)); e.mu.mem_write(0xdd44ac,struct.pack('<I',es))
lvl=e.alloc(0x808); e.call(0x5a18a0,[],ecx=lvl)
try: e.call(0x5a4c20,[stream,1,0,0,0],ecx=lvl)
except Exception as ex: print("stopped",ex,hex(T.pos[0]))
heap=bytes(e.mu.mem_read(0x30000000,e.heap-0x30000000))
def refs(addr,lo=0x30000000):
    pat=struct.pack('<I',addr); out=[]; i=heap.find(pat)
    while i>=0: out.append(lo+i); i=heap.find(pat,i+1)
    return out
for off,n,buf,ra in dest:
    # pointer may be to buf or to buf-header; search buf and buf-4..-16
    hits=[(d,r) for d in (0,4,8,12,16) for r in refs(buf-d)]
    print(f'file {off:#x} n={n:7d} ra={ra:#x} buf={buf:#x} ->', [(f'-{d}', f'lvl+{r-lvl:#x}' if lvl<=r<lvl+0x808 else hex(r)) for d,r in hits][:4])
print('lvl',hex(lvl))
cnt=e.u32(lvl+0x168); arr=e.u32(lvl+0x164)
print('water bodies: ptr',hex(arr),'count',cnt,'cap',e.u32(lvl+0x16c))
for i in range(min(cnt,8)):
    b=bytes(e.mu.mem_read(arr+0x54*i,0x54))
    print(i, b.hex(' '))
import hashlib
wb=e.u32(lvl+0xb8); print('lvl+0xb0 (width)',e.u32(lvl+0xb0),'water buf hash',hashlib.sha256(bytes(e.mu.mem_read(wb,32768))).hexdigest()[:16])
print('reads', len(T.log), 'trace hash', hashlib.sha256(repr([(p,n,ra) for p,n,ra in T.log]).encode()).hexdigest()[:16], 'end pos', hex(T.pos[0]))
