# make_fasteners.py - writes one fasteners JSON per part, in each part's print-orientation coordinates
import sys, os, json, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from params import *
frames = json.load(open(os.path.join(HERE, '..', 'stl', 'print_frames.json')))
HEAD = dict(head_d=7.0, head_h=2.2, tool_d=5.0, tool_len=40.0)       # M3 button head + washer
NUT = dict(head_d=5.4, head_h=2.3, tool_d=5.4, tool_len=2.4)          # M3 nut seated in its pocket/slot

def tx(part, p, ax):
    R = np.array(frames[part]['R'])[:, :3]; t = np.array(frames[part]['t'])
    return (R @ np.array(p) + t).round(4).tolist(), (R @ np.array(ax)).round(6).tolist()

def side(x):
    return 'left' if x < SPLIT_X else 'right'

out = {k: [] for k in ('top_left', 'top_right', 'base_left', 'base_right')}
def add(part, name, p, ax, kind):
    s, a = tx(part, p, ax); out[part].append(dict(name=name, seat=s, axis=a, **kind))

SLOT_NUT = dict(head_d=5.4, head_h=2.3, tool_d=5.4, tool_len=2.4)     # nut body in its slot
SLOT_PATH = dict(head_d=2.2, head_h=1.0, tool_d=2.2, tool_len=9.0)    # the way the nut slides in
nuts = {k: [] for k in out}                                           # for nut_clamp_check.py
def addnut(part, name, centre, to_head):
    c, a = tx(part, centre, to_head); nuts[part].append(dict(name=name, centre=c, to_head=a))
# keyboard screws.  Left half (first design): nut in a pocket in the boss tip, open toward the PCB.
# Right half: nut in a side-entry slot, NUT_WALL above the PCB; the screw head is under the PCB.
for k, (kx, ky) in KB_HOLES.items():
    left = KO[0] + kx < SPLIT_X; part = 'top_left' if left else 'top_right'; dx = 0.0 if left else KB_RIGHT_SHIFT
    sh = lambda p: (p[0] + dx, p[1], p[2])
    if False:
        add(part, f'keyboard {k} nut', kb_point(kx, ky, NUT_T), tuple(-c for c in WN), NUT)
        addnut(part, f'keyboard {k} nut', kb_point(kx, ky, NUT_T / 2), tuple(-c for c in WN))
    else:
        add(part, f'keyboard {k} nut', sh(kb_point(kx, ky, NUT_WALL)), WN, SLOT_NUT)
        add(part, f'keyboard {k} nut entry', sh(kb_point(kx, ky, NUT_WALL + NUT_T / 2)), (1, 0, 0), SLOT_PATH)
        addnut(part, f'keyboard {k} nut', sh(kb_point(kx, ky, NUT_WALL + 1.2)), tuple(-c for c in WN))
# top-to-base: head in the base counterbore (axis down); nut in the top-shell boss end
for i, (x, y) in enumerate(TOP_BASE_SCREWS):
    add('base_' + side(x), f'top-base {i+1} head', (x, y, HEAD_H), (0, 0, -1), HEAD)
    if False:
        add('top_left', f'top-base {i+1} nut', (x, y, PAD_TOP + NUT_T), (0, 0, -1), NUT)
        addnut('top_left', f'top-base {i+1} nut', (x, y, PAD_TOP + NUT_T / 2), (0, 0, -1))
    else:
        add('top_' + side(x), f'top-base {i+1} nut', (x, y, PAD_TOP + NUT_WALL), (0, 0, 1), SLOT_NUT)
        add('top_' + side(x), f'top-base {i+1} nut entry', (x, y, PAD_TOP + NUT_WALL + NUT_T / 2), (0, 1 if y < D / 2 else -1, 0), SLOT_PATH)
        addnut('top_' + side(x), f'top-base {i+1} nut', (x, y, PAD_TOP + NUT_WALL + 1.2), (0, 0, -1))
# Mini PET posts: nut in the side slot, pulled up; seat = slot ceiling, axis down
for i, (bx, by) in enumerate(MP_HOLES):
    x, y = mp_xy(bx, by); zt = RIM + MP_POST_H
    add('base_' + side(x), f'Mini PET post {i+1} nut', (x, y, zt - 3.0), (0, 0, -1), NUT)
    addnut('base_' + side(x), f'Mini PET post {i+1} nut', (x, y, zt - 3.0 - 1.2), (0, 0, 1))
# base seam ribs: head on the left rib (axis -X), nut in the right rib slot (axis +X)
for i, (yc, zs, ztop) in enumerate(BASE_RIBS):
    add('base_left', f'base seam {i+1} head', (SPLIT_X - RIB_T, yc, zs), (-1, 0, 0), HEAD)
    add('base_right', f'base seam {i+1} nut', (SPLIT_X + 1.2, yc, zs), (1, 0, 0), NUT)
    addnut('base_right', f'base seam {i+1} nut', (SPLIT_X + 1.2 + 1.2, yc, zs), (-1, 0, 0))
# top seam flanges
for i, (y, z) in enumerate(FLANGE_SCREWS):
    add('top_left', f'top seam {i+1} head', (SPLIT_X - FLANGE_T, y, z), (-1, 0, 0), HEAD)
    add('top_right', f'top seam {i+1} nut', (SPLIT_X + 1.2, y, z), (1, 0, 0), NUT)
    addnut('top_right', f'top seam {i+1} nut', (SPLIT_X + 1.2 + 1.2, y, z), (-1, 0, 0))
for k, v in out.items():
    json.dump(v, open(os.path.join(HERE, f'fasteners_{k}.json'), 'w'), indent=1)
    json.dump(nuts[k], open(os.path.join(HERE, f'nuts_{k}.json'), 'w'), indent=1)
    print(k, len(v), 'fasteners,', len(nuts[k]), 'nuts')
