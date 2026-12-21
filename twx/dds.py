"""DXT5 (BC3) .dds writer with a full mipmap chain, using Pillow's block encoder for each level."""
import io, struct
from PIL import Image


def _level(im):
    b = io.BytesIO()
    im.save(b, format='DDS', pixel_format='DXT5')
    d = b.getvalue()
    hdr_size = 128 + (20 if d[84:88] == b'DX10' else 0)
    return d[hdr_size:]


def save_dxt5(im, mipmaps=True):
    im = im.convert('RGBA')
    w, h = im.size
    levels = [im]
    if mipmaps:
        while min(levels[-1].size) > 1:
            lw, lh = levels[-1].size
            levels.append(levels[-1].resize((max(1, lw // 2), max(1, lh // 2)), Image.LANCZOS))
    data = b''.join(_level(l) for l in levels)
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x80000 | (0x20000 if mipmaps else 0)
    caps = 0x1000 | ((0x8 | 0x400000) if mipmaps else 0)
    linear = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 16
    hdr = struct.pack('<4sIIIIIII', b'DDS ', 124, flags, h, w, linear, 0, len(levels))
    hdr += b'\0' * 44
    hdr += struct.pack('<II4sIIIII', 32, 0x4, b'DXT5', 0, 0, 0, 0, 0)
    hdr += struct.pack('<IIIII', caps, 0, 0, 0, 0)
    assert len(hdr) == 128
    return hdr + data
