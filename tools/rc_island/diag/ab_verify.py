"""A/B verification: byte diff, hashes, and the game's own reader (emulated) on both files."""
import sys, hashlib, struct, numpy as np, subprocess, json
sys.path.insert(0,'/home/claude/diag'); import waterrule
A,B=sys.argv[1],sys.argv[2]
a=open(A,'rb').read(); b=open(B,'rb').read()
WO,WN=0x80bb5,32768
diff=np.nonzero(np.frombuffer(a,np.uint8)!=np.frombuffer(b,np.uint8))[0] if len(a)==len(b) else None
print('sizes',len(a),len(b))
print('differing bytes',len(diff),'first',hex(diff.min()),'last',hex(diff.max()),'inside water map:',bool(diff.min()>=WO and diff.max()<WO+WN))
h=lambda x:hashlib.sha256(x).hexdigest()[:16]
print('sha256 file  A',h(a),' B',h(b))
print('sha256 water A',h(a[WO:WO+WN]),' B',h(b[WO:WO+WN]))
wa=np.frombuffer(a[WO:WO+WN],'<u2'); wb=np.frombuffer(b[WO:WO+WN],'<u2')
ch=wa!=wb
print('cells changed',ch.sum(),' values before',dict(zip(*map(list,np.unique(wa[ch],return_counts=True)))),' after',dict(zip(*map(list,np.unique(wb[ch],return_counts=True)))))
print('water cells A',(wa!=0xffff).sum(),' B',(wb!=0xffff).sum())
d,z,W,lvl=waterrule.grids(B,0x3a1,WO,0x88bc1+8); mn,mx=waterrule.cellstats(z)
print('expected (cellmax>7.5 -> 65535):', int((mx>7.5).sum()),' cells now 65535 that were already 65535 in A:', int(((mx>7.5)&(wa.reshape(128,128)==0xffff)).sum()))
print('B matches rule exactly:', bool(np.array_equal(wb.reshape(128,128)==0xffff, (mx>7.5)|(wa.reshape(128,128)==0xffff))))
