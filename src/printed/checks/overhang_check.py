# overhang_check.py  - usage: python3 overhang_check.py part1.stl part2.stl ...
import sys, struct, numpy as np
from collections import defaultdict
def load(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84+n*50], dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    return a['v'].reshape(-1,3,3).astype(float)
for f in sys.argv[1:]:
    v = load(f); z0 = v[:,:,2].min()
    n = np.cross(v[:,1]-v[:,0], v[:,2]-v[:,0]); area = np.linalg.norm(n, axis=1)/2
    n = n/(2*area[:,None]+1e-12); zmin = v[:,:,2].min(1)-z0
    down = (n[:,2] < -0.71) & (zmin > 0.05)   # steeper than 45 deg and not on the bed
    g = defaultdict(lambda: [0.0, [], []])
    for i in np.where(down)[0]:
        k = round(zmin[i], 1); g[k][0] += area[i]; g[k][1].append(v[i,:,0]); g[k][2].append(v[i,:,1])
    print(f)
    if not g: print('  OK: no unsupported downward faces')
    for k in sorted(g):
        a, xs, ys = g[k]; xs = np.concatenate(xs); ys = np.concatenate(ys)
        print(f'  z={k:6.1f}  {a:8.1f} mm2  x {xs.min():.1f}..{xs.max():.1f}  y {ys.min():.1f}..{ys.max():.1f}')
