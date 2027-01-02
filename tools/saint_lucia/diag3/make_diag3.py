"""sl3-diagnose: hvorfor blir Saint Lucia (gruppe 30) ikke registrert?
ZZ_EWDiag_1.wd:
  Levels\\Map_13_A01.lnd + Levels\\MipMaps\\Map_13_a01@0..3.dds  = World Merges Map_15_A01 med kartbilder (et nivå som virker i WM)
  Levels\\MipMaps\\Map_30_A01@0..3.dds                           = de samme kartbildene som plassholder for Saint Lucia
ZZ_EWStLucia_1.wd tilbake til sl1 (flagg 1, uten Map_13_A01). Config som sl2 (Map = 0 13 2 2).
  13 og 30 virker  -> kartbildene manglet
  bare 13 virker   -> sektorfila vår er feil
  ingen virker     -> registreringen/configen
"""
import sys, os
sys.path.insert(0, '/home/claude/tw2-expanded-world._'); from twx import wd
wd._TAB = open('/home/claude/wdkey.bin', 'rb').read()
W = '/home/claude/wm/x_EVEL_RESSOURC/Levels/'
files = [('Levels\\Map_13_A01.lnd', open(W + 'Map_15_A01.lnd', 'rb').read())]
for i in range(4):
    d = open(W + 'MipMaps/Map_15_a01@%d.dds' % i, 'rb').read()
    files += [('Levels\\MipMaps\\Map_13_a01@%d.dds' % i, d), ('Levels\\MipMaps\\Map_30_A01@%d.dds' % i, d)]
out = sys.argv[1]; wd.pack(files, out)
a = wd.Archive(out); assert sorted(a.names()) == sorted(n for n, _ in files) and all(a.read(n) == b for n, b in files)
print(out, len(files), os.path.getsize(out))
