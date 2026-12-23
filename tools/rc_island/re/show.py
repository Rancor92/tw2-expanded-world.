import struct,sys
def show(trace,lnd,a,b,maxlines=80):
    d=open(lnd,'rb').read(); k=0
    for l in open(trace):
        p,n,c=l.split(); p=int(p,16); n=int(n)
        if a<=p<b:
            k+=1
            if k>maxlines: print('   ...'); break
            v=d[p:p+abs(n)]
            s=''
            if n==4:
                iv=struct.unpack('<i',v)[0]; fv=struct.unpack('<f',v)[0]
                s='%d'%iv + ('  f=%.4g'%fv if 1e-4<abs(fv)<1e7 else '')
            elif n==2: s='%d'%struct.unpack('<h',v)[0]
            elif n==1: s='%d'%v[0]
            elif all(32<=x<127 for x in v): s=v.decode()
            print('%06x %6d %s  %-26s %s'%(p,n,c,v[:13].hex(),s))
if __name__=='__main__':
    show(sys.argv[1],sys.argv[2],int(sys.argv[3],16),int(sys.argv[4],16),int(sys.argv[5]) if len(sys.argv)>5 else 80)
