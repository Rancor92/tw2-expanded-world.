import pefile,capstone,sys
pe=pefile.PE('/home/claude/exe/tw2.exe',fast_load=True); base=pe.OPTIONAL_HEADER.ImageBase
img=pe.get_memory_mapped_image()
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def dis(a,n=60,back=0):
    a-=back
    for i in md.disasm(img[a-base:a-base+n*8],a):
        print(f'{i.address:#x}: {i.mnemonic} {i.op_str}'); n-=1
        if n<=0: break
if __name__=='__main__':
    dis(int(sys.argv[1],16),int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 0)
