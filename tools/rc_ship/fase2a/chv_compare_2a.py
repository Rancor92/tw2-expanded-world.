"""Compare the two EQ_BOAT_01.chv files (Graphics.wd vs DLC_PIRATES_PC.wd) node by node, matched by name."""
import sys,hashlib,struct
sys.path.insert(0,'/home/claude/twx'); from twx.tree import load
A=open(sys.argv[1],'rb').read(); B=open(sys.argv[2],'rb').read()
def i32(v): return struct.unpack('<i',v[:4])[0]
def s(v): return v.split(b'\0')[0].decode('latin1')
def top(d):
    m,items=load(d)
    root=[x for x in items if x[0]=='N']
    return m,items
def nodes(items,depth=0,out=None):
    out=[] if out is None else out
    for x in items:
        if x[0]=='N':
            P={}
            for p in x[2]:
                if p[0]=='P': P.setdefault(s(p[2]) if False else p[2].decode('latin1'),p[3])
            sub=[y for y in x[2] if y[0]=='N']
            mat={}
            for y in sub:
                for p in y[2]:
                    if p[0]=='P': mat[p[2].decode('latin1')]=p[3]
            out.append((depth,x[1],P,mat)); nodes(x[2],depth+1,out)
    return out
def desc(P,mat):
    d={}
    for k in ('Name','Type','LODLevel','Skinned','NumBones','VertexFormat'):
        if k in P: d[k]=s(P[k]) if k=='Name' else (P[k][0] if k=='VertexFormat' else i32(P[k]))
    if 'NumVertexes' in P: d['nv']=i32(P['NumVertexes']); d['nf']=i32(P['NumFaces']); d['vh']=hashlib.sha256(P['Vertexes']).hexdigest()[:8]; d['fh']=hashlib.sha256(P['Faces']).hexdigest()[:8]
    if 'BonesByName' in P: d['bones']=P['BonesByName'].replace(b'\0',b' ').decode('latin1').split()
    if 'ShaderName' in mat: d['shader']=s(mat['ShaderName']); d['tex']=[s(mat[k]) for k in sorted(mat) if k.startswith('TexS')]
    if 'SelfMatrix' in P: d['mh']=hashlib.sha256(P['SelfMatrix']).hexdigest()[:8]
    return d
NA=[desc(P,m) for _,_,P,m in nodes(load(A)[1])]; NB=[desc(P,m) for _,_,P,m in nodes(load(B)[1])]
mA=[d for d in NA if 'nv' in d]; mB=[d for d in NB if 'nv' in d]
print('Graphics.wd: %d byte sha %s, %d noder, %d mesh-noder, %d punkter' % (len(A),hashlib.sha256(A).hexdigest()[:16],len(NA),len(mA),sum(d['nv'] for d in mA)))
print('DLC:         %d byte sha %s, %d noder, %d mesh-noder, %d punkter' % (len(B),hashlib.sha256(B).hexdigest()[:16],len(NB),len(mB),sum(d['nv'] for d in mB)))
bA=[d['bones'] for d in NA if 'bones' in d]; bB=[d['bones'] for d in NB if 'bones' in d]
print('knokler like:', bA==bB, sorted(set(sum(bA,[]))))
key=lambda d:(d.get('Name'),d.get('LODLevel'))
ka={key(d):d for d in mA}; kb={key(d):d for d in mB}
print('\nmesh (navn, LOD): bare Graphics', sorted(set(ka)-set(kb))); print('mesh (navn, LOD): bare DLC', sorted(set(kb)-set(ka)))
same=0
for k in sorted(set(ka)&set(kb), key=str):
    a,b=ka[k],kb[k]; diffs={f:(a.get(f),b.get(f)) for f in set(a)|set(b) if a.get(f)!=b.get(f)}
    if not diffs: same+=1; continue
    print(' ',k,diffs)
print('mesh-noder helt like (punkter, flater, matrise, shader, teksturer):',same)
for d in mA:
    if key(d) not in kb: print('  bare Graphics:',d)
for d in mB:
    if key(d) not in ka: print('  bare DLC:',d)
print('\nAlle mesh-noder i rekkefølge (navn | LOD | punkter | flater | shader | teksturer | punkt-hash):')
for lab,M in (('Graphics',mA),('DLC',mB)):
    print(lab)
    for d in M: print('   %-22s %s %5d %5d %-18s %-60s %s' % (d.get('Name'), d.get('LODLevel'), d['nv'], d['nf'], d.get('shader'), ','.join(d.get('tex',[])), d['vh']))
