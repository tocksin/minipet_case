#!/usr/bin/env python3
"""Generate the MiniPET C64-style case (4 parts) as print-oriented STLs."""
import math, os, json, sys
import numpy as np
import manifold3d as m3
from params import *

M, CS = m3.Manifold, m3.CrossSection
SEG = 48
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl')
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ helpers
def box(x0, x1, y0, y1, z0, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))

def cyl_z(x, y, z0, z1, d, seg=SEG):
    return M.cylinder(z1 - z0, d / 2, d / 2, seg).translate((x, y, z0))

def frame(origin, ex, ey, ez):
    return np.array([[ex[0], ey[0], ez[0], origin[0]],
                     [ex[1], ey[1], ez[1], origin[1]],
                     [ex[2], ey[2], ez[2], origin[2]]], float)

def hexagon(af, rot=0.0):
    return CS.circle(af / math.sqrt(3), 6).rotate(rot)

def teardrop(d, up=(0, 1)):
    """2D hole of diameter d with a 45-degree point toward 'up' (print-up in the section plane)"""
    r = d / 2
    a = math.degrees(math.atan2(up[1], up[0]))
    pts = [(r * math.cos(2 * math.pi * i / SEG), r * math.sin(2 * math.pi * i / SEG)) for i in range(SEG)]
    return CS.hull_points(pts + [(r * math.sqrt(2), 0.0)]).rotate(a)

def rounded_rect(x0, y0, x1, y1, r):
    return CS.square((x1 - x0 - 2 * r, y1 - y0 - 2 * r)).translate((x0 + r, y0 + r)).offset(r, m3.JoinType.Round, quality=SEG)

def ev(s):
    s.num_tri()          # force evaluation (keeps the CSG tree small)
    return s

def union(parts):
    return ev(M.batch_boolean([ev(p) for p in parts], m3.OpType.Add)) if parts else M()

# print-up direction of the top shell, in use coordinates (deck goes on the bed)
PHI = math.radians(180.0 - TILT)
UP_TOP = (0.0, math.sin(PHI), math.cos(PHI))       # = R^T e_z
def rot_top():
    c, s = math.cos(PHI), math.sin(PHI)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0]], float)

# ------------------------------------------------------------------ envelope
def side_profile():
    """outer side profile in (Y, Z): front wall, chamfer, deck, rear roll-over, rear wall"""
    zf = zdeck(0.0)
    p = []
    p.append((0.0, RIM))
    # front chamfer: 47 deg from the deck (54 deg below horizontal) from FRONT_CHAMFER along the deck
    ps = (FRONT_CHAMFER * C, zf + FRONT_CHAMFER * S)
    a = math.radians(TILT + 47.0)
    t = ps[0] / math.cos(a)
    p.append((0.0, ps[1] - t * math.sin(a)))
    p.append(ps)
    # rear: deck, then facets 47 and 70 deg from the deck, then the vertical rear wall
    zr = zdeck(D)
    q0 = (D - REAR_BEVEL * C, zr - REAR_BEVEL * S)
    p.append(q0)
    a1 = math.radians(47.0 - TILT)
    q1 = (q0[0] + 8.0 * math.cos(a1), q0[1] - 8.0 * math.sin(a1))
    p.append(q1)
    a2 = math.radians(70.0 - TILT)
    l2 = (D - q1[0]) / math.cos(a2)
    p.append((D, q1[1] - l2 * math.sin(a2)))
    p.append((D, RIM))
    return p[::-1]   # counter-clockwise

def extrude_profile(cs, x0, x1):
    # local (x, y, z) = (Y, Z, X)
    return M.extrude(cs, x1 - x0).transform(frame((x0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)))

def plan_prism(cs, z0, z1):
    return M.extrude(cs, z1 - z0).translate((0, 0, z0))

def envelope(inset):
    prof = CS([side_profile()])
    if inset:
        prof = prof.offset(-inset, m3.JoinType.Miter) + CS.square((D - 2 * inset, RIM + inset + 3.0)).translate((inset, -2.0))
    body = extrude_profile(prof, -1.0, L + 1.0)
    plan = rounded_rect(inset, inset, L - inset, D - inset, CORNER_R - inset)
    return body ^ plan_prism(plan, -5.0, 120.0)

