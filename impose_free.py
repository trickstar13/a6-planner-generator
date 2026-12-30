#!/usr/bin/env python3
"""All free pages are identical, so sheet order does not matter."""
import os
import shutil

from pypdf import PdfReader, PdfWriter

import config
from imposition import add_sheet, write_pdf

SHEETS_PER_SIGNATURE = 2


def impose(filename, sheets):
    """Write `sheets` A4 sheets of free pages to the output folder."""
    source = PdfReader(os.path.join(config.OUTPUT_DIR, "free.pdf"))
    if len(source.pages) != config.free_page_count():
        raise ValueError("Page count mismatch. Run free.py again.")
    page = source.pages[0]
    piece = ((page, page), (page, page))
    writer = PdfWriter()
    for _ in range(sheets):
        add_sheet(writer, piece, piece)
    path = os.path.join(config.OUTPUT_DIR, filename)
    write_pdf(writer, path)
    return path


def main():
    signatures = config.printed_free_pages() // config.SIGNATURE_PAGES
    path = impose("free-half.pdf", signatures * SHEETS_PER_SIGNATURE)
    # Keep the original filename for workflows that print in reverse.
    shutil.copyfile(path, os.path.join(config.OUTPUT_DIR, "free-half-rev.pdf"))


if __name__ == "__main__":
    main()
