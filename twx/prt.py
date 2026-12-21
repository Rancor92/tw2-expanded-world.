import struct
class R:
    def __init__(s,d,p=0): s.d=d; s.p=p
    def u(s): v=struct.unpack_from('<I',s.d,s.p)[0]; s.p+=4; return v
    def b(s): v=s.d[s.p]; s.p+=1; return v
    def raw(s,n):
        assert s.p+n<=len(s.d),'eof'; v=s.d[s.p:s.p+n]; s.p+=n; return v
    def s_(s):
        n=s.u(); assert n<1024,('strlen',n,s.p-4); return s.raw(n)
def env(r):
    n=r.u(); x=r.u(); assert n<5000,('env',n,r.p-8); r.raw(n*20)
OBJ1C=None
def strlist(r):
    n=r.u(); x=r.u(); assert n<100,('sl',n)
    for _ in range(n): r.s_()
def hdr(r):
    for _ in range(17): r.u()
    for _ in range(12): env(r); r.s_()
    for _ in range(12): OBJ1C(r); r.b(); r.u()
    for _ in range(7): r.u()
def emitter(r,rc=False):
    r.s_(); r.s_(); [r.u() for _ in range(3)]; strlist(r)
    [r.u() for _ in range(12)]; r.s_(); [r.u() for _ in range(18)]; r.s_(); [r.u() for _ in range(25)]
    mark=r.p
    if rc: r.u(); r.u()
    for _ in range(44): env(r); r.s_()
    for _ in range(44): OBJ1C(r); r.b(); r.u()
    for _ in range(23): r.u()
    return mark

def _o(r): n=r.u(); x=r.u(); assert n<5000,('o',n); r.raw(n*4)
OBJ1C=_o
def rc_to_tw2(d):
    """Convert a Raven's Cry particle file (PR v0, emitters with 2 extra u32) to TW2 (PR v5)."""
    assert d[:4]==b'PR\x00\x00'
    r=R(d,4); r.s_(); hdr(r); n=r.u()
    out=bytearray(b'PR\x00\x05'); out+=d[4:r.p]; last=r.p
    for _ in range(n):
        st=r.p; mark=emitter(r,rc=True)
        out+=d[last:mark]; last=mark+8
    out+=d[last:]
    return bytes(out)
def check_tw2(d):
    r=R(d,4); r.s_(); hdr(r); n=r.u()
    for _ in range(n): emitter(r)
    n2=r.u(); return n,n2,len(d)-r.p

V2A=V2B=V3=None
def block2(r):
    r.s_(); r.s_(); [r.u() for _ in range(4)]; r.s_(); [r.u() for _ in range(9)]
    V2A(r); V2B(r); [r.u() for _ in range(14)]; [r.u() for _ in range(37)]
    for _ in range(28): env(r); r.s_()
    for _ in range(28): OBJ1C(r); r.b(); r.u()
    [r.u() for _ in range(14+4)]
def block3(r):
    for _ in range(4): r.s_()
    [r.u() for _ in range(13)]; V3(r); r.u(); r.u()
def parse_full(d):
    """returns dict with byte spans: header, emitters[], b2[], b3[], trailer"""
    r=R(d,4); r.s_(); hdr(r); hend=r.p
    n=r.u(); em=[]
    for _ in range(n): s=r.p; emitter(r); em.append((s,r.p))
    n2=r.u(); b2=[]
    for _ in range(n2): s=r.p; block2(r); b2.append((s,r.p))
    n3=r.u(); b3=[]
    for _ in range(n3): s=r.p; block3(r); b3.append((s,r.p))
    s=r.p; r.raw(32); assert r.p==len(d),('tail',len(d)-r.p)
    return dict(hend=hend,em=em,b2=b2,b3=b3,trail=(s,r.p))

def _restr(chunk,k_idx,rename,nstr):
    """rewrite the first nstr length-prefixed strings in chunk; rename those at indices k_idx"""
    r=R(chunk,0); out=bytearray()
    for k in range(nstr):
        s=r.s_()
        if k in k_idx and s: s=rename(s)
        out+=struct.pack('<I',len(s))+s
    return bytes(out)+chunk[r.p:]
def merge(da,db,prefix=b'M_'):
    A=parse_full(da); B=parse_full(db)
    ren=lambda s: prefix+s
    out=bytearray(da[:A['hend']])
    def sect(key,extra_b=None):
        nonlocal out
        out+=struct.pack('<I',len(A[key])+len(B[key]))
        for s,e in A[key]: out+=da[s:e]
        for s,e in B[key]: out+=extra_b(db[s:e])
    sect('em',lambda c:_restr(c,{0},ren,1))
    sect('b2',lambda c:_restr(c,{0},ren,1))
    sect('b3',lambda c:_restr(c,{0,2,3},ren,4))
    s,e=A['trail']; out+=da[s:e]
    res=bytes(out); parse_full(res); return res

def emitter_field_pos(d,s,off):
    """byte position of emitter struct field `off` (0xb4..0x114 block) inside emitter starting at s"""
    r=R(d,s); r.s_(); r.s_(); [r.u() for _ in range(3)]; strlist(r)
    [r.u() for _ in range(12)]; r.s_(); [r.u() for _ in range(18)]; r.s_()
    return r.p+(off-0xb4)
def b2_field_pos(d,s,off):
    r=R(d,s); r.s_(); r.s_(); [r.u() for _ in range(4)]; r.s_(); [r.u() for _ in range(9)]
    V2A(r); V2B(r)
    if off<=0xa8: return r.p+(off-0x74)
    return r.p+14*4+(off-0xb4)

def drop_groups(d,names):
    """remove group (block3) entries whose first string is in names"""
    P=parse_full(d); out=bytearray(d[:P['b3'][0][0]-4]) if P['b3'] else None
    keep=[]
    for s,e in P['b3']:
        r=R(d,s); nm=r.s_()
        if nm not in names: keep.append((s,e))
    out+=struct.pack('<I',len(keep))
    for s,e in keep: out+=d[s:e]
    s,e=P['trail']; out+=d[s:e]
    res=bytes(out); parse_full(res); return res