# ------------------------------------------------------------------ keyboard-plane solids
KB_DX = 0.0     # extra X offset of every keyboard-located feature of the top shell (set per half, see top_shell)
def kb_frame():
    return frame((KO[0] + KB_DX, KO[1], KO[2]), (1, 0, 0), DR, WN)

def kb_solid(sol_in_kb_uvw):
    """solid built in (kx, v = KH - ky, h) coordinates -> case coordinates"""
    return sol_in_kb_uvw.transform(kb_frame())

def key_openings_cs():
    cs = CS()
    for (x0, x1, kyc) in KEY_ROWS:
        y0, y1 = KH - (kyc + U / 2), KH - (kyc - U / 2)
        cs = cs + CS.square((x1 - x0 + 2 * KEY_MARGIN, y1 - y0 + 2 * KEY_MARGIN)).translate((x0 - KEY_MARGIN, y0 - KEY_MARGIN))
    x0, x1, k0, k1 = KEYPAD
    cs2 = CS.square((x1 - x0 + 2 * KEY_MARGIN, k1 - k0 + 2 * KEY_MARGIN)).translate((x0 - KEY_MARGIN, KH - k1 - KEY_MARGIN))
    return cs, cs2

def key_openings():
    a, b = key_openings_cs()
    return kb_solid(M.extrude(a + b, 30.0).translate((0, 0, -1.0)))

def kb_bosses(slot=False):
    """bosses from the deck down to the keyboard PCB top.
    slot=False (the first design, as printed for the left half): hex pocket in the tip, open toward the PCB.
      That pocket does not hold the nut against its screw; those nuts were heat-staked in.
    slot=True: side-entry nut slot with a 1.4 mm wall between the nut and the PCB, so the screw pulls the nut
      against the boss.  The slot runs along X and the screw hole is oval along X, for +/-0.6 mm of float."""
    solid, cut = M(), M()
    d = KB_BOSS_D_SLOT if slot else BOSS_D
    for k, (kx, ky) in KB_HOLES.items():
        v = KH - ky
        boss = M.cylinder(DECK_H - WALL + 1.5, d / 2, d / 2, SEG).translate((kx, v, 0))
        if k in KB_BOSS_CLIP:
            boss = boss ^ box(-50, KB_BOSS_CLIP[k], -50, KH + 50, -5, 50)
        solid = solid + boss
        if not slot:
            cut = cut + M.extrude(hexagon(NUT_AF, 30), NUT_T).translate((kx, v, -0.01))
            cut = cut + M.cylinder(9.0, CLEAR_D / 2, CLEAR_D / 2, SEG).translate((kx, v, -0.01))
        else:
            f = KB_SLOT_FLOAT
            for dx in (-f, f):
                cut = cut + M.cylinder(9.0, CLEAR_D / 2, CLEAR_D / 2, SEG).translate((kx + dx, v, -0.01))
            cut = cut + box(kx - f, kx + f, v - CLEAR_D / 2, v + CLEAR_D / 2, -0.01, 9.0)
            # nut slot: closed toward -X (a nut corner plus the float), open toward +X
            cut = cut + box(kx - 3.2 - f, kx + d / 2 + 1.0, v - NUT_AF / 2, v + NUT_AF / 2, NUT_WALL, NUT_WALL + NUT_T)
    return kb_solid(solid), kb_solid(cut)

# ------------------------------------------------------------------ styling
def deck_pt(x, y):
    return np.array([x, y, zdeck(y)])

