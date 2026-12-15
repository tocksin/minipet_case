#!/usr/bin/env python3
"""1:1 check template (US Letter, print at 100 % / 'actual size').  Lay each board on its outline
and check the mounting holes line up with the crosshairs before printing the case."""
import os
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from params import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'MiniPET_case_check_template.pdf')
c = canvas.Canvas(OUT, pagesize=letter)
c.setTitle('MiniPET case - 1:1 board check template')

def scale_bar(x, y):
    c.setLineWidth(0.6); c.line(x * mm, y * mm, (x + 100) * mm, y * mm)
    for i in range(0, 101, 10):
        c.line((x + i) * mm, y * mm, (x + i) * mm, (y + (3 if i % 50 else 5)) * mm)
    c.setFont('Helvetica', 8); c.drawString(x * mm, (y - 4) * mm, '100 mm - measure this first; it must be exactly 100 mm')

def cross(x, y, d):
    c.setLineWidth(0.25); c.circle(x * mm, y * mm, d / 2 * mm)
    c.line((x - 4) * mm, y * mm, (x + 4) * mm, y * mm); c.line(x * mm, (y - 4) * mm, x * mm, (y + 4) * mm)

def rect(x0, y0, x1, y1, dash=None, lw=0.5):
    c.setLineWidth(lw)
    if dash: c.setDash(*dash)
    c.rect(x0 * mm, y0 * mm, (x1 - x0) * mm, (y1 - y0) * mm); c.setDash()

# ---------------- page 1: Mini PET (portrait).  Board shown component side up, keyboard header on the left.
ox, oy = 50.0, 25.0        # board corner (bx = 0, by = ML) at bottom-left; by runs downward on the page
def mp(bx, by): return ox + bx, oy + (ML - by)
c.setFont('Helvetica-Bold', 11); c.drawString(15 * mm, 270 * mm, 'Mini PET v1.48 - component side up, edge connectors to the right (rev 4: measured hole spacing)')
c.setFont('Helvetica', 8)
c.drawString(15 * mm, 265 * mm, 'Outline, holes, tabs and jacks were measured from a photo (UNVERIFIED). Holes should sit under the crosshairs.')
x0, y0 = mp(0, ML); x1, y1 = mp(MW, 0); rect(x0, y0, x1, y1)
c.setFont('Helvetica', 8)
for (bx, by), nm in zip(MP_HOLES, ('TL', 'TR', 'ML', 'MR', 'BL', 'BR')):
    cross(*mp(bx, by), MP_HOLE_D)
    x, y = mp(bx, by)
    s = f'{nm}  ({bx:g}, {by:g})'
    ty = (y - 6) if nm[0] == 'T' else (y + 3)          # keep the text inside the outline
    if nm[1] == 'R':
        c.drawRightString((x - 3) * mm, ty * mm, s)
    else:
        c.drawString((x + 3) * mm, ty * mm, s)
for nm, (a, b) in TABS.items():
    xa, ya = mp(MW, b); xb, yb = mp(MW + TAB_OUT, a); rect(xa, ya, xb, yb, dash=(2, 2))
    c.drawString((xb + 2) * mm, ((ya + yb) / 2) * mm, nm)
for nm, (a, b) in JACKS.items():
    xa, ya = mp(a, ML + 6); xb, yb = mp(b, ML - 10); rect(xa, ya, xb, yb, dash=(1, 1.5))
    c.drawString(xa * mm, (ya - 4) * mm, nm)
xa, ya = mp(MP_HDR[0] - 1.5, MP_HDR[2]); xb, yb = mp(MP_HDR[0] + 1.5, MP_HDR[1]); rect(xa, ya, xb, yb, dash=(1, 1.5))
c.drawString(18 * mm, ((ya + yb) / 2) * mm, 'keyboard header')
scale_bar(15, 12)
c.showPage()

# ---------------- pages 2-3: keyboard, split in two halves at kx = KW / 2 (landscape)
c.setPageSize(landscape(letter))
half = KW / 2
for page, (k0, k1) in enumerate(((0.0, half + 10), (half - 10, KW))):
    ox, oy = 20.0 - k0 + (0 if page == 0 else 30), 60.0
    def kp(kx, ky): return ox + kx, oy + (KH - ky)
    c.setFont('Helvetica-Bold', 11)
    c.drawString(15 * mm, 200 * mm, f'Petskey keyboard, keys up - {"left" if page == 0 else "right"} half (pages overlap by 20 mm at the line)')
    c.setFont('Helvetica', 8)
    c.drawString(15 * mm, 195 * mm, 'Board outline and holes from a photo (UNVERIFIED). Dashed: deck openings in the case top; keycaps must sit inside with a gap all round.')
    c.saveState(); p = c.beginPath()
    p.rect((ox + k0) * mm, 0, (k1 - k0) * mm, 216 * mm); c.clipPath(p, stroke=0)
    xa, ya = kp(0, KH); xb, yb = kp(KW, 0); rect(xa, ya, xb, yb)
    for k, (kx, ky) in KB_HOLES.items():
        cross(*kp(kx, ky), KB_HOLE_D); c.drawString((kp(kx, ky)[0] + 3) * mm, (kp(kx, ky)[1] + 3) * mm, k)
    for k, (kx, ky) in KB_ALL_HOLES.items():
        if k not in KB_HOLES:
            cross(*kp(kx, ky), KB_HOLE_D); c.drawString((kp(kx, ky)[0] + 3) * mm, (kp(kx, ky)[1] + 3) * mm, k + ' (not used)')
    for (x0, x1, kyc) in KEY_ROWS:
        xa, ya = kp(x0 - KEY_MARGIN, kyc + U / 2 + KEY_MARGIN); xb, yb = kp(x1 + KEY_MARGIN, kyc - U / 2 - KEY_MARGIN)
        rect(xa, ya, xb, yb, dash=(2, 2), lw=0.3)
    x0, x1, q0, q1 = KEYPAD
    xa, ya = kp(x0 - KEY_MARGIN, q1 + KEY_MARGIN); xb, yb = kp(x1 + KEY_MARGIN, q0 - KEY_MARGIN); rect(xa, ya, xb, yb, dash=(2, 2), lw=0.3)
    xa, ya = kp(KB_CONN_KX[0], 3); xb, yb = kp(KB_CONN_KX[1], 0); rect(xa, ya, xb, yb, dash=(1, 1.5), lw=0.3)
    c.restoreState()
    xl = ox + half
    c.setLineWidth(0.8); c.setDash(4, 2); c.line(xl * mm, 40 * mm, xl * mm, 180 * mm); c.setDash()
    c.drawString((xl - 18) * mm, 35 * mm, 'align the two pages on this line')
    scale_bar(15, 20)
    c.showPage()
c.save()
print('wrote', OUT)
