"""Separate test archive: exactly the candidate .phx files (34), nothing else. Checks every file is placed by
an object on the island, then packs, reads back and compares byte for byte."""
import sys, os, hashlib
sys.path.insert(0,'/home/claude/twx'); sys.path.insert(0,'/home/claude/diag')
from twx import wd
import objdiff, scalecheck
wd._TAB=open('/home/claude/wdkey.bin','rb').read()
OUT='/home/claude/ab/ZZ_RCIsland_7_PHXFIX_test.wd'
man=[l.rstrip('\n').split('\t') for l in open('/home/claude/ab/phx_candidate/MANIFEST.txt')]
names={m[2].lower():m for m in man}
# which placed objects resolve to which candidate (same resolver logic as 0x5c3a00: scaled name, then plain)
users={k:[] for k in names}
for c,m,F in objdiff.objects('/tmp/t14.lnd','/tmp/tr_t14.txt'):
    if not c.startswith('MID'): continue
    sc=F[22][4]; base='models\\'+m[:-4].lower()
    cands=([f'{base}@{int(round(sc*100))//100}.{int(round(sc*100))%100:02d}.phx'] if abs(sc-1)>1e-4 else [])+[base+'.phx']
    for k in cands:
        if k in names: users[k].append((m.split('\\')[-1],round(sc,2))); break
        if k in scalecheck.TW2 or k in scalecheck.OURS: break
unused=[names[k][2] for k,v in users.items() if not v]
print('files with no placed object using them:',unused)
files=[(m[2],open(os.path.join('/home/claude/ab/phx_candidate',*m[2].split('\\')),'rb').read()) for m in man]
for n,d in files: assert hashlib.sha256(d).hexdigest()==names[n.lower()][0]
wd.pack(files,OUT)
a=wd.Archive(OUT); got=a.names()
print('archive',OUT,os.path.getsize(OUT),'bytes, sha256',hashlib.sha256(open(OUT,'rb').read()).hexdigest())
print('entries',len(got),'expected',len(files),'same set:',sorted(got)==sorted(n for n,_ in files))
print('all bytes identical after read-back:',all(a.read(n)==d for n,d in files))
print('non-.phx entries:',[n for n in got if not n.lower().endswith('.phx')])
for k,v in sorted(users.items()): print('  %-58s used by %s'%(names[k][2],sorted(set(v))))
