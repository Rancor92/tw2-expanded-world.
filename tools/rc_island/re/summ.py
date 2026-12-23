import sys
rows=[l.split() for l in open(sys.argv[1])]
rows=[(int(a,16),int(b),int(c,16)) for a,b,c in rows]
# compress: group consecutive reads into runs by repeating caller pattern
out=[]; i=0
while i<len(rows):
    p,n,c=rows[i]
    j=i
    tot=0
    while j<len(rows) and rows[j][2]==c and rows[j][1]==n: tot+=rows[j][1]; j+=1
    out.append((p,c,n,j-i,tot)); i=j
for p,c,n,k,t in out:
    print('%08x %08x  %6d x%-5d = %d'%(p,c,n,k,t))
