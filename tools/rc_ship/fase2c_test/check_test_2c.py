"""Fase 2c: completeness / self-consistency of the test package (only what is new; earlier checks are not repeated).
usage: check_test_2c.py <pkg out dir> <base lnd> <installed Mods dir (staged copy)> <tw2 Graphics toc bin>"""
import sys, os, json, struct, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'fase2a')); sys.path.insert(0, '/home/claude/twx')
import tw2lnd, assemble_2a as asm, make_manifest_2a as mm
from twx import wd; from twx.tree import load
OUT, BASE, MODS, GTOC = sys.argv[1:5]
J = json.load(open(os.path.join(OUT, 'pakke_2c.json')))
res = []
def chk(ok, msg): res.append(ok); print(('OK    ' if ok else 'AVVIK ') + msg)
pkg = {}
for w in J['wds']:
    a = wd.Archive(os.path.join(OUT, w['wd'])); names = a.names()
    for n in names: pkg[n.lower()] = (w['wd'], a.read(n))
    chk(sorted(names) == sorted(w['files']), '%s leses tilbake: %d filer' % (w['wd'], len(names)))
chk(len(pkg) == sum(len(w['files']) for w in J['wds']), 'ingen fil i to wd-er i pakken')
# sector
base = open(BASE, 'rb').read(); B = tw2lnd.parse(base); P = tw2lnd.parse(pkg['levels\\mod\\map_rc_37_b02.lnd'][1])
chk(P['pre'] == B['pre'] and P['mid'] == B['mid'] and P['state'] == B['state'], 'sektor: alt foer og mellom typeliste/objekter er byte-likt med oeyas aktive sektor')
chk(P['types'][:len(B['types'])] == B['types'], 'sektor: oeyas %d typer uendret, %d nye lagt til bakerst' % (len(B['types']), len(P['types']) - len(B['types'])))
chk(P['recs'][:len(B['recs'])] == B['recs'] and len(P['recs']) - len(B['recs']) == 83, 'sektor: oeyas %d objekter byte-like, 83 nye' % len(B['recs']))
ids = [struct.unpack_from('<I', r, 96)[0] for r in P['recs']]; chk(len(set(ids)) == len(ids), 'objekt-id-er unike')
T = [t.decode('latin1') for t in P['types']]
new = P['recs'][len(B['recs']):]
meshes = {T[struct.unpack_from('<I', r, 4)[0]] for r in new}
chk(all(('models\\' + m).lower() in pkg for m in meshes), 'alle %d modeller de nye objektene viser til finnes i pakken' % len(meshes))
gt = {e[0].lower() for e in mm.read_dir(open(GTOC, 'rb').read())[0]}
need = set()
for m in meshes:
    def walk(items):
        for x in items:
            if x[0] == 'N': walk(x[2])
            elif x[2].startswith(b'TexS'):
                n = x[3].split(b'\0')[0].decode('latin1')
                if n: need.add(n.lower())
    walk(load(pkg[('models\\' + m).lower()][1])[1])
miss = [n for n in need if 'textures\\' + n not in pkg and 'textures\\' + n not in gt]
chk(not miss, 'alle %d teksturnavn finnes i pakken (%d) eller i TW2 Graphics.wd (%s)' % (len(need), sum('textures\\' + n in pkg for n in need), [n for n in need if 'textures\\' + n not in pkg]) + (' MANGLER %s' % miss if miss else ''))
# geometry: world bounds from the records == assembly bounds + ship position
pts = []
for r in new:
    m = T[struct.unpack_from('<I', r, 4)[0]]; M = np.array(struct.unpack_from('<16f', r, 11)).reshape(4, 4); s = struct.unpack_from('<f', r, 83)[0]
    p = asm.points_from_bytes(pkg[('models\\' + m).lower()][1]) if hasattr(asm, 'points_from_bytes') else None
    if p is None:
        tmp = '/tmp/_c2c.vdf'; open(tmp, 'wb').write(pkg[('models\\' + m).lower()][1]); p = asm.points(tmp)
    a = asm.A(p) * s
    pts.append(a @ M[:3, :3] + M[3, :3])
W = np.vstack(pts); A2 = json.load(open(os.path.join(HERE, '..', 'fase2a', 'assemble_2a_level1.json')))
lo = np.array(A2['all_min']) + J['ship_pos']; hi = np.array(A2['all_max']) + J['ship_pos']
chk(np.allclose(W.min(0), lo, atol=0.15) and np.allclose(W.max(0), hi, atol=0.15), 'verdensutstrekning fra objektpostene = den kontrollerte sammensettingen + skipets posisjon (%s .. %s)' % (W.min(0).round(1).tolist(), W.max(0).round(1).tolist()))
# installed mods: what this package overrides (later in sort order)
inst = {}
for p in ['ZZ_RCIsland_2.wd', 'ZZ_RCIsland_3.wd', 'ZZ_RCIsland_4.wd', 'ZZ_RCIsland_5.wd', 'ZZ_RCIsland_6.wd', 'ZZ_RCIsland_7_PHXFIX_test.wd', 'ZZ_RCIsland_test.wd', 'ZZ_RCIsland_test2.wd', 'ZZ_RCIsland_test3.wd', 'ZZ_RCIsland_test5_crabs.wd', 'ZZ_RCMusket.wd']:
    a = wd.Archive(os.path.join(MODS, p))
    for n in a.names(): inst[n.lower()] = (p, a)
ov = [n for n in pkg if n in inst]
diff = [n for n in ov if inst[n][1].read(next(x for x in inst[n][1].names() if x.lower() == n)) != pkg[n][1]]
chk(diff == ['levels\\mod\\map_rc_37_b02.lnd'], 'overstyrer installerte mods: %d stier, bare sektoren er ulik (de %d andre er byte-like teksturer)' % (len(ov), len(ov) - len(diff)))
chk(all(w['wd'].lower() > 'zz_rcisland_test5_crabs.wd' for w in J['wds']), 'alle pakke-wd-ene sorterer etter ZZ_RCIsland_test5_crabs.wd')
print('\nAVVIK: %d' % (len(res) - sum(res)))
