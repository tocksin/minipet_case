"""MiniPET C64-style case - all dimensions in mm.

Board data below was MEASURED FROM PHOTOS (perspective-corrected), not from a
maker's drawing.  UNVERIFIED: check every value marked (photo) against the real
boards, or with the 1:1 template, before printing.

Case frame: X to the right, Y away from the typist (front = 0), Z up (floor bottom = 0).
"""
import math

# ---------------------------------------------------------------- case
L = 404.0            # width  (C64 is about 404)
D = 233.0            # depth (v3: 11 mm deeper, so the two ribbon plugs clear each other)
RIM = 3.0            # base floor thickness; top shell sits on the floor at Z = RIM
WALL = 2.6           # shell wall and deck thickness
CORNER_R = 10.0      # plan-view corner radius
SPLIT_X = L / 2      # parts split here to fit the 256 mm bed
TILT = 7.0           # keyboard / deck slope, degrees (C64-like)
T = math.radians(TILT)
FRONT_CHAMFER = 6.0  # along the deck, front top edge
REAR_BEVEL = 14.0    # along the deck, rear top edge (breadbin roll-over)

# ---------------------------------------------------------------- keyboard: TexElec Petskey v1.1
# Board 384 x 102 mm (measured by the owner).  Hole centres measured against a ruler beside the
# board edges (rev 2); key positions from the first photo, refitted to those holes (residual
# under 0.5 mm) and checked against the 19.05 mm key pitch.  Still worth a template check.
KW = 384.0
KH = 102.0
KB_X0 = (L - KW) / 2
KB_FRONT_Y = 12.0    # PCB bottom front edge, case Y
KB_FRONT_Z = 9.0     # PCB bottom front edge, case Z
PCB_T = 1.6
DECK_H = 14.0        # deck top, above the keyboard PCB top (MX housing ~11.6 + clearance; estimate)
SWITCH_PINS = 3.5    # pins below the keyboard PCB (estimate)
U = 19.05
KEY_MARGIN = 1.5     # deck opening clearance around the key pitch box
# hole grid: columns (kx from the left edge) and rows (ky from the top/rear edge)
KB_COLS = {'c1': 4.4, 'c2': 44.25, 'c3': 110.0, 'c4': 181.7, 'c5': 250.0, 'c6': 289.3, 'c7': 380.0}
KB_ROWS = {'r1': 3.8, 'r2': 51.5, 'r3': 97.7}
KB_ALL_HOLES = {'TL': ('c1', 'r1'), 'T2': ('c2', 'r1'), 'Ta': ('c3', 'r1'), 'T5': ('c5', 'r1'),
                'T3': ('c6', 'r1'), 'TR': ('c7', 'r1'),
                'ML': ('c1', 'r2'), 'M3': ('c6', 'r2'), 'MR': ('c7', 'r2'),
                'BL': ('c1', 'r3'), 'B2': ('c2', 'r3'), 'Ba': ('c3', 'r3'), 'Bb': ('c4', 'r3'),
                'B3': ('c5', 'r3'), 'B4': ('c6', 'r3'), 'BR': ('c7', 'r3')}
