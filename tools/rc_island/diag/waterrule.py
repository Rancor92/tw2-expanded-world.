import numpy as np, struct
def grids(f, ho, wo, lvl_off):
    d=open(f,'rb').read()
    H=np.frombuffer(d[ho:ho+524288],'<u2').reshape(512,512).astype(float); z=(H-4096)*0.15625
    W=np.frombuffer(d[wo:wo+32768],'<u2').reshape(128,128)
    lvl=(struct.unpack_from('<H',d,lvl_off)[0]-0x1000)*0.15625
    return d,z,W,lvl
def cellstats(z):
    b=z.reshape(128,4,128,4); return b.min((1,3)), b.max((1,3))
if __name__=='__main__':
    for name,f,ho,wo,lo in [('A01','/home/claude/lv/x/Levels/Map_7_A01.lnd',0x7bc2,0x883d6,0x903e2+8),
                            ('E07','/home/claude/lvl/tw_1_E07.lnd',0x3a1,0x80bb5,0x88bc1+8),
                            ('RCbase','/home/claude/ab/base.lnd',0x3a1,0x80bb5,0x88bc1+8)]:
        d,z,W,lvl=grids(f,ho,wo,lo); mn,mx=cellstats(z); wet=W!=0xffff
        print(f'{name}: water level from record = {lvl:.4f}; water cells {wet.sum()}, none {(~wet).sum()}')
        for rule,dry in [('cellmin>level',mn>lvl),('cellmax>level',mx>lvl)]:
            print(f'   rule {rule:14s}: predicts dry {dry.sum():5d}; agrees with file in {(dry==~wet).mean()*100:5.1f}% '
                  f'(file wet but rule dry {(dry&wet).sum()}, file dry but rule wet {(~dry&~wet).sum()})')
