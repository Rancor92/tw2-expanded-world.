"""DEKK-mesh for RC-skonnerten: én kokt PhysX 2.8.3-trianglemesh i .phs-lokal ramme (cfg - O), som bare blokkerer
spilleren der det faktisk står noe: gangflater, skrog og ekte dekksprops. Tau, rigg, seil, vanter, flagg og lamper
tas ikke med, så de aldri blir usynlige vegger.

  mesh  (forenklet med målt avvik): skrog SHIP_01, dekksdeler SHIP_01_1-6, galionsfigur, luker, nederste del av mastene
  skall (konveks hylle per forekomst): tønner, kasser, hauger, kanoner, gangspill, pumpe, mastefot, anker, ankerholder,
        nagleskinner (RACK), røstjern (SHROUD_SHELF), rattstativ og rattet (ikke rattlinene)
  ute   : BOWSPRIT, MAST_02_B, TOP, SQSAIL, SAIL, SHROUD, LINES, STAY, FLAG, LAMP, ROPE, rattets ster_lina/RopeB_skn

usage: build_dekkmesh.py <rc_ship_2a-mappe> <ut-mappe>   (ut-mappa må være ny)
Skriver dekk_mesh.bin (kokte bytes), dekk_mesh_raw.npz (V,F,kilde), dekk_mesh_rapport.json."""
import sys, os, json, hashlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'rc_island', 'physx', 'py'))
import meshkilde as mk
from scipy.spatial import ConvexHull, cKDTree
import fast_simplification

W, OUT = sys.argv[1:3]
if os.path.exists(OUT): sys.exit('STOPP: finnes fra før: ' + OUT)
MAST_TOPP = 75.0          # cfg z: mastene tas med opp til denne høyden (dekk ~ z 9-43, helten ~ 20 høy)
MESH = ('SHIP_01', 'GALION_01', 'HATCH_01', 'HATCH_03', 'MAST_01_A', 'MAST_02_A')
SKALL = ('BARREL_', 'CRATE_', 'PILE_', 'CANNON_', 'CABSTAN_', 'PUMP_', 'MAST_HOLDER_', 'ANCHOR_', 'RACK_', 'SHROUD_SHELF_', 'WHEEL_')
UTE_NODER = ('ster_lina', 'RopeB_skn')
MAKS_SKALLFLATER = 32   # hvert konvekse skall forenkles til høyst så mange flater
TOL_SKALL = 2.5         # største tillatte utstikk for et konvekst skall utenfor den synlige propen
MIN_KOMP = 1.0          # komponenter mindre enn dette (diagonal) tas ikke med: for små til å stoppe helten
FORENKLE = {'GALION_01': 0.85, 'MAST_01_A': 0.8, 'MAST_02_A': 0.8}   # andel trekanter som fjernes


def klasse(del_, node):
    if node in UTE_NODER: return 'ute'
    if del_.startswith('MAST_02_B'): return 'ute'
    if del_.startswith(MESH): return 'mesh'
    if del_.startswith(SKALL): return 'skall'
    return 'ute'


def sveis(V, F, eps=1e-3):
    k = np.round(V / eps).astype(np.int64)
    _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    F2 = inv.reshape(-1)[F]
    F2 = F2[(F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 0] != F2[:, 2])]
    return V[first], F2


