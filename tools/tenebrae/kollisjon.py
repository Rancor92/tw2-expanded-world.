import sys, os, struct, collections
sys.path[:0]=['/home/claude/tw2-expanded-world._','/home/claude/tw2-expanded-world._/tools/potff']
import lanfmt
K=lambda *x: os.path.join('/home/claude/tw2-expanded-world._/tools/potff/kilder',*x)
T=lambda *x: os.path.join('/home/claude/tw2-expanded-world._/tools/tenebrae/kilder',*x)
def linjer(f): return open(f,'rb').read().decode('latin1').replace('\r\n','\n').rstrip('\n').split('\n')
qm,qp,qt=linjer(K('TwoWorldsII_Update13.qtx')),linjer(K('TWII_DLC_SP1.qtx')),linjer(T('TWII_DLC_SP2.qtx'))
def ider(q): return {tuple(l.split()[:2]) for l in q if l.split()[:1] and l.split()[0] in ('QUEST','NPC','LOCATION','GUILD')}
print('typer i DLC2 qtx:',collections.Counter(l.split()[0] for l in qt if l.split()).most_common(12))
for nm,q in (('hoved',qm),('potff',qp)):
  k=sorted(ider(q)&ider(qt)); print('kollisjon DLC2 mot',nm,len(k),k[:30])
d=open(T('TWII_DLC_SP2.dat'),'rb').read(); print('dat',d[:4],struct.unpack_from('<II',d,4))
vm,im,hm=lanfmt.parse(open(K('TwoWorldsII_Update_lan.lan'),'rb').read()); vp,ip,hp=lanfmt.parse(open(K('TWII_DLC_SP1.lan'),'rb').read())
vt,it,ht=lanfmt.parse(open(T('TWII_DLC_SP2.lan'),'rb').read())
km=dict(im); km.update(ip); print('lan ver',vm,vp,vt,'DLC2 keys',len(it))
fel=[k for k,v in it if k in km]; ulik=[k for k,v in it if k in km and km[k]!=v]
print('felles',len(fel),'ulike',len(ulik),ulik[:15])
print('---')
for nm,q in (('hoved',qm),('potff',qp)):
  k=ider(q)&ider(qt); print(nm,collections.Counter(t for t,_ in k))
print('DLC2 antall', collections.Counter(l.split()[0] for l in qt if l.split() and l.split()[0] in ('QUEST','NPC','LOCATION','GUILD')))
import re
nk=[k for k,v in it]; print('lan-nøkkel-eksempler', nk[:5], nk[2000:2005], nk[-5:])
print('lan-mønstre', collections.Counter(re.sub(r'\d+','#',k) for k in nk).most_common(15))
print([l for l in qt if l.startswith('GUILD')])
print('\n'.join(qt[:40]))
