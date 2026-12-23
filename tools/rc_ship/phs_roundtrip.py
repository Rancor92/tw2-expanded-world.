"""Step 0 stop check: write(read(f)) must equal f byte for byte for every TW2 .phs the reader accepts.
usage: phs_roundtrip.py <folder with TW2 Physx models> [report.txt]
Reports: exact round trips, files the reader refuses (with the reason), which fields are raw (not interpreted),
and for EQ_BOAT_01.phs every field."""
import glob, os, sys, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phsfile

root = sys.argv[1]
files = sorted(glob.glob(os.path.join(root, '**', '*.phs'), recursive=True), key=str.lower)
ok, bad_rt, refused = [], [], collections.Counter()
refused_files = collections.defaultdict(list)
trailers, tails, flags = collections.Counter(), collections.Counter(), collections.Counter()
for f in files:
    d = open(f, 'rb').read()
    try:
        m = phsfile.read(d)
    except Exception as e:
        reason = str(e).split(' at ')[0]
        reason = 'version not 2.5' if reason.startswith('version') else reason
        refused[reason] += 1; refused_files[reason].append(os.path.relpath(f, root)); continue
    w = phsfile.write(m)
    if w == d:
        ok.append(f)
        trailers[hashlib.sha256(m['trailer_fixed']).hexdigest()[:12]] += 1
        tails[m['tail'].hex() if len(m['tail']) <= 8 else '%d bytes' % len(m['tail'])] += 1
        flags[(m['flag_a'], m['flag_b'], m['flag_c'])] += 1
    else:
        bad_rt.append((f, phsfile.first_diff(w, d)))

print('files: %d   exact round trip: %d   written but different: %d   refused by reader: %d' % (
    len(files), len(ok), len(bad_rt), sum(refused.values())))
for f, i in bad_rt:
    print('  DIFFERENT', os.path.relpath(f, root), 'first difference at 0x%x' % i)
print('refused (not single-actor v2.5 in this layout):')
for k, v in refused.most_common():
    print('  %3d  %s   e.g. %s' % (v, k, ', '.join(refused_files[k][:3])))
print('raw blocks in the exact files: trailer_fixed variants', dict(trailers), '; tail', dict(tails),
      '; flag_a/b/c', dict(flags))

boat = [f for f in ok if os.path.basename(f).upper() == 'EQ_BOAT_01.PHS']
for f in boat:
    d = open(f, 'rb').read(); m = phsfile.read(d)
    print('\nEQ_BOAT_01.phs  %d bytes  sha256 %s  round trip %s' % (len(d), hashlib.sha256(d).hexdigest()[:16],
          'BYTE-EXACT' if phsfile.write(m) == d else 'DIFFERENT'))
    for k in ('version', 'a', 'b', 'name', 'c', 'id', 'pos', 'rot', 'body', 'mass', 'flag_a', 'sleep_lin', 'sleep_ang',
              'damp_lin', 'damp_ang', 'solver', 'flag_b', 'flag_c'):
        v = m[k]
        v = v.hex(' ') if isinstance(v, bytes) and k == 'id' else v
        print('  %-10s %s' % (k, v if not isinstance(v, tuple) else tuple(round(x, 4) for x in v)))
    for i, s in enumerate(m['shapes']):
        print('  shape %2d @0x%03x type %d pos %s dims %s group %d flags %d' % (
            i, s['off'], s['type'], tuple(round(x, 3) for x in s['pos']), tuple(round(x, 3) for x in s['dims']),
            s['group'], s['flags']))
    print('  trailer_fixed (raw, 0x49 B):', m['trailer_fixed'].hex(' '))
    for i, p in enumerate(m['points']):
        print('  buoyancy point %d: pos %s weight %.3g' % (i, tuple(round(x, 3) for x in p['pos']), p['weight']))
    print('  tail (raw):', m['tail'].hex(' '))

    # edit test: the writer must also produce a readable file after changes (shape and point lists change length)
    import copy
    m2 = copy.deepcopy(m)
    m2['mass'] = 1234.5
    m2['shapes'].append(dict(type=2, pos=(1.0, 2.0, 3.0), rot=m['shapes'][0]['rot'], one=1.0, z1=0, flags=0, group=3,
                             minus_one=-1.0, z3=0, dims=(4.5, 60.0)))
    m2['points'].append(dict(pos=(0.0, -30.0, -4.274), rot=m['points'][0]['rot'], weight=1.0))
    d2 = phsfile.write(m2); r2 = phsfile.read(d2)
    good = (r2['mass'] == 1234.5 and len(r2['shapes']) == 20 and r2['shapes'][-1]['dims'] == (4.5, 60.0)
            and len(r2['points']) == 3 and all(abs(a - b) < 1e-5 for a, b in zip(r2['points'][-1]['pos'], (0.0, -30.0, -4.274)))
            and r2['trailer_fixed'] == m['trailer_fixed'] and r2['tail'] == m['tail']
            and len(d2) == len(d) + 76 + 8 + 52)
    print('  edit test (mass, +1 capsule, +1 buoyancy point, read back):', 'OK' if good else 'FAILED', '(%d bytes)' % len(d2))