def groove(p0, p1):
    """V/trapezoid groove in the deck top from case (x, y) p0 to p1"""
    d = deck_pt(*p1) - deck_pt(*p0); ln = np.linalg.norm(d); dh = d / ln
    wn = np.array(WN)
    ex = np.cross(wn, dh); ex /= np.linalg.norm(ex)
    dep, bot, wall = STYLE_GROOVE['depth'], STYLE_GROOVE['bottom'], math.radians(STYLE_GROOVE['wall'])
    top_half = bot / 2 + (dep + 1.0) / math.tan(wall)
    cs = CS([[(-bot / 2, -dep), (bot / 2, -dep), (top_half, 1.0), (-top_half, 1.0)]])
    ext = bot / 2 + dep / math.tan(wall)          # run past each end so corners meet cleanly
    sol = M.extrude(cs, ln + 2 * ext).translate((0, 0, -ext))
    return sol.transform(frame(deck_pt(*p0), ex, wn, dh))

def style_cuts():
    cuts = [groove(a, b) for a, b in STYLE_LINES]
    if BADGE:
        x0, y0, x1, y1 = BADGE
        cuts += [groove((x0, y0), (x1, y0)), groove((x1, y0), (x1, y1)), groove((x1, y1), (x0, y1)), groove((x0, y1), (x0, y0))]
    cuts.append(badge_slot())
    return union(cuts)

def badge_cs():
    import lettering
    cs, w, h = lettering.word(BADGE_TEXT, BADGE_UNIT)
    return cs.translate((-w / 2, -h / 2)), w, h

def badge_frame():
    # text x -> case +X, text up -> up the deck slope, normal -> deck normal
    cx, cy = BADGE_CENTRE
    return frame(deck_pt(cx, cy), (1, 0, 0), DR, WN)

def badge_slot():
    """lettered slot: straight-sided to BADGE_DEPTH, then each stroke closes with a 48-degree ridged roof,
    so nothing is bridged when the top prints deck-down (see lettering.py)"""
    import lettering
    cs, w, h = badge_cs()
    prism = M.extrude(cs, BADGE_DEPTH + 2.0).translate((0, 0, -BADGE_DEPTH))
    roofs = []
    for p, rg in lettering.word_roofs(BADGE_TEXT):
        pts = [(x - w / 2, y - h / 2, -BADGE_DEPTH + 0.02) for x, y in p]
        pts += [(x - w / 2, y - h / 2, -BADGE_DEPTH) for x, y in p]
        pts += [(x - w / 2, y - h / 2, -BADGE_DEPTH - r) for x, y, r in rg]
        roofs.append(ev(M.hull_points(np.array(pts))))
    clip = M.extrude(cs, 10.0).translate((0, 0, -10.0 - BADGE_DEPTH + 0.03))
    return (prism + (union(roofs) ^ clip)).transform(badge_frame())

def badge_pad():
    """thickening under the deck behind the lettering, so the roofs stay well inside the plastic"""
    cs, w, h = badge_cs()
    m = BADGE_PAD_MARGIN
    return box(-w / 2 - m, w / 2 + m, -h / 2 - m, h / 2 + m, -WALL - BADGE_PAD_T, -WALL + 0.5).transform(badge_frame())

def badge_insert():
    cs, w, h = badge_cs()
    return M.extrude(cs.offset(-INSERT_GAP, m3.JoinType.Miter), INSERT_T)

