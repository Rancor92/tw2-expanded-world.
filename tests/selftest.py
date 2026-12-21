"""Checks that need no game files: every module imports, the data files are complete, the DDS and sound
encoders work, and the archive packer writes a readable archive."""
import io, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from twx import build, install, sources, wd, dds, exepatch
try:
    import tkinter  # noqa: F401  (always present on the Windows build machine)
    from twx import gui  # noqa: F401
except ImportError:
    print('(no tkinter here: window not checked)')
from twx.recipes import small
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
m = sources.load_manifest(D)
keys = set(m['files'])
used = set(build.VERBATIM.values()) | {k for _, k, *_ in build.MODELS} | {t for *_, t in build.ICONS}
missing = used - keys
assert not missing, missing
for n in ('exe_patch.bin', 'crit_patches.json', 'static/autoexecGameZZ_RCMusket.con'):
    assert os.path.getsize(os.path.join(D, n)) > 0, n
im = Image.fromarray((np.random.rand(64, 64, 4) * 255).astype(np.uint8), 'RGBA')
d = dds.save_dxt5(im)
assert Image.open(io.BytesIO(d)).size == (64, 64)
import soundfile as sf
b = io.BytesIO(); sf.write(b, np.sin(np.arange(44100) / 20).astype(np.float32) * 0.3, 44100, format='OGG', subtype='VORBIS')
assert len(small.pitched_ogg(b.getvalue(), 1.06)) > 100 and small.ogg_to_wav(b.getvalue())[:4] == b'RIFF'
t = os.path.join(tempfile.mkdtemp(), 'x.wd')
wd.pack([('A\\b.txt', b'hello' * 100)], t)
assert wd.Archive(t).read('a/B.txt') == b'hello' * 100
print('selftest ok:', len(keys), 'sources')
