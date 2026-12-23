"""Statiske kontroller av RC_SKONNERT_07 (test9zu_vegg.wd) mot RC_SKONNERT_06 (test9zv_skall.wd).
Tyngdepunkt/treghet: PhysX-basert ANTAKELSE (masse fordelt etter formvolum, lik tetthet). Synlig ripe/skrog maales fra
skrogmeshen (SHIP_01*) i kandidatoppsettet, gangflater ved straalesporing av trianglene.
usage: check_vegg.py <rc_ship_2a dir> <07 wd> <06 wd>"""
import sys, os, struct, hashlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
W, W07, W06 = sys.argv[1:4]
sys.argv = [sys.argv[0], W, '/tmp/_check_vegg_unused']
src = open(os.path.join(HERE, 'build_var.py')).read().split('def build_chv')[0]
src = src.replace("if os.path.exists(OUT): sys.exit('STOPP: finnes fra foer: ' + OUT)", "")
__file__ = os.path.join(HERE, 'build_var.py'); exec(src)
import phsfile
res = []
def check(n, ok, info=''): res.append(bool(ok)); print('%s %s %s' % ('PASS' if ok else 'FAIL', n, info))
def get(p, suf):
    a = wd.Archive(p); return a.read([x for x in a.names() if x.upper().endswith(suf)][0]), a.names()
phs7, names7 = get(W07, 'RC_SKONNERT_07.PHS'); chv7, _ = get(W07, 'RC_SKONNERT_07.CHV')
phs6, _ = get(W06, 'RC_SKONNERT_06.PHS'); chv6, _ = get(W06, 'RC_SKONNERT_06.CHV')
check('wd inneholder bare par + chv + phs for 07', sorted(n.upper() for n in names7) == sorted(['PARAMETERS\\ZZ_RCSKONNERTVEGG.PAR', 'MODELS\\EQ\\RC_SKONNERT_07\\RC_SKONNERT_07.CHV', 'MODELS\\EQ\\RC_SKONNERT_07\\RC_SKONNERT_07.PHS']))
check('.chv 07 byte-lik .chv 06', chv7 == chv6, 'sha %s' % hashlib.sha256(chv7).hexdigest()[:16])
p7, p6 = phsfile.read(phs7), phsfile.read(phs6)
check('.phs 07 round-trip byte-likt', phsfile.write(p7) == phs7, 'sha %s' % hashlib.sha256(phs7).hexdigest()[:16])
hdr = all(p7[k] == p6[k] for k in p6 if k != 'shapes')
check('.phs-hode (masse, demping, sleep, solver, aktoer, flytepunkter, ...) identisk med 06', hdr)
check('148 former', len(p7['shapes']) == 148 == len(p6['shapes']))
changed = [i for i, (a, b) in enumerate(zip(p7['shapes'], p6['shapes'])) if a != b]
check('bare formene #14, #16, #18, #24 er endret', changed == [14, 16, 18, 24], str(changed))
only_pos = all({k for k in p7['shapes'][i] if p7['shapes'][i][k] != p6['shapes'][i][k]} == {'pos'} for i in changed)
check('i de endrede formene er bare pos endret (rot, dims, felt uendret)', only_pos)
print('DIFF (lokal .phs-ramme = cfg - O):')
for i in changed:
    a, b = np.array(p6['shapes'][i]['pos']), np.array(p7['shapes'][i]['pos'])
    print('  #%d pos %s -> %s  (flytt %s, lengde %.3f)' % (i, np.round(a, 3).tolist(), np.round(b, 3).tolist(), np.round(b - a, 3).tolist(), np.linalg.norm(b - a)))
# tyngdepunkt / treghet
def body(m):
    V = np.array([8 * np.prod(s['dims']) for s in m['shapes']]); ms = m['mass'] * V / V.sum()
    C = np.array([s['pos'] for s in m['shapes']]); com = (ms[:, None] * C).sum(0) / m['mass']; I = np.zeros((3, 3))
    for s, mi in zip(m['shapes'], ms):
        R = np.array(s['rot']).reshape(3, 3); a, b, c = 2 * np.array(s['dims'])
        I += R.T @ (mi / 12 * np.diag([b * b + c * c, a * a + c * c, a * a + b * b])) @ R; d = np.array(s['pos']) - com
        I += mi * (d @ d * np.eye(3) - np.outer(d, d))
    return com, I
