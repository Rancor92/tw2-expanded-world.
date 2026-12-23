import objdiff, sys
def runs(tr, d):
    L=objdiff.trace(tr); out=[]; 
    for p,n,ra in L:
        if out and out[-1][0]==ra and out[-1][2]+out[-1][3]==p and n==out[-1][4]: out[-1][3]+=n; out[-1][1]+=1
        else: out.append([ra,1,p,n,n])
    return out
for name,l,t in [('A01','/home/claude/lv/x/Levels/Map_7_A01.lnd','/tmp/tr_Map_7_A01.txt'),('E07','/home/claude/lvl/tw_1_E07.lnd','/tmp/tr_tw_1_E07.txt'),('RC','/tmp/t14.lnd','/tmp/tr_t14.txt')]:
    d=open(l,'rb').read(); R=runs(t,d)
    big=[r for r in R if r[3]>=256]
    print('==',name)
    for ra,c,p,n,u in big:
        blk=d[p:p+n]; z=blk.count(0)/n; ff=blk.count(255)/n
        print(f'  ra={ra:#x} off={p:#9x} bytes={n:8d} unit={u} zero={z:.2f} ff={ff:.2f} distinct={len(set(blk))}')
