import pickle,sys
ins=pickle.load(open('/home/claude/diag/tw2_ins.pkl','rb'))
idx={a:i for i,(a,m,o) in enumerate(ins)}
def body(a,maxn=3000):
    i=idx[a]; out=[]; n=0
    # stop at first ret followed by int3/padding or next function prologue after a ret beyond all jump targets
    far=a
    while n<maxn:
        x=ins[i+n]; out.append(x)
        if x[1].startswith('j'):
            try:
                t=int(x[2],16)
                if t>far: far=t
            except: pass
        if x[1]=='ret' and x[0]>=far: break
        n+=1
    return out
def summary(a):
    b=body(a); calls=[x[2] for x in b if x[1]=='call']; consts=[x[2] for x in b if '0x' in x[2] and x[1] in('push','mov','movss','fld','comiss','cmp','fmul','mulss','addss')]
    return b,calls,consts
if __name__=='__main__':
    for a in sys.argv[1:]:
        b,c,k=summary(int(a,16)); print('==',a,len(b),'ins; calls:',c[:40]); 
