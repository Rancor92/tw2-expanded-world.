import struct
def rstr(d,p):
    n=struct.unpack_from('<I',d,p)[0]; return d[p+4:p+4+n].decode('latin1'),p+4+n
def read_val(d,p,t):
    if t==0: return d[p],p+1
    if t==1: return struct.unpack_from('<H',d,p)[0],p+2
    if t in (2,4): return struct.unpack_from('<i',d,p)[0],p+4
    if t==3: return struct.unpack_from('<f',d,p)[0],p+4
    if t==5: return struct.unpack_from('<i',d,p)[0],p+4      # string pool offset (-1 = none)
    if t==6: return None,p
    if t in (7,8,9,10,11,12):
        f=d[p]; p+=1
        if not f: return None,p
        n=struct.unpack_from('<I',d,p)[0]; p+=4
        if t==7: v=list(d[p:p+n]); p+=n
        elif t==8: v=list(struct.unpack_from('<%dH'%n,d,p)); p+=2*n
        elif t in (9,10,11): v=list(struct.unpack_from('<%di'%n,d,p)); p+=4*n
        else:
            v=[]
            for _ in range(n): s,p=rstr(d,p); v.append(s)
        return v,p
    raise ValueError('type %d at %d'%(t,p))
def parse(d):
    assert d[:4]==b'PR\x01\x00'
    h=struct.unpack_from('<II',d,4); guid=d[12:28]
    L=struct.unpack_from('<I',d,28)[0]; pool=d[32:32+L]; p=32+L
    n0,n1,n2=struct.unpack_from('<III',d,p); p+=12
    objs=[]; types=b''
    for i in range(n1):
        start=p
        name,p=rstr(d,p)
        fl=d[p]; nf,s1,s2=struct.unpack_from('<HHH',d,p+1); reuse=d[p+7]; p+=8
        if not reuse: types=d[p:p+nf]; p+=nf
        vals=[]
        for t in types[:nf]:
            v,p=read_val(d,p,t); vals.append(v)
        objs.append(dict(name=name,fl=fl,nf=nf,s1=s1,s2=s2,reuse=reuse,types=types[:nf],vals=vals,start=start,end=p))
    return dict(h=h,guid=guid,pool=pool,counts=(n0,n1,n2),objs=objs,end=p)
def pstr(pool,off):
    if off is None or off<0 or off>=len(pool): return None
    e=pool.find(b'\0',off); return pool[off:e].decode('latin1')

def parse_full(d):
    r=parse(d); p=r['end']
    n,z=struct.unpack_from('<II',d,p); p+=8; tail=[]
    for i in range(n): s,p=rstr(d,p); tail.append(s)
    assert p==len(d),(p,len(d))
    r['tail']=tail; r['tailz']=z; return r
def wstr(s):
    b=s.encode('latin1'); return struct.pack('<I',len(b))+b
def write_val(t,v):
    if t==0: return bytes([v])
    if t==1: return struct.pack('<H',v)
    if t in (2,4,5): return struct.pack('<i',v)
    if t==3: return struct.pack('<f',v)
    if t==6: return b''
    if v is None: return b'\0'
    o=b'\x01'+struct.pack('<I',len(v))
    if t==7: return o+bytes(v)
    if t==8: return o+struct.pack('<%dH'%len(v),*v)
    if t in (9,10,11): return o+struct.pack('<%di'%len(v),*v)
    return o+b''.join(wstr(s) for s in v)
def build(r):
    out=bytearray(b'PR\x01\x00'+struct.pack('<II',*r['h'])+r['guid']+struct.pack('<I',len(r['pool']))+r['pool'])
    n0,n1,n2=r['counts']; n1=len(r['objs']); n0=max(n0,n1) if r['counts'][0]==r['counts'][1] else n0
    if r['counts'][0]==r['counts'][1]: n0=n1
    out+=struct.pack('<III',n0,n1,n2)
    prev=None
    for o in r['objs']:
        out+=wstr(o['name'])
        types=o['types']; reuse=1 if (o['reuse'] and prev is not None and prev[:len(types)]==types and len(prev)>=len(types)) else 0
        if o['reuse'] and not reuse: raise ValueError('reuse mismatch '+o['name'])
        out+=bytes([o['fl']])+struct.pack('<HHH',o['nf'],o['s1'],o['s2'])+bytes([reuse])
        if not reuse: out+=bytes(types); prev=bytes(types)
        for t,v in zip(types,o['vals']): out+=write_val(t,v)
    out+=struct.pack('<II',len(r['tail']),r['tailz'])+b''.join(wstr(s) for s in r['tail'])
    return bytes(out)
