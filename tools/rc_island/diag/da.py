import pickle,sys,bisect
ins=pickle.load(open(sys.argv[1],'rb')); A=[x[0] for x in ins]
s,e=int(sys.argv[2],16),int(sys.argv[3],16)
k=bisect.bisect_left(A,s)
while k<len(ins) and ins[k][0]<e:
    a,m,o=ins[k]
    if m!='int3': print(f'{a:#x}: {m} {o}')
    k+=1
