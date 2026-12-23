"""Fase 2a: RC model format vs TW2 (tree format, vertex formats, shaders, textures). Arg: folder with unpacked files (u/)."""
import os,sys,struct,collections,glob
sys.path.insert(0,'/home/claude/twx'); from twx.tree import load
def params(items,path=(),acc=None):
    acc=[] if acc is None else acc
    for it in items:
        if it[0]=='N': params(it[2],path+(it[1],),acc)
        else: acc.append((path,it[2].decode('latin1'),it[1],it[3]))
    return acc
def i32(v): return struct.unpack('<i',v[:4])[0] if len(v)>=4 else None
def summarize(f):
    m,it=load(open(f,'rb').read()); P=params(it)
    names=collections.Counter((p[1],p[2]) for p in P)
    meshes=[];cur={}
    # mesh info: walk nodes with NumVertexes
    def walk(items):
        d={x[2].decode('latin1'):x for x in items if x[0]=='P'}
        if 'NumVertexes' in d and 'Vertexes' in d:
            nv=i32(d['NumVertexes'][3]); vb=d['Vertexes'][3]
            nf=i32(d['NumFaces'][3]) if 'NumFaces' in d else None
            fb=len(d['Faces'][3]) if 'Faces' in d else None
            meshes.append((nv,len(vb),(len(vb)-4)/nv if nv else None,len(vb)/nv if nv else None,nf,fb))
        for x in items:
            if x[0]=='N': walk(x[2])
    walk(it)
    return names,meshes,P
rc=sorted(glob.glob(sys.argv[1]+'/rc/**/*.vdf',recursive=True)); tw=glob.glob(sys.argv[1]+'/tw2/Graphics.wd/**/*FAKE.vdf',recursive=True)
U=collections.Counter(); strides=collections.Counter(); nmesh=0; nv=0
for f in rc:
    n,ms,_=summarize(f); U.update({k:1 for k in n})
    for m in ms: strides[(m[2],m[3])]+=1; nmesh+=1; nv+=m[0]
tn,tms,_=summarize(tw[0])
print('RC vdf: %d filer, %d mesh-noder, %d punkter'%(len(rc),nmesh,nv))
print('RC punkt-stride ((len-4)/n, len/n):',strides.most_common(6))
print('TW2 FAKE.vdf mesh:',[(m[0],m[2],m[3],m[4]) for m in tms][:5])
print('param (navn,type) i RC men ikke TW2:',sorted(set(U)-set(tn)))
print('param i TW2 men ikke RC:',sorted(set(tn)-set(U)))
print('felles:',len(set(U)&set(tn)))

def nodes(items,out):
    for x in items:
        if x[0]=='N':
            P={p[2].decode('latin1'):p[3] for p in x[2] if p[0]=='P'}
            out.append(P); nodes(x[2],out)
    return out
print()
for label,files in [('RC',rc),('TW2 FAKE',tw),('TW2 island-kjent (fix_shaders sier 36/44)',[])]:
    vf=collections.Counter(); sh=collections.Counter(); tex=set()
    for f in files:
        for P in nodes(load(open(f,'rb').read())[1],[]):
            if 'VertexFormat' in P and 'NumVertexes' in P:
                n=i32(P['NumVertexes']); L=len(P.get('Vertexes',b''))
                vf[(P['VertexFormat'][:1].hex(), L//n if n else 0, L%n if n else 0)]+=1
            if 'ShaderName' in P: sh[P['ShaderName'].split(b'\0')[0].decode('latin1')]+=1
            for k,v in P.items():
                if k.startswith('TexS'): tex.add(v.split(b'\0')[0].decode('latin1'))
    if files: print(label,'VertexFormat (fmt, byte/punkt, rest):',dict(vf)); print('  shadere:',dict(sh)); print('  teksturer:',len(tex),sorted(tex)[:8])