KB_ALL_HOLES = {k: (KB_COLS[c], KB_ROWS[r]) for k, (c, r) in KB_ALL_HOLES.items()}
# the top row mirrors the bottom row, except at c4 where the ribbon connector is (owner).  Holes used for screws.  Not used: T2, Ta, T5,
# Ba, Bb (under the top-row keycaps / the space bar) and the right
# column TR, MR, BR (only 2.7 mm from the keypad caps, no room for a boss).  The right edge is
# pinched between a rib under the deck and fins on the base instead.
KB_HOLES = {k: KB_ALL_HOLES[k] for k in ('TL', 'ML', 'BL', 'B2', 'B3', 'B4', 'M3', 'T3')}
KB_BOSS_CLIP = {'TL': 4.4 + 5.9 / 2}   # boss trimmed flat at this kx (it sits beside the top-row caps)
KB_HOLE_D = 3.2      # confirmed by the owner against the template
# key rows: (kx left edge, kx right edge, ky centre) on the 19.05 mm pitch grid
_R = [11.7 + i * U for i in range(5)]
KEY_ROWS = [
    (18.65 - U / 2, 18.65 + 13 * U + U / 2, _R[0]),       # @ .. ]          (14 x 1u)
    (21.9 - 0.75 * U, 46.8 + 12 * U + U / 2, _R[1]),      # OFF/RVS (1.5u), Q .. >
    (28.4 - 0.75 * U, 265.9 + 0.75 * U, _R[2]),           # SHIFT LOCK (1.5u) .. RETURN (1.5u)
    (36.0 - U, 261.7 + U, _R[3]),                         # L SHIFT .. R SHIFT (2u)
    (78.2 - 0.625 * U, 216.9 + 0.625 * U, _R[4]),         # extra key, space bar, extra key
]
KEYPAD = (310.28 - U / 2, 310.28 + 3 * U + U / 2, 11.65 - U / 2, 11.65 + 4 * U + U / 2)
KB_CONN_KX = (160.0, 208.6)   # ribbon header on the rear edge, top side
# fins on the base that back up the keyboard where it has no screw (kx, ky); 0.3 mm below the PCB
KB_RESTS = [(140.0, 100.5), (215.0, 100.5), (75.0, 3.0), (145.0, 3.0), (230.0, 3.0),
            (381.5, 10.0), (381.5, 51.0), (381.5, 92.0)]
KB_REST_GAP = 0.3
# presser rib under the deck along the right edge (kx range, ky range)
KB_EDGE_RIB = ((380.5, 382.5), (2.0, 100.0))

# ---------------------------------------------------------------- Mini PET (Tynemouth v1.48)
MW, ML = 98.0, 238.4           # holes 5 mm from every edge (owner; photo of the pin test agrees)
MP_HOLE_D = 4.1                # board mounting holes, measured from the pin-test photos (about 4.1 mm)
MP_T = 1.6
# hole spacing from the owner's ruler: 88.0 mm across, 113.5 mm between rows along the board.
MP_HOLES = [(5.0, 5.0), (93.0, 5.0), (5.0, 119.2), (93.0, 119.2), (5.0, 233.4), (93.0, 233.4)]   # 88.0 across, 114.2 between rows: corrected from the printed pin test (was 87.5 and 113.5)
MP_POST_H = 7.5               # board underside at Z = RIM + 7.5
MP_X0 = 159.3                 # case X of board y = 0 (board y runs along +X); jacks end up flush with the right side
MP_Y0 = 123.9                 # case Y of board x = 0 (keyboard-header edge, faces the keyboard)
TAB_OUT = 10.5                # edge-connector tabs stick out past the rear edge (photo)
# connector tabs on the rear edge (board y ranges) and the plug housings around them (photo)
TABS = {'IEEE-488': (28.0, 79.0), 'User port': (113.4, 164.2), 'Datasette': (198.0, 223.2)}
REAR_OPEN = {'IEEE-488': (176.0, 248.0), 'User port': (261.0, 331.0), 'Datasette': (342.0, 392.0)}  # case X
REAR_OPEN_TOP = 21.0
# jacks on the board's far end (board x ranges), they face the right side of the case
JACKS = {'Power': (21.5, 30.0), 'Video': (36.7, 45.5)}
JACK_NOTCH = (MP_Y0 + 18.0, MP_Y0 + 49.0, 28.0)   # case Y range, top Z
# reset / NMI buttons and READY LED (board x, board y)
BUTTONS = {'RESET': (9.1, 96.5), 'NMI': (8.9, 86.5)}
LED = (6.4, 143.2)
MP_HDR = (8.0, 29.0, 79.0)    # keyboard header: board x, board y range

def mp_xy(bx, by):
    return (MP_X0 + by, MP_Y0 + bx)

