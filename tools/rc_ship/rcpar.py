import sys; sys.path.insert(0,'/home/claude/tw2-expanded-world._')
from twx import parfmt
from twx.parfmt import pstr
def load(path):
    d=open(path,'rb').read()
    d2=b'PR\x01\x00'+d[4:]
    return parfmt.parse(d2)
def fields(r,o):
    out=[]
    for i,(t,v) in enumerate(zip(o['types'],o['vals'])):
        if t==5: v=pstr(r['pool'],v)
        out.append((i,t,v))
    return out
