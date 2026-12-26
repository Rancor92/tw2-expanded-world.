import sys,struct,re
OP={1:'mov',2:'add',3:'sub',4:'mad',5:'mul',6:'rcp',7:'rsq',8:'dp3',9:'dp4',10:'min',11:'max',12:'slt',13:'sge',14:'exp',15:'log',18:'lrp',19:'frc',35:'abs',36:'nrm',37:'sincos',40:'if',41:'ifc',42:'else',43:'endif',66:'texld',81:'def',31:'dcl',88:'cmp',90:'dp2add',91:'dsx',92:'dsy',95:'texldl',32:'pow',65:'texkill',0xffff:'end',0xfffe:'comment',89:'bem',24:'rep',39:'endrep',29:'loop',27:'endloop',82:'defb',83:'defi'}
RT={0:'r',1:'v',2:'c',3:'a',5:'oPos?',8:'oC',9:'oDepth',10:'s',15:'vFace?',17:'vPos'}
def reg(t,dst=False):
    n=t&0x7ff; ty=((t>>28)&7)|((t>>8)&0x18)
    s='%s%d'%(RT.get(ty,'t%d'%ty),n)
    if dst:
        m=(t>>16)&15; s+='' if m==15 else '.'+''.join('xyzw'[i] for i in range(4) if m>>i&1)
        if (t>>20)&1: s+='_sat'
    else:
        sw=(t>>16)&0xff; c=''.join('xyzw'[(sw>>(2*i))&3] for i in range(4))
        if c!='xyzw': s+='.'+(c[0] if len(set(c))==1 else c)
        mod=(t>>24)&15; s={1:'-'+s,11:'|%s|'%s,12:'-|%s|'%s}.get(mod,s)
    return s
def dis(b,consts):
    w=struct.unpack('<%dI'%(len(b)//4),b[:len(b)//4*4]); i=1; out=[]
    while i<len(w):
        t=w[i]; op=t&0xffff
        if op==0xffff: break
        if op==0xfffe: n=(t>>16)&0x7fff; i+=1+n; continue
        L=(t>>24)&15; args=w[i+1:i+1+L]; nm=OP.get(op,'op%d'%op)
        if op==81: out.append('def %s %s'%(reg(args[0],1),[round(struct.unpack('<f',struct.pack('<I',x))[0],4) for x in args[1:]]))
        elif op==31: out.append('dcl %s'%reg(args[1],1))
        else: out.append(nm+' '+', '.join([reg(args[0],1)]+[reg(a) for a in args[1:]]) if args else nm)
        i+=1+L
    return out
d=open(sys.argv[1],'rb').read()
for m in re.finditer(b'\x00\x03\xff\xff',d):   # ps_3_0 version token
    s=m.start(); ctab=d[s:s+4000]
    names=re.findall(rb'IN_\w+',d[s:s+3000])
    print('==== ps @%x'%s, sorted(set(n.decode() for n in names))[:30])
    for l in dis(d[s:s+6000],None)[:80]: print('  ',l)