# ---------------------------------------------------------------- fasteners (M3)
CLEAR_D = 3.8        # loose clearance hole (drop-through)
NUT_AF = 5.9         # loose nut pocket across flats
NUT_T = 2.6          # pocket depth for a 2.4 mm nut
HEAD_D = 7.6         # counterbore for button head + washer
HEAD_H = 2.4
BOSS_D = 9.4
KB_BOSS_D_SLOT = 10.6  # keyboard bosses with a side-entry nut slot (right half)
KB_SLOT_FLOAT = 0.6    # +/- float along X of the screw in those bosses
NUT_WALL = 1.4         # plastic between a slotted nut and the part it clamps
KB_RIGHT_SHIFT = 1.6   # right half: keyboard bosses and key openings moved +X by this much. Measured on the PETG
                       # prints: with the seam closed the right-half holes sat one hole radius toward the seam.
MP_POST_D = 10.4

TOP_BASE_SCREWS = [(40.0, 6.0), (165.0, 6.0), (239.0, 6.0), (364.0, 6.0),
                   (40.0, 227.2), (130.0, 227.2), (254.0, 227.2), (336.5, 227.2)]
PAD_D = 10.0
PAD_TOP = 6.0
LIP_H = 8.0
LIP_T = 1.6
LIP_GAP = 0.25

# base seam ribs: (Y centre, Z of screw axis, rib top)
BASE_RIBS = [(7.1, 9.0, 13.0), (80.0, 7.5, 12.5), (104.0, 7.5, 12.5)]
RIB_T = 5.0          # each half
RIB_LEN = 8.5
# top-shell seam flanges: rear region, (Y, Z) of each screw
FLANGE_Y = (140.0, D)
FLANGE_Z0 = 26.0
FLANGE_T = 4.0
FLANGE_R_EXTRA = 1.2         # extra thickness on the right half's flange, behind the nut slots
FLANGE_SCREWS = [(160.0, 31.0), (200.0, 36.0)]

# ---------------------------------------------------------------- styling (deck top, C64C / C128 family look)
# grooves: depth, flat-bottom width (a short straight bridge when printed face-down), wall angle from the deck
STYLE_GROOVE = dict(depth=1.0, bottom=1.4, wall=60.0)
STYLE_LINES = [((130.0, y), (392.0, y)) for y in (148.0, 158.0, 168.0, 178.0, 188.0)]   # rear grooves, case (X, Y)
BADGE = None                                 # (old outline panel, replaced by the lettered slot)
BADGE_TEXT = 'MINI PET'
BADGE_UNIT = 3.0             # stroke width (mm); cap height is 5 units, joining bar 1 unit
BADGE_CENTRE = (66.0, 159.0) # case (X, Y) of the middle of the word
BADGE_DEPTH = 1.0            # straight-sided slot depth; above it each stroke closes with a 48-degree roof
BADGE_PAD_T = 2.0            # extra deck thickness behind the lettering (inside the case)
BADGE_PAD_MARGIN = 3.0
INSERT_GAP = 0.2             # clearance per side between the slot and the insert
INSERT_T = 1.0               # insert thickness: flush with the deck, resting on the shallowest strokes

# ---------------------------------------------------------------- keyboard plane
S, C = math.sin(T), math.cos(T)
DR = (0.0, C, S)          # along the deck, toward the rear
WN = (0.0, -S, C)         # deck normal, up
KO = (KB_X0, KB_FRONT_Y - PCB_T * S, KB_FRONT_Z + PCB_T * C)   # PCB top, front-left corner

def kb_point(kx, ky, h):
    """keyboard coordinates (kx right, ky from the rear edge toward the typist, h above PCB top)"""
    v = KH - ky
    return (KO[0] + kx, KO[1] + v * DR[1] + h * WN[1], KO[2] + v * DR[2] + h * WN[2])

def zdeck(y):
    p = kb_point(0, KH, DECK_H)
    return p[2] + (y - p[1]) * math.tan(T)
