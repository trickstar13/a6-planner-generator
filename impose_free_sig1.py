#!/usr/bin/env python3
"""One single 16-page signature of free pages (2 A4 sheets).

Print this file 23 times to get the whole free section, one
signature at a time -- safer than printing all 46 sheets at once,
and each printed copy comes out as its own 2-sheet set. All free
pages are identical, so every copy is the same.

Output: output/free-sig1.pdf (2 A4 sheets = 4 PDF pages)

Requires output/free.pdf (run free.py first). Run from the
repository root:  python3 impose_free_sig1.py
"""
import os

from pypdf import PdfWriter
from reportlab.lib.pagesizes import A4, A6

import config
import impose_free as fh

OUT = os.path.join(config.OUTPUT_DIR, "free-sig1.pdf")
A4W, A4H = A4
A6W, A6H = A6


def main():
    writer = PdfWriter()
    # The signature's 4 pieces on 2 sheets:
    # sheet A = pieces 1,2; sheet B = pieces 3,4 (top, bottom unit).
    for top, bottom in ((fh.a5_sheet(0, 1), fh.a5_sheet(0, 2)),
                        (fh.a5_sheet(0, 3), fh.a5_sheet(0, 4))):
        pg = writer.add_blank_page(width=A4W, height=A4H)
        for unit, y in ((bottom, 0), (top, fh.UNIT_H)):
            fh.place(pg, fh.book_page(unit[("L", "front")]), 0, y)
            fh.place(pg, fh.book_page(unit[("R", "front")]), A6W, y)
        pg = writer.add_blank_page(width=A4W, height=A4H)
        for unit, y in ((bottom, 0), (top, fh.UNIT_H)):
            fh.place(pg, fh.book_page(unit[("R", "back")]), 0, y)
            fh.place(pg, fh.book_page(unit[("L", "back")]), A6W, y)
    with open(OUT, "wb") as f:
        writer.write(f)
    print("written:", OUT)


if __name__ == "__main__":
    main()
