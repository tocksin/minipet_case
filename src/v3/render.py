#!/usr/bin/env python3
"""Z-buffer previews of STLs (orthographic).  usage: render.py out.png elev azim file[:color] ..."""
import sys, struct, numpy as np
from PIL import Image
import matplotlib.colors as mc

def load(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84 + n * 50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    return a['v'].reshape(-1, 3, 3).astype(float)

def view_matrix(elev, azim):
    e, a = np.radians(elev), np.radians(azim)
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])   # toward the viewer
    right = np.cross([0, 0, 1], d); right /= np.linalg.norm(right)
    up = np.cross(d, right)
    return np.array([right, up, d])

def render(out, elev, azim, items, W=1400, H=900, bg=(255, 255, 255), lims=None, labels=None):
    R = view_matrix(elev, azim)
    tris, cols = [], []
    for path, col in items:
        T = load(path) if isinstance(path, str) else path
        tris.append(T); cols.append(np.repeat(np.array(mc.to_rgb(col))[None], len(T), 0))
    T = np.vstack(tris); Cc = np.vstack(cols)
    P = T @ R.T
    lo = P.reshape(-1, 3).min(0); hi = P.reshape(-1, 3).max(0)
    s = 0.94 * min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1]))
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    X = (P[..., 0] - cx) * s + W / 2; Y = H / 2 - (P[..., 1] - cy) * s; Z = P[..., 2]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    Lw = R.T @ np.array([-0.35, 0.55, 0.75]); Lw /= np.linalg.norm(Lw)
    shade = 0.32 + 0.6 * np.abs(n @ Lw) + 0.08 * np.abs(n @ R[2])
    zb = np.full((H, W), -np.inf); img = np.zeros((H, W, 3)); img[:] = np.array(bg) / 255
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
        if not m.any(): continue
        zz = l0 * z[0] + l1 * z[1] + l2 * z[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        w = m & (zz > sub)
        sub[w] = zz[w]
        img[y0:y1 + 1, x0:x1 + 1][w] = Cc[i] * shade[i]
    # dark outline where depth jumps
    gz = np.zeros_like(zb); fin = np.isfinite(zb); zf = np.where(fin, zb, zb[fin].min() - 50 if fin.any() else 0)
    gz[1:-1, 1:-1] = np.maximum(np.abs(zf[2:, 1:-1] - zf[:-2, 1:-1]), np.abs(zf[1:-1, 2:] - zf[1:-1, :-2]))
    edge = gz > 2.5
    img[edge] *= 0.45
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if labels:
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(im)
        try:
            font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
        except Exception:
            font = ImageFont.load_default()
        for (p3, text, off) in labels:
            q = np.array(p3) @ R.T
            sx = (q[0] - cx) * s + W / 2; sy = H / 2 - (q[1] - cy) * s
            tx, ty = sx + off[0], sy + off[1]
            d.line([(sx, sy), (tx, ty)], fill=(40, 40, 40), width=2)
            bb = d.textbbox((tx, ty), text, font=font, anchor='mm')
            d.rectangle([bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4], fill=(255, 255, 255), outline=(40, 40, 40))
            d.text((tx, ty), text, fill=(20, 20, 20), font=font, anchor='mm')
    im.save(out)

if __name__ == '__main__':
    out, elev, azim = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    items = [(a.split(':')[0], a.split(':')[1] if ':' in a else '#c9b48a') for a in sys.argv[4:]]
    render(out, elev, azim, items)
