import sys,glob,struct,collections
sys.path.insert(0,'/home/claude/twx'); from twx.tree import load
s=lambda v:v.split(b'\0')[0].decode('latin1')
def meshes(f):
    out=[]
    def walk(items):
        for x in items:
            if x[0]!='N': continue
            P={p[2].decode():p[3] for p in x[2] if p[0]=='P'}
            if 'NumVertexes' in P and 'Vertexes' in P:
                mat={}
                for y in x[2]:
                    if y[0]=='N':
                        for p in y[2]:
                            if p[0]=='P': mat[p[2].decode()]=p[3]
                n=struct.unpack('<i',P['NumVertexes'][:4])[0]
                vf=P['VertexFormat'][0] if 'VertexFormat' in P else None
                out.append((s(mat.get('ShaderName',b'?')),s(P.get('Name',b'')),vf,len(P['Vertexes'])//n if n else 0,tuple(s(mat[k]) for k in sorted(mat) if k.startswith('TexS'))))
            walk(x[2])
    walk(load(open(f,'rb').read())[1]); return out
if __name__=='__main__':
    rows=collections.defaultdict(list)
    for f in sorted(glob.glob(sys.argv[1]+'/rc/**/*.vdf',recursive=True)):
        for m in meshes(f): rows[m[0]].append((f.split('/')[-1],)+m[1:])
    for sh in sorted(rows):
        c=collections.Counter((r[0],r[2],r[3],r[4]) for r in rows[sh])
        print(sh,len(rows[sh]))
        for k,v in sorted(c.items(),key=str): print('   %2d'%v,k)
