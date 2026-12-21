"""The mod's sound bank SOUNDDATA\\RCMusket.idx / .idx.asncdat / .idx.database (TW2 BDXF format), made from
Raven's Cry's own sounds. The game picks one of a cue's files at random each time it plays.

  MUSKET_SHOT  RC SHOT_PISTOL_1..6, each also pitched down and up (x0.94 / x1.06): 18 variants.
               NOT RC's SHOT_MUSKET sounds: the mod author finds them worse.
  PISTOL_SHOT  the same 18 files (flintlocks, Dueling Pistols; own cue so the pistols can get other sounds later)
  MUSKET_LOAD  RC KNOK_LOAD_MUSKET_1..7
  MUSKET_CRIT  RC SHOT_CANNONS_1..12
Cue headers (28 bytes: volume / distance settings) as TW2's own BOW_SHOT cue, the load cue quieter.
"""
from .. import sndbank
from .small import pitched_ogg

HDR_SHOT = bytes.fromhex('01000000000000000000000004000000f2a7123e020000002db2cd3f')
HDR_LOAD = bytes.fromhex('010000000000000000000000040000006320793c020000004e62503f')
HDR_CRIT = bytes.fromhex('01000000000000000000000004000000f2a7123e020000003f357e40')
PITCH = [('', None), ('_LO', 0.94), ('_HI', 1.06)]


def make(get, log=lambda *a: None):
    """get(key) returns a source file (sources.json key). Returns {file name: bytes}."""
    oggs, cues = {}, []
    shots = []
    for k in range(1, 7):
        blob = get('rcsnd.SHOT_PISTOL_%d' % k)
        for suf, rate in PITCH:
            name = 'MUSKET_SHOT\\MUSKET_SHOT_%d%s.OGG' % (k, suf)
            oggs[name] = blob if rate is None else pitched_ogg(blob, rate)
            shots.append(name)
        log('  shot sound %d/6' % k)
    cues.append(('MUSKET_SHOT', HDR_SHOT, shots))
    cues.append(('PISTOL_SHOT', HDR_SHOT, list(shots)))
    for cue, hdr, src, n in (('MUSKET_LOAD', HDR_LOAD, 'KNOK_LOAD_MUSKET', 7), ('MUSKET_CRIT', HDR_CRIT, 'SHOT_CANNONS', 12)):
        names = []
        for k in range(1, n + 1):
            name = '%s\\%s_%d.OGG' % (cue, cue, k)
            oggs[name] = get('rcsnd.%s_%d' % (src, k))
            names.append(name)
        cues.append((cue, hdr, names))
    return sndbank.write_bank('RCMusket', cues, oggs)
