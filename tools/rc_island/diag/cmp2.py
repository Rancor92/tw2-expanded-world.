import objdiff, numpy as np, sys
S={'A01':('/home/claude/lv/x/Levels/Map_7_A01.lnd','/tmp/tr_Map_7_A01.txt'),'E07':('/home/claude/lvl/tw_1_E07.lnd','/tmp/tr_tw_1_E07.txt'),'RC':('/tmp/t14.lnd','/tmp/tr_t14.txt')}
O={k:objdiff.objects(*v) for k,v in S.items()}
want=['1_ROCK_02','2_STONE_09','OS_WORK1','STONE_01_','SHIPWRECK_01_']
def row(o):
    c,m,F=o; M=np.array([f for *_,f in F[4:20]]).reshape(4,4)
    t=[x[3] if x[4] is None else x[4] for x in F[20:]]
    return f"{c:10s} {m.split(chr(92))[-1]:22s} flag={F[2][3]:3d} i16={F[3][3]} norms={np.linalg.norm(M[:3,:3],axis=1).round(3)} col3={M[:3,3].round(3)} pos={M[3,:3].round(1)} a={t[0]:.3f} b={t[1]:.3f} s={[round(x,3) for x in t[2:5]]} var={t[5]} tail={[('nan' if x!=x else x) for x in t[7:]]}"
for w in want:
    for k in O:
        L=[o for o in O[k] if w in o[1]]
        print(f'--- {w} in {k}: {len(L)}')
        for o in L[:3]: print('  ',row(o))
