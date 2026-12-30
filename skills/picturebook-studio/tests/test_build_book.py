"""Tests for build_book.py, run through its command line on small sample books.

    python3 -m unittest discover -s skills/picturebook-studio/tests
"""
import json
import os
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

    def run_cli(self, *args, env=None):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                              cwd=self.dir, env={**os.environ, **(env or {})})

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

    def test_reports_a_page_marked_drawn_without_a_picture(self):
        pages = sample_pages()
        pages[1]["art"] = pages[1].pop("image")  # the wrong key
        r = self.run_cli("check", self.write_book(pages))
        self.assertIn('p02: marked approved, but "image" names no picture', r.stdout)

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


class DividerTests(BookCase):
    def divided(self, **fields):
        pages = sample_pages()
        pages.insert(1, {"id": "d1", "layout": "divider", "chapter": 1, "thumb": "p02",
                         "caption": "Chapter 1\nThe Box\nShe had not meant to keep the lamp.", **fields})
        return pages + [{"id": "end", "layout": "divider", "chapter": 2, "caption": "The End"}]

    def test_needs_no_picture_or_approval_and_builds_in_every_format(self):
        book = self.write_book(self.divided())
        r = self.run_cli("check", book)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = self.run_cli("build", book, "--format", "pdf,html,epub", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('alt="Chapter 1 The Box She had not meant to keep the lamp."',
                      (self.dir / "out/pip-and-the-lamp.html").read_text(encoding="utf-8"))

    def test_picture_follows_the_page_it_names(self):
        book = self.write_book(self.divided())
        centre = []
        for color in ((200, 30, 30), (30, 30, 200)):
            Image.new("RGB", (1080, 1920), color).save(self.dir / "art/p02.png")
            self.assertEqual(self.run_cli("sheet", book, "-o", self.dir / "s.png").returncode, 0)
            with Image.open(self.dir / "s.png") as s:
                centre.append(s.getpixel((12 + 252 + 120, 12 + 22 + 213)))
        self.assertGreater(centre[0][0], 150)
        self.assertGreater(centre[1][2], 150)

    def test_names_what_is_wrong(self):
        for fields, message in (({"thumb": "p99"}, 'thumb must name a page with a picture, not "p99"'),
                                ({"caption": ""}, "d1: no text"),
                                ({"caption": "One\nTwo\n" + "word " * 120}, "do not fit on a divider")):
            r = self.run_cli("check", self.write_book(self.divided(**fields)))
            self.assertIn(message, r.stdout)

    def test_words_on_a_divider_are_not_missing_from_or_added_to_the_story(self):
        (self.dir / "story.md").write_text(
            "---\ntitle: T\nform: illustrated story\n---\n# Chapter 1: Box\nShe kept it.\n\n## Pages\n"
            "### d1 (divider)\nChapter 1\nBox\n\n### p02\nShe kept it.\n", encoding="utf-8")
        r = self.run_cli("sync", self.dir / "story.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("status", self.book()["pages"][1])


class SheetTests(BookCase):
    def test_pages_lists_numbers_ids_and_words(self):
        r = self.run_cli("pages", self.write_book())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("  2  p02  full  Still there?", r.stdout.splitlines())

    def test_a_caption_on_busy_art_is_pointed_to_the_calm_side(self):
        book = self.write_book()
        art = Image.new("RGB", (1080, 1920), "#ebe1cd")
        for y in range(0, 700, 14):
            art.paste("#1e140a", (0, y, 1080, y + 7))
        art.save(self.dir / "art/p02.png")
        r = self.run_cli("sheet", book, "-o", self.dir / "s.png")
        self.assertIn('p02: art behind the caption is busy, so a soft shade was added; the bottom is calm', r.stdout)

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

PROSE = ("The lamp had been her mother's, and before that it had hung in a boat. "
         "Nobody had asked the lamp what it wanted. It burned because it was lit, and it went out "
         "because the oil was gone, and in between it made a small yellow room in the dark.")


def text_page(pid, text=PROSE + "\n\n" + PROSE, **fields):
    return {"id": pid, "layout": "text", "caption": text, **fields}


class TextPageTests(BookCase):
    def pages(self, **fields):
        pages = sample_pages()
        pages.insert(2, text_page("t01", chapter=1, **fields))
        return pages

    def test_text_page_needs_no_picture_alt_or_approval(self):
        book = self.write_book(self.pages())
        self.assertEqual(self.run_cli("check", book).returncode, 0)
        r = self.run_cli("build", book, "--format", "pdf,html,epub", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("5 pages", r.stdout)

    def test_text_is_left_aligned_paragraphs_in_html(self):
        self.run_cli("build", self.write_book(self.pages()), "--format", "html", "-o", self.dir / "out")
        text = (self.dir / "out" / "pip-and-the-lamp.html").read_text(encoding="utf-8")
        self.assertIn("text-align:left", text)
        self.assertEqual(text.count("The lamp had been her"), 2)
        self.assertIn("<span>&#160;</span>", text)  # the blank line between the two paragraphs

    def test_text_that_overflows_is_reported(self):
        r = self.run_cli("check", self.write_book(self.pages(text=" ".join([PROSE] * 5))))
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stdout, r"t01: text takes \d+ lines, a text page holds \d+: split the page")

    def test_empty_text_page_is_reported(self):
        r = self.run_cli("check", self.write_book(self.pages(text="")))
        self.assertEqual(r.returncode, 1)
        self.assertIn("t01: no text", r.stdout)

    def test_text_page_does_not_hide_look_alike_neighbours(self):
        pages = [sample_pages()[0], page("p02"), text_page("t01"), page("p03", light="cold blue")]
        r = self.run_cli("check", self.write_book(pages))
        self.assertIn("p03: too close to the page before it (p02)", r.stdout)

    def test_text_page_appears_on_the_sheet(self):
        pages = [text_page("t01"), text_page("t02")]
        r = self.run_cli("sheet", self.write_book(pages), "-o", self.dir / "sheet.png")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_a_text_page_holds_about_130_words(self):
        words = ("The lamp burned low and the room grew small around it while she waited. " * 40).split()
        fits = lambda n: self.run_cli("check", self.write_book([text_page("t01", " ".join(words[:n]))])).returncode == 0
        self.assertTrue(fits(120))
        self.assertFalse(fits(190))

CHINESE = "灯还亮着吗？她在黑暗里等了很久。"


class FontTests(BookCase):
    def chinese_book(self):
        pages = sample_pages()
        pages[1]["caption"] = CHINESE
        pages.insert(2, text_page("t01", CHINESE + "\n\n" + CHINESE * 3))
        return self.write_book(pages, language="zh")

    def test_bundled_font_is_kept_when_it_covers_the_text(self):
        r = self.run_cli("check", self.write_book())
        self.assertNotIn("Font:", r.stdout)

    def test_names_what_to_do_when_no_installed_font_covers_the_text(self):
        empty = self.dir / "nofonts"
        empty.mkdir()
        r = self.run_cli("check", self.chinese_book(), env={"PICTUREBOOK_FONT_DIRS": str(empty)})
        self.assertEqual(r.returncode, 1)
        self.assertIn("no installed font has", r.stdout)
        self.assertIn("style.font", r.stdout)

    def test_picks_an_installed_font_for_chinese_and_builds(self):
        book = self.chinese_book()
        r = self.run_cli("check", book)
        if "no installed font has" in r.stdout:
            self.skipTest("this machine has no font for Chinese")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"Font: .+ \(installed\)")
        r = self.run_cli("build", book, "--format", "pdf,html,epub", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = (self.dir / "out" / "pip-and-the-lamp.html").read_text(encoding="utf-8")
        self.assertIn("灯还亮着吗", text)

    def test_a_stray_symbol_does_not_put_an_english_book_in_a_chinese_font(self):
        pages = sample_pages()
        pages[1]["caption"] = "Home \u2192 the hill"
        r = self.run_cli("check", self.write_book(pages))
        self.assertNotRegex(r.stdout, r"Font: .*(Zen Hei|CJK|Han )")

    def test_a_bad_colour_is_refused(self):
        r = self.run_cli("check", self.write_book(style={"ink": '#2b2118"><script>'}))
        self.assertEqual(r.returncode, 1)
        self.assertIn("style.ink must be a colour", r.stderr)

    def test_style_font_wins_over_the_search(self):
        book = self.chinese_book()
        data = json.loads(book.read_text(encoding="utf-8"))
        data["style"] = {"font": str(SCRIPT.parent.parent / "fonts" / "SourceSerifPro-Regular.ttf")}
        book.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        r = self.run_cli("check", book)
        self.assertEqual(r.returncode, 1)
        self.assertIn("the font has no", r.stdout)

STORY = """---
title: Pip and the Lamp
author: W. Y.
language: en
reader: adult
form: illustrated story
tone: slightly sad, slight hope
---

## Under-story
- **Question:** Can you keep a light you did not ask for?

# Chapter 1: The Box

She had not meant to keep the lamp. It came in a box.

For a week it sat on the table.

## Pages

### p02 (panel)
She had not meant to keep the lamp.

> Sees: a box on a kitchen table, lid half open.

### t03 (text)
It came in a box.

For a week it sat
on the table.

# Chapter 2: The Dark

The power went out.

## Pages

### p04 (wordless)
> Sees: the street goes dark, one window at a time.

### p05
The power went out.
"""


class StoryCase(BookCase):
    def story(self, text=STORY):
        path = self.dir / "story.md"
        path.write_text(text, encoding="utf-8")
        return path


class SyncTests(StoryCase):
    def test_creates_the_book_from_the_story(self):
        r = self.run_cli("sync", self.story())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        book = self.book()
        self.assertEqual((book["title"], book["author"], book["language"]), ("Pip and the Lamp", "W. Y.", "en"))
        self.assertEqual((book["reader"], book["form"]), ("adult", "illustrated story"))
        self.assertEqual([p["id"] for p in book["pages"]], ["cover", "p02", "t03", "p04", "p05"])
        by = {p["id"]: p for p in book["pages"]}
        self.assertEqual(by["cover"]["layout"], "cover")
        self.assertEqual(by["p02"]["caption"], "She had not meant to keep the lamp.")
        self.assertEqual(by["p02"]["sees"], "a box on a kitchen table, lid half open.")
        self.assertEqual((by["p02"]["chapter"], by["p02"]["layout"], by["p02"]["status"]), (1, "panel", "planned"))
        self.assertEqual(by["t03"]["caption"], "It came in a box.\n\nFor a week it sat on the table.")
        self.assertEqual((by["p04"]["layout"], by["p04"]["caption"], by["p04"]["chapter"]), ("wordless", "", 2))
        self.assertEqual(by["p05"]["layout"], "full")
        self.assertIn("added: p02, t03, p04, p05", r.stdout)

    def drawn_book(self):
        self.run_cli("sync", self.story())
        book = self.book()
        for p in book["pages"]:
            if p["layout"] != "text":
                p.update(status="approved", image=f"art/{p['id']}.png", alt="A picture.", subject="lamp")
        (self.dir / "book.json").write_text(json.dumps(book), encoding="utf-8")

    def test_changed_words_send_only_that_page_back_for_another_look(self):
        self.drawn_book()
        r = self.run_cli("sync", self.story(STORY.replace("The power went out.", "The lights went out.")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        by = {p["id"]: p for p in self.book()["pages"]}
        self.assertEqual((by["p05"]["caption"], by["p05"]["status"]), ("The lights went out.", "drawn"))
        self.assertEqual(by["p05"]["image"], "art/p05.png")
        self.assertEqual((by["p04"]["status"], by["p04"]["subject"]), ("approved", "lamp"))
        self.assertEqual(by["cover"]["status"], "approved")
        self.assertRegex(r.stdout, r"changed: p05 \(was approved")
        self.assertNotIn("p04", r.stdout.split("changed:")[1].splitlines()[0])

    def test_the_story_names_a_layout_only_when_it_wants_to_set_it(self):
        self.drawn_book()
        book = self.book()
        book["pages"][1]["layout"] = "spot"  # chosen at the storyboard
        (self.dir / "book.json").write_text(json.dumps(book), encoding="utf-8")
        r = self.run_cli("sync", self.story(STORY.replace("### p02 (panel)", "### p02")))
        self.assertEqual((self.book()["pages"][1]["layout"], self.book()["pages"][1]["status"]), ("spot", "approved"))
        self.assertIn("no page changed", r.stdout)

    def test_a_layout_set_by_the_story_counts_as_a_change(self):
        self.drawn_book()
        r = self.run_cli("sync", self.story(STORY.replace("### p02 (panel)", "### p02 (full)")))
        self.assertIn("changed: p02 (was approved", r.stdout)
        self.assertEqual((self.book()["pages"][1]["layout"], self.book()["pages"][1]["status"]), ("full", "drawn"))

    def test_refuses_to_drop_drawn_pages_unless_told(self):
        self.drawn_book()
        before = (self.dir / "book.json").read_text(encoding="utf-8")
        for broken in (STORY.replace("## Pages", "## Page"), STORY.replace("### p05", "### p50")):
            r = self.run_cli("sync", self.story(broken))
            self.assertEqual(r.returncode, 1)
            self.assertEqual((self.dir / "book.json").read_text(encoding="utf-8"), before)
        self.assertIn("would remove pages that have pictures: p05", r.stderr)

    def test_keeps_fields_it_does_not_own(self):
        self.drawn_book()
        book = self.book()
        book.update(style={"caption_size": 20}, style_block="Oil paint", chapters={"1": "night blue"}, notes="mine")
        del book["pages"][1]["layout"]  # older books may leave the default out
        (self.dir / "book.json").write_text(json.dumps(book), encoding="utf-8")
        r = self.run_cli("sync", self.story(STORY.replace("### p02 (panel)", "### p02")))
        self.assertEqual(r.returncode, 0, r.stderr)
        book = self.book()
        self.assertEqual((book["style"], book["style_block"], book["chapters"], book["notes"]),
                         ({"caption_size": 20}, "Oil paint", {"1": "night blue"}, "mine"))

    def test_odd_files_get_a_message_not_a_traceback(self):
        story = self.story()
        for content in ("[1, 2]", '{"pages": ["p02"]}', '{"pages": [{"id": "a"}, {"id": "a"}]}', "{"):
            (self.dir / "book.json").write_text(content, encoding="utf-8")
            r = self.run_cli("sync", story)
            self.assertEqual(r.returncode, 1, content)
            self.assertNotIn("Traceback", r.stderr, content)
            r = self.run_cli("check", self.dir / "book.json")
            self.assertNotIn("Traceback", r.stderr, content)
        (self.dir / "book.json").unlink()
        story.write_bytes(STORY.encode("utf-16"))
        self.assertNotIn("Traceback", self.run_cli("sync", story).stderr)
        story.write_bytes(b"\xef\xbb\xbf" + STORY.encode("utf-8"))
        self.assertEqual(self.run_cli("sync", story).returncode, 0)

    def test_notes_inside_a_chapter_are_not_story_text(self):
        text = STORY.replace("## Pages\n\n### p02", "## Notes\nMaybe cut the sister.\n\n## Pages\n\n### p02")
        r = self.run_cli("sync", self.story(text))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_reports_added_and_removed_pages_and_follows_the_story_order(self):
        self.drawn_book()
        text = STORY.replace("### p04 (wordless)\n> Sees: the street goes dark, one window at a time.\n\n", "")
        text = text.replace("### t03 (text)", "### p06\nA new page.\n\n### t03 (text)")
        self.assertEqual(self.run_cli("sync", self.story(text)).returncode, 1)
        r = self.run_cli("sync", self.story(text), "--remove")
        self.assertEqual([p["id"] for p in self.book()["pages"]], ["cover", "p02", "p06", "t03", "p05"])
        self.assertIn("added: p06", r.stdout)
        self.assertIn("removed: p04", r.stdout)

    def test_dry_run_changes_nothing(self):
        self.drawn_book()
        before = (self.dir / "book.json").read_text(encoding="utf-8")
        r = self.run_cli("sync", self.story(STORY.replace("### p05\nThe power went out.", "### p05\nGone.")), "--dry-run")
        self.assertIn("changed: p05", r.stdout)
        self.assertEqual((self.dir / "book.json").read_text(encoding="utf-8"), before)

    def test_nothing_to_do_says_so(self):
        self.drawn_book()
        r = self.run_cli("sync", self.story())
        self.assertIn("no page changed", r.stdout)

    def test_a_short_book_has_no_chapters(self):
        r = self.run_cli("sync", self.story("---\ntitle: Moon Soup\n---\n\n# Story\n\nSoup.\n\n## Pages\n\n### p02\nSoup.\n"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("chapter", self.book()["pages"][1])

    def test_story_mistakes_are_named(self):
        r = self.run_cli("sync", self.story(STORY.replace("### p05", "### p02")))
        self.assertEqual(r.returncode, 1)
        self.assertIn("two pages share the id p02", r.stderr)
        r = self.run_cli("sync", self.story(STORY.replace("title: Pip and the Lamp\n", "")))
        self.assertIn("needs a title", r.stderr)
        r = self.run_cli("sync", self.story(STORY.replace("(panel)", "(poster)")))
        self.assertIn('unknown layout "poster"', r.stderr)

    def test_synced_book_passes_check_and_builds_a_draft(self):
        self.drawn_book()
        book = self.book()
        for n, p in enumerate(book["pages"]):
            if p["layout"] != "text":
                Image.new("RGB", (1080, 1920), (40 + 30 * n, 60, 90)).save(self.dir / f"art-{n}.png")
                p.update(image=f"art-{n}.png", picture_idea="x", subject=f"s{n}", place="p", shot=["wide", "close"][n % 2],
                         angle="low")
        (self.dir / "book.json").write_text(json.dumps(book), encoding="utf-8")
        r = self.run_cli("build", self.dir / "book.json", "--format", "pdf,html,epub", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

class FormTests(StoryCase):
    def test_illustrated_story_must_print_every_word(self):
        r = self.run_cli("sync", self.story(STORY.replace("\n\nFor a week it sat\non the table.", "")))
        self.assertEqual(r.returncode, 1)
        self.assertIn('"Chapter 1: The Box": the pages leave out "For a week it sat on the table."', r.stdout)
        self.assertTrue((self.dir / "book.json").is_file())  # still written, so the page list is up to date

    def test_illustrated_story_must_not_add_or_reorder_words(self):
        r = self.run_cli("sync", self.story(STORY.replace("### p05\nThe power went out.", "### p05\nThe power suddenly went out.")))
        self.assertEqual(r.returncode, 1)
        self.assertIn('"Chapter 2: The Dark": the pages add "suddenly"', r.stdout)

    def test_picture_book_may_shorten_the_full_text(self):
        text = STORY.replace("form: illustrated story", "form: picture book").replace("### t03 (text)\nIt came in a box.", "### t03 (text)\nIt came.")
        self.assertEqual(self.run_cli("sync", self.story(text)).returncode, 0)

    def test_chinese_full_text_is_compared_too(self):
        text = ("---\ntitle: 灯\nlanguage: zh\nform: illustrated story\n---\n\n# Chapter 1: 盒子\n\n她没想留下那盏灯。它装在盒子里。"
                "\n\n## Pages\n\n### p02\n她没想留下那盏灯。\n\n### t03 (text)\n它装在盒子里。\n")
        self.assertEqual(self.run_cli("sync", self.story(text)).returncode, 0)
        r = self.run_cli("sync", self.story(text.replace("### t03 (text)\n它装在盒子里。", "### t03 (text)\n它装在里。")))
        self.assertEqual(r.returncode, 1)
        self.assertIn('the pages leave out "盒子"', r.stdout)

    def test_illustrated_story_needs_a_picture_every_second_page(self):
        text = STORY.replace("### t03 (text)\nIt came in a box.\n\nFor a week it sat\non the table.",
                             "### t03 (text)\nIt came in a box.\n\n### t04 (text)\nFor a week it sat on the table.")
        self.run_cli("sync", self.story(text))
        r = self.run_cli("check", self.dir / "book.json")
        self.assertIn("t04: second text page in a row", r.stdout)

    def test_picture_book_with_text_pages_is_questioned(self):
        self.run_cli("sync", self.story(STORY.replace("form: illustrated story", "form: picture book")))
        r = self.run_cli("check", self.dir / "book.json")
        self.assertIn("t03: a picture book has a picture on every page", r.stdout)

def panel(n, **fields):
    base = {"sees": f"panel {n}", "image": f"art/c{n}.png", "alt": f"Panel {n}.", "picture_idea": "an idea",
            "subject": f"subject {n}", "place": "field", "shot": ["wide", "close", "medium", "very wide"][n % 4],
            "angle": ["low", "high", "eye level", "straight down"][n % 4]}
    base.update(fields)
    return base


def comic_page(pid="c01", count=3, **fields):
    return {"id": pid, "layout": "comic", "status": "approved", "panels": [panel(n) for n in range(1, count + 1)],
            **fields}


class ComicCase(BookCase):
    def write_comic(self, *pages, **top):
        pages = list(pages) or [comic_page()]
        (self.dir / "art").mkdir(exist_ok=True)
        for page_ in pages:
            for n, pan in enumerate(page_.get("panels", [])):
                if pan.get("image"):
                    Image.new("RGB", (1200, 800), (60 + 40 * n, 90, 120)).save(self.dir / pan["image"])
        return self.write_book(pages, **top)


class ComicLayoutTests(ComicCase):
    def test_a_book_read_right_to_left_puts_the_first_panel_on_the_right(self):
        book = self.write_comic(comic_page(count=2, grid="2"), style={"paper": "#ffffff"}, reads="right-to-left")
        r = self.run_cli("check", book)
        self.assertIn("Reads right to left", r.stdout)
        self.run_cli("sheet", book, "-o", self.dir / "sheet.png", "--columns", "1")
        with Image.open(self.dir / "sheet.png") as sheet:
            page_ = sheet.convert("RGB").crop((12, 34, 252, 34 + 427))
            w, h = page_.size
            left, right = page_.getpixel((w // 4, h // 2)), page_.getpixel((3 * w // 4, h // 2))
        self.assertGreater(left[0], right[0])  # panel 2 (the redder picture) is on the left, panel 1 on the right

    def test_a_book_read_right_to_left_says_so_in_the_epub(self):
        book = self.write_comic(comic_page(), reads="right-to-left")
        r = self.run_cli("build", book, "--format", "pdf,epub", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with zipfile.ZipFile(next((self.dir / "out").glob("*.epub"))) as z:
            opf = next(z.read(n).decode() for n in z.namelist() if n.endswith(".opf"))
        self.assertIn('page-progression-direction="rtl"', opf)

    def test_an_unknown_reading_direction_is_refused(self):
        r = self.run_cli("check", self.write_comic(comic_page(), reads="sideways"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("reads must be", r.stdout + r.stderr)

    def test_builds_a_page_of_panels_in_every_format(self):
        book = self.write_comic(comic_page(), comic_page("c02", 3, grid="1/2"), comic_page("c03", 1))
        self.assertEqual(self.run_cli("check", book).returncode, 0)
        r = self.run_cli("build", book, "--format", "pdf,html,epub", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = (self.dir / "out" / "pip-and-the-lamp.html").read_text(encoding="utf-8")
        self.assertIn('alt="Panel 1. Panel 2. Panel 3."', text)
        r = self.run_cli("sheet", book, "-o", self.dir / "sheet.png")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_panels_fill_the_page_in_rows_with_gutters(self):
        self.run_cli("sheet", self.write_comic(comic_page(count=2, grid="2"), style={"paper": "#ffffff"}),
                     "-o", self.dir / "sheet.png", "--columns", "1")
        with Image.open(self.dir / "sheet.png") as sheet:
            page_ = sheet.convert("RGB").crop((12, 34, 252, 34 + 427))  # the one page on the sheet
            w, h = page_.size
            self.assertEqual(page_.getpixel((w // 2, h // 2)), (255, 255, 255))      # gutter between two columns
            self.assertNotEqual(page_.getpixel((w // 4, h // 2)), (255, 255, 255))   # left panel
            self.assertNotEqual(page_.getpixel((3 * w // 4, h // 2)), (255, 255, 255))  # right panel

    def test_names_what_is_wrong_with_a_comic_page(self):
        cases = {"needs 1 to 4 panels": comic_page(count=5), "no panels": comic_page(count=0),
                 'grid "2/2" holds 4 panels, the page has 3': comic_page(grid="2/2"),
                 "heights needs one number per row": comic_page(heights=[1, 2])}
        for message, page_ in cases.items():
            r = self.run_cli("check", self.write_comic(page_))
            self.assertEqual(r.returncode, 1, message)
            self.assertIn(message, r.stdout)

    def test_build_needs_every_panel_drawn_and_described(self):
        page_ = comic_page()
        del page_["panels"][1]["image"]
        del page_["panels"][2]["alt"]
        r = self.run_cli("build", self.write_comic(page_), "-o", self.dir / "out")
        self.assertEqual(r.returncode, 1)
        self.assertIn("c01 panel 2: no image yet", r.stderr)
        self.assertIn("c01 panel 3: needs alt", r.stderr)

    def test_check_tells_the_shape_to_draw_each_undrawn_panel(self):
        page_ = comic_page(count=3, grid="1/2", status="planned")
        for pan in page_["panels"]:
            del pan["image"]
        r = self.run_cli("check", self.write_comic(page_))
        self.assertIn("c01 panel 1: draw it about 1:1", r.stdout)
        self.assertIn("c01 panel 2: draw it about 9:16", r.stdout)

    def test_neighbouring_panels_must_differ(self):
        page_ = comic_page()
        page_["panels"][1].update(shot=page_["panels"][0]["shot"], angle=page_["panels"][0]["angle"])
        r = self.run_cli("check", self.write_comic(page_))
        self.assertIn("c01 panel 2: too close to the panel before it", r.stdout)

    def test_a_recurring_subject_is_normal_in_a_comic(self):
        book = self.write_comic(comic_page(), comic_page("c02"))
        r = self.run_cli("check", book)
        self.assertNotIn("LOOK-ALIKE", r.stdout)

def say(text, **fields):
    return {"kind": "speech", "who": "Kip", "text": text, **fields}


class BalloonTests(ComicCase):
    def lettered(self, *lines, count=2, **page_fields):
        page_ = comic_page(count=count, **page_fields)
        page_["panels"][0]["lines"] = list(lines)
        return page_

    def white_ratio(self, book, box):
        """Share of pure white pixels in a region of the first page, given in page fractions."""
        self.assertEqual(self.run_cli("sheet", book, "-o", self.dir / "s.png", "--columns", "1").returncode, 0)
        with Image.open(self.dir / "s.png") as sheet:
            page_ = sheet.convert("RGB").crop((12, 34, 252, 34 + 427))
            w, h = page_.size
            region = page_.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
            px = list(region.getdata())
            return sum(c == (255, 255, 255) for c in px) / len(px)

    def test_a_speech_balloon_is_drawn_where_it_is_placed(self):
        plain = self.white_ratio(self.write_comic(self.lettered(), style={"paper": "#eeeeee"}), (0.05, 0.03, 0.6, 0.2))
        book = self.write_comic(self.lettered(say("Too small! There must be a bigger one.", at="top-left", tail=[0.5, 0.8])),
                                style={"paper": "#eeeeee"})
        self.assertEqual(self.run_cli("check", book).returncode, 0)
        self.assertEqual(plain, 0)
        self.assertGreater(self.white_ratio(book, (0.05, 0.03, 0.6, 0.2)), 0.05)
        self.assertEqual(self.white_ratio(book, (0.5, 0.35, 0.95, 0.48)), 0)  # nothing in the opposite corner

    def test_every_kind_of_lettering_builds_in_every_format(self):
        lines = [say("Mine!", tail=[0.3, 0.7]), {"kind": "thought", "who": "Kip", "text": "So hungry...", "tail": [0.7, 0.7]},
                 {"kind": "narration", "text": "By moonrise, the field was quiet."}, {"kind": "sfx", "text": "SNAP!"}]
        book = self.write_comic(self.lettered(*lines, count=1))
        r = self.run_cli("check", book)
        self.assertEqual(r.returncode, 0, r.stdout)
        r = self.run_cli("build", book, "--format", "pdf,html,epub", "-o", self.dir / "out")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = (self.dir / "out" / "pip-and-the-lamp.html").read_text(encoding="utf-8")
        self.assertIn("Kip: Mine!", text)             # the words reach readers who cannot see the page
        self.assertIn("By moonrise, the field was quiet.", text)

    def test_names_what_is_wrong_with_lettering(self):
        cases = {
            'panel 1: unknown kind "shout"': say("Hi", kind="shout"),
            'panel 1: unknown place "upper"': say("Hi", at="upper"),
            "panel 1: a line of lettering has no text": say(""),
            "panel 1: tail must be two numbers between 0 and 1": say("Hi", tail=[2, 0.5]),
            "words in one balloon": say("word " * 40),
        }
        for message, line in cases.items():
            r = self.run_cli("check", self.write_comic(self.lettered(line)))
            self.assertEqual(r.returncode, 1, message)
            self.assertIn(message, r.stdout)

    def test_balloons_that_collide_or_crowd_the_panel_are_reported(self):
        r = self.run_cli("check", self.write_comic(self.lettered(say("One", at="top-left"), say("Two", at="top-left"))))
        self.assertIn("c01: panel 1: two balloons overlap", r.stdout)
        four = [say(f"Line {n}", at=a) for n, a in enumerate(("top-left", "top-right", "bottom-left", "bottom-right"))]
        r = self.run_cli("check", self.write_comic(self.lettered(*four)))
        self.assertIn("c01: panel 1: 4 balloons and boxes", r.stdout)

    def test_balloons_get_different_corners_when_none_is_named(self):
        r = self.run_cli("check", self.write_comic(self.lettered(say("One"), say("Two"), count=1)))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_chinese_dialogue_uses_a_font_that_has_it(self):
        book = self.write_comic(self.lettered(say("太小了！一定还有更大的。", who="小猴"), count=1), language="zh")
        r = self.run_cli("check", book)
        if "no installed font has" in r.stdout:
            self.skipTest("this machine has no font for Chinese")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(self.run_cli("build", book, "-o", self.dir / "out").returncode, 0)

COMIC = """---
title: The Biggest Corn
language: en
reader: kids
form: comic
---

# Story

Kip was a hungry monkey with empty hands and very big plans. He snatched a neat little cob. "Too small," muttered Kip.

## Pages

### c02 (comic)
> Sees: Kip arrives hungry and rejects the first cob.

1. Close on Kip's belly, both hands pressed to it.
   - SFX: GRRROWL
   - Kip (thought): So hungry...
2. Kip holds up a small cob and frowns at it,
   the field stretching behind him.
   - Narration: The first cob was neat and little.
   - Kip: Too small!
   - Kip: There must be a bigger one.

### c03 (comic)
1. Wide: the corn field at dusk, one huge cob above the rest.
"""


class ComicStoryTests(StoryCase):
    def test_a_panel_script_becomes_panels_and_lines(self):
        r = self.run_cli("sync", self.story(COMIC))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        by = {p["id"]: p for p in self.book()["pages"]}
        page_ = by["c02"]
        self.assertEqual((page_["layout"], page_["caption"], page_["form"] if "form" in page_ else None), ("comic", "", None))
        self.assertEqual(self.book()["form"], "comic")
        self.assertEqual(page_["sees"], "Kip arrives hungry and rejects the first cob.")
        self.assertEqual([x["sees"] for x in page_["panels"]],
                         ["Close on Kip's belly, both hands pressed to it.",
                          "Kip holds up a small cob and frowns at it, the field stretching behind him."])
        self.assertEqual(page_["panels"][0]["lines"], [{"kind": "sfx", "text": "GRRROWL"},
                                                       {"kind": "thought", "who": "Kip", "text": "So hungry..."}])
        self.assertEqual([(l["kind"], l.get("who"), l["text"]) for l in page_["panels"][1]["lines"]],
                         [("narration", None, "The first cob was neat and little."), ("speech", "Kip", "Too small!"),
                          ("speech", "Kip", "There must be a bigger one.")])
        self.assertEqual(by["c03"]["panels"], [{"sees": "Wide: the corn field at dusk, one huge cob above the rest.", "lines": []}])
        self.assertIn("words", r.stdout)
        r = self.run_cli("check", self.dir / "book.json")
        self.assertIn("c02 panel 1: draw it about", r.stdout)  # ready for the storyboard

    def drawn(self):
        self.run_cli("sync", self.story(COMIC))
        book = self.book()
        for p in book["pages"]:
            p["status"] = "approved"
            for n, x in enumerate(p.get("panels", []), 1):
                x.update(image=f"art/{p['id']}-{n}.png", alt="A panel.", subject="Kip", shot="close")
        book["pages"][1]["grid"] = "2"
        book["pages"][1]["panels"][1]["lines"][1].update(at="top-right", tail=[0.4, 0.6])
        (self.dir / "book.json").write_text(json.dumps(book), encoding="utf-8")

    def test_changed_dialogue_keeps_the_picture_and_the_placement(self):
        self.drawn()
        r = self.run_cli("sync", self.story(COMIC.replace("Kip: Too small!", "Kip: Much too small!")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"changed: c02 \(was approved")
        page_ = self.book()["pages"][1]
        line = page_["panels"][1]["lines"][1]
        self.assertEqual((line["text"], line["at"], line["tail"]), ("Much too small!", "top-right", [0.4, 0.6]))
        self.assertEqual((page_["status"], page_["grid"], page_["panels"][1]["image"]), ("drawn", "2", "art/c02-2.png"))
        self.assertEqual(self.book()["pages"][2]["status"], "approved")

    def test_unchanged_script_changes_nothing(self):
        self.drawn()
        self.assertIn("no page changed", self.run_cli("sync", self.story(COMIC)).stdout)

    def test_cutting_a_drawn_panel_needs_a_yes(self):
        self.drawn()
        cut = COMIC.split("2. Kip holds up")[0] + "\n### c03 (comic)\n1. Wide: the corn field at dusk, one huge cob above the rest.\n"
        r = self.run_cli("sync", self.story(cut))
        self.assertEqual(r.returncode, 1)
        self.assertIn("would remove pictures: c02 panel 2", r.stderr)
        r = self.run_cli("sync", self.story(cut), "--remove")
        self.assertEqual(r.returncode, 0, r.stderr)
        page_ = self.book()["pages"][1]
        self.assertEqual(len(page_["panels"]), 1)
        self.assertNotIn("grid", page_)  # the old grid no longer matches the panel count

    def test_script_mistakes_are_named(self):
        cases = {"needs numbered panels": COMIC.replace("1. Wide: the corn field at dusk, one huge cob above the rest.", "A field."),
                 "before the first panel": COMIC.replace("1. Close on", "- Kip: Hi\n1. Close on"),
                 "has 5 panels": COMIC.replace("1. Wide: the corn field at dusk, one huge cob above the rest.",
                                               "1. a\n2. b\n3. c\n4. d\n5. e")}
        for message, text in cases.items():
            r = self.run_cli("sync", self.story(text))
            self.assertEqual(r.returncode, 1, message)
            self.assertIn(message, r.stderr)

    def test_a_comic_has_no_text_only_pages(self):
        self.run_cli("sync", self.story(COMIC + "\n### t04 (text)\nA long passage of prose.\n"))
        r = self.run_cli("check", self.dir / "book.json")
        self.assertIn("t04: a comic tells the story in panels", r.stdout)

class ComicReviewTests(ComicStoryTests):
    def test_a_known_comic_page_needs_no_layout_in_its_heading(self):
        self.drawn()
        text = COMIC.replace("### c02 (comic)", "### c02").replace("Kip: Too small!", "Kip: Much too small!")
        r = self.run_cli("sync", self.story(text))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        page_ = self.book()["pages"][1]
        self.assertEqual((page_["layout"], page_["caption"]), ("comic", ""))
        self.assertEqual(page_["panels"][1]["lines"][1]["text"], "Much too small!")

    def test_a_new_panel_in_front_does_not_take_another_panels_picture(self):
        self.drawn()
        r = self.run_cli("sync", self.story(COMIC.replace("1. Close on Kip's belly", "1. A new opening panel.\n2. Close on Kip's belly")
                                            .replace("2. Kip holds up", "3. Kip holds up")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        panels = self.book()["pages"][1]["panels"]
        self.assertEqual([x.get("image") for x in panels], [None, "art/c02-1.png", "art/c02-2.png"])
        self.assertEqual(panels[2]["lines"][1]["tail"], [0.4, 0.6])

    def test_cutting_the_first_panel_names_that_panel(self):
        self.drawn()
        cut = COMIC.replace("1. Close on Kip's belly, both hands pressed to it.\n   - SFX: GRRROWL\n   - Kip (thought): So hungry...\n", "")
        r = self.run_cli("sync", self.story(cut))
        self.assertIn("would remove pictures: c02 panel 1;", r.stderr)
        self.run_cli("sync", self.story(cut), "--remove")
        self.assertEqual([x["image"] for x in self.book()["pages"][1]["panels"]], ["art/c02-2.png"])

    def test_a_line_added_in_front_keeps_placement_and_notes_with_their_words(self):
        self.drawn()
        book = self.book()
        book["pages"][1]["panels"][1]["lines"][1]["note"] = "mine"
        (self.dir / "book.json").write_text(json.dumps(book), encoding="utf-8")
        self.run_cli("sync", self.story(COMIC.replace("   - Narration: The first cob", "   - Kip: Hm.\n   - Narration: The first cob")))
        lines = self.book()["pages"][1]["panels"][1]["lines"]
        self.assertEqual([l["text"] for l in lines][:3], ["Hm.", "The first cob was neat and little.", "Too small!"])
        self.assertEqual((lines[2]["at"], lines[2]["tail"], lines[2]["note"]), ("top-right", [0.4, 0.6], "mine"))
        self.assertNotIn("at", lines[0])

    def test_script_slips_are_named(self):
        r = self.run_cli("sync", self.story(COMIC.replace("   - Kip: Too small!", "   - too small")))
        self.assertIn("names no speaker", r.stderr)


class ComicInputTests(ComicCase):
    def test_bad_values_get_a_message_from_check_not_a_traceback_from_build(self):
        cases = {"unknown place": {"at": [0, 0]}, "turn must be a number": {"kind": "sfx", "turn": "left"},
                 "size must be a number": {"size": 500}}
        for message, extra in cases.items():
            page_ = comic_page(count=2)
            page_["panels"][0]["lines"] = [{"kind": "speech", "who": "Kip", "text": "Hi", **extra}]
            r = self.run_cli("check", self.write_comic(page_))
            self.assertEqual(r.returncode, 1, message)
            self.assertIn(message, r.stdout)
            self.assertNotIn("Traceback", r.stderr)
        for heights in ([100000, 1], [400, 1], [1e308, 1e308]):
            r = self.run_cli("check", self.write_comic(comic_page(count=2, heights=heights)))
            self.assertEqual(r.returncode, 1, heights)
            self.assertNotIn("Traceback", r.stderr)
        page_ = comic_page(count=1)
        page_["panels"][0]["lines"] = [{"kind": "sfx", "text": "BAM", "turn": None}, {"text": ["a"]}]
        r = self.run_cli("check", self.write_comic(page_))
        self.assertIn("a line's text must be text", r.stderr)

    def test_a_far_tail_and_a_turned_word_stay_cheap_and_inside_the_panel(self):
        page_ = comic_page(count=2, grid="2")
        page_["panels"][0]["lines"] = [{"kind": "speech", "text": "Hi", "at": "top-left", "tail": [1, 1]},
                                       {"kind": "sfx", "text": "GRRROWL", "at": "bottom-right", "turn": 40}]
        book = self.write_comic(page_, style={"paper": "#ffffff"})
        self.assertEqual(self.run_cli("sheet", book, "-o", self.dir / "s.png", "--columns", "1").returncode, 0)
        with Image.open(self.dir / "s.png") as sheet:
            page_img = sheet.convert("RGB").crop((12, 34, 252, 34 + 427))
            w, h = page_img.size
            gutter = [page_img.getpixel((w // 2, y)) for y in range(10, h - 10)]
            self.assertTrue(all(c == (255, 255, 255) for c in gutter))  # nothing spills between the panels


if __name__ == "__main__":
    unittest.main()
