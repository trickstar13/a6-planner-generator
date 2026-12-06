#!/usr/bin/env python3
"""Free pages, A6: undated dot-grid pages, one per day.

Design (bilevel: everything is solid black, no grays):
  - On a typical monochrome laser printer, grays are halftoned and
    come out faint and speckled ("kasuri"). So instead of gray lines,
    the grid is drawn with small sparse black dots: 0.4 pt dots at a
    pitch of 5 mm / 4, which coincide at every 5 mm intersection.
  - A guide column after the 2nd cell uses a denser dot pitch
    (5 mm / 8) instead of a solid line.
  - Along the bottom edge, month marks (Jan..Dec) and day marks
    (1..31) are printed small; you circle or fill in the current
    date by hand, which is what makes an undated page a diary page.

Run from the repository root:  python3 free.py
Output: output/free.pdf (FREE_PAGE_COUNT pages, all identical)
"""
import os

from reportlab.lib.pagesizes import A6
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import config

FONT = config.register_font()
W, H = A6  # 105 x 148 mm


def daily_page(c):
    """Draw one free page on the canvas and advance to the next."""
    left = config.FREE_SIDE_MARGIN_MM * mm
    right = left + config.FREE_GRID_W_MM * mm
    bottom = config.FREE_BOTTOM_MM * mm
    top = bottom + config.FREE_HEIGHT_MM * mm

    c.setLineWidth(0.4)
    c.setLineCap(1)  # round caps: a dash of ~0 length becomes a dot
    # dotted horizontal and vertical lines at a 5 mm pitch
    pitch = (5 * mm) / 4
    c.setDash(0.01, pitch - 0.01)
    y = top
    while y >= bottom - 0.01:
        c.line(left, y, right, y)
        y -= 5 * mm
    x = left
    while x <= right + 0.01:
        c.line(x, bottom, x, top)
        x += 5 * mm
    # guide column after the 2nd cell: denser dots
    vpitch = (5 * mm) / 8
    c.setDash(0.01, vpitch - 0.01)
    vx = left + 2 * 5 * mm
    c.line(vx, bottom, vx, top)
    c.setDash()
    c.setLineCap(0)
    # The dash dot at the top-right corner can render clipped; draw
    # it as a full circle so it never chips.
    c.circle(right, top, 0.2, stroke=0, fill=1)

    # date marks along the bottom edge
    c.setFont(FONT, 5.5)
    for i, name in enumerate(config.MONTH_ABBR):
        cx = left + (i + 0.5) * (config.FREE_GRID_W_MM * mm / 12)
        c.drawCentredString(cx,
                            config.FREE_DATE_MONTHS_BASELINE_MM * mm,
                            name)
    c.setFont(FONT, 4.8)
    for i in range(31):
        cx = left + (i + 0.5) * (config.FREE_GRID_W_MM * mm / 31)
        c.drawCentredString(cx,
                            config.FREE_DATE_DAYS_BASELINE_MM * mm,
                            str(i + 1))
    c.showPage()


def main():
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    out = os.path.join(config.OUTPUT_DIR, "free.pdf")
    c = canvas.Canvas(out, pagesize=A6)
    c.setTitle(f"{config.YEAR} Planner - Free pages")
    for _ in range(config.FREE_PAGE_COUNT):
        daily_page(c)
    c.save()
    print("written:", out)


if __name__ == "__main__":
    main()
