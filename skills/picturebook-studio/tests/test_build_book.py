"""Tests for build_book.py, run through its command line on small sample books.

    python3 -m unittest discover -s skills/picturebook-studio/tests
"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "build_book.py"


def page(pid, **fields):
    base = {"id": pid, "layout": "full", "caption": "Still there?", "alt": "A picture.",
            "image": f"art/{pid}.png", "status": "approved", "picture_idea": "an idea",
            "subject": "Pip", "place": "hill", "shot": "wide", "angle": "low", "light": "lamp glow"}
    base.update(fields)
    return base


def sample_pages():
    return [
        {"id": "p01", "layout": "cover", "image": "art/p01.png", "status": "approved", "alt": "The cover."},
        page("p02", chapter=1),
        page("p03", chapter=1, layout="panel", subject="bowl", place="table", shot="close", angle="straight down",
             caption="The soup was cold by the time the moon came up over the hill."),
        page("p04", chapter=2, layout="wordless", caption="", subject="door", place="hall", shot="medium",
             angle="eye level"),
    ]


class BookCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def write_book(self, pages=None, **top):
        pages = sample_pages() if pages is None else pages
        (self.dir / "art").mkdir(exist_ok=True)
        for n, p in enumerate(pages):
            if p.get("image"):
                Image.new("RGB", (1080, 1920), (40 + 30 * n, 60, 90)).save(self.dir / p["image"])
        book = {"title": "Pip and the Lamp", "language": "en", "pages": pages, **top}
        path = self.dir / "book.json"
        path.write_text(json.dumps(book, ensure_ascii=False), encoding="utf-8")
        return path

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                              cwd=self.dir)

    def book(self):
        return json.loads((self.dir / "book.json").read_text(encoding="utf-8"))


class CheckTests(BookCase):
    def test_clean_book_passes(self):
        r = self.run_cli("check", self.write_book())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("4 pages, 4 approved, 0 thing(s) to look at", r.stdout)

    def test_reports_look_alike_pages(self):
        pages = sample_pages() + [page("p05", angle="high")]  # same subject, place and shot as p02
        r = self.run_cli("check", self.write_book(pages))
        self.assertEqual(r.returncode, 1)
        self.assertIn("p05: LOOK-ALIKE of p02", r.stdout)

    def test_reports_caption_that_does_not_fit(self):
        pages = sample_pages()
        pages[1]["caption"] = "word " * 60
        r = self.run_cli("check", self.write_book(pages))
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stdout, r'p02: caption takes \d+ lines, "full" holds 5')

    def test_missing_book_is_an_error(self):
        r = self.run_cli("check", self.dir / "nope.json")
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot read", r.stderr)


class BuildTests(BookCase):
    def test_builds_every_format(self):
        r = self.run_cli("build", self.write_book(), "--format", "pdf,html,epub", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = self.dir / "out"
        pdf = (out / "pip-and-the-lamp.pdf").read_bytes()
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b(?!s)", pdf)), 4)
        text = (out / "pip-and-the-lamp.html").read_text(encoding="utf-8")
        self.assertEqual(text.count("<section>"), 4)
        self.assertIn("Still there?", text)
        with zipfile.ZipFile(out / "pip-and-the-lamp.epub") as z:
            names = z.namelist()
            self.assertEqual(names[0], "mimetype")
            self.assertEqual(sum(n.endswith(".xhtml") and "page" in n for n in names), 4)

    def test_refuses_unapproved_pages_unless_draft(self):
        pages = sample_pages()
        pages[2]["status"] = "drawn"
        book = self.write_book(pages)
        r = self.run_cli("build", book, "-o", self.dir / "out")
        self.assertEqual(r.returncode, 1)
        self.assertIn("p03: not approved yet", r.stderr)
        r = self.run_cli("build", book, "--draft", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.dir / "out" / "pip-and-the-lamp-draft.pdf").is_file())

    def test_refuses_page_without_image_or_alt(self):
        pages = sample_pages()
        del pages[1]["image"]
        del pages[2]["alt"]
        r = self.run_cli("build", self.write_book(pages), "-o", self.dir / "out")
        self.assertEqual(r.returncode, 1)
        self.assertIn("p02: no image yet", r.stderr)
        self.assertIn("p03: needs alt", r.stderr)


class SheetTests(BookCase):
    def test_sheet_of_a_book(self):
        r = self.run_cli("sheet", self.write_book(), "-o", self.dir / "sheet.png")
        self.assertEqual(r.returncode, 0, r.stderr)
        with Image.open(self.dir / "sheet.png") as sheet:
            self.assertGreater(sheet.width, 240 * 4)

    def test_sheet_of_loose_images(self):
        self.write_book()
        r = self.run_cli("sheet", "--images", self.dir / "art/p01.png", self.dir / "art/p02.png",
                         "-o", self.dir / "loose.png")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.dir / "loose.png").is_file())


if __name__ == "__main__":
    unittest.main()