# ------------------------------------------------------------------ top shell
def top_shell(kb_dx=0.0, slot_nuts=False):
    """kb_dx shifts every keyboard-located feature in X; slot_nuts uses side-entry nut slots (see kb_bosses)"""
    global KB_DX
    KB_DX = kb_dx
    outer = envelope(0.0)
    inner = envelope(WALL)
    shell = outer - inner
    # keyboard bosses
    kb_b, kb_c = kb_bosses(slot_nuts)
    shell = shell + (kb_b ^ outer)
    # presser rib under the deck along the keyboard's right edge
    (rx0, rx1), (ry0, ry1) = KB_EDGE_RIB
    shell = shell + (kb_solid(box(rx0, rx1, KH - ry1, KH - ry0, 0, DECK_H - WALL + 1.5)) ^ outer)
    # top-to-base bosses (vertical) with nut pocket at the bottom end
    tbl = []
    for x, y in TOP_BASE_SCREWS:      # boss plus a web into the nearest wall (no wedge-shaped slits)
        tbl.append(cyl_z(x, y, PAD_TOP, 80.0, BOSS_D))
        tbl.append(box(x - BOSS_D / 2, x + BOSS_D / 2, -1.0, y, PAD_TOP, 80.0) if y < D / 2 else
                   box(x - BOSS_D / 2, x + BOSS_D / 2, y, D + 1.0, PAD_TOP, 80.0))
    tb = union(tbl) ^ outer
    shell = shell + tb
    # seam flanges (rear area)
    # the right flange is 1.2 mm thicker, so a proper wall (not a 0.2 mm skin) closes the far side of the nut slots
    fl = box(SPLIT_X - FLANGE_T, SPLIT_X + FLANGE_T + FLANGE_R_EXTRA, FLANGE_Y[0], FLANGE_Y[1], FLANGE_Z0, 80.0) ^ outer
    shell = shell + fl
    shell = shell + badge_pad()
    # ---- cuts
    cuts = [key_openings(), kb_c, style_cuts()]
    for x, y in TOP_BASE_SCREWS:
        cuts.append(cyl_z(x, y, PAD_TOP - 0.01, PAD_TOP + 10.0, CLEAR_D))
        if not slot_nuts:      # first design: pocket open toward the base pad (does not hold the nut; heat-staked)
            cuts.append(M.extrude(hexagon(NUT_AF, 30), NUT_T).translate((x, y, PAD_TOP - 0.01)))
        else:                  # side-entry slot, open toward the inside of the case, NUT_WALL above the boss end
            ya, yb = (y - NUT_AF / 2 - 0.2, y + BOSS_D / 2 + 1.0) if y < D / 2 else (y - BOSS_D / 2 - 1.0, y + NUT_AF / 2 + 0.2)
            cuts.append(box(x - NUT_AF / 2, x + NUT_AF / 2, ya, yb, PAD_TOP + NUT_WALL, PAD_TOP + NUT_WALL + NUT_T))
    # flange screw holes along X: teardrop pointing to print-up (projected on the YZ plane)
    for (y, z) in FLANGE_SCREWS:
        td = teardrop(CLEAR_D, (UP_TOP[1], UP_TOP[2]))
        cuts.append(extrude_profile(td.translate((y, z)), SPLIT_X - FLANGE_T - 1, SPLIT_X + FLANGE_T + FLANGE_R_EXTRA + 1))
        # drop-in nut slot in the right flange, open toward the rim (down in use)
        cuts.append(box(SPLIT_X + 1.2, SPLIT_X + 1.2 + NUT_T, y - NUT_AF / 2, y + NUT_AF / 2, FLANGE_Z0 - 1, z + NUT_AF / 2))
    # rear connector openings (notches from the rim)
    for nm, (x0, x1) in REAR_OPEN.items():
        cuts.append(box(x0, x1, D - WALL - 3, D + 1, RIM - 1, REAR_OPEN_TOP))
    # jack notch on the right side
    y0, y1, ztop = JACK_NOTCH
    cuts.append(box(L - WALL - 3, L + 1, y0, y1, RIM - 1, ztop))
    # reset / NMI / READY LED holes through the deck (vertical)
    for nm, (bx, by) in BUTTONS.items():
        x, y = mp_xy(bx, by); cuts.append(cyl_z(x, y, 20.0, 80.0, 4.0))
    x, y = mp_xy(*LED); cuts.append(cyl_z(x, y, 20.0, 80.0, 5.0))
    res = ev(ev(shell) - union(cuts))
    KB_DX = 0.0
    return res

