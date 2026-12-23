"""Find strings in an exe and the instructions that reference them."""
import pefile,pickle,re,sys,struct
exe,pk=sys.argv[1],sys.argv[2]; pats=sys.argv[3:]
pe=pefile.PE(exe,fast_load=True); base=pe.OPTIONAL_HEADER.ImageBase; img=pe.get_memory_mapped_image()
ins=pickle.load(open(pk,'rb'))
refs={}
for k,(a,m,o) in enumerate(ins):
    for h in re.findall(r'0x[0-9a-f]{6,7}',o): refs.setdefault(int(h,16),[]).append(a)
for p in pats:
    for enc in (p.encode(), p.encode('utf-16-le')):
        for mm in re.finditer(re.escape(enc),img,re.I):
            s=mm.start()
            # back up to string start
            while s>0 and img[s-1]!=0 and (enc[1:2]!=b'\0'): s-=1
            a=base+s; e=img.find(b'\0'*(2 if enc[1:2]==b'\0' else 1),mm.start())
            txt=img[s:e+1][:80]
            print(f'{p!r} str@{a:#x} {txt!r} xrefs:',[hex(x) for x in refs.get(a,[])][:8])
