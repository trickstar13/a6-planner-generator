#!/usr/bin/env python3
"""Shared configuration for the planner generator.

Everything you are likely to customize lives in this file: the year,
the font, the line width, and the page geometry of both designs
(monthly spreads and free pages). All other modules read their
parameters from here.
"""
import os

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ----------------------------------------------------------------------
# Font
#
# Default: Helvetica, which is built into reportlab (and every PDF
# reader), so no font file is needed.
#
# To use your own font, point the generator at a TrueType (.ttf) file,
# either with the environment variable:
#
#     PLANNER_FONT_PATH=/path/to/YourFont.ttf python3 monthly.py
#
# or by setting FONT_PATH below:
FONT_PATH = None
#
# Note: reportlab's TTFont only accepts TrueType-flavored fonts. If
# your font is a CFF-based .otf (many commercial fonts are), convert
# it to .ttf first with the bundled helper:
#
#     python3 otf2ttf.py YourFont.otf YourFont.ttf
#
# Commercial fonts are NOT included in this repository; bring your own.
# ----------------------------------------------------------------------
FONT_FILE = os.environ.get("PLANNER_FONT_PATH") or FONT_PATH

_registered = False


def register_font():
    """Register the configured font (if any) and return the font name
    to draw with. Falls back to Helvetica when no font file is set."""
    global _registered
    if FONT_FILE:
        if not _registered:
            pdfmetrics.registerFont(TTFont("PlannerCustom", FONT_FILE))
            _registered = True
        return "PlannerCustom"
    return "Helvetica"


# ----------------------------------------------------------------------
# Calendar
# ----------------------------------------------------------------------
YEAR = 2027
FREE_PAGE_COUNT = 365  # one undated free page per day

MONTH_NAMES = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November",
               "December"]
MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
# 3-letter weekday abbreviations, no period, Monday first.
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

# ----------------------------------------------------------------------
# Drawing style
# ----------------------------------------------------------------------
LINE_W = 0.2  # grid line width in points (monthly design)

# ----------------------------------------------------------------------
# Monthly design geometry (A6 page, all values in mm)
#
# The grid is 5 rows for every month. Months that need 6 rows put
# their week-6 days in a separate column on the right page instead
# (see monthly.py), so the row height never changes.
#
# Each cell's INNER width is exactly CELL_INNER_W_MM: the column pitch
# is inner width + one line width, so a photo/sticker of that width
# fits inside the cell lines with no gap. (The author's layout was
# sized for a 22.5 mm wide photo print.)
# ----------------------------------------------------------------------
MONTHLY_CELL_INNER_W_MM = 22.5
MONTHLY_ROW_H_MM = 23.6        # cell height
MONTHLY_GRID_BOTTOM_MM = 12    # grid bottom edge above the page bottom
MONTHLY_HEADING_TOP_MM = 9.5   # month heading baseline below the page top

# ----------------------------------------------------------------------
# Free page geometry (A6 page, all values in mm)
#
# Dot grid of 5 mm cells. The bottom edge carries month (Jan..Dec)
# and day (1..31) marks to circle or fill in by hand, so the grid
# sits higher than the monthly grid to leave the marks some air.
# ----------------------------------------------------------------------
FREE_GRID_W_MM = 90            # 18 cells
FREE_SIDE_MARGIN_MM = 7.5
FREE_BOTTOM_MM = 16            # grid bottom edge above the page bottom
FREE_HEIGHT_MM = 125           # 25 rows
FREE_DATE_MONTHS_BASELINE_MM = 10.6  # Jan..Dec row, from the page bottom
FREE_DATE_DAYS_BASELINE_MM = 6.0     # 1..31 row, from the page bottom

# ----------------------------------------------------------------------
# Output
# ----------------------------------------------------------------------
OUTPUT_DIR = "output"
