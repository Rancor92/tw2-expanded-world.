import sys,struct
sys.path.insert(0,'/home/claude/re')
from dx import load
def vt(path,addr,n=4):
    base,img=load(path); return [struct.unpack_from('<I',img,addr-base+4*i)[0] for i in range(n)]
