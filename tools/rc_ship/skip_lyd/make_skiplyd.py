"""RCMusket\\skiplyd.bin: RCs skipslyder som PCM 16 bit mono 22050 Hz, til mikseren i fiende.c.
Format: 'SKLY', antall, antall * (gruppe, startbyte, bytes, rate), PCM.  usage: make_skiplyd.py <mappe med lyd\\CUE\\*.OGG> <ut>"""
import sys, os, glob, struct, subprocess, numpy as np
SRC, OUT = sys.argv[1:3]; SR = 22050
# gruppe: (cue, antall, maks sekunder, mål-RMS, løkke)
G = [('SHIP_KEEL_WATER_2_LOOP', 1, 22, .11, 1), ('SHIP_KEEL_WATER', 1, 20, .12, 1), ('SAILS_FLAP_LOOP', 1, 18, .08, 1), ('WIND_MOD_SOFT', 1, 14, .08, 1), ('SHIP_FLAMES_LOOP', 1, 14, .12, 1),
     ('SHIP_CREAK', 14, 6, .09, 0), ('SMALL_SIDE_SPLASH', 8, 2.5, .10, 0), ('MEDIUM_SIDE_SPLASH', 8, 3.5, .12, 0), ('LARGE_SIDE_SPLASH', 6, 4, .14, 0), ('SAILS_FLAP', 8, 3, .10, 0),
     ('SAILS_MOUNT', 4, 2.5, .10, 0), ('SAILS_UNMOUNT', 4, 2, .10, 0), ('STERRIN_WHEEL', 4, 1.2, .08, 0), ('MISSILE_WOOD_HIT', 8, 2.7, .16, 0), ('MAST_BRAKE_FALL', 3, 5.5, .14, 0), ('SHIP_COLLISION_SHIP', 6, 2, .20, 0)]
def les(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, '<i2').astype(np.float64) / 32768
recs, pcm = [], bytearray()
for g, (cue, n, mx, rms, lk) in enumerate(G):
    fs = sorted(glob.glob(os.path.join(SRC, 'lyd', cue, '*')))[:n]; assert fs, cue
    for f in fs:
        x = les(f)
        if lk:
            m = int(mx * SR); k = SR
            if len(x) > m + k:                                   # kortes ned: 1 s kryssfade så løkka ikke klikker
                t = np.linspace(0, 1, k); y = x[:m].copy(); y[:k] = y[:k] * np.sqrt(t) + x[m:m + k] * np.sqrt(1 - t); x = y
        else:
            x = x[:int(mx * SR)].copy(); k = min(len(x) // 4, int(.25 * SR)); x[-k:] *= np.linspace(1, 0, k); x[:60] *= np.linspace(0, 1, 60)
        env = np.sqrt(np.convolve(x ** 2, np.ones(2205) / 2205, 'same')); a = env[env > env.max() * .2]     # nivå av den hørbare delen
        x = x * rms / max(np.sqrt((a ** 2).mean()), 1e-4); pk = np.abs(x).max(); x = x * min(1, .95 / pk)
        b = np.round(x * 32767).astype('<i2').tobytes(); recs.append((g, len(pcm), len(b), SR)); pcm += b
h = b'SKLY' + struct.pack('<I', len(recs)); base = 8 + 16 * len(recs)
open(OUT, 'wb').write(h + b''.join(struct.pack('<4I', g, base + o, n, r) for g, o, n, r in recs) + pcm)
print(len(recs), 'lyder', len(G), 'grupper', round((base + len(pcm)) / 1e6, 1), 'MB')