c6, I6 = body(p6); c7, I7 = body(p7); dI = 100 * (np.diag(I7) - np.diag(I6)) / np.diag(I6)
check('tyngdepunkt flyttet <= 0,6 mot 06 (ANTATT, PhysX)', np.linalg.norm(c7 - c6) <= 0.6, 'flytt %s = %.3f' % (np.round(c7 - c6, 3).tolist(), np.linalg.norm(c7 - c6)))
print('INFO treghet Ixx / Iyy / Izz endret %+.2f / %+.2f / %+.2f %% mot 06 (Iyy = rulling om lengdeaksen)' % tuple(dI))
# synlig skrog
meshes, _ = build_meshes(lambda r: r[3].upper().startswith('SHIPS\\SHIP_01\\'))
T = []; HV = []
for m in meshes:
    V = np.frombuffer(m['V'], np.uint8).reshape(m['n'], 52)[:, :12].copy().view(np.float32).reshape(-1, 3).astype(float) @ AM + O
    nf = struct.unpack('<i', m['nf'][:4])[0]; T.append(V[np.frombuffer(m['faces'], np.uint16)[:nf * 3].reshape(-1, 3)]); HV.append(V)
T = np.vstack(T); HV = np.vstack(HV)
def vis_tops(x, y):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; v0 = b - a; v1 = c - a; p = np.array([x, y])
    d = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]; ok = np.abs(d) > 1e-9; w = p - a[:, :2]
    u = (w[:, 0] * v1[:, 1] - w[:, 1] * v1[:, 0]) / np.where(ok, d, 1); v = (v0[:, 0] * w[:, 1] - v0[:, 1] * w[:, 0]) / np.where(ok, d, 1)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1); z = a[:, 2] + u * v0[:, 2] + v * v1[:, 2]
    n = np.cross(v0, v1); nz = n[:, 2] / (np.linalg.norm(n, axis=1) + 1e-12)
    return np.sort(z[hit & (np.abs(nz) > 0.7)])
def band(y): return (8, 17) if y > -90 else (21, 30) if y > -154 else (32, 38)
def boxes(m, idx): return [(np.array(m['shapes'][i]['pos']), np.array(m['shapes'][i]['rot']).reshape(3, 3), np.array(m['shapes'][i]['dims'])) for i in idx]
def intrusion(m, ys):
    bx = boxes(m, [14, 16, 18, 24]); hits = 0; worst = 0
    for y in ys:
        lo, hi = band(y)
        for side in (-1, 1):
            S = HV[(np.abs(HV[:, 1] - y) < 1.5) & (HV[:, 2] > lo + 3) & (HV[:, 2] < hi + 10) & (HV[:, 0] * side > 20)]
            if not len(S): continue
            inner = np.abs(S[:, 0]).min()                       # synlig ripes innerkant
            for ax in np.arange(20, inner, 0.5):
                x = side * ax; vt = vis_tops(x, y); vt = vt[(vt >= lo) & (vt <= hi)]
                for zf in vt:
                    for dz in (1, 4, 8):
                        p = np.array([x, y, zf + dz]) - O
                        for c, R, e in bx:
                            if np.all(np.abs((p - c) @ R.T) <= e):
                                hits += 1; worst = max(worst, inner - ax)
    return hits, worst
z1 = list(range(-85, -39, 2)); z2 = list(range(-170, -149, 2))
for lab, ys in (('sone 1 (rekka ved kanonen, y -85..-40)', z1), ('sone 2 (akterdekket ved rekka, y -170..-150)', z2)):
    h6, w6 = intrusion(p6, ys); h7, w7 = intrusion(p7, ys)
    print('INFO %s: 06 har %d proevepunkter i vegg (dypest %.1f fra ripa)' % (lab, h6, w6))
    check('ingen veggflate over gangflaten innenfor synlig ripe, %s' % lab, h7 == 0, '07: %d punkter' % h7)
# utstikk utenfor synlig skrog
print('UTSTIKK utenfor synlig skrogside (veggens ytterflate minus synlig ytterkant, maalt i snitt med 4 enheters steg):')
for k in (14, 16, 18, 24):
    for lab, m in (('06', p6), ('07', p7)):
        c, R, e = boxes(m, [k])[0]; side = np.sign(c[0] + O[0]); worst = -99; at = None
        for y in np.arange(-200, 150, 4):
            for z in np.arange(-10, 46, 2):
                g = np.array([[side * ax, y, z] for ax in np.arange(20, 70, 0.25)]) - O
                ins = np.all(np.abs((g - c) @ R.T) <= e, axis=1)
                if not ins.any(): continue
                bx = np.abs(g[ins][:, 0] + O[0]).max()
                S = HV[(np.abs(HV[:, 1] - y) < 2) & (np.abs(HV[:, 2] - z) < 2) & (HV[:, 0] * side > 0)]
                if not len(S): continue
                out = bx - np.abs(S[:, 0]).max()
                if out > worst: worst, at = out, (int(y), int(z))
        print('  #%d %s: maks %.1f enheter utenfor synlig skrog (ved cfg y,z %s)' % (k, lab, worst, at))
print('RESULTAT', 'ALLE PASS' if all(res) else 'FEIL', '%d/%d' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
