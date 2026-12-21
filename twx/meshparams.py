import struct
def parse(d):
    assert d[:4]==b'MS\0\0'
    n=struct.unpack_from('<I',d,4)[0]; p=8; ents=[]
    for i in range(n):
        L=struct.unpack_from('<I',d,p)[0]; nm=d[p+4:p+4+L]; a,b=struct.unpack_from('<HH',d,p+4+L); ents.append((nm,a,b)); p+=8+L
    n2,z=struct.unpack_from('<II',d,p); p+=8; s2=p
    offs=[]
    for nm,_,_ in ents:
        key=struct.pack('<I',len(nm))+nm+b'd\x00'
        o=d.find(key,s2); 
        while o!=-1 and d.find(key,o+1)!=-1 and False: pass
        offs.append(o)
    order=sorted(range(n),key=lambda i:offs[i])
    recs={}
    for k,i in enumerate(order):
        e=offs[order[k+1]] if k+1<n else len(d)
        recs[ents[i][0]]=d[offs[i]:e]
    return ents,(n2,z),recs,order,offs
def build(ents,hdr2,recs,order_names):
    out=bytearray(b'MS\0\0'+struct.pack('<I',len(ents)))
    for nm,a,b in ents: out+=struct.pack('<I',len(nm))+nm+struct.pack('<HH',a,b)
    out+=struct.pack('<II',len(order_names),hdr2[1])
    for nm in order_names: out+=recs[nm]
    return bytes(out)
