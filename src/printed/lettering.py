"""Lettering for the badge slot and its insert.
Letter shapes are fitted to the keycap legends in the owner's keyboard photo (fit/fit_letters.py
writes fit/letters.json, all sizes relative to cap height).  The underline is added afterwards,
directly under the baseline, so every letter joins it and the insert is one piece."""
import json, math, os
import manifold3d as m3
CS = m3.CrossSection
SEG = 32
FIT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fit', 'letters.json')))

H = 11.5        # cap height, mm
GAP = 0.22      # space between letters, in cap heights
SPACE = 0.60    # space between words, in cap heights
BAR = 0.20      # underline thickness, in cap heights

def rect(x0, y0, x1, y1):
    return CS.square((x1 - x0, y1 - y0)).translate((x0, y0))

def rrect_right(x0, y0, x1, y1, r):
    """rectangle with only its right-hand corners rounded"""
    r = max(0.0, min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3))
    if r < 1e-3:
        return rect(x0, y0, x1, y1)
    return rect(x0 + r, y0 + r, x1 - r, y1 - r).offset(r, m3.JoinType.Round, quality=SEG) + rect(x0, y0, x0 + 2 * r, y1)

def poly(*pts):
    pts = list(pts)
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return CS([pts if a > 0 else pts[::-1]])

def g_I(sw):
    return sw, rect(0, 0, sw, 1)
def g_T(w, sw, tb):
    return w, rect(0, 1 - tb, w, 1) + rect((w - sw) / 2, 0, (w + sw) / 2, 1)
def g_E(w, sw, tb, wm, ym, tm):
    return w, rect(0, 0, sw, 1) + rect(0, 1 - tb, w, 1) + rect(0, 0, w, tb) + rect(0, ym - tm / 2, wm, ym + tm / 2)
def g_N(w, sw, dl, dt):
    return w, rect(0, 0, sw, 1) + rect(w - sw, 0, w, 1) + poly((dl, 1), (dl + dt, 1), (w - dl, 0), (w - dl - dt, 0))
def g_M(w, sw, dl, dt, vb):
    c = w / 2; ya = 1 - (c - dl - dt) / (c - vb / 2 - dl)
    return w, rect(0, 0, sw, 1) + rect(w - sw, 0, w, 1) + \
        poly((dl, 1), (dl + dt, 1), (c, ya), (w - dl - dt, 1), (w - dl, 1), (c + vb / 2, 0), (c - vb / 2, 0))
def g_P(w, sw, yb, tb, tr, ro, ri):
    return w, rect(0, 0, sw, 1) + (rrect_right(0, yb, w, 1, ro) - rrect_right(sw, yb + tb, w - tr, 1 - tb, ri))
GLYPHS = {'M': g_M, 'I': g_I, 'N': g_N, 'P': g_P, 'E': g_E, 'T': g_T}

def glyph(ch):
    """(width, outline) in units of cap height, baseline at y = 0"""
    return GLYPHS[ch](*FIT[ch]['params'])

# ---- strokes, for the slot's roof.  The top prints deck-down, so the slot's floor would be a bridge, and the
# slicer (not the model) picks a bridge's direction.  Instead each stroke gets a ridged roof, sloped 48 degrees,
# that closes with no bridge at all.  Each stroke is a convex piece with a ridge line along its middle.
ROOF_RUN = 0.9          # horizontal run per unit of rise: 48 degrees from horizontal

def _pts(cs_):
    import numpy as np
    return np.array(cs_.to_polygons()[0])

def _ridge(p):
    """middle line of a convex stroke: ((x, y, rise), (x, y, rise))"""
    import numpy as np
    e = np.roll(p, -1, 0) - p; ln = np.hypot(e[:, 0], e[:, 1]); k = ln.argmax()
    u = e[k] / ln[k]; n = np.array([-u[1], u[0]]); d = (p - p[k]) @ n; far = d[np.abs(d).argmax()]
    dm = d - far / 2; ts = []
    for a in range(len(p)):
        b = (a + 1) % len(p)
        if (dm[a] <= 0) != (dm[b] <= 0):
            f = dm[a] / (dm[a] - dm[b]); ts.append(((p[a] + f * (p[b] - p[a])) - p[k]) @ u)
    o = p[k] + n * far / 2; r = abs(far) / 2 / ROOF_RUN
    return (tuple(o + min(ts) * u) + (r,), tuple(o + max(ts) * u) + (r,))

