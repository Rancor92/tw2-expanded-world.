import sys
sys.path.insert(0,'/home/claude/re')
from dx import load
exe={'tw':'/home/claude/exe/tw2.exe','rc':'/home/claude/rc/game.exe'}[sys.argv[1]]
base,img=load(exe)
cache={}
def fstart(a):
    if a in cache: return cache[a]
    o=a-base
    for k in range(0x6000):
        q=o-k
        if img[q-1] in (0xcc,0xc3,0x90) and ((img[q]==0x6a and img[q+1]==0xff) or (img[q]==0x55 and img[q+1]==0x8b and img[q+2]==0xec) or img[q] in (0x53,0x55,0x56,0x57,0x83,0x8b,0x51,0x81,0x64)) and img[q-1]==0xcc:
            cache[a]=q+base; return q+base
    cache[a]=0; return 0
rows=[l.split() for l in open(sys.argv[2])]
rows=[(int(a,16),int(b),int(c,16)) for a,b,c in rows]
# skip generic helpers (string read / read wrappers) by attributing to previous non-helper
helpers=set(int(x,16) for x in sys.argv[3:])
secs=[]
for p,n,c in rows:
    f=fstart(c)
    if f in helpers and secs: f=secs[-1][0]
    if secs and secs[-1][0]==f: secs[-1][2]+=abs(n); secs[-1][3]+=1
    else: secs.append([f,p,abs(n),1])
for f,p,t,k in secs: print('%08x fn %08x  bytes %8d reads %d'%(p,f,t,k))
