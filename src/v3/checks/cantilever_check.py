# cantilever_check.py - usage: python3 cantilever_check.py part.stl
# Repeats Bambu Studio's "floating cantilever" test (TreeSupport.cpp, detect_overhangs) on an STL in print
# orientation: 0.2 mm layers, 0.42 mm line, 30 degree threshold.  An overhang patch counts as a cantilever when
# one of its outlines has no point over the layer below, or its farthest point is more than 3 mm from its base.
import sys, numpy as np, manifold3d as m3, struct
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
LH, W, TH = 0.2, 0.42, np.radians(30)
def load(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84+n*50], dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    v = a['v'].reshape(-1,3).astype(np.float32); u, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    return m3.Manifold(m3.Mesh(vert_properties=u.astype(np.float32), tri_verts=inv.reshape(-1,3).astype(np.uint32)))
def shp(cs):
    polys = [np.array(p) for p in cs.to_polygons() if len(p) >= 3]
    if not polys: return Polygon()
    g = Polygon()
    for p in sorted(polys, key=lambda p: -abs(Polygon(p).area)):       # even-odd build: outers and holes
        q = Polygon(p).buffer(0)
        g = g.symmetric_difference(q)
    return g
def parts(g): return [] if g.is_empty else (list(g.geoms) if hasattr(g, 'geoms') else [g])
for f in sys.argv[1:]:
    M = load(f); zmin, zmax = M.bounding_box()[2], M.bounding_box()[5]; n = int(round((zmax - zmin) / LH))
    print(f, f'({n} layers, mesh status {M.status()})'); lower = None; found = 0
    for k in range(n):
        L = shp(M.slice(zmin + (k + 0.5) * LH))
        ext = L.intersection(L.buffer(-W/2).buffer(W))
        if lower is not None:
            off = LH / np.tan(TH); base = lower.buffer(off); thr = lower.buffer(W); grown = base.buffer(max(W - off, 0) + 0.1)
            for poly in parts(ext.difference(base)):
                if poly.geom_type != 'Polygon' or poly.area < 1e-4: continue
                rings = [poly.exterior] + list(poly.interiors); canti = False; dist = 0.0; why = ''
                for r in rings:
                    pts = [Point(c) for c in r.coords]
                    if not any(thr.contains(p) for p in pts):
                        canti = True; dist = max(thr.distance(p) for p in pts); why = 'floating outline'; break
                if not canti:
                    b = poly.intersection(grown)
                    if b.is_empty: continue
                    dist = max(b.distance(Point(c)) for c in poly.exterior.coords); canti = dist > 3; why = 'reaches > 3 mm'
                if canti:
                    found += 1; x0, y0, x1, y1 = poly.bounds
                    print(f'  layer {k+1} (z {k*LH:.1f}-{(k+1)*LH:.1f}): {why}, {poly.area:6.2f} mm2, reach {dist:.2f} mm, x {x0:.1f}..{x1:.1f}  y {y0:.1f}..{y1:.1f}')
        lower = ext
    print('  PASS: Bambu Studio would find no cantilever' if not found else f'  {found} cantilever patch(es)')
