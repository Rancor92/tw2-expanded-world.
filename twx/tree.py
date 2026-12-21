import struct
def load(d):
    def walk(p,end):
        items=[]
        while p<end:
            tag=d[p]; size=struct.unpack_from('<I',d,p+1)[0]; cend=p+1+size
            if tag==2:
                items.append(['N',struct.unpack_from('<I',d,p+5)[0],walk(p+9,cend)])
            elif tag==1:
                vt=d[p+5]; nl=struct.unpack_from('<I',d,p+6)[0]
                items.append(['P',vt,d[p+10:p+10+nl],d[p+10+nl:cend]])
            else: raise ValueError('tag %d at %d'%(tag,p))
            p=cend
        return items
    return d[:4], walk(4,len(d))
def dump(magic,items):
    def ser(items):
        out=bytearray()
        for it in items:
            if it[0]=='N':
                body=struct.pack('<I',it[1])+ser(it[2]); out+=bytes([2])+struct.pack('<I',len(body)+4)+body
            else:
                body=bytes([it[1]])+struct.pack('<I',len(it[2]))+it[2]+it[3]; out+=bytes([1])+struct.pack('<I',len(body)+4)+body
        return bytes(out)
    return magic+ser(items)
def find(items,name,acc=None):
    acc=[] if acc is None else acc
    for it in items:
        if it[0]=='P' and it[2]==name: acc.append(it)
        elif it[0]=='N': find(it[2],name,acc)
    return acc
