#!/usr/bin/env python3
"""Exploded view of the case with every screw, nut and washer (M3)."""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render, gen_case as g
from params import *
M = g.M

def frame_on(p, ax):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax)
    a = np.cross(ax, [1, 0, 0]) if abs(ax[0]) < .9 else np.cross(ax, [0, 1, 0]); a /= np.linalg.norm(a)
    b = np.cross(ax, a)
    return g.frame(p, a, b, ax)

def screw(p, ax, length):
    """head bearing face at p, shank pointing along ax (into the joint)"""
    head = M.cylinder(1.65, 2.85, 2.6, 32).translate((0, 0, -1.65))
    shank = M.cylinder(length, 1.5, 1.5, 24)
    return (head + shank).transform(frame_on(p, ax))

def nut(p, ax):
    return M.extrude(g.hexagon(5.5, 30), 2.4).transform(frame_on(p, ax))

def washer(p, ax):
    return (M.cylinder(0.5, 3.5, 3.5, 32) - M.cylinder(1.2, 1.6, 1.6, 24).translate((0, 0, -0.1))).transform(frame_on(p, ax))

def tri(sol):
    mesh = sol.to_mesh(); v = np.asarray(mesh.vert_properties)[:, :3]; f = np.asarray(mesh.tri_verts)
    return v[f]

def fasteners(PULL=14.0):
    groups = {k: [] for k in ('kb', 'top_l', 'top_r', 'base_l', 'base_r', 'below_l', 'below_r', 'mp')}
    side = lambda x: 'l' if x < SPLIT_X else 'r'
    WN_ = np.array(WN)
    # keyboard: M3x6 + washer from under the PCB (go with the keyboard), nut in the boss tip (goes with the top shell)
    for k, (kx, ky) in KB_HOLES.items():
        pb = np.array(kb_point(kx, ky, -PCB_T)); x = pb[0]
        groups['kb'] += [screw(pb - WN_ * (2 * PULL + 0.5), WN_, 6), washer(pb - WN_ * (2 * PULL + 0.5), WN_)]
        groups['top_' + side(x)].append(nut(np.array(kb_point(kx, ky, NUT_T)) - WN_ * (PULL * 0.6), -WN_))
    # top to base: M3x8 + washer up through the base counterbore, nut in the top-shell boss end
    for x, y in TOP_BASE_SCREWS:
        s = side(x)
        groups['below_' + s] += [screw((x, y, HEAD_H - PULL * 1.6), (0, 0, 1), 8), washer((x, y, HEAD_H - PULL * 1.6), (0, 0, 1))]
        groups['top_' + s].append(nut((x, y, PAD_TOP + NUT_T - PULL * 0.6 ), (0, 0, -1)))
    # Mini PET: M3x8 down through the board, nut in the post's side slot (drawn out to the front)
    for bx, by in MP_HOLES:
        x, y = mp_xy(bx, by); zt = RIM + MP_POST_H
        groups['mp'].append(screw((x, y, zt + MP_T + PULL), (0, 0, -1), 8))
        groups['base_' + side(x)].append(nut((x, y - PULL, zt - 3.0 - 2.4), (0, 0, 1)))
    # base seam: M3x10 + washer from the left rib, nut dropped into the right rib slot (drawn out upward)
    for (yc, zs, ztop) in BASE_RIBS:
        groups['base_l'] += [screw((SPLIT_X - RIB_T - PULL, yc, zs), (1, 0, 0), 10), washer((SPLIT_X - RIB_T - PULL, yc, zs), (1, 0, 0))]
        groups['base_r'].append(nut((SPLIT_X + 1.2, yc, zs + PULL), (1, 0, 0)))
    # top seam: M3x10 + washer from the left flange, nut in the right flange slot (drawn out toward the rim)
    for (y, z) in FLANGE_SCREWS:
        groups['top_l'] += [screw((SPLIT_X - FLANGE_T - PULL, y, z), (1, 0, 0), 10), washer((SPLIT_X - FLANGE_T - PULL, y, z), (1, 0, 0))]
        groups['top_r'].append(nut((SPLIT_X + 1.2, y, z - PULL), (1, 0, 0)))


    return groups

if __name__ == '__main__':
    groups = fasteners()
    top = g.top_shell(); bas = g.base()
    tl, tr = g.halves(top); bl, br = g.halves(bas)
    L = render.load
    kb = L('stl/_boards_keyboard.stl'); mp = L('stl/_boards_minipet.stl')
    GAP, Z_MP, Z_KB, Z_TOP = 30, 70, 150, 250
    o = lambda T, dx, dz: T + np.array([dx, 0, dz])
    METAL = '#9aa3ad'
    items = [(o(tri(bl), -GAP, 0), '#7b5e3c'), (o(tri(br), GAP, 0), '#86683f'),
             (o(mp, 0, Z_MP), '#2e7d32'), (o(kb, 0, Z_KB), '#333333'),
             (o(tri(tl), -GAP, Z_TOP), '#cdb88e'), (o(tri(tr), GAP, Z_TOP), '#d8c49b')]
    place = {'kb': (0, Z_KB), 'top_l': (-GAP, Z_TOP), 'top_r': (GAP, Z_TOP), 'base_l': (-GAP, 0), 'base_r': (GAP, 0),
             'below_l': (-GAP, 0), 'below_r': (GAP, 0), 'mp': (0, Z_MP)}
    for k, parts in groups.items():
        if parts:
            items.append((o(tri(g.union(parts)), *place[k]), METAL))
    labels = [((30 - GAP, 150, Z_TOP + 45), 'Top shell - left half', (-40, -90)),
              ((380 + GAP, 150, Z_TOP + 45), 'Top shell - right half', (40, -90)),
              ((20, 60, Z_KB + 20), 'Petskey keyboard', (-150, 0)),
              ((396, 150, Z_MP + 15), 'Mini PET', (120, 0)),
              ((30 - GAP, 60, 3), 'Base - left half', (-110, 50)),
              ((380 + GAP, 60, 3), 'Base - right half', (110, 60)),
              ((40 - GAP, 6, -20), '8 x M3x8 + washer, base to top', (150, 60)),
              ((165 - GAP, 6, Z_TOP + 9 - 8.4), '16 nuts in the top-shell bosses (keyboard + base)', (-200, 40)),
              ((KB_X0 + 4.4, 12, Z_KB + 9 - 29), '8 x M3x6 + washer, keyboard', (90, 70)),
              ((mp_xy(5, 5)[0], mp_xy(5, 5)[1], Z_MP + 26), '6 x M3x8, Mini PET (nuts in post slots)', (-120, -60)),
              ((SPLIT_X - GAP - 15, 80, 7.5), '3 x M3x10 + washer, base seam', (-40, 120)),
              ((SPLIT_X - GAP - 15, 180, Z_TOP + 34), '2 x M3x10 + washer, top seam', (10, -150))]
    render.render(sys.argv[1] if len(sys.argv) > 1 else 'prev/exploded_fasteners.png', 22, -62, items, W=2000, H=1900, labels=labels)
    print({k: len(v) for k, v in groups.items()})
