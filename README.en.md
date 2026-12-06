# a6-planner-generator

A set of Python scripts that generate PDFs for a simple A6 planner: print double-sided on A4 paper and bind by hand with thread (sewn binding).

It produces two kinds of pages:

- **Monthly spreads**: Monday–Thursday on the left page, Friday–Sunday on the right. Dates and weekdays only — no holidays, no rokuyo, no quotes. Months that need six weeks put the extra days in a spare column at the right edge of the right page, so the grid always stays at five rows.
- **Free pages**: an undated 5 mm dot grid. Along the bottom edge, month marks (Jan–Dec) and day marks (1–31) are printed, so you can circle or fill in the date by hand — an undated diary format.

Print the A4 sheets, cut each one in half, fold and nest the pieces, sew them together, and you get an A6 book of about 400 pages.

A monthly spread (August 2027 — the sixth-week overflow days sit in the spare column at the right edge):

![Monthly spread](images/monthly-spread.svg)

A free-page spread:

![Free pages spread](images/free-spread.svg)

## How this repository is meant to be used

This is not so much a finished, general-purpose generator as a **worked example / reference implementation**. The intended use: if you want a planner like this in your own size and design, have your AI assistant (Muse, etc.) read this code, tell it "I want something like this," and let it generate a customized version for you.

You can of course also run the scripts as they are.

## Requirements

- Python 3
- reportlab, pypdf

```bash
pip install -r requirements.txt
```

## Fonts

The default font is **Helvetica** (built into reportlab, no font file needed).

To use your own font, provide a TrueType (.ttf) file and point to it with an environment variable:

```bash
PLANNER_FONT_PATH=/path/to/YourFont.ttf python3 monthly.py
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

Run from the repository root, in order. All output goes to `output/`.

| Script | What it does | Output |
|---|---|---|
| `python3 monthly.py` | Monthly pages (A6, 12 months as spreads) | `output/monthly.pdf` (24 pages) |
| `python3 free.py` | Free pages (A6, undated) | `output/free.pdf` (365 pages) |
| `python3 impose_monthly.py` | Imposition for the monthly section (pile scheme, see below) | `output/monthly-pile.pdf`, `output/monthly-pile-rev.pdf` (A4, 4 sheets each) |
| `python3 impose_free.py` | Imposition for the free pages (pile scheme) | `output/free-half.pdf`, `output/free-half-rev.pdf` (A4, 46 sheets each) |
| `python3 impose_free_sig1.py` | Imposition for a single free-page signature | `output/free-sig1.pdf` (A4, 2 sheets) |

The imposition scripts need the A6 source PDFs, so run `monthly.py` and `free.py` first.

`free-sig1.pdf` contains one 16-page signature. Print it 23 times to get the whole free section (46 sheets) — handy if you don't want to print everything at once, or want to bind a little at a time.

Files with `-rev` have the A4 sheet order reversed (front/back pairs kept together), so you don't have to restack the printer output in reverse. The monthly section is normally printed from the `-rev` file. For the free pages, every page looks the same, so the normal and `-rev` versions are effectively identical.

## The pile imposition scheme

The imposition assumes this binding workflow: cut, fold, nest, sew.

1. Print all A4 sheets double-sided (**long-edge binding**) and stack them in print order.
2. Cut each sheet in half horizontally.
3. **The top halves form the first half of the book; the bottom halves form the second half.**
4. Within each pile, take the pieces in print order, four at a time, and nest them to make a 16-page signature. To fold a piece: front side up, fold the left half over the right half (the front sides meet inside).
5. Sew the signatures together in order.

The monthly section is 4 A4 sheets = 32 book pages (page 1 is blank, pages 2–25 are the monthly spreads, pages 26–32 are filled with the free-page design). The free section is 46 A4 sheets = 368 pages (365 days plus 3 spare), as 23 signatures of 16 pages.

In total: 50 sheets of paper, 25 signatures (2 monthly + 23 free).

## Customization

The main parameters are collected in `config.py`:

- `YEAR`: the target year
- `FREE_PAGE_COUNT`: number of free pages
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
