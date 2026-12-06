#!/usr/bin/env python3
"""Monthly spreads, A6: 12 months x 2 pages = 24 pages.

Layout (monochrome, everything black):
  - Left page:  Mon-Thu (4 columns) + month heading at the top-left,
                a small square with the month number, then the month
                name:  [01] January
  - Right page: Fri-Sun (3 columns). If the month needs 6 rows, the
                week-6 days go into separate boxes in a far-right
                column, bottom-aligned, with a 2 mm gap to the grid,
                so the main grid is always 5 rows at a fixed height.
  - Dates and weekday labels only: no holidays, no lunar calendar,
    no quotes.

Run from the repository root:  python3 monthly.py
Output: output/monthly.pdf
"""
import calendar
import os

from reportlab.lib.pagesizes import A6
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import config

FONT = config.register_font()
W, H = A6  # 105 x 148 mm

# Column pitch = cell inner width + one line width, so the inner
# width of every cell is exactly MONTHLY_CELL_INNER_W_MM.
CW = config.MONTHLY_CELL_INNER_W_MM * mm + config.LINE_W
GX = (W - 4 * CW) / 2  # grid is horizontally centred on the left page
ROW_H = config.MONTHLY_ROW_H_MM * mm
GT = config.MONTHLY_GRID_BOTTOM_MM * mm + 5 * ROW_H  # grid top edge


def draw_grid(c, month, cols, weeks5):
    """Weekday labels, grid lines and date numbers for one page."""
    # weekday labels above the grid
    c.setFont(FONT, 6.8)
    for i, col in enumerate(cols):
        cx = GX + i * CW
        c.drawCentredString(cx + CW / 2, GT + 2.2 * mm,
                            config.WEEKDAYS[col])
    # grid lines
    grid_bottom = GT - 5 * ROW_H
    c.setLineWidth(config.LINE_W)
    for i in range(len(cols) + 1):
        x = GX + i * CW
        c.line(x, grid_bottom, x, GT)
    for r in range(6):
        y = GT - r * ROW_H
        c.line(GX, y, GX + len(cols) * CW, y)
    # date numbers, top-left inside each cell
    for r, week in enumerate(weeks5):
        cell_top = GT - r * ROW_H
        for i, col in enumerate(cols):
            d = week[col]
            if d.month != month:
                continue
            cx = GX + i * CW
            c.setFont(FONT, 7.5)
            c.drawString(cx + 1.2 * mm, cell_top - 3.6 * mm, str(d.day))


def month_label(c, month):
    """One-line heading at the top-left of the left page:
    a 5.5 mm square holding the month number, then the month name."""
    y = H - config.MONTHLY_HEADING_TOP_MM * mm  # heading baseline
    box = 5.5 * mm
    box_bottom = y - 1.2 * mm
    c.setLineWidth(config.LINE_W)
    c.rect(GX, box_bottom, box, box, stroke=1, fill=0)
    c.setFont(FONT, 7)
    # number vertically centred in the box (by cap height)
    baseline = box_bottom + (box - 7 * 0.716) / 2
    c.drawCentredString(GX + box / 2, baseline, f"{month:02d}")
    c.setFont(FONT, 11.5)
    c.drawString(GX + box + 2 * mm, y, config.MONTH_NAMES[month - 1])


def spread(c, month, weeks):
    """Draw one monthly spread (left page, then right page)."""
    overflow = []
    if len(weeks) == 6:
        overflow = [(col, weeks[5][col]) for col in range(7)
                    if weeks[5][col].month == month]
        weeks = weeks[:5]
    grid_bottom = GT - 5 * ROW_H

    # left page: Mon-Thu + heading
    draw_grid(c, month, range(0, 4), weeks)
    month_label(c, month)
    c.showPage()

    # right page: Fri-Sun + week-6 overflow boxes at the far right
    draw_grid(c, month, range(4, 7), weeks)
    lx = GX + 3 * CW + 2 * mm  # 2 mm gap between grid and boxes
    box_w = CW  # same pitch as a grid cell, so inner width matches too
    for k, (col, d) in enumerate(overflow):
        top = grid_bottom + (len(overflow) - k) * ROW_H
        c.setLineWidth(config.LINE_W)
        c.rect(lx, top - ROW_H, box_w, ROW_H, stroke=1, fill=0)
        c.setFont(FONT, 6.8)
        c.drawString(lx + 1.2 * mm, top - 3.6 * mm,
                     config.WEEKDAYS[col])
        c.setFont(FONT, 7.5)
        c.drawRightString(lx + box_w - 1.2 * mm, top - 3.6 * mm,
                          str(d.day))
    c.showPage()


def main():
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    out = os.path.join(config.OUTPUT_DIR, "monthly.pdf")
    cal = calendar.Calendar(firstweekday=0)  # Monday start
    c = canvas.Canvas(out, pagesize=A6)
    c.setTitle(f"{config.YEAR} Planner - Monthly")
    for m in range(1, 13):
        spread(c, m, cal.monthdatescalendar(config.YEAR, m))
    c.save()
    print("written:", out)


if __name__ == "__main__":
    main()
