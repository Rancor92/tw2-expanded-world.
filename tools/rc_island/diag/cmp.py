import objdiff, collections, struct, numpy as np
A=objdiff.objects('/home/claude/lv/x/Levels/Map_7_A01.lnd','/tmp/tr_Map_7_A01.txt')
B=objdiff.objects('/tmp/t14.lnd','/tmp/tr_t14.txt')
ca=collections.Counter(o[1] for o in A); cb=collections.Counter(o[1] for o in B)
common=[m for m in cb if m in ca]
print('meshes in both:',[(m,ca[m],cb[m]) for m in common][:20])
def show(o,tag):
    cls,mesh,F=o
    M=np.array([f for ra,p,n,v,f in F[4:20]]).reshape(4,4)
    tail=[(hex(ra),p,v if f is None or abs(f)>1e6 or (f!=0 and abs(f)<1e-6) else round(f,4)) for ra,p,n,v,f in F[20:]]
    print(tag,cls,mesh,'flag',F[2][3],'i16',F[3][3])
    print('  M rows:',np.round(M,4).tolist()); print('  row norms (scale in matrix):',np.round(np.linalg.norm(M[:3,:3],axis=1),4))
    print('  tail:',tail)
for m in common[:4]:
    oa=[o for o in A if o[1]==m][:2]; ob=[o for o in B if o[1]==m][:2]
    for o in oa: show(o,'PotFF')
    for o in ob: show(o,'RC   ')
