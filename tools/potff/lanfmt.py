import struct
def parse(d):
    assert d[:4]==b'LAN\0'; ver,n=struct.unpack_from('<II',d,4); p=12; out=[]
    for i in range(n):
        kl=struct.unpack_from('<I',d,p)[0]; p+=4; k=d[p:p+kl].decode('latin1'); p+=kl
        vl=struct.unpack_from('<I',d,p)[0]; p+=4; v=d[p:p+2*vl].decode('utf-16le'); p+=2*vl
        out.append((k,v))
    return ver,out,d[p:]
def build(ver,items,tail=b''):
    b=b'LAN\0'+struct.pack('<II',ver,len(items))
    for k,v in items:
        kb=k.encode('latin1'); vb=v.encode('utf-16le')
        b+=struct.pack('<I',len(kb))+kb+struct.pack('<I',len(v))+vb
    return b+tail
