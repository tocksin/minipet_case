# thin_check.py - usage: python3 thin_check.py part.stl ...
# Finds printed features thinner than 1.2 mm (walls, ribs, stubs, whiskers) in print orientation, layer by layer.
import sys, numpy as np, struct, manifold3d as m3
from shapely.geometry import Polygon
MINW, STEP = 1.2, 0.2
def load(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84+n*50], dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    v = a['v'].reshape(-1,3).astype(np.float32); u, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    return m3.Manifold(m3.Mesh(vert_properties=u.astype(np.float32), tri_verts=inv.reshape(-1,3).astype(np.uint32)))
def shp(cs):
    g = Polygon()
    for p in sorted([np.array(p) for p in cs.to_polygons() if len(p) >= 3], key=lambda p: -abs(Polygon(p).area)):
        g = g.symmetric_difference(Polygon(p).buffer(0))
    return g
for f in sys.argv[1:]:
    M = load(f); b = M.bounding_box(); found = {}
    for z in np.arange(b[2] + STEP / 2, b[5], STEP):
        L = shp(M.slice(float(z))); r = MINW / 2 - 0.02
        thin = L.difference(L.buffer(-r, join_style=2).buffer(r + 0.01, join_style=2))
        for g in (list(thin.geoms) if hasattr(thin, 'geoms') else [thin]):
            if g.is_empty or g.area < 0.03: continue
            core = g.buffer(-0.02)
            if core.is_empty: continue
            x0, y0, x1, y1 = g.bounds; k = (round(x0), round(y0), round(x1), round(y1))
            e = found.setdefault(k, [z, z, 0.0, g.bounds]); e[1] = z; e[2] = max(e[2], g.area)
    print(f)
    if not found: print('  OK: nothing thinner than %.1f mm' % MINW)
    for k, (z0, z1, a, bd) in sorted(found.items()):
        print(f'  thin feature  x {bd[0]:.1f}..{bd[2]:.1f}  y {bd[1]:.1f}..{bd[3]:.1f}  z {z0-0.1:.1f}..{z1+0.1:.1f}  up to {a:.2f} mm2 per layer')
