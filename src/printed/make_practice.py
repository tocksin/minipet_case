"""Practice strip for heat-staking nuts: four bosses identical to the keyboard bosses in the top shell
(same diameter, nut pocket and screw hole), on a strip the thickness of the deck.
Print: strip flat on the bed, bosses up, no supports, no brim."""
import os
from gen_case import *
from params import *
N, PITCH, H = 4, 14.0, DECK_H - WALL + 1.5            # boss height as in the case (12.9 mm)
def strip():
    parts = [box(0, N * PITCH, 0, PITCH, 0, WALL)]; cuts = []
    for i in range(N):
        x, y = (i + 0.5) * PITCH, PITCH / 2
        parts.append(M.cylinder(H, BOSS_D / 2, BOSS_D / 2, SEG).translate((x, y, WALL - 0.01)))
        top = WALL + H
        cuts.append(M.extrude(hexagon(NUT_AF, 30), NUT_T + 0.01).translate((x, y, top - NUT_T)))
        cuts.append(M.cylinder(9.0, CLEAR_D / 2, CLEAR_D / 2, SEG).translate((x, y, top - 9.0)))
    return ev(union(parts) - union(cuts))
if __name__ == '__main__':
    s = strip(); save_stl(s, os.path.join(OUT, 'nut_staking_practice.stl')); b = s.bounding_box()
    print('nut_staking_practice %.1f x %.1f x %.1f mm, %.2f cm3' % (b[3], b[4], b[5], s.volume() / 1000))
