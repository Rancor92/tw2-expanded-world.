import pickle,bisect,sys
ins=pickle.load(open(sys.argv[1],'rb')); A=[x[0] for x in ins]
k=bisect.bisect_left(A,int(sys.argv[2],16)); n=0; mx=int(sys.argv[3]) if len(sys.argv)>3 else 5000
while n<mx:
    a,m,o=ins[k]; k+=1
    if m=='int3' and n>5: break
    print(f'{a:#x}: {m} {o}'); n+=1
