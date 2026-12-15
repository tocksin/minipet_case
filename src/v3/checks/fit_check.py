# fit_check.py - collision check of the assembled case against envelope models of both boards
import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import gen_case as g
from params import *
M = g.M

def kb(sol):            # solid in keyboard (kx, v = KH - ky, h) coordinates
    return g.kb_solid(sol)

def kbox(kx0, kx1, ky0, ky1, h0, h1):
    return kb(g.box(kx0, kx1, KH - ky1, KH - ky0, h0, h1))

def keyboard_model():
    parts = {'keyboard PCB': kbox(0, KW, 0, KH, -PCB_T, 0)}
    caps, housings, pins = [], [], []
    def keyrow(x0, x1, kyc):
        caps.append(kbox(x0 + 0.45, x1 - 0.45, kyc - 9.1, kyc + 9.1, 12.0, 24.0))      # caps, from fully pressed to top
        housings.append(kbox(x0 + 2.0, x1 - 2.0, kyc - 7.8, kyc + 7.8, 0, 11.6))
        pins.append(kbox(x0 + 4.0, x1 - 4.0, kyc - 5.5, kyc + 5.5, -PCB_T - SWITCH_PINS, -PCB_T))
    for (x0, x1, kyc) in KEY_ROWS:
        keyrow(x0, x1, kyc)
    x0, x1, k0, k1 = KEYPAD
    for j in range(5):
        keyrow(x0, x1, 12.5 + j * U)
    parts['keycaps (pressed..top)'] = g.union(caps)
    parts['switch housings'] = g.union(housings)
    parts['switch pins under PCB'] = g.union(pins)
    parts['keyboard ribbon plug'] = kbox(KB_CONN_KX[0], KB_CONN_KX[1], -9.0, 3.0, -2.5, 7.0)
    return parts

def mbox(bx0, bx1, by0, by1, z0, z1):
    x0, y0 = mp_xy(bx0, by0); x1, y1 = mp_xy(bx1, by1)
    return g.box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1)

def minipet_model():
    zb = RIM + MP_POST_H; zt = zb + MP_T
    p = {'Mini PET PCB': mbox(0, MW, 0, ML, zb, zt),
         'Mini PET parts (10 mm envelope)': mbox(1.5, MW - 1.5, 1.5, ML - 1.5, zt, zt + 10.0),
         'Mini PET keyboard header + ribbon plug': mbox(MP_HDR[0] - 4, MP_HDR[0] + 4, MP_HDR[1] - 2, MP_HDR[2] + 2, zt, zt + 20.0)}
    for nm, (a, b) in TABS.items():
        p[f'{nm} tab'] = mbox(MW, MW + TAB_OUT, a, b, zb, zt)
    for nm, (a, b) in JACKS.items():
        p[f'{nm} jack'] = mbox(a, b, ML - 12, ML + (4.5 if nm == 'Power' else 6.9), zt, zt + (11 if nm == 'Power' else 13))
    return p

if __name__ == '__main__':
    base = g.base()
    tl, _ = g.halves(g.top_shell(slot_nuts=True)); _, tr = g.halves(g.top_shell(kb_dx=KB_RIGHT_SHIFT, slot_nuts=True))
    top = tl + tr
    # The printed PETG top halves come out short, so with the seam closed the real keyboard sits KB_RIGHT_SHIFT
    # further along X relative to the right half than the model's nominal position.  Check each half against
    # the keyboard where it really is for that half.
    kb = keyboard_model(); mp = minipet_model()
    kb_r = {k: v.translate((KB_RIGHT_SHIFT, 0, 0)) for k, v in kb.items()}
    boards = {**kb, **mp}
    bad = 0
    def hit(bn, bs, cn, cs):
        global bad
        v = (bs ^ cs).volume()
        if v > 0.01:
            bad += 1; bb = (bs ^ cs).bounding_box()
            print(f'  COLLISION {bn} x {cn}: {v:.2f} mm3 at x {bb[0]:.1f}..{bb[3]:.1f} y {bb[1]:.1f}..{bb[4]:.1f} z {bb[2]:.1f}..{bb[5]:.1f}')
    for bn, bs in kb.items(): hit(bn, bs, 'top left half', tl); hit(bn, bs, 'base', base)
    for bn, bs in kb_r.items(): hit(bn + ' (as it sits in the right half)', bs, 'top right half', tr); hit(bn + ' (shifted)', bs, 'base', base)
    for bn, bs in mp.items(): hit(bn, bs, 'top shell', top); hit(bn, bs, 'base', base)
    # the boards must not hit each other either: at least 2 mm between anything on the keyboard and anything on the Mini PET
    for kn, ks in kb_r.items():
        for mn, ms in mp.items():
            d = ks.min_gap(ms, 50.0)
            if d < 2.0: bad += 1; print(f'  BOARD CLASH {kn} x {mn}: gap {d:.2f} mm (need 2.0)')
            elif d < 10.0: print(f'  ok   {kn} to {mn}: {d:.1f} mm')
    # the two case parts must not overlap each other either
    v = (top ^ base).volume()
    if v > 0.01: bad += 1; print(f'  COLLISION top shell x base: {v:.2f} mm3')
    # clearance from the deck openings to the keycaps (horizontal)
    caps = boards['keycaps (pressed..top)']
    grown = g.kb_solid(g.M.extrude(g.key_openings_cs()[0] + g.key_openings_cs()[1], 1))  # (only for reporting)
    print('fit check:', 'PASS' if bad == 0 else f'FAIL ({bad})')
    # export board models for previews
    for nm, s in (('_boards_keyboard', g.union([v for k, v in boards.items() if 'Mini PET' not in k and 'tab' not in k and 'jack' not in k])),
                  ('_boards_minipet', g.union([v for k, v in boards.items() if 'Mini PET' in k or 'tab' in k or 'jack' in k]))):
        g.save_stl(s, os.path.join(HERE, '..', 'stl', nm + '.stl'))