# ------------------------------------------------------------------ base
def base():
    plan = rounded_rect(0, 0, L, D, CORNER_R)
    floor = plan_prism(plan, 0.0, RIM)
    # 1 mm 45-degree chamfer on the bottom outer edge
    floor = (plan_prism(plan.offset(-1.0, m3.JoinType.Round, quality=SEG), 0.0, 0.01) +
             plan_prism(plan, 1.0, RIM)).hull()
    parts = [floor]
    # locating lip inside the top-shell walls
    lo = LIP_GAP + WALL
    lip = plan_prism(rounded_rect(lo, lo, L - lo, D - lo, CORNER_R - lo), RIM - 0.01, LIP_H) - \
          plan_prism(rounded_rect(lo + LIP_T, lo + LIP_T, L - lo - LIP_T, D - lo - LIP_T, max(1.0, CORNER_R - lo - LIP_T)), RIM - 1, LIP_H + 1)
    lipcut = [box(x0, x1, D - 15, D + 1, 0, 20) for (x0, x1) in REAR_OPEN.values()]
    lipcut.append(box(L - 15, L + 1, JACK_NOTCH[0], JACK_NOTCH[1], 0, 20))
    ro = sorted(REAR_OPEN.values())                                     # no lip stubs between neighbouring openings
    lipcut += [box(a[1] - 0.01, b[0] + 0.01, D - 15, D + 1, 0, 20) for a, b in zip(ro, ro[1:]) if b[0] - a[1] < 15]
    lipcut += [cyl_z(x, y, 0, 20, PAD_D + 2.4) for x, y in TOP_BASE_SCREWS]
    lipcut.append(box(SPLIT_X - 45, SPLIT_X + RIB_T, -1, 15, 0, 20))   # room for the front seam screw head
    parts.append(lip - union(lipcut))
    # pads under the top-shell bosses
    inside = plan_prism(rounded_rect(lo, lo, L - lo, D - lo, CORNER_R - lo), 0, 50)
    parts += [cyl_z(x, y, 0, PAD_TOP, PAD_D) ^ inside for x, y in TOP_BASE_SCREWS]
    # Mini PET posts and edge rests
    posts = []
    for bx, by in MP_HOLES:
        x, y = mp_xy(bx, by); posts.append(cyl_z(x, y, RIM - 0.01, RIM + MP_POST_H, MP_POST_D))
    for bx, by in [(3.0, 62.0), (3.0, 176.0), (94.0, 104.0), (94.0, 186.0)]:
        x, y = mp_xy(bx, by); posts.append(cyl_z(x, y, RIM - 0.01, RIM + MP_POST_H, 5.0))
    parts += posts
    # keyboard edge rests: fins whose sloped tops sit just under the keyboard PCB
    above = kb_solid(box(-50, KW + 50, -50, KH + 50, -PCB_T - KB_REST_GAP, 100))
    for kx, ky in KB_RESTS:
        p = kb_point(kx, ky, 0)
        parts.append(box(p[0] - 5, p[0] + 5, p[1] - 1.2, p[1] + 1.2, RIM - 0.01, 40) - above)
    # seam ribs
    for (yc, zs, ztop) in BASE_RIBS:
        parts.append(box(SPLIT_X - RIB_T, SPLIT_X + RIB_T, max(lo, yc - RIB_LEN / 2), yc + RIB_LEN / 2, RIM - 0.01, ztop))
    b = union(parts)
    cuts = []
    # top-to-base screws: counterbore on the bed face with sacrificial bridge layers
    LH = 0.2
    for x, y in TOP_BASE_SCREWS:
        cuts.append(cyl_z(x, y, -1.0, HEAD_H, HEAD_D))
        cuts.append(box(x - CLEAR_D / 2, x + CLEAR_D / 2, y - HEAD_D / 2, y + HEAD_D / 2, HEAD_H - 0.01, HEAD_H + LH))   # slot layer
        cuts.append(box(x - CLEAR_D / 2, x + CLEAR_D / 2, y - CLEAR_D / 2, y + CLEAR_D / 2, HEAD_H + LH - 0.01, HEAD_H + 2 * LH))  # square layer
        cuts.append(cyl_z(x, y, HEAD_H + 2 * LH - 0.01, PAD_TOP + 1, CLEAR_D))
    # Mini PET posts: bore + side nut slot (open toward -Y)
    for bx, by in MP_HOLES:
        x, y = mp_xy(bx, by)
        zt = RIM + MP_POST_H
        cuts.append(cyl_z(x, y, RIM - 1.0, zt + 1, CLEAR_D))
        cuts.append(box(x - NUT_AF / 2, x + NUT_AF / 2, y - 7.0, y + NUT_AF / 2 + 0.2, zt - 3.0 - NUT_T, zt - 3.0))
    # seam rib screws: teardrop hole along X, drop-in nut slot in the right rib (open to the top)
    for (yc, zs, ztop) in BASE_RIBS:
        td = teardrop(CLEAR_D, (0, 1))
        cuts.append(extrude_profile(td.translate((yc, zs)), SPLIT_X - RIB_T - 1, SPLIT_X + RIB_T + 1))
        cuts.append(box(SPLIT_X + 1.2, SPLIT_X + 1.2 + NUT_T, yc - NUT_AF / 2, yc + NUT_AF / 2, zs - NUT_AF / 2, ztop + 1))
    # floor vents under the Mini PET
    keep = [mp_xy(bx, by) for bx, by in MP_HOLES]
    for x in np.arange(176.0, 390.0, 12.0):
        if abs(x - SPLIT_X) < 9 or any(abs(x - kx) < 8 for kx, _ in keep):
            continue
        cuts.append(box(x - 1.5, x + 1.5, 140.0, 190.0, -1, RIM + 1))
    return ev(ev(b) - union(cuts))

