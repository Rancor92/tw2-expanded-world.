import pefile,capstone,pickle
pe=pefile.PE('/home/claude/exe/tw2.exe',fast_load=True); base=pe.OPTIONAL_HEADER.ImageBase
img=pe.get_memory_mapped_image()
t=[s for s in pe.sections if s.Name.startswith(b'.text')][0]
lo=base+t.VirtualAddress; hi=lo+t.Misc_VirtualSize
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32); md.skipdata=True
ins=[(i.address,i.mnemonic,i.op_str) for i in md.disasm(img[lo-base:hi-base],lo)]
pickle.dump(ins,open('/home/claude/diag/tw2_ins.pkl','wb'))
print(len(ins))
