"""RCMusket\\skiplyd.bin: Raven's Cry's ship sounds as 16-bit mono PCM at 22050 Hz for the exe's own mixer (fiende.c).
Format: 'SKLY', count, count * (group, start byte, bytes, rate), PCM. Same groups, lengths and levels as
tools/rc_ship/skip_lyd/make_skiplyd.py (which used ffmpeg); here decoded with soundfile and resampled with scipy."""
import struct
import numpy as np
from .small import _decode, resample

SR = 22050
# group: (cue, max seconds, target RMS, loop, source keys in data/sources.json, in the order of the original bank)
GROUPS = [
 [
  "SHIP_KEEL_WATER_2_LOOP",
  22,
  0.11,
  1,
  [
   "rcsnd.skip.SHIP_KEEL_WATER_2_LOOP"
  ]
 ],
 [
  "SHIP_KEEL_WATER",
  20,
  0.12,
  1,
  [
   "rcsnd.skip.SHIP_KEEL_WATER"
  ]
 ],
 [
  "SAILS_FLAP_LOOP",
  18,
  0.08,
  1,
  [
   "rcsnd.skip.SAILS_FLAP_LOOP"
  ]
 ],
 [
  "WIND_MOD_SOFT",
  14,
  0.08,
  1,
  [
   "rcsnd.skip.WIND_MOD_SOFT_1"
  ]
 ],
 [
  "SHIP_FLAMES_LOOP",
  14,
  0.12,
  1,
  [
   "rcsnd.skip.SHIP_FLAMES_LOOP"
  ]
 ],
 [
  "SHIP_CREAK",
  6,
  0.09,
  0,
  [
   "rcsnd.skip.SHIP_CREAK_1",
   "rcsnd.skip.SHIP_CREAK_10",
   "rcsnd.skip.SHIP_CREAK_11",
   "rcsnd.skip.SHIP_CREAK_12",
   "rcsnd.skip.SHIP_CREAK_13",
   "rcsnd.skip.SHIP_CREAK_14",
   "rcsnd.skip.SHIP_CREAK_15",
   "rcsnd.skip.SHIP_CREAK_16",
   "rcsnd.skip.SHIP_CREAK_17",
   "rcsnd.skip.SHIP_CREAK_18",
   "rcsnd.skip.SHIP_CREAK_19",
   "rcsnd.skip.SHIP_CREAK_2",
   "rcsnd.skip.SHIP_CREAK_20",
   "rcsnd.skip.SHIP_CREAK_21"
  ]
 ],
 [
  "SMALL_SIDE_SPLASH",
  2.5,
  0.1,
  0,
  [
   "rcsnd.skip.SMALL_SIDE_SPLASH_1",
   "rcsnd.skip.SMALL_SIDE_SPLASH_10",
   "rcsnd.skip.SMALL_SIDE_SPLASH_11",
   "rcsnd.skip.SMALL_SIDE_SPLASH_12",
   "rcsnd.skip.SMALL_SIDE_SPLASH_13",
   "rcsnd.skip.SMALL_SIDE_SPLASH_14",
   "rcsnd.skip.SMALL_SIDE_SPLASH_15",
   "rcsnd.skip.SMALL_SIDE_SPLASH_16"
  ]
 ],
 [
  "MEDIUM_SIDE_SPLASH",
  3.5,
  0.12,
  0,
  [
   "rcsnd.skip.MEDIUM_SIDE_SPLASH_1",
   "rcsnd.skip.MEDIUM_SIDE_SPLASH_10",
   "rcsnd.skip.MEDIUM_SIDE_SPLASH_11",
   "rcsnd.skip.MEDIUM_SIDE_SPLASH_12",
   "rcsnd.skip.MEDIUM_SIDE_SPLASH_13",
   "rcsnd.skip.MEDIUM_SIDE_SPLASH_14",
   "rcsnd.skip.MEDIUM_SIDE_SPLASH_2",
   "rcsnd.skip.MEDIUM_SIDE_SPLASH_3"
  ]
 ],
 [
  "LARGE_SIDE_SPLASH",
  4,
  0.14,
  0,
  [
   "rcsnd.skip.LARGE_SIDE_SPLASH_1",
   "rcsnd.skip.LARGE_SIDE_SPLASH_2",
   "rcsnd.skip.LARGE_SIDE_SPLASH_3",
   "rcsnd.skip.LARGE_SIDE_SPLASH_4",
   "rcsnd.skip.LARGE_SIDE_SPLASH_5",
   "rcsnd.skip.LARGE_SIDE_SPLASH_6"
  ]
 ],
 [
  "SAILS_FLAP",
  3,
  0.1,
  0,
  [
   "rcsnd.skip.SAILS_FLAP_1",
   "rcsnd.skip.SAILS_FLAP_10",
   "rcsnd.skip.SAILS_FLAP_11",
   "rcsnd.skip.SAILS_FLAP_12",
   "rcsnd.skip.SAILS_FLAP_13",
   "rcsnd.skip.SAILS_FLAP_14",
   "rcsnd.skip.SAILS_FLAP_15",
   "rcsnd.skip.SAILS_FLAP_16"
  ]
 ],
 [
  "SAILS_MOUNT",
  2.5,
  0.1,
  0,
  [
   "rcsnd.skip.SAILS_MOUNT_1",
   "rcsnd.skip.SAILS_MOUNT_2",
   "rcsnd.skip.SAILS_MOUNT_3",
   "rcsnd.skip.SAILS_MOUNT_4"
  ]
 ],
 [
  "SAILS_UNMOUNT",
  2,
  0.1,
  0,
  [
   "rcsnd.skip.SAILS_UNMOUNT_1",
   "rcsnd.skip.SAILS_UNMOUNT_2",
   "rcsnd.skip.SAILS_UNMOUNT_3",
   "rcsnd.skip.SAILS_UNMOUNT_4"
  ]
 ],
 [
  "STERRIN_WHEEL",
  1.2,
  0.08,
  0,
  [
   "rcsnd.skip.STERRIN_WHEEL_15",
   "rcsnd.skip.STERRIN_WHEEL_16",
   "rcsnd.skip.STERRIN_WHEEL_17",
   "rcsnd.skip.STERRIN_WHEEL_18"
  ]
 ],
 [
  "MISSILE_WOOD_HIT",
  2.7,
  0.16,
  0,
  [
   "rcsnd.skip.MISSILE_WOOD_HIT_",
   "rcsnd.skip.MISSILE_WOOD_HIT_1",
   "rcsnd.skip.MISSILE_WOOD_HIT_10",
   "rcsnd.skip.MISSILE_WOOD_HIT_11",
   "rcsnd.skip.MISSILE_WOOD_HIT_12",
   "rcsnd.skip.MISSILE_WOOD_HIT_13",
   "rcsnd.skip.MISSILE_WOOD_HIT_14",
   "rcsnd.skip.MISSILE_WOOD_HIT_15"
  ]
 ],
 [
  "MAST_BRAKE_FALL",
  5.5,
  0.14,
  0,
  [
   "rcsnd.skip.MAST_BRAKE_FALL_1",
   "rcsnd.skip.MAST_BRAKE_FALL_2",
   "rcsnd.skip.MAST_BRAKE_FALL_3"
  ]
 ],
 [
  "SHIP_COLLISION_SHIP",
  2,
  0.2,
  0,
  [
   "rcsnd.skip.SHIP_COLLISION_SHIP_1",
   "rcsnd.skip.SHIP_COLLISION_SHIP_10",
   "rcsnd.skip.SHIP_COLLISION_SHIP_11",
   "rcsnd.skip.SHIP_COLLISION_SHIP_12",
   "rcsnd.skip.SHIP_COLLISION_SHIP_13",
   "rcsnd.skip.SHIP_COLLISION_SHIP_14"
  ]
 ]
]