def _hit(c, dirn, pg):
    """where the ray from c along dirn leaves the convex polygon pg"""
    import numpy as np
    best = None
    for a in range(len(pg)):
        p, q = pg[a], pg[(a + 1) % len(pg)]; e = q - p; den = dirn[0] * e[1] - dirn[1] * e[0]
        if abs(den) < 1e-12: continue
        t = ((p[0] - c[0]) * e[1] - (p[1] - c[1]) * e[0]) / den
        sgm = ((p[0] - c[0]) * dirn[1] - (p[1] - c[1]) * dirn[0]) / den
        if t > 1e-9 and -1e-9 <= sgm <= 1 + 1e-9 and (best is None or t > best): best = t
    return c + best * dirn

# Every stroke that meets another runs right through it (stems go down through the underline, bars go through
# their stem), so their roofs cross.  Roofs that only touched along an edge would leave a knife-edge of plastic
# hanging over the open slot between them.  The E's bottom bar lies on the underline, so the two share one roof.
def r_I(sw): return [rect(0, -BAR, sw, 1)]
def r_T(w, sw, tb): return [rect((w - sw) / 2, -BAR, (w + sw) / 2, 1), rect(0, 1 - tb, w, 1)]
def r_E(w, sw, tb, wm, ym, tm):
    return [rect(0, -BAR, sw, 1), rect(0, 1 - tb, w, 1), rect(0, -BAR, w, tb), rect(0, ym - tm / 2, wm, ym + tm / 2)]
def r_N(w, sw, dl, dt):
    return [rect(0, -BAR, sw, 1), rect(w - sw, -BAR, w, 1), poly((dl, 1), (dl + dt, 1), (w - dl, 0), (w - dl - dt, 0))]
def r_M(w, sw, dl, dt, vb):
    c = w / 2; ya = 1 - (c - dl - dt) / (c - vb / 2 - dl)
    v = poly((dl, 1), (dl + dt, 1), (c, ya), (w - dl - dt, 1), (w - dl, 1), (c + vb / 2, 0), (c - vb / 2, 0))
    return [rect(0, -BAR, sw, 1), rect(w - sw, -BAR, w, 1), v ^ rect(-1, -1, c, 2), v ^ rect(c, -1, w + 1, 2),
            rect(c - vb / 2, -BAR, c + vb / 2, ya)]
def r_P(w, sw, yb, tb, tr, ro, ri):
    import numpy as np
    xc, yc = (sw + w - tr) / 2, (yb + 1) / 2
    out = [rect(0, -BAR, sw, 1), rect(0, 1 - tb, xc, 1), rect(0, yb, xc, yb + tb)]
    po, pi_ = _pts(rrect_right(0, yb, w, 1, ro)), _pts(rrect_right(sw, yb + tb, w - tr, 1 - tb, ri))
    c = np.array([xc, yc]); rays = []
    for a in np.linspace(-math.pi / 2, math.pi / 2, 41):
        dv = np.array([math.cos(a), math.sin(a)]); rays.append((_hit(c, dv, po), _hit(c, dv, pi_)))
    for (o0, i0), (o1, i1) in zip(rays, rays[1:]):                    # the bowl, as a fan of narrow pieces
        rg = (tuple((o0 + i0) / 2) + (np.hypot(*(o0 - i0)) / 2 / ROOF_RUN,), tuple((o1 + i1) / 2) + (np.hypot(*(o1 - i1)) / 2 / ROOF_RUN,))
        out.append((np.array([i0, o0, o1, i1]), rg))
    return out
ROOFS = {'M': r_M, 'I': r_I, 'N': r_N, 'P': r_P, 'E': r_E, 'T': r_T}

def word_roofs(text):
    """roof pieces for the word with underline, in mm, same origin as word():
    list of (outline points, ((x, y, rise), (x, y, rise)))"""
    import numpy as np
    out = []; x = 0.0
    def add(item, dx, dy):
        p, rg = item if isinstance(item, tuple) else (_pts(item), None)
        if rg is None: rg = _ridge(p)
        sh = np.array([dx, dy])
        out.append(((p + sh) * H, tuple(((r[0] + dx) * H, (r[1] + dy) * H, r[2] * H) for r in rg)))
    for ch in text:
        if ch == ' ':
            x += SPACE - GAP; continue
        w, _ = glyph(ch)
        for it in ROOFS[ch](*FIT[ch]['params']): add(it, x, BAR)
        x += w + GAP
    add(rect(0, 0, x - GAP, BAR), 0, 0)
    return out

def word(text, unit=None, underline=True, **_):
    """the word in mm: outline, width, height.  Origin at the bottom-left (of the underline if present)"""
    cs = CS(); x = 0.0
    for ch in text:
        if ch == ' ':
            x += SPACE - GAP; continue
        w, g = glyph(ch)
        cs = cs + g.translate((x, 0)); x += w + GAP
    total = x - GAP
    if underline:
        cs = cs.translate((0, BAR)) + rect(0, 0, total, BAR + 0.001)
    return cs.scale((H, H)), total * H, (1 + (BAR if underline else 0)) * H
