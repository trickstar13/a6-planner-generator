#!/usr/bin/env python3
"""Shared settings for the A6 planner."""
import calendar
import os

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Set a .ttf path here or override it with PLANNER_FONT_PATH.
FONT_PATH = None
FONT_FILE = os.environ.get("PLANNER_FONT_PATH") or FONT_PATH

_registered = False


def register_font():
    """Return the registered font name or Helvetica by default."""
    global _registered
    if FONT_FILE:
        if not _registered:
            pdfmetrics.registerFont(TTFont("PlannerCustom", FONT_FILE))
            _registered = True
        return "PlannerCustom"
    return "Helvetica"


# Calendar
YEAR = 2027
FREE_PAGE_COUNT = 366 if calendar.isleap(YEAR) else 365

SIGNATURE_PAGES = 16  # book pages per signature (4 folded A5 pieces)


def free_page_count():
    count = FREE_PAGE_COUNT
    if type(count) is not int or count < 1:
        raise ValueError("FREE_PAGE_COUNT must be a positive integer")
    return count


def printed_free_pages():
    """Round up to whole signatures for printing."""
    count = free_page_count()
    return -(-count // SIGNATURE_PAGES) * SIGNATURE_PAGES


MONTH_NAMES = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November",
               "December"]
MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

LINE_W = 0.2  # grid line width in points (monthly design)

# Inner width excludes the grid lines so a 22.5 mm photo fits.
MONTHLY_CELL_INNER_W_MM = 22.5
MONTHLY_ROW_H_MM = 23.6
MONTHLY_GRID_BOTTOM_MM = 12    # grid bottom edge above the page bottom
MONTHLY_HEADING_TOP_MM = 9.5   # month heading baseline below the page top

# Leave room below the grid for the two date rows.
FREE_GRID_W_MM = 90            # 18 cells
FREE_SIDE_MARGIN_MM = 7.5
FREE_BOTTOM_MM = 16            # grid bottom edge above the page bottom
FREE_HEIGHT_MM = 125           # 25 rows
FREE_DATE_MONTHS_BASELINE_MM = 10.6  # Jan..Dec row, from the page bottom
FREE_DATE_DAYS_BASELINE_MM = 6.0     # 1..31 row, from the page bottom

OUTPUT_DIR = "output"
