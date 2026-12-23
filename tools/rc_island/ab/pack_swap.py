"""Load-order-free variant: copies of ZZ_RCIsland_5.wd and _6.wd in which only the .phx entries are replaced by the
candidate files (the two new @0.60 files go into _5). Every other entry is copied byte for byte."""
import sys, os, hashlib
sys.path.insert(0,'/home/claude/twx'); from twx import wd
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
man={l.split('\t')[2]:l.split('\t') for l in open('/home/claude/ab/phx_candidate/MANIFEST.txt')}
cand=lambda n: open(os.path.join('/home/claude/ab/phx_candidate',*n.split('\\')),'rb').read()
sha=lambda b: hashlib.sha256(b).hexdigest()
used=set()
for i in (5,6):
    src='/tmp/isl/ZZ_RCIsland_%d.wd'%i; a=wd.Archive(src); files=[]
    for n in a.names():
        files.append((n, cand(n) if n in man else a.read(n)))
        if n in man: used.add(n)
    if i==5:
        for n in man:
            if '1_ROCK_02_' in n: files.append((n,cand(n))); used.add(n)
    out='/home/claude/ab/swap/ZZ_RCIsland_%d.wd'%i; wd.pack(files,out)
    b=wd.Archive(out); old=set(a.names()); new=set(b.names())
    same=[n for n in old if not n.lower().endswith('.phx') and b.read(n)==a.read(n)]
    nonphx=[n for n in old if not n.lower().endswith('.phx')]
    print(out, os.path.getsize(out),'bytes sha256',sha(open(out,'rb').read()))
    print('   entries old %d new %d; added %s; removed %s'%(len(old),len(new),sorted(new-old),sorted(old-new)))
    print('   non-phx entries identical: %d of %d'%(len(same),len(nonphx)))
    print('   phx entries equal to candidate: %d of %d'%(sum(b.read(n)==cand(n) for n in new if n in man),sum(1 for n in new if n.lower().endswith('.phx'))))
print('candidate files placed:',len(used),'of',len(man))