def komponenter(V, F):
    """sammenhengende deler (felles hjørner) som egne (V,F)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]
    g = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V), len(V)))
    nk, lab = connected_components(g, directed=False)
    fl = lab[F[:, 0]]
    for k in range(nk):
        Fk = F[fl == k]
        if len(Fk) == 0: continue
        used = np.unique(Fk); remap = -np.ones(len(V), np.int64); remap[used] = np.arange(len(used))
        yield V[used], remap[Fk]


def forenklet_skall(P, Fh, maks=MAKS_SKALLFLATER):
    """konvekst skall med høyst MAKS flater: skallet av et utvalg av hjørnene (lengst-unna-utvalg), som alltid
    ligger innenfor det fulle skallet"""
    if len(Fh) <= maks: return (P, Fh.copy())
    H = P[np.unique(Fh)]; n = maks // 2 + 2
    valgt = [int(np.argmax(np.linalg.norm(H - H.mean(0), axis=1)))]; d = np.linalg.norm(H - H[valgt[0]], axis=1)
    while len(valgt) < min(n, len(H)):
        k = int(np.argmax(d)); valgt.append(k); d = np.minimum(d, np.linalg.norm(H - H[k], axis=1))
    Q = H[valgt]
    try: return (Q, ConvexHull(Q).simplices.copy())
    except Exception: return (P, Fh.copy())


def konveks_oppdeling(V, F, mål, tol=None, dybde=0):
    """enkel konveks oppdeling: konveks hylle av trekantene; stikker den mer enn TOL utenfor den synlige flaten,
    deles trekantene i to langs lengste akse (median av tyngdepunktene) og hver halvdel behandles likt"""
    tol = TOL_SKALL if tol is None else tol
    used = np.unique(F); P = V[used]
    if len(P) < 3 or (dybde == 0 and np.linalg.norm(P.max(0) - P.min(0)) < MIN_KOMP): return []
    try: h = ConvexHull(P)
    except Exception:                                   # flat/degenerert bit (f.eks. en planke): bruk trekantene som de er
        remap = -np.ones(len(V), np.int64); remap[used] = np.arange(len(used))
        return [(P, remap[F])]
    S = forenklet_skall(P, h.simplices)
    over = float(mål.query(prøver(S[0], S[1], per=4))[0].max())
    if over <= tol or dybde >= 16 or len(F) < 2: return [S]
    c = V[F].mean(1); ax = int(np.argmax(np.ptp(P, 0))); m = np.median(c[:, ax])
    venstre = c[:, ax] <= m
    if venstre.all() or (~venstre).all(): return [S]
    return konveks_oppdeling(V, F[venstre], mål, tol, dybde + 1) + konveks_oppdeling(V, F[~venstre], mål, tol, dybde + 1)


def normaler(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def prøver(V, F, per=4, seed=1):
    """punkter jevnt fordelt over flatene (minst hjørner + tyngdepunkt)"""
    rng = np.random.default_rng(seed)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    pts = [a, b, c, (a + b + c) / 3]
    for _ in range(per):
        u, v = rng.random((2, len(F), 1)); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
        pts.append(a + u * (b - a) + v * (c - a))
    return np.vstack(pts)


def flate_avstand(P, V, F):
    """omtrentlig avstand fra punktene P til flaten (V,F): tett prøvetaking av flaten + nærmeste nabo"""
    S = prøver(V, F, per=24)
    return cKDTree(S).query(P)[0]


def nedstråler(V, F, xs, ys, med_indeks=False):
    """høyeste treff for loddrette stråler ned i (xs,ys); nan der ingenting treffes. Rutenett-binning i xy."""
    T = V[F]; lo = T[:, :, :2].min(1); hi = T[:, :, :2].max(1)
    cell = 4.0; gx = np.floor(lo / cell).astype(int); gX = np.floor(hi / cell).astype(int)
    bins = {}
    for i in range(len(F)):
        for a in range(gx[i, 0], gX[i, 0] + 1):
            for b in range(gx[i, 1], gX[i, 1] + 1): bins.setdefault((a, b), []).append(i)
    out = np.full(len(xs), np.nan); idx = -np.ones(len(xs), np.int64)
    for j, (x, y) in enumerate(zip(xs, ys)):
        ids = bins.get((int(np.floor(x / cell)), int(np.floor(y / cell))))
        if not ids: continue
        t = T[ids]; a, b, c = t[:, 0], t[:, 1], t[:, 2]
        d1 = (b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])
        d2 = (c[:, 0] - b[:, 0]) * (y - b[:, 1]) - (c[:, 1] - b[:, 1]) * (x - b[:, 0])
        d3 = (a[:, 0] - c[:, 0]) * (y - c[:, 1]) - (a[:, 1] - c[:, 1]) * (x - c[:, 0])
        inn = ((d1 >= 0) & (d2 >= 0) & (d3 >= 0)) | ((d1 <= 0) & (d2 <= 0) & (d3 <= 0))
        if not inn.any(): continue
        a, b, c = a[inn], b[inn], c[inn]
        n = np.cross(b - a, c - a); ok = np.abs(n[:, 2]) > 1e-9
        if not ok.any(): continue
        z = a[ok, 2] - (n[ok, 0] * (x - a[ok, 0]) + n[ok, 1] * (y - a[ok, 1])) / n[ok, 2]
        k = int(np.argmax(z)); out[j] = z[k]; idx[j] = np.asarray(ids)[inn][ok][k]
    return (out, idx) if med_indeks else out


# ---- samle deler --------------------------------------------------------------------------------------------
synlig_med, synlig_ute, deler = [], [], []
for del_, node, V, F, rid in mk.parts(W):
    k = klasse(del_, node)
    (synlig_ute if k == 'ute' else synlig_med).append((del_, node, V, F, rid))
    deler.append((del_, node, k, len(F)))

# retning: hvilken vei peker RC-trianglenes normaler i .phs-lokal ramme? (dekket skal ha |nz| ~ 1)
hV = np.vstack([V for d, n, V, F, _ in synlig_med if d.startswith('SHIP_01')])
off = 0; hF = []
for d, n, V, F, _ in synlig_med:
    if d.startswith('SHIP_01'): hF.append(F + off); off += len(V)
hF = np.vstack(hF); nn = normaler(hV, hF)
gx, gy = np.meshgrid(np.arange(-40, 40.01, 2.0) - mk.O[0], np.arange(-190, 140.01, 2.0) - mk.O[1])
_, ti = nedstråler(hV, hF, gx.ravel(), gy.ravel(), med_indeks=True); ti = ti[ti >= 0]
dekk_opp = float(np.mean(np.sign(nn[ti, 2])))             # topp-flatene sett ovenfra: +1 = normal opp (utover)
UTOVER = 1.0 if dekk_opp >= 0 else -1.0

Vs, Fs, kilde = [], [], []; off = 0; rapport_deler = []; avvik = {}
def legg(V, F, navn):
    global off
    Vs.append(V); Fs.append(F + off); kilde.extend([navn] * len(F)); off += len(V)

grupper = {}
for d, n, V, F, rid in synlig_med:
    k = klasse(d, n)
    nøkkel = (d, n, k) if k == 'mesh' else (d, rid, k)
    grupper.setdefault(nøkkel, []).append((V, F))
for nøkkel, lst in grupper.items():
    if nøkkel[2] == 'skall' and len(lst) > 1:          # slå sammen nodene i én forekomst
        o = 0; Vv = []; Ff = []
        for v, f in lst: Vv.append(v); Ff.append(f + o); o += len(v)
        grupper[nøkkel] = [(np.vstack(Vv), np.vstack(Ff))]
inst = 0
for (d, n, k), lst in grupper.items():
    for V, F in lst:
        inst += 1
        V, F = sveis(V, F)
        if k == 'mesh':
            if d.startswith('MAST_0'):
                hold = ((V[F] + mk.O)[:, :, 2] <= MAST_TOPP).all(1); F = F[hold]
                if len(F) == 0: continue
            orig_V, orig_F = V, F
            r = FORENKLE.get(d)
            if r and len(F) > 200:
                V2, F2 = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=r)
                V, F = V2.astype(np.float64), F2.astype(np.int64)
                avv = flate_avstand(prøver(orig_V, orig_F, per=2), V, F)
                avvik.setdefault(d, []).append(float(np.percentile(avv, 99.9)))
            legg(V, F, d + '|' + n)
            rapport_deler.append((d, n, 'mesh', len(orig_F), len(F)))
        else:
            nh_tot = 0; mål = cKDTree(prøver(V, F, per=8)); verst = 0.0
            for Vc, Fc in konveks_oppdeling(V, F, mål):
                used = np.unique(Fc); remap = -np.ones(len(Vc), np.int64); remap[used] = np.arange(len(used))
                Vc, Fc = Vc[used], remap[Fc]
                nh = normaler(Vc, Fc); cen = Vc.mean(0)
                ut = np.einsum('ij,ij->i', nh, Vc[Fc].mean(1) - cen)
                snu = (np.sign(ut) != UTOVER); Fc[snu] = Fc[snu][:, [0, 2, 1]]      # samme vindingskonvensjon som RC-flatene
                legg(Vc, Fc, d + '|' + n + '|skall')
                verst = max(verst, float(mål.query(prøver(Vc, Fc, per=6))[0].max()))
                nh_tot += len(Fc)
            avvik.setdefault(d + ' (skall)', []).append(verst)
            Fh = np.zeros((nh_tot, 3))
            rapport_deler.append((d, n, 'skall', len(F), len(Fh)))

V = np.vstack(Vs); F = np.vstack(Fs); kilde = np.array(kilde)
kq = np.round(V / 1e-3).astype(np.int64)
_, first, inv = np.unique(kq, axis=0, return_index=True, return_inverse=True)
V = V[first]; Fw = inv.reshape(-1)[F]
areal = np.linalg.norm(np.cross(V[Fw[:, 1]] - V[Fw[:, 0]], V[Fw[:, 2]] - V[Fw[:, 0]]), axis=1)
ok = areal > 1e-6; Fw = Fw[ok]; kilde = kilde[ok]
_, ui = np.unique(np.sort(Fw, 1), axis=0, return_index=True); ui = np.sort(ui); Fw = Fw[ui]; kilde = kilde[ui]
# sveis kan fjerne degenererte trekanter; hold kilde i takt
keep_src = None
assert len(V) < 65535, 'for mange hjørner for 16-bits indekser: %d' % len(V)

# ---- kontroller ---------------------------------------------------------------------------------------------
def samlet(lst):
    Vv = []; Ff = []; o = 0; nav = []
    for d, n, v, f, _ in lst: Vv.append(v); Ff.append(f + o); o += len(v); nav += [klasse(d, n)] * len(f)
    samlet.nav = np.array(nav)
    return np.vstack(Vv), np.vstack(Ff)

# (1) gangflater: overalt der helten kan stå (toppen av synlig skip uten rigg), skal kollisjonen ligge på samme høyde
VS, FS = samlet(synlig_med)
hold = ((VS[FS] + mk.O)[:, :, 2] <= MAST_TOPP).all(1); FSk = FS[hold]; navk = samlet.nav[hold]
xs, ys = np.meshgrid(np.arange(-45, 45.01, 1.0) - mk.O[0], np.arange(-200, 150.01, 1.0) - mk.O[1])
xs, ys = xs.ravel(), ys.ravel()
z_syn, i_syn = nedstråler(VS, FSk, xs, ys, med_indeks=True); z_kol, i_kol = nedstråler(V, Fw, xs, ys, med_indeks=True)
treff = ~np.isnan(z_syn)
bom = treff & np.isnan(z_kol)
begge = treff & ~np.isnan(z_kol)
dz = np.abs(z_kol - z_syn)[begge]
typ = np.where(i_syn >= 0, navk[np.maximum(i_syn, 0)], '')
def dzstat(m):
    d = (z_kol - z_syn)[begge & m]
    return dict(stråler=int(len(d)), median=float(np.median(np.abs(d))) if len(d) else 0.0, p99=float(np.percentile(np.abs(d), 99)) if len(d) else 0.0,
                over_1=int((np.abs(d) > 1).sum()), høyere_enn_synlig_over_1=int((d > 1).sum()), lavere_enn_synlig_over_1=int((d < -1).sum()))
# (2) tau/rigg: ingen kollisjonsflate der bare utelatte deler står (kollisjonsprøver langt fra all synlig medtatt geometri)
P = prøver(V, Fw, per=3)
d_med = cKDTree(prøver(VS, FS, per=6)).query(P)[0]
# (3) ingen utelatt del er med i meshen
utelatt_med = sorted({k.split('|')[0] for k in kilde if klasse(k.split('|')[0], k.split('|')[1]) == 'ute'})

print('mesh: hjørner %d trekanter %d' % (len(V), len(Fw)), flush=True)
if os.environ.get('BARE_TELL'):          # rask kontroll uten koking
    cooked = b''
else:
    from nxcook import Cooker
    kokk = Cooker(); _kall = kokk._call
    kokk._call = lambda fn, args, ecx=0, limit=0: _kall(fn, args, ecx, limit=20_000_000_000)   # stor mesh: høyere instruksjonsgrense
    cooked = kokk.cook(V.astype('<f4'), Fw.astype(np.int64))
os.makedirs(OUT)
open(os.path.join(OUT, 'dekk_mesh.bin'), 'wb').write(cooked)
np.savez_compressed(os.path.join(OUT, 'dekk_mesh_raw.npz'), V=V, F=Fw)
rap = dict(
    hjørner=int(len(V)), trekanter=int(len(Fw)), kokt_bytes=len(cooked), kokt_sha256=hashlib.sha256(cooked).hexdigest(),
    dekk_normal_opp=dekk_opp, skall_vinding_utover=UTOVER, mast_topp_cfg_z=MAST_TOPP,
    deler=[dict(del_=d, node=n, type=k, trekanter=t) for d, n, k, t in deler],
    bygget=[dict(del_=d, node=n, type=k, før=a, etter=b) for d, n, k, a, b in rapport_deler],
    forenkling_avvik_p999={k: max(v) for k, v in avvik.items() if '(skall)' not in k},
    skall_maks_utstikk={k: max(v) for k, v in avvik.items() if '(skall)' in k},
    gangflate=dict(stråler=int(treff.sum()), uten_kollisjon=int(bom.sum()), dz_median=float(np.median(dz)),
                   dz_p99=float(np.percentile(dz, 99)), dz_maks=float(dz.max()),
                   over_1=int((dz > 1.0).sum()), bom_eksempler=[[float(x + mk.O[0]), float(y + mk.O[1])] for x, y in zip(xs[bom][:10], ys[bom][:10])]),
    gangflate_skrog_dekk_avvik_kilder=dict(__import__('collections').Counter(kilde[i_kol[begge & (typ == 'mesh') & ((z_kol - z_syn) > 1)]]).most_common(12)),
    gangflate_skrog_dekk=dzstat(typ == 'mesh'),
    skall_over_aapent_dekk_maks_sideavstand_til_prop=float(cKDTree(prøver(VS, FS[samlet.nav == 'skall'], per=4)[:, :2]).query(np.c_[xs, ys][begge & (typ == 'mesh') & ((z_kol - z_syn) > 1)])[0].max()), gangflate_props=dzstat(typ == 'skall'),
    rigg=dict(kollisjonsprøver=int(len(P)), maks_avstand_til_medtatt_synlig=float(d_med.max()), over_3=int((d_med > 3).sum())),
    utelatte_deler_i_mesh=utelatt_med)
json.dump(rap, open(os.path.join(OUT, 'dekk_mesh_rapport.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in rap.items() if k not in ('deler', 'bygget')}, indent=1, ensure_ascii=False))
