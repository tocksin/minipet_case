# nut_clamp_check.py - usage: python3 nut_clamp_check.py part.stl nuts.json
# A nut is always pulled toward its screw's head.  This checks that the part holding each nut has its own
# material on that side of the nut, so tightening seats the nut against the part instead of pulling it out.
# nuts.json: list of {"name", "centre":[x,y,z], "to_head":[ax,ay,az]}, in the STL's coordinates, mm.
#   centre  = middle of the nut (or threaded insert) where it sits in this part
#   to_head = unit direction from the nut toward the head of its own screw
# Optional per entry: "nut_t" (default 2.4), "af" (5.5), "hole_d" (3.8).  One entry per nut, on the part that
# holds the nut.  Material of the OTHER clamped part does not count, so run it on each part's own STL.
import sys, json, struct, numpy as np
def load(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84+n*50], dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    return a['v'].reshape(-1,3,3).astype(float)
def inside(T, P):
    r = np.array([0.5773, 0.5774, 0.5772]); r /= np.linalg.norm(r)
    v0, e1, e2 = T[:,0], T[:,1]-T[:,0], T[:,2]-T[:,0]
    h = np.cross(r, e2); a = (e1*h).sum(1); ok = np.abs(a) > 1e-12; f = np.where(ok, 1/np.where(ok, a, 1), 0)
    out = []
    for p in P:
        s = p - v0; u = f*(s*h).sum(1); q = np.cross(s, e1); v = f*(q@r); t = f*(q*e2).sum(1)
        out.append(int(((u >= 0) & (v >= 0) & (u+v <= 1) & (t > 1e-9) & ok).sum()) % 2 == 1)
    return np.array(out)
T = load(sys.argv[1]); bad = 0
for n in json.load(open(sys.argv[2])):
    c = np.array(n['centre'], float); ax = np.array(n['to_head'], float); ax /= np.linalg.norm(ax)
    nt, af, hd = n.get('nut_t', 2.4), n.get('af', 5.5), n.get('hole_d', 3.8)
    a = np.cross(ax, [1,0,0]) if abs(ax[0]) < .9 else np.cross(ax, [0,1,0]); a /= np.linalg.norm(a); b = np.cross(ax, a)
    pts = [c + ax*(nt/2 + dz) + rr*(np.cos(t)*a + np.sin(t)*b)          # ring just beyond the nut face, toward the head
           for dz in (0.4, 0.8) for rr in (hd/2 + 0.25, af/2 - 0.2) for t in np.linspace(0, 2*np.pi, 24, endpoint=False)]
    frac = inside(T, np.array(pts)).mean()
    if frac >= 0.6: print(f"  OK {n['name']}: {frac*100:.0f}% of the nut face bears on this part")
    else:
        bad += 1; print(f"  NOT HELD {n['name']}: only {frac*100:.0f}% of the nut face has this part's material on the head side; tightening pulls the nut out")
print(sys.argv[1], 'FAIL' if bad else 'PASS')
