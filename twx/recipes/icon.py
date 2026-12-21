"""Inventory icon: renders a weapon model (.chv/.vdf) with its diffuse texture into a 256x256 DXT5 icon
(diagonal view, simple lighting, 3x supersampled)."""
import io, struct, math
import numpy as np
from PIL import Image
from ..dds import save_dxt5


def _props(d):
    out = {}

    def walk(p, end):
        while p < end:
            tag = d[p]
            size = struct.unpack_from('<I', d, p + 1)[0]
            cend = p + 1 + size
            if tag == 2:
                walk(p + 9, cend)
            elif tag == 1:
                nl = struct.unpack_from('<I', d, p + 6)[0]
                name = d[p + 10:p + 10 + nl].decode('latin1')
                out[name] = d[p + 10 + nl:cend]   # last one wins, as in the original tool
            p = cend
    walk(4, len(d))
    return out


def render_rgba(model, texture):
    ps = _props(model)
    nv = struct.unpack('<I', ps['NumVertexes'][:4])[0]
    vb = ps['Vertexes']
    stride = len(vb) // nv
    V = np.frombuffer(vb[:nv * stride], np.uint8).reshape(nv, stride)
    pos = V[:, 0:12].copy().view('<f4').reshape(nv, 3)
    off = stride - 24
    nrm = (V[:, off:off + 3].astype(np.float32) - 128) / 127
    uv = V[:, off + 8:off + 16].copy().view('<f4').reshape(nv, 2)
    F = np.frombuffer(ps['Faces'], '<u2')
    F = F[:len(F) // 3 * 3].reshape(-1, 3)
    tex = np.asarray(Image.open(io.BytesIO(texture)).convert('RGB')).astype(np.float32) / 255
    ext = pos.max(0) - pos.min(0)
    ax = np.argsort(ext)[::-1]
    P = pos - (pos.max(0) + pos.min(0)) / 2
    X, Y, Z = -P[:, ax[0]], P[:, ax[1]], P[:, ax[2]]
    N = np.stack([-nrm[:, ax[0]], nrm[:, ax[1]], nrm[:, ax[2]]], 1)
    S = 256; ss = 3; W = S * ss
    a = math.radians(-35); c, s = math.cos(a), math.sin(a)
    rx, ry = X * c - Y * s, X * s + Y * c
    rnx, rny = N[:, 0] * c - N[:, 1] * s, N[:, 0] * s + N[:, 1] * c
    sc = 0.88 * W / max(np.ptp(rx), np.ptp(ry))
    sx = (rx - (rx.max() + rx.min()) / 2) * sc + W / 2
    sy = W / 2 - (ry - (ry.max() + ry.min()) / 2) * sc
    img = np.zeros((W, W, 3), np.float32)
    zb = np.full((W, W), -1e9)
    al = np.zeros((W, W), np.float32)
    L = np.array([-0.4, 0.6, 0.7]); L /= np.linalg.norm(L)
    th, tw = tex.shape[:2]
    for tri in F:
        xs, ys = sx[tri], sy[tri]
        x0, x1 = int(max(0, xs.min())), int(min(W - 1, xs.max()) + 1)
        y0, y1 = int(max(0, ys.min())), int(min(W - 1, ys.max()) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
        w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
        w2 = 1 - w0 - w1
        m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not m.any():
            continue
        z = w0 * Z[tri[0]] + w1 * Z[tri[1]] + w2 * Z[tri[2]]
        sub = zb[y0:y1, x0:x1]
        m &= z > sub
        if not m.any():
            continue
        u = w0 * uv[tri[0], 0] + w1 * uv[tri[1], 0] + w2 * uv[tri[2], 0]
        v = w0 * uv[tri[0], 1] + w1 * uv[tri[1], 1] + w2 * uv[tri[2], 1]
        col = tex[((1 - np.mod(v, 1)) * th).astype(int).clip(0, th - 1), (np.mod(u, 1) * tw).astype(int).clip(0, tw - 1)]
        nn = np.stack([w0 * rnx[tri[0]] + w1 * rnx[tri[1]] + w2 * rnx[tri[2]],
                       w0 * rny[tri[0]] + w1 * rny[tri[1]] + w2 * rny[tri[2]],
                       w0 * N[tri[0], 2] + w1 * N[tri[1], 2] + w2 * N[tri[2], 2]], -1)
        nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-6
        sh = 0.6 + 0.9 * np.abs(nn @ L)
        sub[m] = z[m]
        img[y0:y1, x0:x1][m] = (col * sh[..., None])[m]
        al[y0:y1, x0:x1][m] = 1
    return Image.fromarray((np.dstack([img.clip(0, 1), al]) * 255).astype(np.uint8), 'RGBA').resize((S, S), Image.LANCZOS)


def render(model, texture):
    return save_dxt5(render_rgba(model, texture))
