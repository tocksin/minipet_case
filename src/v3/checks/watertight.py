# watertight.py - every edge shared by exactly two triangles with opposite orientation
import sys, struct, numpy as np
from collections import Counter
def load(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84+n*50], dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    return a['v'].reshape(-1,3,3).astype(float)
for f in sys.argv[1:]:
    T = load(f)
    V, inv = np.unique(np.round(T.reshape(-1, 3), 5), axis=0, return_inverse=True)
    F = inv.reshape(-1, 3)
    directed = Counter()
    for a, b, c in F:
        for e in ((a, b), (b, c), (c, a)):
            directed[e] += 1
    bad_dup = sum(1 for e, k in directed.items() if k != 1)
    bad_pair = sum(1 for (a, b), k in directed.items() if directed.get((b, a), 0) != 1)
    degen = int((np.linalg.norm(np.cross(T[:,1]-T[:,0], T[:,2]-T[:,0]), axis=1) < 1e-12).sum())
    print(f, f'{len(F)} triangles', 'PASS' if bad_dup == 0 and bad_pair == 0 else 'FAIL',
          f'(edges used twice same way: {bad_dup}, edges without an opposite partner: {bad_pair}, degenerate: {degen})')