def make(get):
    recs, pcm = [], bytearray()
    for g, (cue, mx, rms, lk, keys) in enumerate(GROUPS):
        for key in keys:
            x, sr = _decode(get(key))
            x = x.mean(1).astype(np.float64)
            if sr != SR:
                x = resample(x, sr, SR)
            if lk:
                m = int(mx * SR); k = SR
                if len(x) > m + k:                       # shortened with a 1 s crossfade so the loop does not click
                    t = np.linspace(0, 1, k); y = x[:m].copy(); y[:k] = y[:k] * np.sqrt(t) + x[m:m + k] * np.sqrt(1 - t); x = y
            else:
                x = x[:int(mx * SR)].copy(); k = min(len(x) // 4, int(.25 * SR)); x[-k:] *= np.linspace(1, 0, k); x[:60] *= np.linspace(0, 1, 60)
            env = np.sqrt(np.convolve(x ** 2, np.ones(2205) / 2205, 'same')); a = env[env > env.max() * .2]
            x = x * rms / max(np.sqrt((a ** 2).mean()), 1e-4); pk = np.abs(x).max(); x = x * min(1, .95 / pk)
            b = np.round(x * 32767).astype('<i2').tobytes(); recs.append((g, len(pcm), len(b), SR)); pcm += b
    base = 8 + 16 * len(recs)
    return b'SKLY' + struct.pack('<I', len(recs)) + b''.join(struct.pack('<4I', g, base + o, n, r) for g, o, n, r in recs) + bytes(pcm)
