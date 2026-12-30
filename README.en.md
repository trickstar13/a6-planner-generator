# a6-planner-generator

A set of Python scripts that generate PDFs for a simple A6 planner: print double-sided on A4 paper and bind by hand with thread (sewn binding).

It produces two kinds of pages:

- **Monthly spreads**: Monday–Thursday on the left page, Friday–Sunday on the right. Dates and weekdays only — no holidays, no rokuyo, no quotes. Months that need six weeks put the extra days in a spare column at the right edge of the right page, so the grid always stays at five rows.
- **Free pages**: an undated 5 mm dot grid. Along the bottom edge, month marks (Jan–Dec) and day marks (1–31) are printed, so you can circle or fill in the date by hand — an undated diary format.

Print the A4 sheets, cut each one in half, fold and nest the pieces, sew them together, and you get an A6 book of about 400 pages.

A monthly spread (August 2027 — the sixth-week overflow days sit in the spare column at the right edge):

![Monthly spread](images/monthly-spread.png)

A free-page spread:

![Free pages spread](images/free-spread.png)

[How I made my 2027 planner](https://www.pentaprogram.tokyo/blog/handmade-planner-2027/) (in Japanese)

## How this repository is meant to be used

This is not so much a finished, general-purpose generator as a **worked example / reference implementation**. The intended use: if you want a planner like this in your own size and design, have your AI assistant (Muse, etc.) read this code, tell it "I want something like this," and let it generate a customized version for you.

You can of course also run the scripts as they are.

## Requirements

- Python 3.10 or later
- reportlab, pypdf (`requirements.txt` pins the tested versions)

```bash
python3 -m pip install -r requirements.txt
```

## Fonts

The default font is **Helvetica** (built into reportlab, no font file needed).

To use your own font, provide a TrueType (.ttf) file and point to it with an environment variable:

```bash
PLANNER_FONT_PATH=/path/to/YourFont.ttf python3 generate.py
```

You can also set `FONT_PATH` directly in `config.py`.

Notes:

- CFF-based .otf files cannot be read by reportlab. Convert them to .ttf with the included `otf2ttf.py` (requires fontTools and cu2qu):

  ```bash
  pip install fonttools cu2qu
  python3 otf2ttf.py YourFont.otf YourFont.ttf
  ```

- The author's own copy was typeset in DIN Next LT Pro (a commercial font). **No commercial fonts are included in this repository** — please supply your own. The `fonts/` folder and `*.ttf` / `*.otf` files are excluded via `.gitignore`.

## Running the scripts

Run this from the repository root. All PDFs are written to `output/`.

```bash
python3 generate.py
```

| Output | Contents | To generate it separately |
|---|---|---|
| `output/monthly.pdf` | Monthly source pages (A6, 24 pages) | `python3 monthly.py` |
| `output/free.pdf` | Free source pages (A6, 365 pages) | `python3 free.py` |
| `output/monthly-pile.pdf` | Monthly section for printing (A4, 4 sheets) | `python3 impose_monthly.py` |
| `output/monthly-pile-rev.pdf` | Same, with the sheet order reversed | same as above |
| `output/free-half.pdf` | Free pages for printing (A4, 46 sheets) | `python3 impose_free.py` |
| `output/free-half-rev.pdf` | Compatibility copy (all pages are identical) | `python3 impose_free.py` |
| `output/free-sig1.pdf` | One free-page signature (A4, 2 sheets) | `python3 impose_free_sig1.py` |

Page and sheet counts are for the default settings. When generating files separately, run `monthly.py` and `free.py` first.

Print these two:

- **Monthly section**: `monthly-pile-rev.pdf`, for printers that deliver pages face down; turn the whole pile over and it is in folding order. If yours delivers them face up, use `monthly-pile.pdf`.
- **Free pages**: either `free-half.pdf` once, or `free-sig1.pdf` once per signature (23 times by default). Every page is identical, so sheet order does not matter.

## Printing and binding

1. Print on A4 at **100% scale ("Actual size")**, **double-sided, long-edge binding**. Turn off "Fit to page" and any other scaling. Print one sheet first and check that the inside of a monthly cell is 22.5 mm wide.
2. Cut each sheet horizontally at mid-height (148.5 mm from the top) into two A5 pieces. Each A6 page is centred in its half, leaving about 0.25 mm of extra paper above and below it.
3. Group the pieces in fours. Four pieces make one 16-page signature.
   - **Monthly section**: the four top halves are the first signature (pages 1–16) and the four bottom halves are the second (pages 17–32). Keep the two groups separate and in order.
   - **Free pages**: any four pieces will do.
4. Keep the four pieces stacked and fold them together, **bringing the left half over onto the right half**. For the monthly section, check the stack before folding:
   - First signature: the top piece shows April, Monday–Thursday (left) and Friday–Sunday (right); the bottom piece shows January, Monday–Thursday (left) and July, Friday–Sunday (right).
   - Second signature: the top piece shows December, Monday–Thursday (left) and Friday–Sunday (right); the bottom piece shows September, Monday–Thursday (left) and a free page (right).
5. Stack the signatures in order (first monthly, second monthly, then free pages) and sew them together.

The monthly section has 32 pages (page 1 is blank, pages 2–25 are the monthly spreads, pages 26–32 use the free-page design). The free section has 368 pages (365 days in 2027 plus 3 spare) in 23 signatures of 16 pages. In total: 50 sheets of paper and 25 signatures.

## Customization

The main parameters are collected in `config.py`:

- `YEAR`: the target year
- `FREE_PAGE_COUNT`: number of free pages. Defaults to the number of days in the target year (365, or 366 in a leap year). Any positive integer works; it is rounded up to a multiple of 16 for printing
- `LINE_W`: monthly grid line width (pt)
- Monthly geometry: cell inner width (`MONTHLY_CELL_INNER_W_MM`, default 22.5 mm — in the author's copy this matches the width of the photos pasted into the cells), cell height, bottom margin
- Free-page geometry: grid width/height, bottom margin, date-mark positions

Design notes:

- **Bilevel (black only)**: on a home monochrome laser printer, grays are halftoned and come out faint and speckled. The free-page grid is therefore drawn not as gray lines but as rows of tiny black dots.
- **Monthly cell inner width**: the column pitch is "inner width + line width," so the inside of each cell measures exactly the specified size.

## License

MIT License (see `LICENSE`).

Note: font files themselves are not covered by this repository's license. Please follow the license of your own fonts.

## Author

[Pentaprogram](https://www.pentaprogram.tokyo/)
