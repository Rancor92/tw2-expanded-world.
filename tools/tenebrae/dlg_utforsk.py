import struct,sys
def rs(d,p):
  L,=struct.unpack_from('<I',d,p); return d[p+4:p+4+L].decode('latin1'), p+4+L
def parse(d, verbose=False):
  assert d[:4]==b'DLG\0'; ver,n=struct.unpack_from('<II',d,4); p=12; out=[]
  for i in range(n):
    s0=p; name,p=rs(d,p); nl,k=struct.unpack_from('<II',d,p); p+=8
    lines=[]
    for j in range(nl):
      spk,=struct.unpack_from('<I',d,p); sp=p; p+=4
      key,p=rs(d,p); cue,p=rs(d,p)
      A,B=struct.unpack_from('<II',d,p); p+=8+4*A
      p+=8+44
      lines.append((sp,spk,key,cue))
    out.append((s0,name,nl,k,lines))
  return out,p
if __name__=='__main__':
  d=open(sys.argv[1],'rb').read()
  try:
    o,p=parse(d); print('ok, slutt', p, len(d))
  except Exception as e: print('feil',e)
def trailer(d,p):
  n,=struct.unpack_from('<I',d,p); q=p+4; ents=[]
  for _ in range(n):
    a,b=struct.unpack_from('<II',d,q); s0=q; q+=8; st=[]
    for _k in range(4):
      x,q=rs(d,q); st.append(x)
    ents.append((s0,a,b,st))
  return ents,q
