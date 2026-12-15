"""Mini PET fit test: six pins on a thin frame, plus everything that stands next to the board's edges in the case.
The surroundings are a slice of the real case models (top shell and base) at board height: the rear wall with
its three connector openings, the side wall with its jack notch, the two rear screw bosses, the posts and edge
rests, and the keyboard support fins in front.  Print: frame flat on the bed, no supports, no brim."""
import os, numpy as np
from gen_case import *
from params import *
FRAME_T, STRIP_W = 0.4, 5.0          # frame: two layers thick
PIN_D, PIN_H = 3.4, 3.0              # holes are about 4.1 mm: 0.35 mm clearance per side
Z_BOARD = RIM + MP_POST_H            # board underside in the case
SHOULDER_H = 2.4                     # the same surface in the test piece
ZC = Z_BOARD - SHOULDER_H            # case Z that becomes the bed
WALL_TOP = Z_BOARD + PCB_T + 7.0     # walls stand 7 mm above the board top; the openings are open-topped here
X0, X1, Y0, Y1 = MP_X0 - 4.0, L, MP_Y0 - 4.5, D
def test_piece():
    region = box(X0, X1, Y0, Y1, ZC, WALL_TOP)
    around = ev((top_shell() + base()) ^ region)
    h = STRIP_W / 2
    xs = sorted({MP_X0 + by for _, by in MP_HOLES}); ys = sorted({MP_Y0 + bx for bx, _ in MP_HOLES})
    fr = [box(xs[0] - h, X1, y - h, y + h, ZC, ZC + FRAME_T) for y in ys]                       # rows, out to the side wall
    fr += [box(x - h, x + h, Y0, Y1, ZC, ZC + FRAME_T) for x in xs]                            # columns, fins to rear wall
    fr += [box(X0, X1, Y1 - 8.0, Y1, ZC, ZC + FRAME_T), box(X1 - 12.0, X1, Y0, Y1, ZC, ZC + FRAME_T),
           box(X0, X1, Y0, ys[0] + h, ZC, ZC + FRAME_T)]                                         # under the walls and the fins
    pins = []
    for bx, by in MP_HOLES:
        x, y = mp_xy(bx, by)
        pins.append(cyl_z(x, y, ZC, Z_BOARD + PIN_H - 0.5, PIN_D))
        pins.append(cyl_z(x, y, ZC, Z_BOARD, CLEAR_D + 0.4))                 # fill the post's screw hole
        pins.append(M.cylinder(0.5, PIN_D / 2, PIN_D / 2 - 0.4, 48).translate((x, y, Z_BOARD + PIN_H - 0.51)))
    fill = [cyl_z(x, y, ZC, WALL_TOP, 7.6) for x, y in TOP_BASE_SCREWS if X0 < x < X1 and Y0 < y < Y1]   # bosses solid: no nut pocket here
    t = ev(union([around] + fr + pins + fill) ^ box(X0, X1, Y0, Y1, ZC, 99))
    parts = t.decompose(); keep = max(parts, key=lambda p: p.volume())
    for p in parts:
        if p is not keep: print('  LOOSE piece dropped: %.1f mm3, bbox' % p.volume(), np.round(p.bounding_box(), 1))
    return keep
if __name__ == '__main__':
    t = test_piece(); bb = t.bounding_box(); off = (-bb[0], -bb[1], -bb[2])
    p = t.translate(off); save_stl(p, os.path.join(OUT, 'minipet_fit_test.stl'))
    json.dump({'t': list(off)}, open(os.path.join(OUT, 'fit_test_frame.json'), 'w'))
    b2 = p.bounding_box(); print('minipet_fit_test %.1f x %.1f x %.1f mm, volume %.2f cm3' % (b2[3], b2[4], b2[5], p.volume() / 1000))
