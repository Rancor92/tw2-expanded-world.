import struct
def read_db(b):
    assert b[:4]==b'BDXF'; p=4; out={}
    while p<len(b):
        n=struct.unpack_from('<I',b,p+4)[0]; name=b[p+8:p+8+n].decode(); q=p+8+n+1
        hdr=b[q:q+28]; cnt=struct.unpack_from('<I',b,q+28)[0]; q+=32; files=[]
        for _ in range(cnt):
            L=struct.unpack_from('<I',b,q)[0]; files.append(b[q+4:q+4+L].decode()); q+=4+L+1
        out[name]=(hdr,files); p=q
    return out
def write_bank(base, cues, oggs):
    """base: bank name e.g. 'RCMusket'; cues: list of (cuename, hdr28, [relpaths]); oggs: {relpath: bytes}
    relpath like 'MUSKET_SHOT\\MUSKET_SHOT_1.OGG'. Returns {filename: bytes}"""
    data=bytearray(); ents=[]
    for rel,blob in oggs.items():
        off=len(data); data+=blob; ents.append((rel,len(blob),off))
        data+=b'\0'*((-len(data))%4096)
    asn=base+'.idx.asncdat'
    idx=bytearray(b'DWXF'+struct.pack('<I',len(asn))+asn.encode()+b'\0'+struct.pack('<I',len(ents)))
    for rel,size,off in ents:
        p=('\\'+rel).encode(); idx+=b'RTNE'+struct.pack('<I',len(p))+p+b'\0'+struct.pack('<4I',size,off,0,0)
    db=bytearray(b'BDXF')
    for name,hdr,files in cues:
        db+=b'MEUC'+struct.pack('<I',len(name))+name.encode()+b'\0'+hdr+struct.pack('<I',len(files))
        for f in files: db+=struct.pack('<I',len(f))+f.encode()+b'\0'
    return {base+'.idx':bytes(idx), asn:bytes(data), base+'.idx.database':bytes(db)}
