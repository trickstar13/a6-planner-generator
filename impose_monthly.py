#!/usr/bin/env python3
"""Pile imposition for the monthly block (32 book pages).

How the pile scheme works:
  1. Print all A4 sheets double-sided (long-edge binding), in order.
  2. Cut every sheet in half horizontally.
  3. The pile of TOP halves is the first half of the book
     (book pages 1..16); the pile of BOTTOM halves is the second
     half (pages 17..32).
  4. Each pile is ONE 16-page signature: nest its 4 pieces in print
     order (piece 1 outermost), fold, and thread-sew.

Each A4 sheet therefore carries one piece of each half: sheet i's
top unit is piece i+1 of the first signature, its bottom unit is
piece i+1 of the second signature.

Book pages: 1 = blank (the back of the January left page),
2..25 = the monthly spreads (from output/monthly.pdf),
26..32 = filler pages, which use the free-page design
(from output/free.pdf) instead of being blank.

Folding a piece: front side up, fold the left half over the right
half (the two front sides meet inside). For piece j (1..4) of a
16-page signature with base page b:
    L back = b+2j-1,  L front = b+2j,
    R front = b+17-2j, R back = b+18-2j.
On the front of an A4 sheet each unit reads [L front | R front];
on the back (the long-edge flip mirrors x) it reads [R back | L back].

Outputs (4 A4 sheets = 8 PDF pages each):
  output/monthly-pile.pdf      sheets in print order
  output/monthly-pile-rev.pdf  sheets in reverse order (front/back
                               pairs kept together), so the printer's
                               output pile is already in nesting
                               order and needs no restacking.

Requires output/monthly.pdf and output/free.pdf (run monthly.py and
free.py first). Run from the repository root:
  python3 impose_monthly.py
"""
import os

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4, A6

import config

SRC = os.path.join(config.OUTPUT_DIR, "monthly.pdf")
FREE_SRC = os.path.join(config.OUTPUT_DIR, "free.pdf")
OUT = os.path.join(config.OUTPUT_DIR, "monthly-pile.pdf")
OUT_REV = os.path.join(config.OUTPUT_DIR, "monthly-pile-rev.pdf")
A4W, A4H = A4
A6W, A6H = A6
UNIT_H = 419.53  # height of one half-sheet unit in pt (148 mm)

N_A4 = 4

reader = PdfReader(SRC)
assert len(reader.pages) == 24, "monthly.pdf must have 24 pages"
free_page = PdfReader(FREE_SRC).pages[0]


def book_page(n):
    """Map a book page number (1..32) to a source PDF page."""
    if n == 1:
        return None  # page 1 stays pure blank
    if 2 <= n <= 25:
        return reader.pages[n - 2]
    return free_page  # filler pages 26..32 use the free-page design


def a5_sheet(sig_base, j):
    """('L'/'R', 'front'/'back') -> book page number, for piece j
    (1..4) of a 16-page signature starting at sig_base."""
    return {
        ("L", "back"): sig_base + 2 * j - 1,
        ("L", "front"): sig_base + 2 * j,
        ("R", "front"): sig_base + 17 - 2 * j,
        ("R", "back"): sig_base + 18 - 2 * j,
    }


def place(sheet, page, x, y):
    if page is not None:
        sheet.merge_transformed_page(page, (1, 0, 0, 1, x, y))


def main():
    writer = PdfWriter()
    for i in range(N_A4):
        j = i + 1
        top = a5_sheet(0, j)      # first signature: pages 1..16
        bottom = a5_sheet(16, j)  # second signature: pages 17..32
        # front of the A4 sheet
        pg = writer.add_blank_page(width=A4W, height=A4H)
        for unit, y in ((bottom, 0), (top, UNIT_H)):
            place(pg, book_page(unit[("L", "front")]), 0, y)
            place(pg, book_page(unit[("R", "front")]), A6W, y)
        # back of the A4 sheet (panels swap: long-edge flip mirrors x)
        pg = writer.add_blank_page(width=A4W, height=A4H)
        for unit, y in ((bottom, 0), (top, UNIT_H)):
            place(pg, book_page(unit[("R", "back")]), 0, y)
            place(pg, book_page(unit[("L", "back")]), A6W, y)
    with open(OUT, "wb") as f:
        writer.write(f)
    print("written:", OUT)

    # Reversed variant: A4 sheets in reverse order, front/back pairs
    # kept together, so the output pile needs no reverse restacking.
    pages = PdfReader(OUT).pages
    rev = PdfWriter()
    for s in reversed(range(N_A4)):
        rev.add_page(pages[2 * s])
        rev.add_page(pages[2 * s + 1])
    with open(OUT_REV, "wb") as f:
        rev.write(f)
    print("written:", OUT_REV)


if __name__ == "__main__":
    main()
