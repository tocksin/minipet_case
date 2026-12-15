# bridge_check.py - usage: python3 bridge_check.py part.stl [zmax]
# Lists every separate flat ceiling patch (a patch the slicer bridges in one direction) in print orientation,
# with its shortest possible bridge span, the direction of that span, and the span if bridged the long way.
import sys, struct, numpy as np
from scipy import ndimage
PX = 0.1
def load(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84+n*50], dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    return a['v'].reshape(-1,3,3).astype(float)
def raster(tris):
    lo = tris[:,:,:2].min((0,1)) - 1; hi = tris[:,:,:2].max((0,1)) + 1
    nx, ny = np.ceil((hi-lo)/PX).astype(int)
    m = np.zeros((ny, nx), bool)
    for t in tris[:,:,:2]:
        a, b = np.floor((t.min(0)-lo)/PX).astype(int), np.ceil((t.max(0)-lo)/PX).astype(int)+1
        X, Y = np.meshgrid(lo[0]+(np.arange(a[0],b[0])+.5)*PX, lo[1]+(np.arange(a[1],b[1])+.5)*PX)
        d = (t[1,1]-t[2,1])*(t[0,0]-t[2,0]) + (t[2,0]-t[1,0])*(t[0,1]-t[2,1])
        if abs(d) < 1e-12: continue
        u = ((t[1,1]-t[2,1])*(X-t[2,0]) + (t[2,0]-t[1,0])*(Y-t[2,1]))/d
        v = ((t[2,1]-t[0,1])*(X-t[2,0]) + (t[0,0]-t[2,0])*(Y-t[2,1]))/d
        m[a[1]:b[1], a[0]:b[0]] |= (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6)
    return m
def maxrun(m):
    best = 0
    for row in m:
        if not row.any(): continue
        p = np.diff(np.concatenate([[0], row.view(np.int8), [0]])); best = max(best, (np.where(p==-1)[0]-np.where(p==1)[0]).max())
    return best*PX
v = load(sys.argv[1]); zmax = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
z0 = v[:,:,2].min(); n = np.cross(v[:,1]-v[:,0], v[:,2]-v[:,0]); n /= np.linalg.norm(n,axis=1)[:,None]+1e-12
zt = v[:,:,2].min(1)-z0
sel = np.where((n[:,2] < -0.999) & (zt > 0.05) & (zt < zmax))[0]
print(sys.argv[1]); worst = 0
for z in sorted(set(np.round(zt[sel],2))):
    T = v[sel[np.round(zt[sel],2)==z]]
    key = {}; par = list(range(len(T)))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, t in enumerate(T):
        for p in t:
            k = tuple(np.round(p[:2],3))
            if k in key: par[find(i)] = find(key[k])
            else: key[k] = i
    lab = np.array([find(i) for i in range(len(T))]); rows = []
    for c in np.unique(lab):
        R = T[lab==c]; m = raster(R)
        if m.sum()*PX*PX < 0.5: continue
        spans = {a: maxrun(ndimage.rotate(m.astype(np.uint8), -a, order=0, reshape=True) > 0) for a in range(0,180,5)}
        a = min(spans, key=spans.get); rows.append((R[:,:,0].min(), R[:,:,1].min(), m.sum()*PX*PX, spans[a], a, max(spans.values())))
    print(f'  z={z:.2f}: {len(rows)} separate bridge patches')
    for x, y, ar, s, a, l in sorted(rows):
        worst = max(worst, s)
        print(f'    at x {x:6.1f} y {y:6.1f}  {ar:6.1f} mm2  shortest span {s:4.1f} mm at {a:3d} deg   (long way {l:5.1f} mm)')
print(f'  longest "shortest span": {worst:.1f} mm')
