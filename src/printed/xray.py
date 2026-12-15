#!/usr/bin/env python3
"""Assembled views with a semi-transparent case, so the boards and fasteners show through."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render, gen_case as g, exploded
from PIL import Image, ImageDraw, ImageFont
import matplotlib.colors as mc

def raster(T, X, Y, Z, W, H, cb):
    for i in range(len(T)):
        x, y, z = X[i], Y[i], Z[i]
        x0, x1 = int(max(0, np.floor(x.min()))), int(min(W - 1, np.ceil(x.max())))
        y0, y1 = int(max(0, np.floor(y.min()))), int(min(H - 1, np.ceil(y.max())))
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-9: continue
        l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
        l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if m.any():
            cb(i, y0, y1, x0, x1, m, l0 * z[0] + l1 * z[1] + l2 * z[2])

def xray(out, elev, azim, opaque, clear, W=1200, H=850, alpha=0.28):
    R = render.view_matrix(elev, azim)
    allT = np.vstack([t for t, c in opaque + clear])
    P = allT @ R.T
    lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    s = 0.92 * min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1])); cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    Lw = R.T @ np.array([-0.35, 0.55, 0.75]); Lw /= np.linalg.norm(Lw)
    def prep(items):
        T = np.vstack([t for t, c in items]); C = np.vstack([np.repeat(np.array(mc.to_rgb(c))[None], len(t), 0) for t, c in items])
        Pp = T @ R.T
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        sh = 0.32 + 0.6 * np.abs(n @ Lw) + 0.08 * np.abs(n @ R[2])
        return T, (Pp[..., 0] - cx) * s + W / 2, H / 2 - (Pp[..., 1] - cy) * s, Pp[..., 2], C * sh[:, None]
    # opaque pass
    zb = np.full((H, W), -np.inf); img = np.ones((H, W, 3))
    T, X, Y, Z, C = prep(opaque)
    def cb_o(i, y0, y1, x0, x1, m, zz):
        sub = zb[y0:y1 + 1, x0:x1 + 1]; w = m & (zz > sub); sub[w] = zz[w]; img[y0:y1 + 1, x0:x1 + 1][w] = C[i]
    raster(T, X, Y, Z, W, H, cb_o)
    gz = np.zeros_like(zb); fin = np.isfinite(zb); zf = np.where(fin, zb, zb[fin].min() - 50)
    gz[1:-1, 1:-1] = np.maximum(np.abs(zf[2:, 1:-1] - zf[:-2, 1:-1]), np.abs(zf[1:-1, 2:] - zf[1:-1, :-2]))
    img[gz > 2.5] *= 0.5
    # transparent pass: count the layers in front of the opaque surface, average their colour
    cnt = np.zeros((H, W)); acc = np.zeros((H, W, 3)); front = np.full((H, W), -np.inf)
    T, X, Y, Z, C = prep(clear)
    def cb_t(i, y0, y1, x0, x1, m, zz):
        w = m & (zz > zb[y0:y1 + 1, x0:x1 + 1])
        cnt[y0:y1 + 1, x0:x1 + 1][w] += 1
        acc[y0:y1 + 1, x0:x1 + 1][w] += C[i]
        f = front[y0:y1 + 1, x0:x1 + 1]; v = m & (zz > f); f[v] = zz[v]
    raster(T, X, Y, Z, W, H, cb_t)
    k = cnt > 0
    keep = (1 - alpha) ** cnt[..., None]
    mean = np.where(k[..., None], acc / np.maximum(cnt, 1)[..., None], 0)
    img = img * keep + mean * (1 - keep)
    # outline the case silhouette and creases
    ff = np.where(np.isfinite(front), front, front[np.isfinite(front)].min() - 50)
    ge = np.zeros_like(ff)
    ge[1:-1, 1:-1] = np.maximum(np.abs(ff[2:, 1:-1] - ff[:-2, 1:-1]), np.abs(ff[1:-1, 2:] - ff[1:-1, :-2]))
    img[ge > 2.5] *= 0.55
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out)

if __name__ == '__main__':
    tri = exploded.tri
    top = tri(g.top_shell()); base = tri(g.base())
    kb = render.load('stl/_boards_keyboard.stl'); mp = render.load('stl/_boards_minipet.stl')
    fast = tri(g.union([p for v in exploded.fasteners(0.0).values() for p in v]))
    opaque = [(kb, '#2b2b2b'), (mp, '#2e7d32'), (fast, '#5b6670')]
    clear = [(top, '#c9a86a'), (base, '#7b5e3c')]
    views = [('Front left', 28, -118), ('Rear right', 30, 62), ('Top', 88, -90), ('Right side', 4, 0)]
    tiles = []
    for nm, e, a in views:
        f = f'prev/xray_{nm.replace(" ", "_").lower()}.png'
        xray(f, e, a, opaque, clear); tiles.append((nm, Image.open(f)))
    W, H = tiles[0][1].size
    sheet = Image.new('RGB', (2 * W, 2 * H + 60), 'white'); d = ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    except Exception: font = ImageFont.load_default()
    for i, (nm, im) in enumerate(tiles):
        x, y = (i % 2) * W, (i // 2) * (H + 30)
        sheet.paste(im, (x, y + 30)); d.text((x + 20, y + 2), nm, fill=(30, 30, 30), font=font)
    sheet.save(sys.argv[1] if len(sys.argv) > 1 else 'prev/xray_views.png')
    print('ok')
