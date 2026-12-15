"""Fit clean letter outlines to the keycap legends in the owner's keyboard photo.
Each letter is a small parametric shape; parameters are found by maximising overlap (IoU)
with the thresholded photo.  Output: letters.json (all sizes relative to cap height)."""
import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageFont
from scipy.optimize import minimize
from scipy import ndimage as ndi
SRC = sys.argv[1]
K = 10
im = Image.open(SRC).convert('L')
CROPS = {'M': (950, 368, 1030, 432), 'N': (845, 368, 912, 432), 'I': (990, 146, 1046, 210),
         'P': (1208, 146, 1278, 210), 'E': (420, 146, 492, 210), 'T': (646, 146, 716, 210)}

def mask_of(box):
    c = im.crop(box)
    big = np.asarray(c.resize((c.width * K, c.height * K), Image.BICUBIC)).astype(float)
    bg, fg = np.percentile(big, 20), np.percentile(big, 99.5)
    m = big > (bg + fg) / 2
    lab, n = ndi.label(m)
    if n > 1:                                   # keep the blob nearest the crop centre (the legend itself)
        cy, cx = m.shape[0] / 2, m.shape[1] / 2
        best = min(range(1, n + 1), key=lambda i: np.hypot(*(np.array(ndi.center_of_mass(lab == i)) - (cy, cx))) - 0.002 * (lab == i).sum())
        m = lab == best
    return m, c

# ---- shapes: return a list of ('poly', pts) / ('rrect', x0, y0, x1, y1, r, fill) in units of cap height, y up
def S_I(sw): return [('poly', [(0, 0), (sw, 0), (sw, 1), (0, 1)])], sw
def S_T(w, sw, tb): return [('poly', [(0, 1 - tb), (w, 1 - tb), (w, 1), (0, 1)]), ('poly', [((w - sw) / 2, 0), ((w + sw) / 2, 0), ((w + sw) / 2, 1), ((w - sw) / 2, 1)])], w
def S_E(w, sw, tb, wm, ym, tm):
    return [('poly', [(0, 0), (sw, 0), (sw, 1), (0, 1)]), ('poly', [(0, 1 - tb), (w, 1 - tb), (w, 1), (0, 1)]),
            ('poly', [(0, 0), (w, 0), (w, tb), (0, tb)]), ('poly', [(0, ym - tm / 2), (wm, ym - tm / 2), (wm, ym + tm / 2), (0, ym + tm / 2)])], w
def S_N(w, sw, dl, dt):
    return [('poly', [(0, 0), (sw, 0), (sw, 1), (0, 1)]), ('poly', [(w - sw, 0), (w, 0), (w, 1), (w - sw, 1)]),
            ('poly', [(dl, 1), (dl + dt, 1), (w - dl, 0), (w - dl - dt, 0)])], w
def S_M(w, sw, dl, dt, vb):
    c = w / 2; ya = 1 - (c - dl - dt) / (c - vb / 2 - dl)
    return [('poly', [(0, 0), (sw, 0), (sw, 1), (0, 1)]), ('poly', [(w - sw, 0), (w, 0), (w, 1), (w - sw, 1)]),
            ('poly', [(dl, 1), (dl + dt, 1), (c, ya), (w - dl - dt, 1), (w - dl, 1), (c + vb / 2, 0), (c - vb / 2, 0)])], w
def S_P(w, sw, yb, tb, tr, ro, ri):
    return [('poly', [(0, 0), (sw, 0), (sw, 1), (0, 1)]),
            ('rrect', 0, yb, w, 1, ro, 1), ('rrect', sw, yb + tb, w - tr, 1 - tb, ri, 0)], w
SHAPES = {'I': (S_I, [0.18]), 'T': (S_T, [1.2, 0.18, 0.17]), 'E': (S_E, [1.1, 0.18, 0.17, 1.0, 0.5, 0.17]),
          'N': (S_N, [1.1, 0.18, 0.02, 0.26]), 'M': (S_M, [1.6, 0.18, 0.10, 0.23, 0.10]),
          'P': (S_P, [1.2, 0.18, 0.42, 0.17, 0.2, 0.25, 0.1])}

def raster(items, x0, ytop, H, shape):
    img = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(img)
    X = lambda u: (x0 + u * H) * K; Y = lambda v: (ytop + (1 - v) * H) * K
    for it in items:
        if it[0] == 'poly':
            d.polygon([(X(u), Y(v)) for u, v in it[1]], fill=255)
        else:                                   # rounded on the right-hand corners only
            _, a, b, c, e, r, fill = it
            x_a, x_c, y_top, y_bot = X(a), X(c), Y(e), Y(b)
            if x_c - x_a < 2 or y_bot - y_top < 2: continue
            rr = max(0.0, min(r * H * K, (x_c - x_a) / 2 - 1, (y_bot - y_top) / 2 - 1))
            col = 255 if fill else 0
            d.rounded_rectangle([x_a, y_top, x_c, y_bot], radius=rr, fill=col)
            d.rectangle([x_a, y_top, x_a + rr + 1, y_bot], fill=col)
    return np.asarray(img) > 0

def fit(ch):
    m, crop = mask_of(CROPS[ch]); fn, p0 = SHAPES[ch]
    ys, xs = np.nonzero(m)
    g0 = [xs.min() / K, ys.min() / K, (ys.max() - ys.min()) / K]
    def cost(p):
        if min(p[3:]) <= 0: return 1.0
        items, _ = fn(*p[3:]); g = raster(items, p[0], p[1], p[2], m.shape)
        return 1 - (g & m).sum() / max(1, (g | m).sum())
    best = None
    for jit in (1.0, 0.9, 1.1):
        r = minimize(cost, g0 + [v * jit for v in p0], method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-6, maxiter=8000))
        r = minimize(cost, r.x, method='Nelder-Mead', options=dict(xatol=1e-4, fatol=1e-7, maxiter=8000))
        if best is None or r.fun < best.fun: best = r
    p = best.x; items, w = fn(*p[3:])
    return dict(params=[round(float(v), 4) for v in p[3:]], iou=round(1 - best.fun, 3), capH_px=round(float(p[2]), 2)), (m, crop, raster(items, p[0], p[1], p[2], m.shape))

if __name__ == '__main__':
    out = {}; tiles = []
    for ch in 'MINPET':
        res, (m, crop, g) = fit(ch); out[ch] = res; print(ch, res)
        A = ImageOps.autocontrast(crop).resize((m.shape[1], m.shape[0]), Image.BICUBIC).convert('RGB')
        o = np.asarray(A).copy(); o[g ^ ndi.binary_erosion(g, iterations=2)] = (255, 40, 40)
        B = Image.fromarray((g * 255).astype(np.uint8)).convert('RGB')
        tiles.append((ch, A, B, Image.fromarray(o)))
    json.dump(out, open('letters.json', 'w'), indent=1)
    W = max(t[1].width for t in tiles); Hh = max(t[1].height for t in tiles)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    sheet = Image.new('RGB', (len(tiles) * (W + 10) + 250, 3 * (Hh + 10) + 10), 'white'); d = ImageDraw.Draw(sheet)
    for r, lab in enumerate(('Keycap photo', 'My redraw', 'Outline over photo')):
        d.text((10, r * (Hh + 10) + Hh // 2), lab, fill=(0, 0, 0), font=font)
    for i, (ch, A, B, C) in enumerate(tiles):
        for r, t in enumerate((A, B, C)):
            sheet.paste(t, (250 + i * (W + 10), 10 + r * (Hh + 10)))
    sheet.save('letters_compare.png'); print(sheet.size)
