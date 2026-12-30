"""Run from the repository root:  python3 -m unittest discover tests"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pypdf import PdfReader
from reportlab.lib.pagesizes import A4, A6
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import config
import generate
import impose_monthly
from imposition import piece_pages

A4W, A4H = A4
A6W, A6H = A6


def labels(page):
    """Return [(text, x, y)] for each piece of text on a page."""
    found = []

    def visit(text, cm, tm, font, size):
        if text.strip():
            x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
            y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
            found.append((text.strip(), x, y))

    page.extract_text(visitor_text=visit)
    return found


def layout(page):
    """Return [top left, top right, bottom left, bottom right] labels."""
    grid = [None] * 4
    for text, x, y in labels(page):
        grid[(0 if y > A4H / 2 else 2) + (x > A4W / 2 - 1)] = text
    return grid


class OutputDirTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        patch = mock.patch.object(config, "OUTPUT_DIR", tmp.name)
        patch.start()
        self.addCleanup(patch.stop)

    def read(self, name):
        return PdfReader(self.out / name)


class FreePageCountTest(unittest.TestCase):
    def test_default_follows_leap_year(self):
        source = (ROOT / "config.py").read_text(encoding="utf-8")
        for year, days in ((2027, 365), (2028, 366), (2100, 365)):
            changed = source.replace("YEAR = 2027", f"YEAR = {year}")
            namespace = {}
            exec(changed, namespace)
            self.assertEqual(namespace["YEAR"], year)
            self.assertEqual(namespace["FREE_PAGE_COUNT"], days)

    def test_rounds_up_to_whole_signatures(self):
        for count, printed in ((1, 16), (16, 16), (17, 32), (365, 368),
                               (366, 368), (369, 384)):
            with mock.patch.object(config, "FREE_PAGE_COUNT", count):
                self.assertEqual(config.printed_free_pages(), printed)

    def test_rejects_invalid_counts(self):
        for count in (0, -1, 1.5, True):
            with mock.patch.object(config, "FREE_PAGE_COUNT", count):
                with self.assertRaises(ValueError):
                    config.printed_free_pages()


class ImportTest(unittest.TestCase):
    def test_import_needs_no_files_and_writes_none(self):
        env = {**os.environ, "PYTHONPATH": str(ROOT),
               "PLANNER_FONT_PATH": "missing.ttf"}
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "-c", "import generate"],
                           cwd=tmp, env=env, check=True)
            self.assertEqual(os.listdir(tmp), [])


class ImpositionTest(OutputDirTest):
    def test_folded_pieces_read_in_order(self):
        pieces = [piece_pages(range(1, 17), p) for p in range(1, 5)]
        # Fold each piece left over right: its first leaf is
        # (back right, front left), its last is (front right, back left).
        first = [n for front, back in pieces for n in (back[1], front[0])]
        last = [n for front, back in reversed(pieces)
                for n in (front[1], back[0])]
        self.assertEqual(first + last, list(range(1, 17)))

    def test_monthly_layout_position_and_reverse(self):
        for name, prefix, count in (("monthly", "M", 24), ("free", "F", 1)):
            c = canvas.Canvas(str(self.out / f"{name}.pdf"), pagesize=A6)
            for n in range(1, count + 1):
                c.drawString(0, 0, f"{prefix}{n}")
                c.showPage()
            c.save()
        impose_monthly.main()

        pages = self.read("monthly-pile.pdf").pages
        self.assertEqual([layout(p) for p in pages], [
            # [top left, top right, bottom left, bottom right]
            ["M1", "M14", "M17", "F1"], ["M15", None, "F1", "M16"],
            ["M3", "M12", "M19", "F1"], ["M13", "M2", "F1", "M18"],
            ["M5", "M10", "M21", "F1"], ["M11", "M4", "F1", "M20"],
            ["M7", "M8", "M23", "M24"], ["M9", "M6", "F1", "M22"],
        ])

        # The space below and above each A6 page is equal in both halves.
        margin = (A4H / 2 - A6H) / 2
        self.assertGreater(margin, 0)
        for page in pages:
            for _, x, y in labels(page):
                self.assertAlmostEqual(min(abs(x), abs(x - A6W)), 0, 2)
                self.assertAlmostEqual(y % (A4H / 2), margin, 2)

        reverse = self.read("monthly-pile-rev.pdf").pages
        self.assertEqual([layout(p) for p in reverse],
                         [layout(pages[i]) for i in (6, 7, 4, 5, 2, 3, 0, 1)])


class GenerateTest(OutputDirTest):
    def test_generates_all_files(self):
        with mock.patch.object(config, "FREE_PAGE_COUNT", 17):
            generate.main()
        counts = {p.name: len(PdfReader(p).pages)
                  for p in self.out.iterdir()}
        self.assertEqual(counts, {
            "monthly.pdf": 24, "free.pdf": 17,
            "monthly-pile.pdf": 8, "monthly-pile-rev.pdf": 8,
            "free-half.pdf": 8, "free-half-rev.pdf": 8, "free-sig1.pdf": 4,
        })
        for page in self.read("free-half.pdf").pages:
            self.assertAlmostEqual(float(page.mediabox.width), A4W, 2)
            self.assertAlmostEqual(float(page.mediabox.height), A4H, 2)
            self.assertEqual(page.extract_text().count("Jan"), 4)


if __name__ == "__main__":
    unittest.main()
