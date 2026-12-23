import sys,zlib,struct,os
def dir_pos(d):
    if d[3]==3: return 0x30,struct.unpack_from('<I',d,0x2c)[0]
    L=struct.unpack_from('<I',d,0x24)[0]; p=0x28+L+4
    return p+4,struct.unpack_from('<I',d,p)[0]
def read_dir(d):
    dp,csz=dir_pos(d)
    raw=zlib.decompressobj().decompress(d[dp:dp+csz+64])
    n=struct.unpack_from('<I',raw,0)[0]; p=4; ents=[]
    for i in range(n):
        L=raw[p]; p+=1; name=raw[p:p+L].decode('latin1'); p+=L
        fl=raw[p]; p+=1
        off,cs,us,h=struct.unpack_from('<QIII',raw,p); p+=20
        ents.append((name,fl,off,cs,us,h))
    return ents,p,len(raw)
_TAB=open('/home/claude/wdkey.bin','rb').read()
def derive(key,g):
    A=(struct.unpack_from('<H',g,4)[0]^struct.unpack_from('<H',g,6)[0]^0xbf8d^struct.unpack_from('<I',g,0)[0])&0xffffffff
    key^=A
    B=((g[15]^g[11])<<24)|((g[14]^g[10])<<16)|((g[13]^g[9])<<8)|(g[12]^g[8])
    return ((B^key^0x6e6dd675)&0xffffffff) or 1
def crypt(buf,seed):
    s=(seed^0x19730811)&0xffffffff
    if s&0x80000000: s=(-s)&0xffffffff
    n=len(buf); i=((n//3+s+13)&0xffffffff)%195
    ks=(_TAB*(n//195+2))[i:i+n]
    return bytes(a^b for a,b in zip(buf,ks))
def get(d,e):
    name,fl,off,cs,us,h=e
    blob=d[off:off+cs]
    if h: blob=crypt(blob,derive(h,d[4:20]))
    if cs==us: return blob
    return zlib.decompress(blob)
if __name__=='__main__':
    f=sys.argv[1]; d=open(f,'rb').read()
    ents,p,rl=read_dir(d)
    print(f,'entries',len(ents),'parsed',p,'of',rl)
    from collections import Counter
    print('flags',Counter(e[1] for e in ents))
    print('exts',Counter(os.path.splitext(e[0])[1].lower() for e in ents).most_common(25))
    ok=bad=0
    for e in ents:
        try:
            x=get(d,e); ok+= len(x)==e[4]; bad+= len(x)!=e[4]
        except Exception as ex: bad+=1; 
    print('decoded ok',ok,'bad',bad)
    if len(sys.argv)>2:
        out=sys.argv[2]
        for e in ents:
            fp=os.path.join(out,e[0].replace('\\','/')); os.makedirs(os.path.dirname(fp),exist_ok=True)
            open(fp,'wb').write(get(d,e))

def pack(files, out, guid=None, filetime=None, a=0, b=1):
    """files: list of (archive_name, bytes). Writes plain (unencrypted) zlib entries, 0x800 aligned.
    The header time is the build time: the game seems to reuse cached data while it is unchanged."""
    import os, time
    if filetime is None: filetime=int((time.time()+11644473600)*10**7)
    guid = guid or os.urandom(16)
    comp=[zlib.compress(x,9) for _,x in files]
    def build_dir(offsets):
        r=bytearray(struct.pack('<I',len(files)))
        for (n,x),c,o in zip(files,comp,offsets):
            nb=n.encode('latin1'); r+=bytes([len(nb)])+nb+bytes([1])+struct.pack('<QIII',o,len(c),len(x),0)
        return zlib.compress(bytes(r),9)
    offs=[0]*len(files)
    dz=build_dir(offs)
    pos=(0x30+len(dz)*2+4096+0x7ff)&~0x7ff
    for i,c in enumerate(comp): offs[i]=pos; pos=(pos+len(c)+0x7ff)&~0x7ff
    dz=build_dir(offs)
    hdr=b'WD\x01\x03'+guid+struct.pack('<QIIIII',filetime,a,b,0,0,len(dz))
    buf=bytearray(pos); buf[0:len(hdr)]=hdr; buf[0x30:0x30+len(dz)]=dz
    assert 0x30+len(dz)+64 <= offs[0] if offs else True
    for o,c in zip(offs,comp): buf[o:o+len(c)]=c
    open(out,'wb').write(buf)

def pack4(files, out, desc='PC Mods.wd', a=0, b=3):
    """Raven's Cry style (v4) archive, plain zlib entries."""
    import os
    guid=os.urandom(16); ft=0x01d13988a3e4ee80
    comp=[zlib.compress(x,9) for _,x in files]
    def build_dir(offs):
        r=bytearray(struct.pack('<I',len(files)))
        for (n,x),c,o in zip(files,comp,offs):
            nb=n.encode('latin1'); r+=bytes([len(nb)])+nb+bytes([1])+struct.pack('<QIII',o,len(c),len(x),0)
        return zlib.compress(bytes(r),9)
    db=desc.encode('latin1')
    hdr0=b'WD\x01\x04'+guid+struct.pack('<QII',ft,a,b)+struct.pack('<I',len(db))+db+b'\0\0\0\0'
    dp=len(hdr0)+4
    dz=build_dir([0]*len(files)); pos=(dp+len(dz)*2+4096+0x7ff)&~0x7ff
    offs=[]
    for c in comp: offs.append(pos); pos=(pos+len(c)+0x7ff)&~0x7ff
    dz=build_dir(offs); assert dp+len(dz)<=offs[0]
    buf=bytearray(pos); buf[:len(hdr0)]=hdr0; buf[len(hdr0):dp]=struct.pack('<I',len(dz)); buf[dp:dp+len(dz)]=dz
    for o,c in zip(offs,comp): buf[o:o+len(c)]=c
    open(out,'wb').write(buf)
