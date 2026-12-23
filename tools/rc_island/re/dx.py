import pefile,capstone,sys
_c={}
def load(path):
    if path not in _c:
        pe=pefile.PE(path,fast_load=True); _c[path]=(pe.OPTIONAL_HEADER.ImageBase,pe.get_memory_mapped_image())
    return _c[path]
def fn(path,addr,maxn=2000,stop_ret=True):
    base,img=load(path)
    md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    out=[]; seen_jmp=set(); end=addr
    # linear sweep until ret followed by int3/padding beyond all jump targets
    a=addr; maxtarget=addr
    while len(out)<maxn:
        ins=next(md.disasm(img[a-base:a-base+16],a),None)
        if ins is None: break
        out.append(ins)
        if ins.mnemonic.startswith('j') and ins.op_str.startswith('0x'):
            t=int(ins.op_str,16)
            if t>maxtarget and t<addr+0x4000: maxtarget=t
        a+=ins.size
        if ins.mnemonic in ('ret','retn') and a>maxtarget and stop_ret: break
    return out
if __name__=='__main__':
    p={'tw':'/home/claude/exe/tw2.exe','rc':'/home/claude/rc/game.exe'}[sys.argv[1]]
    for i in fn(p,int(sys.argv[2],16),int(sys.argv[3]) if len(sys.argv)>3 else 2000): print(hex(i.address),i.mnemonic,i.op_str)
