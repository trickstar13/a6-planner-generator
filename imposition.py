"""Shared imposition: place A6 book pages on double-sided A4 sheets.

Each A4 sheet is cut in half horizontally into two A5 pieces, and four
folded pieces nest into one 16-page signature.
"""
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4, A6

A4W, A4H = A4
A6W, A6H = A6

# Half an A4 sheet is 148.5 mm high and A6 is 148 mm, so centre each A6
# page in its half: the cut then falls exactly between the two units.
BOTTOM_Y = (A4H / 2 - A6H) / 2
TOP_Y = A4H / 2 + BOTTOM_Y


def piece_pages(signature, piece):
    """Return ((front left, front right), (back left, back right)) for
    one piece (1 = outermost .. 4 = innermost) of a 16-page signature.

    Folding: front side up, left half over the right half. The back is
    listed as printed, i.e. mirrored by the long-edge flip.
    """
    first = 2 * (piece - 1)
    last = 15 - first
    front = (signature[first + 1], signature[last - 1])
    back = (signature[last], signature[first])
    return front, back


def add_sheet(writer, top, bottom):
    """Append the front and back of one A4 sheet. `top` and `bottom` are
    piece_pages() results; a page of None is left blank."""
    for top_side, bottom_side in zip(top, bottom):
        sheet = writer.add_blank_page(width=A4W, height=A4H)
        for side, y in ((bottom_side, BOTTOM_Y), (top_side, TOP_Y)):
            for page, x in zip(side, (0, A6W)):
                if page is not None:
                    sheet.merge_transformed_page(page, (1, 0, 0, 1, x, y))


def write_pdf(writer, path):
    writer.write(path)
    print(f"written: {path} ({len(writer.pages) // 2} A4 sheets)")


def write_reversed(source, path):
    """Write the sheets of `source` in reverse order, keeping the front
    and back of each sheet together."""
    pages = PdfReader(source).pages
    writer = PdfWriter()
    for front in range(len(pages) - 2, -1, -2):
        writer.add_page(pages[front])
        writer.add_page(pages[front + 1])
    write_pdf(writer, path)
