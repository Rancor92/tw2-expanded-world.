"""laste1 (Rancor 31.12 00.45: «kan du bytte ut loading screen bilde?»): ZZ_EWLoading_1.wd.
Spillet leter etter Textures\\Interface\\Bkg\\BkgSlideShow<0..49>.<bmp|tga|jpg|dds> (0x4a1d40, løkke til 0x32) og hopper over numre som mangler.
Alle 50 numre fylles med samme bilde, så ingen av spillets egne blir igjen. Format som BkgMainMenu.dds: 1280x720 DXT1 (headeren kopieres derfra).
Usikkert om dette er lasteskjermen (CSlideShowDialog, interface.ShowSlideShow); laste1 er testen."""
import sys, os, io
sys.path[:0] = [os.path.join(os.path.dirname(__file__), '..', '..')]
from twx import wd
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
mal = wd.Archive('/home/claude/icons/graphics_utdrag-rc/graphics_utdrag.wd').read('Textures\\Interface\\Bkg\\BkgMainMenu.dds')
im = Image.open(os.path.join(here, 'expanded_world_loading.png')).convert('RGB').resize((1280, 720), Image.LANCZOS)
b = io.BytesIO(); im.save(b, format='DDS', pixel_format='DXT1'); d = b.getvalue()
assert len(d) == len(mal) and d[84:88] == mal[84:88] == b'DXT1' and d[12:20] == mal[12:20]
dds = mal[:128] + d[128:]
wd.pack([('Textures\\Interface\\Bkg\\BkgSlideShow%d.dds' % i, dds) for i in range(50)], out)
print('ok', out, os.path.getsize(out))
