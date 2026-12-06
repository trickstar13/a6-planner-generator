#!/usr/bin/env python3
"""Pile imposition for the free pages: 368 book pages on 46 A4 sheets.

Same pile scheme as impose_monthly.py: print all sheets in order
(double-sided, long-edge), cut each in half, and nest the pieces in
print order into 16-page signatures (4 pieces each) for thread
sewing. 23 signatures x 16 pages = 368 pages (365 + 3 spare).

Because every free page is identical and undated, the order of the
pieces does not actually matter; the mapping below is just one
consistent assignment: signatures 1..11 sit in the top units,
13..23 in the bottom units, and the middle signature (12) sits on
the last 2 sheets (both halves).

Outputs (46 A4 sheets = 92 PDF pages each):
  output/free-half.pdf      sheets in print order
  output/free-half-rev.pdf  sheets in reverse order (see
                            impose_monthly.py). For identical pages
                            the two files are interchangeable.

Requires output/free.pdf (run free.py first). Run from the
repository root:  python3 impose_free.py
"""
import os

from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4, A6

import config

SRC = os.path.join(config.OUTPUT_DIR, "free.pdf")
OUT = os.path.join(config.OUTPUT_DIR, "free-half.pdf")
OUT_REV = os.path.join(config.OUTPUT_DIR, "free-half-rev.pdf")
A4W, A4H = A4
A6W, A6H = A6
UNIT_H = 419.53  # height of one half-sheet unit in pt (148 mm)

N_PAGES = config.FREE_PAGE_COUNT  # 365 dated slots
N_TOTAL = 368                     # padded to whole signatures
N_A4 = 46
SIG = 16                          # pages per signature

reader = PdfReader(SRC)
assert len(reader.pages) == N_PAGES, "free.pdf page count mismatch"
page0 = reader.pages[0]  # all free pages are identical


def book_page(n):
    # Padding pages (366..368) are free pages too, not blanks.
    if 1 <= n <= N_TOTAL:
        return page0
    return None


def a5_sheet(sig_base, j):
    """('L'/'R', 'front'/'back') -> book page number, for piece j
    (1..4) of a 16-page signature starting at sig_base. Fold: front
    side up, left half over the right half. Same mapping as the
    monthly imposition."""
    return {
        ("L", "back"): sig_base + 2 * j - 1,
        ("L", "front"): sig_base + 2 * j,
        ("R", "front"): sig_base + 17 - 2 * j,
        ("R", "back"): sig_base + 18 - 2 * j,
    }


def sheet_units(i):
    """(top unit, bottom unit) page maps for A4 sheet i (0-based)."""
    if i < 44:
        sig = i // 4
        j = i % 4 + 1
        top = a5_sheet(SIG * sig, j)           # signatures 1..11
        bottom = a5_sheet(192 + SIG * sig, j)  # signatures 13..23
        return top, bottom
    # The last 2 sheets carry the middle signature (12, base 176) in
    # both units: sheet 44 = pieces 1,2; sheet 45 = pieces 3,4.
    j = 2 * (i - 44) + 1
    return a5_sheet(176, j), a5_sheet(176, j + 1)


def place(sheet, page, x, y):
    if page is not None:
        sheet.merge_transformed_page(page, (1, 0, 0, 1, x, y))


def build_sheet(writer, i):
    """Append the front and back of A4 sheet i to the writer."""
    top, bottom = sheet_units(i)
    pg = writer.add_blank_page(width=A4W, height=A4H)
    for unit, y in ((bottom, 0), (top, UNIT_H)):
        place(pg, book_page(unit[("L", "front")]), 0, y)
        place(pg, book_page(unit[("R", "front")]), A6W, y)
    pg = writer.add_blank_page(width=A4W, height=A4H)
    for unit, y in ((bottom, 0), (top, UNIT_H)):
        place(pg, book_page(unit[("R", "back")]), 0, y)
        place(pg, book_page(unit[("L", "back")]), A6W, y)


def simulate():
    """Check that every book page is placed exactly once."""
    seen = []
    for i in range(N_A4):
        for unit in sheet_units(i):
            seen.extend(unit.values())
    assert sorted(seen) == list(range(1, N_TOTAL + 1)), \
        "page coverage mismatch"
    print(f"simulation ok: {N_A4} sheets, "
          f"pages 1..{N_TOTAL} covered once each")


def main():
    simulate()
    writer = PdfWriter()
    for i in range(N_A4):
        build_sheet(writer, i)
    with open(OUT, "wb") as f:
        writer.write(f)
    print(f"written: {OUT} ({N_A4} A4 sheets)")

    # Reversed variant (front/back pairs kept together).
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
