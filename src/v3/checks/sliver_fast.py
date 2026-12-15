# sliver_fast.py - same test as sliver_check.py (facing surfaces 0.05..1.0 mm apart across air),
# vectorised with a sparse distance matrix so it runs on large case parts.
import sys, struct, numpy as np
from scipy.spatial import cKDTree
GMIN, GMAX, STEP = 0.05, 1.0, 0.4
def load(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84+n*50], dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    return a['v'].reshape(-1,3,3).astype(float)
rng = np.random.default_rng(1)
for f in sys.argv[1:]:
    T = load(f); n = np.cross(T[:,1]-T[:,0], T[:,2]-T[:,0]); area = np.linalg.norm(n, axis=1)/2
    ok = area > 1e-9; T, n, area = T[ok], n[ok]/(2*area[ok,None]), area[ok]
    cnt = np.maximum(1, np.ceil(area/STEP**2)).astype(int); idx = np.repeat(np.arange(len(T)), cnt)
    u, v = rng.random(len(idx)), rng.random(len(idx)); s = u+v > 1; u[s], v[s] = 1-u[s], 1-v[s]
    P = T[idx,0] + u[:,None]*(T[idx,1]-T[idx,0]) + v[:,None]*(T[idx,2]-T[idx,0]); N = n[idx]
    tree = cKDTree(P); gap = np.full(len(P), np.inf)
    # pairs with opposite-facing normals only matter; process in chunks to bound memory
    order = np.arange(len(P)); CH = 200000
    for c0 in range(0, len(P), CH):
        sub = cKDTree(P[c0:c0+CH])
        M = sub.sparse_distance_matrix(tree, GMAX*1.05, output_type='ndarray')
        i = M['i'] + c0; j = M['j']
        keep = (N[i]*N[j]).sum(1) < -0.7
        i, j = i[keep], j[keep]
        d = P[j]-P[i]; along = (d*N[i]).sum(1)
        lat = np.linalg.norm(d - along[:,None]*N[i], axis=1)
        m = (along > GMIN) & (along <= GMAX) & (lat < STEP)
        np.minimum.at(gap, i[m], along[m])
    hit = np.isfinite(gap); print(f, f'({len(P)} samples)')
    if not hit.any(): print('  OK: no gaps narrower than %.1f mm' % GMAX); continue
    H = P[hit]; G = gap[hit]; lab = -np.ones(len(H), int); k = 0; t2 = cKDTree(H)
    for a in range(len(H)):
        if lab[a] >= 0: continue
        stack = [a]; lab[a] = k
        while stack:
            for b in t2.query_ball_point(H[stack.pop()], 2.0):
                if lab[b] < 0: lab[b] = k; stack.append(b)
        k += 1
    for c in range(k):
        m = lab == c
        if m.sum() < 5: continue
        lo, hi = H[m].min(0), H[m].max(0)
        print(f'  gap {np.median(G[m]):.2f} mm  about {m.sum()*STEP**2/2:5.1f} mm2  x {lo[0]:.1f}..{hi[0]:.1f}  y {lo[1]:.1f}..{hi[1]:.1f}  z {lo[2]:.1f}..{hi[2]:.1f}')