# ------------------------------------------------------------------ split + export
def halves(sol):
    left = sol ^ box(-10, SPLIT_X, -10, D + 10, -10, 200)
    right = sol ^ box(SPLIT_X, L + 10, -10, D + 10, -10, 200)
    return left, right

def save_stl(sol, path):
    mesh = sol.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]; f = np.asarray(mesh.tri_verts)
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
    with open(path, 'wb') as fh:
        fh.write(b'MiniPET case'.ljust(80, b' ')); fh.write(np.uint32(len(f)).tobytes())
        rec = np.zeros(len(f), dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
        rec['n'] = n; rec['v'] = tri.reshape(-1, 9); fh.write(rec.tobytes())

def to_print_top(sol):
    s = sol.transform(rot_top())
    bb = s.bounding_box()
    return s.translate((-bb[0], -bb[1], -bb[2])), rot_top(), (-bb[0], -bb[1], -bb[2])

def to_print_base(sol):
    bb = sol.bounding_box()
    return sol.translate((-bb[0], -bb[1], 0.0)), (-bb[0], -bb[1], 0.0)

if __name__ == '__main__':
    bas = base()
    # left half: first design, exactly as printed.  Right half (reprint): keyboard features moved by
    # KB_RIGHT_SHIFT to match the real board with the seam closed, and side-entry nut slots.
    tl, _ = halves(top_shell(slot_nuts=True)); _, tr = halves(top_shell(kb_dx=KB_RIGHT_SHIFT, slot_nuts=True))
    top = tl + tr; bl, br = halves(bas)
    info = {}
    for nm, s in (('top_left', tl), ('top_right', tr)):
        p, R, t = to_print_top(s); save_stl(p, os.path.join(OUT, f'{nm}.stl'))
        info[nm] = {'R': R.tolist(), 't': list(t), 'bbox': list(p.bounding_box())}
    for nm, s in (('base_left', bl), ('base_right', br)):
        p, t = to_print_base(s); save_stl(p, os.path.join(OUT, f'{nm}.stl'))
        info[nm] = {'R': np.eye(3, 4).tolist(), 't': list(t), 'bbox': list(p.bounding_box())}
    # assembled (use orientation) for previews and the fit check
    save_stl(top, os.path.join(OUT, '_assembled_top.stl')); save_stl(bas, os.path.join(OUT, '_assembled_base.stl'))
    ins = badge_insert(); save_stl(ins, os.path.join(OUT, 'badge_insert.stl'))
    info['badge_insert'] = {'R': np.eye(3, 4).tolist(), 't': [0, 0, 0], 'bbox': list(ins.bounding_box())}
    json.dump(info, open(os.path.join(OUT, 'print_frames.json'), 'w'), indent=1)
    for k, v in info.items():
        b = v['bbox']; print(f'{k:11s} {b[3]-b[0]:6.1f} x {b[4]-b[1]:6.1f} x {b[5]-b[2]:5.1f} mm')
