#!/usr/bin/env python3
"""The top halves form pages 1–16 and the bottom halves form pages 17–32."""
import os

from pypdf import PdfReader, PdfWriter

import config
from imposition import add_sheet, piece_pages, write_pdf, write_reversed

N_SHEETS = 4


def main():
    monthly = PdfReader(os.path.join(config.OUTPUT_DIR, "monthly.pdf"))
    free = PdfReader(os.path.join(config.OUTPUT_DIR, "free.pdf"))
    if len(monthly.pages) != 24:
        raise ValueError("monthly.pdf must have 24 pages")

    # A blank first page puts January on a left-hand page.
    book = [None, *monthly.pages] + [free.pages[0]] * 7

    writer = PdfWriter()
    for piece in range(1, N_SHEETS + 1):
        top = piece_pages(book[:16], piece)
        bottom = piece_pages(book[16:], piece)
        add_sheet(writer, top, bottom)

    out = os.path.join(config.OUTPUT_DIR, "monthly-pile.pdf")
    write_pdf(writer, out)
    write_reversed(out, os.path.join(config.OUTPUT_DIR,
                                     "monthly-pile-rev.pdf"))


if __name__ == "__main__":
    main()
