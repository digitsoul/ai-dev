#!/usr/bin/env python3
"""Check, preview, and build a phone picture book from book.json. Works offline.

  build_book.py sync story.md [book.json] [--dry-run] [--remove]  copy the story's words into book.json, list changes
  build_book.py check book.json                     find look-alike pages and captions that do not fit
  build_book.py sheet book.json -o sheet.png        all drawn pages side by side, with captions
  build_book.py pages book.json                     which page of the finished file is which id
  build_book.py sheet --images a.png b.png -o s.png the same for loose images (e.g. a finished book)
  build_book.py build book.json --format pdf,html,epub -o out/ [--draft] [--only p03,p04]

Needs Pillow. Uses reportlab when present, so PDF text stays sharp and selectable;
without it, PDF text is drawn into the page image. The book.json format is in TOOLS.md.
A page with the layout "text" is a page of story text and needs no picture.
"""
import argparse
import base64
import datetime
import difflib
import html
import io
import json
import os
import re
import sys
import unicodedata
import uuid
import zipfile
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
except ImportError:
    sys.exit("Pillow is missing. Install it with: pip install pillow reportlab")

W, H = 360, 640  # page size in points: 9:16, about as wide as a phone, so sizes match phone text
PX = 3  # image pixels per point (pages are 1080 x 1920)
SIDE, EDGE, PAD = 28, 48, 28  # side margin, top/bottom margin on full art, padding inside a text panel
LEADING = 1.4
LIGHT, DARK = "#fff8ec", "#2b2118"
MIN_CONTRAST = 4.5
MIN_CAPTION = 16
LAYOUTS = {"cover": 0, "wordless": 0, "full": 5, "spot": 6, "panel": 11, "text": None, "comic": 0,
           "divider": 0}  # most caption lines
THUMB = 264  # room for the picture on a divider page, in points, with the gap below it
MARGIN, GUTTER, BORDER = 10, 6, 1.5  # a comic page: edge of the page, gap between panels, panel outline
MAX_PANELS, MIN_PANEL = 4, 70  # panels on a page, and the least height of one in points
FONTS = Path(__file__).resolve().parent.parent / "fonts"
COMIC_FONT, SFX_FONT = FONTS / "ComicNeue-Bold.ttf", FONTS / "Bangers-Regular.ttf"
KINDS = ("speech", "thought", "narration", "sfx")
PLACES = {"top-left": (0, 0), "top": (.5, 0), "top-right": (1, 0), "left": (0, .5), "center": (.5, .5),
          "right": (1, .5), "bottom-left": (0, 1), "bottom": (.5, 1), "bottom-right": (1, 1)}
PLACE_ORDER = ("top-left", "top-right", "bottom-right", "bottom-left")  # when a line names no place
PLACE_ORDER_RTL = ("top-right", "top-left", "bottom-left", "bottom-right")  # the same, in a book read right to left
READS = ("left-to-right", "right-to-left")
INSET, PAD_X, PAD_Y, LETTER_LEADING = 6, 7, 5, 1.2  # balloon to panel edge, text to balloon edge, line spacing
MAX_LINES, MAX_WORDS = 3, 25  # per panel, per balloon: what a phone panel can carry
RATIOS = ("1:1", "5:4", "4:3", "3:2", "16:9", "21:9", "4:5", "3:4", "2:3", "9:16")  # shapes image tools can draw
BLANK = "\u00a0"  # a line that holds the gap between two paragraphs on a text page
AREAS = ("top", "middle", "bottom")
DEFAULT_FONT = Path(__file__).resolve().parent.parent / "fonts" / "SourceSerifPro-Regular.ttf"
CLOSERS = "、。，．！？；：」』）】》〉”’…"
# Scripts whose letters join or reorder; this simple typesetter would draw them wrongly.
COMPLEX = [(0x0900, 0x0DFF), (0x0E00, 0x0EFF), (0x1000, 0x109F), (0x1780, 0x17FF)]


# Where installed fonts live, and which to prefer when the bundled font lacks the book's characters.
FONT_DIRS = ["/usr/share/fonts", "/usr/local/share/fonts", "~/.fonts", "~/.local/share/fonts",
             "/System/Library/Fonts", "/Library/Fonts", "~/Library/Fonts", "C:/Windows/Fonts"]
FONT_ORDER = ("notoserifcjk", "sourcehanserif", "notosanscjk", "sourcehansans", "songti", "pingfang", "hiragino",
              "yumin", "yugoth", "msyh", "malgun", "simsun", "wqy", "wenquanyi", "notoserif", "notosans",
              "dejavuserif", "dejavusans")
FONT_LATIN = ("sourceserif", "notoserif", "dejavuserif", "liberationserif", "notosans", "dejavusans")
FONT_LAST = ("unifont", "emoji", "symbol", "mono", "bold", "italic", "oblique", "light", "black", "thin")
FACE_HINTS = {"zh-tw": ("TC", "Hant"), "zh-hk": ("HK", "TC"), "zh-hant": ("TC", "Hant"), "zh": ("SC", "CN", "Hans"),
              "ja": ("JP", "Japan"), "ko": ("KR", "Korea")}  # words in a face's family name, or after "CJK" in its file name
EMBED_LIMIT = 3_000_000  # a larger font is named in HTML and EPUB instead of being embedded


class BookError(Exception):
    pass


def check_shape(book):
    """Refuse a book.json whose parts have the wrong type, with a message instead of a traceback."""
    if not isinstance(book.get("style", {}), dict):
        raise BookError("style must be an object")
    for n, page in enumerate(book.get("pages") or [], 1):
        if not isinstance(page, dict):
            raise BookError(f"page {n} must be an object with an id, a layout and a caption")
        for key in ("id", "layout", "caption", "image", "status"):
            if page.get(key) is not None and not isinstance(page[key], str):
                raise BookError(f"page {n}: {key} must be text")
        panels = page.get("panels", [])
        if not isinstance(panels, list) or not all(isinstance(x, dict) for x in panels):
            raise BookError(f"page {n}: panels must be a list of objects")
        for x in panels:
            if x.get("image") is not None and not isinstance(x["image"], str):
                raise BookError(f"page {n}: a panel's image must be text")
            lines = x.get("lines", [])
            if not isinstance(lines, list) or not all(isinstance(line, dict) for line in lines):
                raise BookError(f"page {n}: a panel's lines must be a list of objects")
            for line in lines:
                for key in ("kind", "who", "text"):
                    if line.get(key) is not None and not isinstance(line[key], str):
                        raise BookError(f"page {n}: a line's {key} must be text")


# ---------- fonts ----------

def is_cjk(ch):
    return unicodedata.east_asian_width(ch) in "WF"


def lacking(font, chars):
    """The characters this PIL font cannot draw."""
    blank = bytes(font.getmask("\U0010ffff"))
    bad = []
    for ch in chars:
        if ch.isspace() or unicodedata.category(ch) in ("Cf", "Mn"):
            continue
        mask = bytes(font.getmask(ch))
        if not any(mask) or mask == blank:
            bad.append(ch)
    return bad


def font_files(cjk):
    """Installed font files with their rank, best first. Fonts for Chinese, Japanese and Korean lead only when
    the book needs them, so a stray symbol in an English book does not put the whole book in such a font."""
    dirs = os.environ.get("PICTUREBOOK_FONT_DIRS")
    dirs = dirs.split(os.pathsep) if dirs is not None else FONT_DIRS
    files = [f for d in dirs if d for f in Path(d).expanduser().rglob("*") if f.suffix.lower() in (".ttf", ".otf", ".ttc")]
    key = lambda f: re.sub(r"[^a-z]", "", f.name.lower())
    order = FONT_ORDER if cjk else FONT_LATIN

    def rank(f):
        k = key(f)
        wrong_kind = not cjk and ("cjk" in k or any(w in k for w in FONT_ORDER[:-4]))
        return (any(w in k for w in FONT_LAST) or wrong_kind, next((i for i, w in enumerate(order) if w in k), len(order)))
    return sorted(((rank(f), f) for f in files), key=lambda rf: (rf[0], rf[1].name))


def find_font(chars, language):
    """(path, face index, family) of the best installed font that can draw every character, or None."""
    lang = (language or "").lower().replace("_", "-")
    hints = next((v for k, v in FACE_HINTS.items() if lang.startswith(k)), ())
    suits = lambda path, family: any(h in family for h in hints) or any(
        re.search(rf"cjk[-_ ]?{h.lower()}(?![a-z])", path.name.lower()) for h in hints)
    sample = chars[::max(1, len(chars) // 40)]
    faces, best = [], None
    for rank, path in font_files(any(is_cjk(c) for c in chars)):
        if faces and rank != best:
            break  # only fonts of the same rank compete on the language hint
        for index in range(16 if path.suffix.lower() == ".ttc" else 1):
            try:
                face = ImageFont.truetype(str(path), 40, index=index)
                family, style = (face.getname()[0] or path.stem), (face.getname()[1] or "")
                if any(w in (family + style).lower() for w in FONT_LAST) or lacking(face, sample) or lacking(face, chars):
                    continue
            except OSError:
                break
            except Exception:  # a damaged font must not stop the search
                continue
            faces.append((path, index, family))
            best = rank
    return next((f for f in faces if suits(f[0], f[2])), faces[0] if faces else None)


# ---------- book file ----------

def load(path):
    path = Path(path)
    try:
        book = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise BookError(f"cannot read {path}: {e}")
    if not isinstance(book, dict) or not book.get("title") or not isinstance(book.get("pages"), list) or not book["pages"]:
        raise BookError("book.json needs a title and a non-empty list of pages")
    check_shape(book)
    style = {"caption_size": 18, "balloon_size": 13, "sfx_size": 26, "paper": "#f7f1e3", "ink": DARK,
             "balloon": "#ffffff", **book.get("style", {})}
    for key, least in (("balloon_size", 10), ("sfx_size", 14)):
        if not isinstance(style[key], (int, float)) or isinstance(style[key], bool) or not least <= style[key] <= 80:
            raise BookError(f"style.{key} must be a number from {least} to 80")
    for key in ("paper", "ink", "balloon"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(style[key])):
            raise BookError(f'style.{key} must be a colour like "#f7f1e3"')
    if style["caption_size"] < MIN_CAPTION:
        raise BookError(f"caption_size {style['caption_size']} is too small for a phone (minimum {MIN_CAPTION})")
    font = path.parent / style["font"] if style.get("font") else DEFAULT_FONT
    if not font.is_file():
        raise BookError(f"font not found: {font}")
    if book.get("reads", READS[0]) not in READS:
        raise BookError(f'reads must be "{READS[0]}" or "{READS[1]}"')
    book.update(style=style, _dir=path.parent, _font=font, _face=0, _family=None, _rtl=book.get("reads") == READS[1])
    if not style.get("font"):  # the bundled font: look for an installed one if it lacks this language
        text = "".join(p.get("caption") or "" for p in book["pages"]) + "".join(
            str(line.get("text") or "") for p in book["pages"] for x in p.get("panels") or []
            for line in x.get("lines") or [] if isinstance(line, dict))
        need = lacking(ImageFont.truetype(str(font), 40), sorted(set(text)))
        found = need and find_font(need + sorted(set(text) - set(need)), book.get("language"))
        if found:
            book["_font"], book["_face"], book["_family"] = found
            print(f"Font: {found[2]} (installed), because the bundled font lacks characters this book uses")
        elif need:
            book["_no_font"] = True
    book["_measure"] = ImageFont.truetype(str(book["_font"]), style["caption_size"] * 10, index=book["_face"])
    seen = set()
    for n, page in enumerate(book["pages"], 1):
        page.setdefault("id", f"p{n:02d}")
        page.setdefault("layout", "full")
        page["caption"] = (page.get("caption") or "").strip()
        if page["id"] in seen:
            raise BookError(f"two pages share the id {page['id']}")
        seen.add(page["id"])
    return book


# ---------- story file ----------

def read_story(path):
    """Parse story.md (format in TOOLS.md) into (header, chapters). Each chapter is a dict with
    name, number, full text, and pages; each page has id, layout (or None), caption, and sees."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as e:
        raise BookError(f"cannot read {path}: {e}")
    head = re.match(r"\s*---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    header = dict(re.findall(r"^([A-Za-z_]+):[ \t]*(.*?)[ \t]*$", head.group(1), re.M)) if head else {}
    header = {k: v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'" else v for k, v in header.items()}
    if not header.get("title"):
        raise BookError(f"{Path(path).name} needs a title in its header (--- title: … ---)")
    chapters, chapter, page, in_pages, in_full, seen = [], None, None, False, False, set()
    for line in text[head.end():].splitlines():
        line = line.rstrip()
        if line.startswith("# "):
            name = line[2:].strip()
            num = re.match(r"chapter\s+(\d+)", name, re.I)
            chapter = {"name": name, "number": int(num.group(1)) if num else None if name.lower() == "story" else name,
                       "full": [], "pages": []}
            chapters.append(chapter)
            page, in_pages, in_full = None, False, True
        elif chapter is None:
            continue  # notes before the first chapter: under-story, outline
        elif line.startswith("## "):
            page, in_pages, in_full = None, line[3:].strip().lower() == "pages", False
        elif in_pages and line.startswith("### "):
            m = re.match(r"(\S+)(?:\s+\((\w+)\))?\s*$", line[4:].strip())
            if not m:
                raise BookError(f'cannot read the page heading "{line}": write "### p07" or "### p07 (panel)"')
            pid, layout = m.groups()
            if pid in seen:
                raise BookError(f"two pages share the id {pid}")
            if layout and layout not in LAYOUTS:
                raise BookError(f'{pid}: unknown layout "{layout}" (use {", ".join(LAYOUTS)})')
            if layout == "cover":
                raise BookError(f"{pid}: a cover has no words, so it is not listed in the story")
            seen.add(pid)
            page = {"id": pid, "layout": layout, "lines": [], "sees": []}
            chapter["pages"].append(page)
        elif page is not None:
            if line.startswith(">"):
                page["sees"].append(re.sub(r"^\**sees:?\**:?\s*", "", line[1:].strip(), flags=re.I))
            else:
                page["lines"].append(line)
        elif line.startswith("### ") and re.match(r"[pt]\d+\b", line[4:].strip()):
            raise BookError(f'"{line}" is outside a "## Pages" section, so it would not become a page')
        elif in_full:
            chapter["full"].append(line)
    for chapter in chapters:
        chapter["full"] = "\n".join(chapter["full"]).strip()
        for page in chapter["pages"]:
            blocks = [b.strip() for b in re.split(r"\n\s*\n", "\n".join(page["lines"]).strip()) if b.strip()]
            if page["layout"] == "comic":
                page["caption"], page["panels"] = "", read_panels(page["id"], page["lines"])
            elif page["layout"] == "text":  # paragraphs; a line break inside one is only how the file is wrapped
                page["caption"] = "\n\n".join(" ".join(b.split()) for b in blocks)
            else:
                page["caption"] = "\n".join("\n".join(l.strip() for l in b.splitlines()) for b in blocks)
            page["sees"] = " ".join(s for s in page["sees"] if s)
            page["_lines"] = page.pop("lines")  # kept in case the book already knows this page as a comic page
    return header, chapters


def read_panels(pid, lines):
    """A comic page's script: numbered panels, each with what is seen and then who says what."""
    panels = []
    for raw in lines:
        line = raw.strip()
        start = re.match(r"(\d+)[.)](?:\s+(.*))?$", line)
        said = re.match(r"[-*]\s+(.+?)\s*[:：]\s*(.*)", line)
        if not line:
            continue
        if start:
            panels.append({"sees": (start.group(2) or "").strip(), "lines": []})
        elif not panels:
            raise BookError(f'{pid}: "{line[:40]}" comes before the first panel; a comic page needs numbered panels (1. …)')
        elif said:
            label, text = said.group(1).strip(), said.group(2).strip()
            thought = re.match(r"(.+?)\s*[(（]\s*(?:thought|thinks|thinking)\s*[)）]$", label, re.I)
            if label.lower() in ("sfx", "sound"):
                panels[-1]["lines"].append({"kind": "sfx", "text": text})
            elif label.lower() in ("narration", "narrator", "caption"):
                panels[-1]["lines"].append({"kind": "narration", "text": text})
            elif thought:
                panels[-1]["lines"].append({"kind": "thought", "who": thought.group(1).strip(), "text": text})
            else:
                panels[-1]["lines"].append({"kind": "speech", "who": label, "text": text})
        elif re.match(r"[-*]\s", line):
            raise BookError(f'{pid}: "{line[:40]}" names no speaker; write "- Name: words", "- Narration: words" or "- SFX: WORD"')
        elif panels[-1]["lines"]:
            panels[-1]["lines"][-1]["text"] += " " + line
        else:
            panels[-1]["sees"] += " " + line
    if not panels:
        raise BookError(f"{pid}: a comic page needs numbered panels (1. …)")
    if len(panels) > MAX_PANELS:
        raise BookError(f"{pid} has {len(panels)} panels; a phone page holds {MAX_PANELS} at most, so split the page")
    return panels


def script_of(panels):
    """What the story says about a comic page, without pictures or placement."""
    return [(x.get("sees", ""), [(l.get("kind", "speech"), l.get("who"), l.get("text", "")) for l in x.get("lines") or []])
            for x in panels or []]


def continues(old, new, key):
    """For each new item, the index of the old item it continues, or None: same content first, then same position."""
    taken, out = set(), [None] * len(new)
    for i, n in enumerate(new):
        j = next((j for j, o in enumerate(old) if j not in taken and key(o) == key(n)), None)
        if j is not None:
            out[i] = j
            taken.add(j)
    for i in range(len(new)):
        if out[i] is None and i < len(old) and i not in taken:
            out[i] = i
            taken.add(i)
    return out


def merge_panels(old, new):
    """The story's panels, each keeping the picture, storyboard and balloon placement of the old panel it
    continues. Returns (panels, numbers of old panels that have a picture and are continued by none)."""
    out, kept_from = [], continues(old, new, lambda x: " ".join(str(x.get("sees") or "").split()))
    said = lambda l: (l.get("kind", "speech"), l.get("who"), l.get("text"))
    for panel, j in zip(new, kept_from):
        kept = dict(old[j]) if j is not None else {}
        old_lines = kept.get("lines") or []
        lines = []
        for line, k in zip(panel["lines"], continues(old_lines, panel["lines"], said)):
            mine = {key: v for key, v in old_lines[k].items() if key not in ("kind", "who", "text")} \
                if k is not None and old_lines[k].get("kind", "speech") == line["kind"] else {}
            lines.append({**mine, **line})
        out.append({**kept, "sees": panel["sees"], "lines": lines})
    dropped = [n for n, x in enumerate(old, 1) if n - 1 not in kept_from and x.get("image")]
    return out, dropped


def sync_story(header, chapters, book, remove=False):
    """Bring book (a dict, changed in place) in line with the story. Returns the report lines."""
    if not isinstance(book, dict) or not isinstance(book.get("pages", []), list):
        raise BookError("book.json must be an object with a list of pages")
    check_shape(book)
    for key in ("title", "author", "language", "reader", "form", "tone", "reads"):
        if header.get(key):
            book[key] = header[key]
    old = book.get("pages") or [{"id": "cover", "layout": "cover", "status": "planned"}]
    for n, p in enumerate(old, 1):
        p.setdefault("id", f"p{n:02d}")
        p.setdefault("layout", "full")
    by_id = {p["id"]: p for p in old}
    if len(by_id) != len(old):
        twice = next(p["id"] for i, p in enumerate(old) if p["id"] in {q["id"] for q in old[:i]})
        raise BookError(f"two pages in book.json share the id {twice}")
    story_ids = [p["id"] for c in chapters for p in c["pages"]]
    clash = [i for i in story_ids if by_id.get(i, {}).get("layout") == "cover"]
    if clash:
        raise BookError(f"{clash[0]} is a cover in book.json, so the story cannot use that id for a page")
    first = next((i for i, p in enumerate(old) if p.get("layout") != "cover"), len(old))
    pages = [p for p in old[:first]]  # covers at the front stay there
    lost = [p["id"] for p in old if p["layout"] != "cover" and p["id"] not in story_ids
            and (p.get("image") or any(x.get("image") for x in p.get("panels") or []))]
    merged, cut = {}, []
    for chapter in chapters:
        for sp in chapter["pages"]:
            known = by_id.get(sp["id"])
            if not sp["layout"] and known and known["layout"] == "comic":  # a comic page whose heading names no layout
                sp.update(layout="comic", caption="", panels=read_panels(sp["id"], sp["_lines"]))
            if sp["layout"] == "comic":
                merged[sp["id"]], dropped = merge_panels((known or {}).get("panels") or [], sp["panels"])
                cut += [f"{sp['id']} panel {n}" for n in dropped]
    if cut and not remove:
        raise BookError(f"this would remove pictures: {', '.join(cut)}; those panels are no longer in the story. "
                        "Nothing was written. Run sync again with --remove if that is intended")
    if lost and not remove:
        why = "the story has no pages (is a \"# Chapter\" or \"## Pages\" heading missing?)" if not story_ids else \
            "they are no longer in the story (a renamed id counts as a new page)"
        raise BookError(f"this would remove pages that have pictures: {', '.join(lost)}; {why}. "
                        "Nothing was written. Run sync again with --remove if that is intended")
    added, changed = [], []
    for chapter in chapters:
        for sp in chapter["pages"]:
            page = by_id.get(sp["id"])
            if page is None:
                page = {"id": sp["id"], "layout": sp["layout"] or "full", "status": "planned"}
                added.append(sp["id"])
            else:
                if (page.get("caption") or "").strip() != sp["caption"] or (sp["layout"] and sp["layout"] != page["layout"]) \
                        or (sp["layout"] == "comic" and script_of(page.get("panels")) != script_of(sp["panels"])):
                    was = page.get("status")
                    if was == "approved":
                        page["status"] = "drawn"
                    changed.append(f"{sp['id']} (was approved, now needs another look)" if was == "approved" else sp["id"])
                if sp["layout"]:
                    page["layout"] = sp["layout"]
            page["caption"] = sp["caption"]
            if sp["layout"] == "comic":
                if len(page.get("panels") or []) != len(sp["panels"]):
                    page.pop("grid", None)  # the grid counted the old panels
                    page.pop("heights", None)
                page["panels"] = merged[sp["id"]]
            if chapter["number"] is None:
                page.pop("chapter", None)
            else:
                page["chapter"] = chapter["number"]
            if sp["sees"]:
                page["sees"] = sp["sees"]
            if page["layout"] in ("text", "divider"):
                page.pop("status", None)
            pages.append(page)
    pages += [p for p in old[first:] if p.get("layout") == "cover"]  # a back cover stays last
    removed = [p["id"] for p in old if p.get("layout") != "cover" and p["id"] not in story_ids]
    kept = [p["id"] for p in old if p["id"] in story_ids]
    moved = kept != [i for i in story_ids if i in by_id]
    book["pages"] = pages
    report = [f"{label}: {', '.join(ids)}" for label, ids in (("added", added), ("changed", changed), ("removed", removed)) if ids]
    if moved:
        report.append("the page order changed: run check again, since neighbouring pictures are compared")
    for chapter in chapters:
        if not chapter["pages"]:
            report.append(f'"{chapter["name"]}" has no pages yet')
    return report or ["no page changed"]


def illustrated(form):
    return "illustrated" in str(form or "").lower()


def coverage_problems(chapters):
    """In an illustrated story every word of a chapter's full text is printed, in order, and nothing is added."""
    out = []
    words = lambda text: [t for t in tokens(text) if t != " "]
    printed = lambda c: " ".join(p["caption"] for p in c["pages"] if p["layout"] != "divider")
    for chapter in chapters:
        if not chapter["pages"]:
            continue
        full, paged = words(chapter["full"]), words(printed(chapter))
        cjk = any(is_cjk(c) for c in chapter["full"])
        show = lambda toks: ("" if cjk else " ").join(toks[:12]) + (" …" if len(toks) > 12 else "")
        for op, a, b, c, d in difflib.SequenceMatcher(None, full, paged, autojunk=False).get_opcodes():
            if op in ("delete", "replace"):
                out.append(f'"{chapter["name"]}": the pages leave out "{show(full[a:b])}"')
            if op in ("insert", "replace"):
                out.append(f'"{chapter["name"]}": the pages add "{show(paged[c:d])}", which is not in the full text')
    return out


def form_problems(book):
    out, pages = [], book["pages"]
    texts = [p for p in pages if p["layout"] == "text"]
    if illustrated(book.get("form")):
        for a, b in zip(pages, pages[1:]):
            if a["layout"] == b["layout"] == "text":
                out.append(f"{b['id']}: second text page in a row; an illustrated story needs a picture at least "
                           "every second page")
    elif "comic" in str(book.get("form") or "").lower() and texts:
        out.append(f"{texts[0]['id']}: a comic tells the story in panels; turn this text into panels, "
                   "or set the form to illustrated story")
    elif book.get("form") and texts:
        out.append(f"{texts[0]['id']}: a picture book has a picture on every page; use a picture layout, "
                   "or set the form to illustrated story")
    return out


# ---------- typesetting ----------

def tokens(text):
    """Words for spaced scripts, single characters for CJK, closing marks kept with what they close."""
    out = []
    for word in re.findall(r"\s+|\S+", text):
        if word.isspace():
            out.append(" ")
            continue
        run = ""
        for ch in word:
            if ch in CLOSERS and (run or out) and (run or out[-1] != " "):
                if run:
                    run += ch
                else:
                    out[-1] += ch
            elif is_cjk(ch):
                if run:
                    out.append(run)
                    run = ""
                out.append(ch)
            else:
                run += ch
        if run:
            out.append(run)
    return out


def wrap(book, text, width, measure=None):
    measure = measure or book["_measure"]
    size = lambda s: measure.getlength(s) / 10
    lines = []
    for part in text.split("\n"):
        line = ""
        for tok in tokens(part.strip()):
            if size((line + tok).rstrip()) <= width:
                line += tok
                continue
            if line.strip():
                lines.append(line.strip())
            line = tok.lstrip()
            if size(line) > width:
                raise BookError(f'"{line}" is wider than the page')
        lines.append(line.strip())
    return lines


def balanced(book, text, measure=None):
    """Wrap to the fewest lines, then narrow the column so no line is left with one lonely word."""
    full = W - 2 * SIDE
    best = wrap(book, text, full, measure)
    for width in range(full - 8, full // 2, -8):
        try:
            lines = wrap(book, text, width, measure)
        except BookError:
            break
        if len(lines) > len(best):
            break
        best = lines
    return best


def text_lines(book, text):
    """A text-only page: paragraphs at full width, with one blank line between them."""
    lines = wrap(book, re.sub(r"\n\s*\n+", "\n\n", text.strip()), W - 2 * SIDE)
    return [line or BLANK for line in lines]


def page_lines(book, page):
    if not page["caption"]:
        return []
    return text_lines(book, page["caption"]) if page["layout"] == "text" else balanced(book, page["caption"])


def capacity(book, layout):
    """Most lines a page of this layout can hold."""
    if layout == "text":
        return int((H - 2 * EDGE) / (book["style"]["caption_size"] * LEADING))
    return LAYOUTS[layout]


def missing_glyphs(book, text):
    return lacking(book["_measure"], sorted(set(text)))


def panel_boxes(page, rtl=False):
    """(x, y, width, height) in points of each panel of a comic page, row by row.
    In a book read right to left, the first panel of each row is the one on the right."""
    panels = page.get("panels") or []
    if not 1 <= len(panels) <= MAX_PANELS:
        raise BookError(f"a comic page needs 1 to {MAX_PANELS} panels, this one has {len(panels)}" if panels
                        else "no panels: a comic page needs 1 to 4 panels")
    grid = str(page.get("grid") or "/".join("1" * len(panels)))
    if not re.fullmatch(r"[1-3](/[1-3])*", grid):
        raise BookError(f'grid "{grid}" is not understood: write the panels per row, such as "1/2"')
    rows = [int(r) for r in grid.split("/")]
    if sum(rows) != len(panels):
        raise BookError(f'grid "{grid}" holds {sum(rows)} panels, the page has {len(panels)}')
    heights = page.get("heights") or [1] * len(rows)
    if not isinstance(heights, list) or len(heights) != len(rows) or \
            not all(isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v < 1e6 for v in heights):
        raise BookError("heights needs one number per row, such as [3, 2]")
    room, y, boxes = H - 2 * MARGIN - GUTTER * (len(rows) - 1), MARGIN, []
    for count, weight in zip(rows, heights):
        h, w = room * weight / sum(heights), (W - 2 * MARGIN - GUTTER * (count - 1)) / count
        if h < MIN_PANEL:
            raise BookError(f"heights leaves a row only {round(h)} points tall; a panel needs at least {MIN_PANEL}")
        row = [(MARGIN + i * (w + GUTTER), y, w, h) for i in range(count)]
        boxes += row[::-1] if rtl else row
        y += h + GUTTER
    return boxes


def nearest_ratio(w, h):
    return min(RATIOS, key=lambda r: abs(int(r.split(":")[0]) / int(r.split(":")[1]) - w / h))


def letter_font(book, kind, text):
    """(path, face index) of the font for a line of lettering: the comic font, or the book's own if that lacks it."""
    path = SFX_FONT if kind == "sfx" else COMIC_FONT
    if path.is_file() and not lacking(ImageFont.truetype(str(path), 40), sorted(set(text))):
        return path, 0
    return book["_font"], book["_face"]


def lettering(book, panel, box):
    """Where each line of a panel's lettering goes. Returns (items, problems); an item has kind, text lines,
    rect (x, y, w, h in points on the page), size, font, and the point its tail aims at (or None)."""
    items, problems, style = [], [], book["style"]
    px, py, pw, ph = box
    free = [p for p in (PLACE_ORDER_RTL if book.get("_rtl") else PLACE_ORDER) if p not in {l.get("at") for l in panel.get("lines") or [] if isinstance(l.get("at"), str)}]
    for line in panel.get("lines") or []:
        kind, text, at, tail = line.get("kind", "speech"), str(line.get("text") or "").strip(), line.get("at"), line.get("tail")
        if kind not in KINDS:
            problems.append(f'unknown kind "{kind}" (use {", ".join(KINDS)})')
            continue
        if at is None:
            at = free.pop(0) if free else "center"
        if not isinstance(at, str) or at not in PLACES:
            problems.append(f'unknown place "{at}" (use {", ".join(PLACES)})')
            continue
        turn = line.get("turn")
        turn = -6 if turn is None else turn
        if not isinstance(turn, (int, float)) or isinstance(turn, bool) or not -90 <= turn <= 90:
            problems.append("turn must be a number of degrees from -90 to 90")
            continue
        if not text:
            problems.append("a line of lettering has no text")
            continue
        if tail is not None and not (isinstance(tail, list) and len(tail) == 2 and all(
                isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 1 for v in tail)):
            problems.append("tail must be two numbers between 0 and 1, the speaker's place in the panel")
            continue
        if any(unicodedata.bidirectional(c) in ("R", "AL") or any(a <= ord(c) <= b for a, b in COMPLEX) for c in text):
            problems.append("this script needs letter shaping that this tool does not do")
            continue
        words = sum(t != " " for t in tokens(text))
        if kind != "sfx" and words > (MAX_WORDS * 2 if any(is_cjk(c) for c in text) else MAX_WORDS):
            problems.append(f"{words} words in one balloon; split it into two, or cut it")
            continue
        font, face = letter_font(book, kind, text)
        measure = ImageFont.truetype(str(font), 40 * 10 // 4, index=face)  # measured at 100 units, scaled below
        bad = lacking(measure, sorted(set(text)))
        if bad:
            problems.append(f'no font here has {" ".join(bad[:12])}: install a font for this language, or set style.font')
            continue
        size = line.get("size", style["sfx_size"] if kind == "sfx" else style["balloon_size"])
        if not isinstance(size, (int, float)) or isinstance(size, bool) or not 10 <= size <= 80:
            problems.append("size must be a number from 10 to 80")
            continue
        pad_x, pad_y = (0, 0) if kind == "sfx" else (PAD_X, PAD_Y)
        inset = 0 if kind == "narration" else INSET
        length = lambda s: measure.getlength(s) * size / 100
        room, best = pw - 2 * inset - 2 * pad_x, None
        for share in (0.4, 0.5, 0.62, 0.75, 0.9, 1.0):  # try several widths, keep the best-shaped block
            try:
                rows = wrap_to(length, text, max(room * share, size * 3))
            except BookError:
                continue
            bw, bh = max(length(r) for r in rows), len(rows) * size * LETTER_LEADING
            if bw > room:
                continue
            score = abs(bw / bh - 2.2) + (2 if len(rows) > 5 else 0)
            if best is None or score < best[0]:
                best = (score, rows, bw, bh)
        if best is None or best[3] + 2 * pad_y > (ph - 2 * inset) * 0.7:
            problems.append(f'"{text[:30]}" does not fit this panel; shorten it')
            continue
        _, rows, bw, bh = best
        w, h = bw + 2 * pad_x, bh + 2 * pad_y
        fx, fy = PLACES[at]
        rect = (px + inset + fx * (pw - 2 * inset - w), py + inset + fy * (ph - 2 * inset - h), w, h)
        items.append({"kind": kind, "rows": rows, "rect": rect, "size": size, "font": font, "face": face,
                      "aim": (px + tail[0] * pw, py + tail[1] * ph) if tail and kind in ("speech", "thought") else None,
                      "turn": turn if kind == "sfx" else 0, "panel": box})
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            (ax, ay, aw, ah), (bx, by, bw_, bh_) = a["rect"], b["rect"]
            if ax < bx + bw_ and bx < ax + aw and ay < by + bh_ and by < ay + ah:
                problems.append('two balloons overlap; move one with "at" (' + ", ".join(PLACES) + ")")
    boxes = sum(i["kind"] != "sfx" for i in items)
    if boxes > MAX_LINES:
        problems.append(f"{boxes} balloons and boxes; a panel on a phone holds about {MAX_LINES}")
    return items, problems


def wrap_to(length, text, width):
    """Wrap text for lettering, measured by length(); a line break in the text is kept."""
    lines = []
    for part in text.split("\n"):
        line = ""
        for tok in tokens(part.strip()):
            if length((line + tok).rstrip()) <= width:
                line += tok
                continue
            if line.strip():
                lines.append(line.strip())
            line = tok.lstrip()
            if length(line) > width:
                raise BookError(f'"{line}" is wider than the balloon')
        lines.append(line.strip())
    return [l for l in lines if l]


def comic_problems(book, page):
    """What is wrong with a comic page, as a list."""
    try:
        boxes = panel_boxes(page, book.get("_rtl"))
    except BookError as e:
        return [str(e)]
    out = []
    for n, (panel, box) in enumerate(zip(page["panels"], boxes), 1):
        out += [f"panel {n}: {why}" for why in dict.fromkeys(lettering(book, panel, box)[1])]
    return out


def caption_problem(book, page):
    """Why this caption cannot be set on its page, or None."""
    text, layout = page["caption"], page["layout"]
    if layout not in LAYOUTS:
        return f'unknown layout "{layout}" (use {", ".join(LAYOUTS)})'
    if layout == "comic":
        return "; ".join(comic_problems(book, page)) or None
    if page.get("text_area", "top") not in AREAS:
        return f'unknown text_area "{page["text_area"]}" (use {", ".join(AREAS)})'
    if not capacity(book, layout) and layout != "divider":
        return f'layout "{layout}" cannot carry a caption' if text else None
    if not text:
        return "no text" if layout in ("text", "divider") else 'no caption: write one, or use the layout "wordless"'
    if any(unicodedata.bidirectional(c) in ("R", "AL") or any(a <= ord(c) <= b for a, b in COMPLEX) for c in text):
        return "this script needs letter shaping that this tool does not do"
    bad = missing_glyphs(book, text)
    if bad:
        if book.get("_no_font"):
            return (f'no installed font has {" ".join(bad[:12])}: install a font for this language '
                    "(such as Noto Serif or Noto Sans for it), or put a font file in the book folder and set style.font")
        return f'the font has no {" ".join(bad[:12])}: set style.font to a font file that covers this language'
    try:
        if layout == "divider":
            return divider_parts(book, page)[2]
        n = len(page_lines(book, page))
    except BookError as e:
        return str(e)
    if layout == "text":
        return f"text takes {n} lines, a text page holds {capacity(book, layout)}: split the page" \
            if n > capacity(book, layout) else None
    if n > LAYOUTS[layout]:
        hint = 'use "panel" or shorten it' if layout != "panel" else "shorten it or split the page"
        return f'caption takes {n} lines, "{layout}" holds {LAYOUTS[layout]}: {hint}'
    return None


def divider_parts(book, page):
    """(rows as (text, size, y), thumbnail box or None, problem or None) of a chapter divider or closing page.
    One line of words is a title; two are a small line and a title; anything after that is a summary."""
    lines, base = page["caption"].split("\n"), book["style"]["caption_size"]
    small, title, rest = ("", lines[0], "") if len(lines) == 1 else (lines[0], lines[1], "\n".join(lines[2:]))
    source = next((p for p in book["pages"] if p["id"] == page.get("thumb")), None)
    if page.get("thumb") and (source is None or source["layout"] in ("text", "divider")):
        return [], None, f'thumb must name a page with a picture, not "{page["thumb"]}"'
    parts = []
    for text, size, gap in ((small, base * 0.8, 10), (title, base * 1.7, 24), (rest, base, 0)):
        font = ImageFont.truetype(str(book["_font"]), round(size * 10), index=book["_face"])
        parts.append(([(t, size) for t in balanced(book, text, font)] if text else [], gap if text else 0))
    height = sum(len(rows) * rows[0][1] * LEADING + gap for rows, gap in parts if rows)
    thumb = THUMB if source else 0
    if height + thumb > H - 2 * EDGE:
        return [], None, "the words do not fit on a divider: shorten the title or the summary"
    y, out, box = (H - height - thumb) / 2, [], None
    for n, (rows, gap) in enumerate(parts):
        if n == 2 and source:  # the picture sits between the title and the summary
            box, y = ((W - THUMB) / 2, y, THUMB, THUMB - 24), y + THUMB
        for text, size in rows:
            out.append((text, size, y + size * LEADING / 2))
            y += size * LEADING
        y += gap
    return out, box, None


# ---------- picture variety ----------

def variety_problems(pages):
    keys = ("shot", "angle", "subject", "place", "light", "layout")
    val = lambda p, k: str(p.get(k) or "").strip().lower()
    out, order = [], {p["id"]: i for i, p in enumerate(pages)}
    # One entry per picture: a page, or each panel of a comic page. Covers and text pages have no storyboard.
    story = []
    for p in pages:
        if p["layout"] == "comic":
            story += [{**x, "id": f"{p['id']} panel {n}", "_panel": True} for n, x in enumerate(p.get("panels") or [], 1)]
        elif p["layout"] not in ("cover", "text", "divider"):
            story.append(p)
    for p in story:
        lacking_ = [k for k in ("picture_idea", "subject", "place", "shot", "angle") if not val(p, k)]
        if lacking_:
            out.append(f"{p['id']}: storyboard is missing {', '.join(lacking_)}")
        ret = p.get("returns")
        if ret and not p.get("_panel"):
            if order.get(ret.get("of"), len(pages)) >= order[p["id"]]:
                out.append(f"{p['id']}: returns.of must name an earlier page")
            if not ret.get("change"):
                out.append(f"{p['id']}: returns.change must say what is different this time")
    ready = [p for p in story if all(val(p, k) for k in ("subject", "place", "shot", "angle"))]
    for a, b in zip(story, story[1:]):
        if a not in ready or b not in ready or b.get("returns"):
            continue
        diff = [k for k in keys if val(a, k) != val(b, k)]
        if not {"shot", "angle"} & set(diff) or len(diff) < 2:
            unit = "panel" if b.get("_panel") else "page"
            out.append(f"{b['id']}: too close to the {unit} before it ({a['id']}); "
                       "change the shot or angle, plus one other thing")
    first, groups = {}, {}
    for p in ready:
        if p.get("_panel"):  # a comic shows the same people in the same place many times
            continue
        look = (val(p, "subject"), val(p, "place"), val(p, "shot"))
        if not p.get("returns"):
            if look in first:
                out.append(f"{p['id']}: LOOK-ALIKE of {first[look]} ({' / '.join(look)}); "
                           "find another picture, or mark it as returning on purpose")
            groups.setdefault(look[:2], []).append(p["id"])
        first.setdefault(look, p["id"])
    for (subject, place), ids in groups.items():
        if len(ids) > 3:
            out.append(f"{subject} / {place} is used {len(ids)} times ({', '.join(ids)}); could some show something else?")
    return out


def panel_shapes(book):
    """For each comic panel without a picture yet, the shape to draw it in."""
    out = []
    for p in book["pages"]:
        if p["layout"] != "comic":
            continue
        try:
            boxes = panel_boxes(p, book.get("_rtl"))
        except BookError:
            continue
        for n, (x, box) in enumerate(zip(p["panels"], boxes), 1):
            if not x.get("image"):
                out.append(f"{p['id']} panel {n}: draw it about {nearest_ratio(box[2], box[3])}")
    return out


# ---------- page images ----------

def rgb(color):
    return tuple(int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))


def luminance(color):
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in color)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hi, lo = sorted((a, b), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def worst_contrast(img, box, ink):
    """Contrast against the least helpful parts of the art behind the text."""
    small = img.crop(box).resize((48, 24), Image.BOX).tobytes()
    lums = sorted(luminance(small[i:i + 3]) for i in range(0, len(small), 3))
    k = len(lums) // 50
    return min(contrast(luminance(rgb(ink)), lums[k]), contrast(luminance(rgb(ink)), lums[-1 - k]))


def cover_fit(img, w, h, name, notes):
    scale = max(w / img.width, h / img.height)
    kept = (w / scale) * (h / scale) / (img.width * img.height)
    if kept < 0.85:
        notes.append(f"{name}: {round((1 - kept) * 100)}% of the picture is cropped off; draw it closer to {w}x{h}")
    if scale > 1.25:
        notes.append(f"{name}: picture is only {img.width}x{img.height} and will look soft; aim for {w}x{h}")
    cw, ch = min(img.width, w / scale), min(img.height, h / scale)
    x, y = (img.width - cw) / 2, (img.height - ch) / 2
    return img.resize((w, h), Image.LANCZOS, box=(x, y, x + cw, y + ch))


def compose(book, page, notes):
    """Return (background image, caption lines, y of the text block in points, ink colour, left-aligned?)."""
    style, layout, size = book["style"], page["layout"], (W * PX, H * PX)
    lines = page_lines(book, page)
    if layout not in ("cover", "wordless", "full"):
        paper = rgb(style["paper"])
        if contrast(luminance(rgb(style["ink"])), luminance(paper)) < MIN_CONTRAST:
            raise BookError("style.ink is too hard to read on style.paper")
    if layout == "text":
        return Image.new("RGB", size, paper), lines, EDGE, style["ink"], True
    if layout == "comic":
        return compose_comic(book, page, notes), [], 0, style["ink"], False
    if layout == "divider":
        return compose_divider(book, page, notes), [], 0, style["ink"], False
    art = open_art(book, page["id"], page["image"])
    height = len(lines) * style["caption_size"] * LEADING
    if layout in ("cover", "wordless", "full"):
        bg = cover_fit(art, *size, page["id"], notes)
        if not lines:
            return bg, [], 0, LIGHT, False
        tops = {"top": EDGE, "middle": (H - height) / 2, "bottom": H - EDGE - height}
        area = page.get("text_area", "top")
        behind = lambda y: tuple(round(v * PX) for v in (SIDE, y - 4, W - SIDE, y + height + 4))
        top, box = tops[area], behind(tops[area])
        ink = max((LIGHT, DARK), key=lambda c: worst_contrast(bg, box, c))
        if worst_contrast(bg, box, ink) < MIN_CONTRAST:
            calm = [a for a in ("top", "bottom", "middle") if a != area and
                    max(worst_contrast(bg, behind(tops[a]), c) for c in (LIGHT, DARK)) >= MIN_CONTRAST]
            notes.append(f"{page['id']}: art behind the caption is busy, so a soft shade was added; "
                         + (f'the {calm[0]} is calm, so try "text_area": "{calm[0]}"' if calm else
                            "calmer art there would look better"))
            mask = Image.new("L", size, 0)
            ImageDraw.Draw(mask).rectangle((0, box[1] - 30, size[0], box[3] + 30), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(36))
            shade = Image.new("RGB", size, rgb(DARK if ink == LIGHT else LIGHT))
            plain = bg
            for strength in range(30, 101, 10):
                bg = Image.composite(shade, plain, mask.point(lambda v, s=strength: v * s // 100))
                if worst_contrast(bg, box, ink) >= MIN_CONTRAST:
                    break
        return bg, lines, top, ink, False
    bg = Image.new("RGB", size, paper)
    if layout == "panel":
        panel = max(height + 2 * PAD, H * 0.22)
        pic_h = round((H - panel) * PX)
        bg.paste(cover_fit(art, size[0], pic_h, page["id"], notes), (0, 0))
        return bg, lines, H - panel + (panel - height) / 2, style["ink"], False
    art.thumbnail((280 * PX, 320 * PX), Image.LANCZOS)  # spot
    x, y = (size[0] - art.width) // 2, 80 * PX + (320 * PX - art.height) // 2
    if luminance(paper) > 0.5:  # a white picture background melts into light paper
        art = ImageChops.multiply(art, Image.new("RGB", art.size, paper))
    bg.paste(art, (x, y))
    return bg, lines, 430, style["ink"], False


def open_art(book, name, image):
    path = book["_dir"] / image
    try:
        return Image.open(path).convert("RGB")
    except OSError as e:
        raise BookError(f"{name}: cannot open {path}: {e}")


def compose_divider(book, page, notes):
    """A chapter divider or closing page as one image. Its picture is read from the page it names, so it is never stale."""
    style = book["style"]
    bg, (rows, box, _) = Image.new("RGB", (W * PX, H * PX), rgb(style["paper"])), divider_parts(book, page)
    draw = ImageDraw.Draw(bg)
    if box:
        source = next(p for p in book["pages"] if p["id"] == page["thumb"])
        if drawn(source):
            art = compose_comic(book, source, []) if source["layout"] == "comic" else \
                open_art(book, source["id"], source["image"])
            x, y, w, h = (round(v * PX) for v in box)
            art.thumbnail((w, h), Image.LANCZOS)
            x, y = x + (w - art.width) // 2, y + (h - art.height) // 2
            bg.paste(art, (x, y))
            draw.rectangle((x, y, x + art.width - 1, y + art.height - 1), outline=rgb(style["ink"]), width=PX)
        else:
            notes.append(f"{page['id']}: its picture is missing, because {source['id']} is not drawn yet")
    for text, size, y in rows:
        font = ImageFont.truetype(str(book["_font"]), round(size * PX), index=book["_face"])
        draw.text((W * PX / 2, y * PX), text, font=font, fill=rgb(style["ink"]), anchor="mm")
    return bg


def compose_comic(book, page, notes):
    """The whole comic page as one image: panels in their grid, outlined, on paper."""
    style = book["style"]
    bg = Image.new("RGB", (W * PX, H * PX), rgb(style["paper"]))
    draw = ImageDraw.Draw(bg)
    for n, (panel, box) in enumerate(zip(page["panels"], panel_boxes(page, book.get("_rtl"))), 1):
        x, y, w, h = (round(v * PX) for v in box)
        name = f"{page['id']} panel {n}"
        bg.paste(cover_fit(open_art(book, name, panel["image"]), w, h, name, notes), (x, y))
        draw.rectangle((x, y, x + w - 1, y + h - 1), outline=rgb(style["ink"]), width=round(BORDER * PX))
    for panel, box in zip(page["panels"], panel_boxes(page, book.get("_rtl"))):
        for item in lettering(book, panel, box)[0]:
            draw_lettering(bg, item, rgb(style["ink"]), rgb(style["balloon"]))
    return bg


def draw_lettering(bg, item, ink, fill):
    """Draw one balloon, box, or sound effect onto the page image."""
    x, y, w, h = (v * PX for v in item["rect"])
    size = item["size"] * PX
    font = ImageFont.truetype(str(item["font"]), round(size), index=item["face"])
    step = size * LETTER_LEADING
    if item["kind"] == "sfx":  # loud letters with a pale edge, slightly turned, and no balloon
        edge = max(2, round(size * 0.09))
        layer = Image.new("RGBA", (round(w + 4 * edge), round(h + 4 * edge)), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for i, row in enumerate(item["rows"]):
            d.text((layer.width / 2, 2 * edge + (i + 0.5) * step), row, font=font, fill=ink + (255,), anchor="mm",
                   stroke_width=edge, stroke_fill=fill + (255,))
        layer = layer.rotate(item["turn"], expand=True, resample=Image.BICUBIC)
        # Keep a turned word inside its own panel.
        qx, qy, qw, qh = (round(v * PX) for v in item["panel"])
        lx, ly = round(x + w / 2 - layer.width / 2), round(y + h / 2 - layer.height / 2)
        lx, ly = min(max(lx, qx), max(qx, qx + qw - layer.width)), min(max(ly, qy), max(qy, qy + qh - layer.height))
        layer = layer.crop((0, 0, min(layer.width, qx + qw - lx), min(layer.height, qy + qh - ly)))
        bg.paste(layer, (lx, ly), layer)
        return
    # Shape: drawn large as a mask and scaled down, so its edge is smooth. The outline is the mask grown by a line width.
    line, grow = round(1.2 * PX), 2
    aim = item["aim"] and (item["aim"][0] * PX, item["aim"][1] * PX)
    radius = 0 if item["kind"] == "narration" else min(h / 2, 12 * PX)
    base = tip = None
    if aim and not (x <= aim[0] <= x + w and y <= aim[1] <= y + h):
        # The tail starts at the point of the balloon's edge nearest the speaker, and reaches part of the way.
        bx, by = min(max(aim[0], x + radius), x + w - radius), min(max(aim[1], y + radius), y + h - radius)
        bx, by = (bx, y if aim[1] < y else y + h) if not y <= aim[1] <= y + h else (x if aim[0] < x else x + w, by)
        dx, dy = aim[0] - bx, aim[1] - by
        dist = (dx * dx + dy * dy) ** 0.5
        if dist > 1:
            reach = min(dist * 0.7, 30 * PX)
            base, tip = (bx, by), (bx + dx / dist * reach, by + dy / dist * reach)
    pad = line * 3 + 5 * PX
    left, top = min(x, tip[0] if tip else x) - pad, min(y, tip[1] if tip else y) - pad
    right, bottom = max(x + w, tip[0] if tip else x) + pad, max(y + h, tip[1] if tip else y) + pad
    to = lambda px_, py_: ((px_ - left) * grow, (py_ - top) * grow)
    mask = Image.new("L", (round((right - left) * grow), round((bottom - top) * grow)), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((*to(x, y), *to(x + w, y + h)), radius=radius * grow, fill=255)
    if tip:
        bx, by = base
        if item["kind"] == "thought":
            for share, r in ((0.3, 4), (0.62, 3), (0.9, 2)):
                cx, cy = bx + (tip[0] - bx) * share, by + (tip[1] - by) * share
                d.ellipse((*to(cx - r * PX, cy - r * PX), *to(cx + r * PX, cy + r * PX)), fill=255)
        else:
            half = 5 * PX
            nx, ny = (half, 0) if by in (y, y + h) else (0, half)  # along the edge the tail leaves from
            inx, iny = (0, half if by == y else -half) if ny == 0 else (half if bx == x else -half, 0)  # into the balloon
            d.polygon([to(bx - nx + inx, by - ny + iny), to(bx + nx + inx, by + ny + iny), to(*tip)], fill=255)
    outline = mask.filter(ImageFilter.MaxFilter(2 * line * grow + 1))
    small = (round(right - left), round(bottom - top))
    at = (round(left), round(top))
    bg.paste(Image.new("RGB", small, ink), at, outline.resize(small, Image.LANCZOS))
    bg.paste(Image.new("RGB", small, fill), at, mask.resize(small, Image.LANCZOS))
    d = ImageDraw.Draw(bg)
    for i, row in enumerate(item["rows"]):
        d.text((x + w / 2, y + PAD_Y * PX + (i + 0.5) * step), row, font=font, fill=ink, anchor="mm")


def spoken(panel):
    """A panel's lettering as plain text, for readers who cannot see the page."""
    out = []
    for line in panel.get("lines") or []:
        text = " ".join(str(line.get("text") or "").split())
        if text:
            who = line.get("who") if line.get("kind", "speech") in ("speech", "thought") else None
            out.append(f"{who}: {text}" if who else text)
    return " ".join(out)


def page_alt(page):
    """One description of the page for readers who cannot see it."""
    if page["layout"] == "comic":
        return " ".join(f"{str(x.get('alt') or '').strip()} {spoken(x)}".strip() for x in page["panels"]).strip()
    return " ".join(page["caption"].split()) if page["layout"] == "divider" else page.get("alt", "")


def drawn(page):
    """Does this page have everything it needs to be put on a sheet?"""
    if page["layout"] == "comic":
        return bool(page.get("panels")) and all(x.get("image") for x in page["panels"])
    return bool(page.get("image")) or page["layout"] in ("text", "divider")


def baselines(book, lines, top):
    size = book["style"]["caption_size"]
    return [top + (i + 0.5) * size * LEADING + size * 0.33 for i in range(len(lines))]


def flat(book, composed):
    """Page image with the caption drawn in, for contact sheets and the no-reportlab PDF."""
    bg, lines, top, ink, left = composed
    img = bg.copy()
    font = ImageFont.truetype(str(book["_font"]), book["style"]["caption_size"] * PX, index=book["_face"])
    draw = ImageDraw.Draw(img)
    for line, y in zip(lines, baselines(book, lines, top)):
        if line != BLANK:
            draw.text(((SIDE if left else W / 2) * PX, y * PX), line, font=font, fill=ink, anchor="ls" if left else "ms")
    return img


def jpeg(img, quality=88):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True)
    return buf.getvalue()


# ---------- output formats ----------

def write_pdf(book, pages, out, notes):
    try:
        from reportlab.lib.utils import ImageReader
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas
        pdfmetrics.registerFont(TTFont("Caption", str(book["_font"]), subfontIndex=book["_face"]))
    except Exception as e:  # reportlab missing, or a font type it cannot embed
        notes.append(f"PDF captions are part of the page image, so they cannot be selected ({e})")
        imgs = [flat(book, c) for _, c in pages]
        imgs[0].save(out, "PDF", save_all=True, append_images=imgs[1:], resolution=72 * PX, quality=88,
                     title=book["title"], author=book.get("author", ""))
    else:
        pdf = canvas.Canvas(str(out), pagesize=(W, H), pageCompression=1)
        pdf.setTitle(book["title"])
        pdf.setAuthor(book.get("author", ""))
        if book.get("_rtl"):  # for viewers that show two pages side by side
            pdf.setViewerPreference("Direction", "R2L")
        chapter = None
        for page, (bg, lines, top, ink, left) in pages:
            if page.get("chapter") not in (None, chapter):
                chapter = page["chapter"]
                pdf.bookmarkPage(page["id"])
                pdf.addOutlineEntry(f"Chapter {chapter}" if isinstance(chapter, int) else str(chapter), page["id"])
            pdf.drawImage(ImageReader(io.BytesIO(jpeg(bg))), 0, 0, W, H)
            pdf.setFont("Caption", book["style"]["caption_size"])
            pdf.setFillColor(ink)
            for line, y in zip(lines, baselines(book, lines, top)):
                if left:
                    pdf.drawString(SIDE, H - y, line)
                else:
                    pdf.drawCentredString(W / 2, H - y, line)
            pdf.showPage()
        pdf.save()
    found = len(re.findall(rb"/Type\s*/Page\b(?!s)", out.read_bytes()))
    if found != len(pages):
        raise BookError(f"{out.name} has {found} pages, expected {len(pages)}")


def caption_html(book, composed, unit):
    _, lines, top, ink, left = composed
    if not lines:
        return ""
    size = book["style"]["caption_size"]
    spans = " ".join(f"<span>{'&#160;' if line == BLANK else html.escape(line)}</span>" for line in lines)
    side = f"left:{unit(SIDE)};width:auto;text-align:left;" if left else ""
    return (f'<p style="{side}top:{unit(top)};font-size:{unit(size)};line-height:{unit(size * LEADING)};'
            f'color:{ink}">{spans}</p>')


def web_font(book, notes):
    """(font bytes or None, CSS family list). A large or collection font is named, not embedded."""
    path = book["_font"]
    if path.suffix.lower() != ".ttc" and path.stat().st_size <= EMBED_LIMIT:
        return path.read_bytes(), "Caption,serif"
    family = book["_family"] or ImageFont.truetype(str(path), 40, index=book["_face"]).getname()[0] or ""
    family = re.sub(r"[^\w .-]", "", family).strip()  # the name goes into CSS
    if not family:
        return None, "serif"
    notes.append(f"the font {family} is too large to put inside HTML or EPUB, so those use the reader's own font "
                 "for this language; line widths may differ slightly")
    return None, f'"{family}",serif'


CSS = ("p{position:absolute;left:0;width:100%;margin:0;text-align:center}"
       "p span{display:block;white-space:nowrap}")


def write_html(book, pages, out, notes):
    unit = lambda pt: f"{pt / W * 100:.3f}cqw"
    b64 = lambda data: base64.b64encode(data).decode()
    font, family = web_font(book, notes)
    face = f"@font-face{{font-family:Caption;src:url(data:font/ttf;base64,{b64(font)})}}\n" if font else ""
    body = "\n".join(
        f'<section><img alt="{html.escape(page_alt(page))}" src="data:image/jpeg;base64,{b64(jpeg(c[0], 84))}">'
        f"{caption_html(book, c, unit)}</section>"
        for page, c in pages)
    out.write_text(f"""<!DOCTYPE html>
<html lang="{html.escape(book.get('language', 'en'))}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(book['title'])}</title>
<style>
{face}html{{scroll-snap-type:y proximity;background:#111}}
body{{margin:0;font-family:{family}}}
section{{position:relative;container-type:inline-size;width:min(100vw,56.25vh);aspect-ratio:9/16;margin:0 auto 8px;scroll-snap-align:center}}
img{{width:100%;height:100%;display:block}}
{CSS}
</style></head><body>
{body}
</body></html>
""", encoding="utf-8")


def write_epub(book, pages, out, notes):
    unit = lambda pt: f"{pt * PX:.1f}px"
    esc, lang = html.escape, html.escape(book.get("language", "en"))
    uid = book.get("identifier") or "urn:uuid:" + str(
        uuid.uuid5(uuid.NAMESPACE_URL, book["title"] + "|" + book.get("author", "")))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    head = f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{lang}" xml:lang="{lang}">'
    manifest, spine, toc, chapter = [], [], [], None
    font_type = "font/otf" if book["_font"].suffix.lower() == ".otf" else "font/ttf"
    font, family = web_font(book, notes)
    suffix = book["_font"].suffix
    face = f"@font-face{{font-family:Caption;src:url(caption{suffix})}}\n" if font else ""
    font_item = f'<item id="font" href="caption{suffix}" media-type="{font_type}"/>\n' if font else ""
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        if font:
            z.writestr("OEBPS/caption" + suffix, font)
        z.writestr("OEBPS/book.css", f"{face}"
                   f"body{{margin:0;position:relative;width:{W * PX}px;height:{H * PX}px;font-family:{family}}}\n"
                   f"img{{position:absolute;left:0;top:0;width:{W * PX}px;height:{H * PX}px}}\n{CSS}\n")
        for n, (page, c) in enumerate(pages, 1):
            name = f"page{n:03d}"
            z.writestr(f"OEBPS/{name}.jpg", jpeg(c[0]), compress_type=zipfile.ZIP_STORED)
            z.writestr(f"OEBPS/{name}.xhtml", f'{head}<head><title>{esc(book["title"])}, page {n}</title>'
                       f'<meta name="viewport" content="width={W * PX}, height={H * PX}"/>'
                       f'<link rel="stylesheet" type="text/css" href="book.css"/></head><body>'
                       f'<img src="{name}.jpg" alt="{esc(page_alt(page))}"/>'
                       f"{caption_html(book, c, unit)}</body></html>")
            cover = ' properties="cover-image"' if n == 1 else ""
            manifest += [f'<item id="{name}" href="{name}.xhtml" media-type="application/xhtml+xml"/>',
                         f'<item id="{name}i" href="{name}.jpg" media-type="image/jpeg"{cover}/>']
            spine.append(f'<itemref idref="{name}"/>')
            if n == 1 or page.get("chapter") not in (None, chapter):
                chapter = page.get("chapter", chapter)
                label = book["title"] if n == 1 else f"Chapter {chapter}" if isinstance(chapter, int) else chapter
                toc.append(f'<li><a href="{name}.xhtml">{esc(str(label))}</a></li>')
        z.writestr("OEBPS/nav.xhtml", f'{head}<head><title>Contents</title></head><body><nav epub:type="toc"><ol>{"".join(toc)}</ol></nav></body></html>')
        author = f"<dc:creator>{esc(book['author'])}</dc:creator>" if book.get("author") else ""
        z.writestr("OEBPS/book.opf", f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" prefix="rendition: http://www.idpf.org/vocab/rendition/#">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">{esc(uid)}</dc:identifier>
<dc:title>{esc(book['title'])}</dc:title><dc:language>{lang}</dc:language>{author}
<meta property="dcterms:modified">{now}</meta><meta property="rendition:layout">pre-paginated</meta>
<meta property="rendition:orientation">portrait</meta><meta property="rendition:spread">none</meta></metadata>
<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="css" href="book.css" media-type="text/css"/>
{font_item}{chr(10).join(manifest)}</manifest><spine{' page-progression-direction="rtl"' if book.get('_rtl') else ''}>{''.join(spine)}</spine></package>""")


WRITERS = {"pdf": write_pdf, "html": write_html, "epub": write_epub}


# ---------- commands ----------

def cmd_check(args):
    book = load(args.book)
    problems = variety_problems(book["pages"]) + form_problems(book)
    for p in book["pages"]:
        why = caption_problem(book, p)
        if why:
            problems.append(f"{p['id']}: {why}")
        if p.get("status") in ("drawn", "approved") and not drawn(p):
            problems.append(f"{p['id']}: marked {p['status']}, but \"image\" names no picture")
    for p in problems:
        print("-", p)
    for line in panel_shapes(book):
        print("·", line)
    if book.get("_rtl") and any(p["layout"] == "comic" for p in book["pages"]):
        print("· Reads right to left: panel 1 of each row sits on the right, and unplaced balloons start top-right")
    done = sum(p.get("status") == "approved" for p in book["pages"])
    print(f"{len(book['pages'])} pages, {done} approved, {len(problems)} thing(s) to look at")
    return 1 if problems else 0


def cmd_pages(args):
    for n, p in enumerate(load(args.book)["pages"], 1):
        words = p["caption"] or " ".join(spoken(x) for x in p.get("panels") or [])
        print(f"{n:>3}  {p['id']}  {p['layout']}  {' '.join(words.split())[:60]}".rstrip())
    return 0


def cmd_sync(args):
    story = Path(args.story)
    target = Path(args.book) if args.book else story.with_name("book.json")
    header, chapters = read_story(story)
    book = {}
    if target.exists():
        try:
            book = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise BookError(f"cannot read {target}: {e}")
    report = sync_story(header, chapters, book, args.remove)
    problems = coverage_problems(chapters) if illustrated(header.get("form")) else []
    for line in report + problems:
        print("-", line)
    words = sum(t != " " for c in chapters for p in c["pages"] for t in tokens(
        p["caption"] + " " + " ".join(l["text"] for x in p.get("panels") or [] for l in x["lines"])))
    print(f"{len(book['pages'])} pages in {len(chapters)} chapter(s), {words} words or characters on pages"
          + (" (dry run, nothing written)" if args.dry_run else f", written to {target}"))
    if not args.dry_run:
        try:
            target.write_text(json.dumps(book, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except OSError as e:
            raise BookError(f"cannot write {target}: {e}")
    if problems:
        print(f"{len(problems)} place(s) where the pages and the full text differ: fix story.md and sync again")
    return 1 if problems else 0


def save_sheet(items, out, columns):
    cell, gap, label = 240, 12, 22
    per = columns * 5
    saved = []
    for s in range(0, len(items), per):
        part = [(n, im.resize((cell, round(im.height * cell / im.width)), Image.LANCZOS)) for n, im in items[s:s + per]]
        row_h = max(im.height for _, im in part) + label + gap
        rows = -(-len(part) // columns)
        sheet = Image.new("RGB", (columns * (cell + gap) + gap, rows * row_h + gap), "#ffffff")
        draw = ImageDraw.Draw(sheet)
        for i, (name, im) in enumerate(part):
            x, y = gap + i % columns * (cell + gap), gap + i // columns * row_h
            draw.text((x, y + 4), name, fill="#000000")
            sheet.paste(im, (x, y + label))
        path = out if len(items) <= per else out.with_name(f"{out.stem}-{s // per + 1}{out.suffix}")
        sheet.save(path)
        saved.append(str(path))
    print("Saved", ", ".join(saved))


def cmd_sheet(args):
    if bool(args.book) == bool(args.images):
        raise BookError("give either book.json or --images")
    if args.images:
        items = [(Path(p).stem, Image.open(p).convert("RGB")) for p in args.images]
    else:
        book, notes = load(args.book), []
        for p in book["pages"]:
            why = drawn(p) and caption_problem(book, p)
            if why:
                raise BookError(f"{p['id']}: {why}")
        items = [(f"{n}: {p['id']}", flat(book, compose(book, p, notes)))
                 for n, p in enumerate(book["pages"], 1) if drawn(p)]
        if not items:
            raise BookError("no page has an image yet")
        print("\n".join("- " + n for n in notes))
    save_sheet(items, Path(args.out), args.columns)
    return 0


def cmd_build(args):
    book, notes = load(args.book), []
    formats = [f.strip().lower() for f in args.format.split(",") if f.strip()]
    unknown = [f for f in formats if f not in WRITERS]
    if unknown or not formats:
        raise BookError(f"choose from {', '.join(WRITERS)}")
    pages = book["pages"]
    if args.only:
        wanted = args.only.split(",")
        absent = set(wanted) - {p["id"] for p in pages}
        if absent:
            raise BookError(f"no such page: {', '.join(sorted(absent))}")
        pages = [p for p in pages if p["id"] in wanted]
    problems = []
    for p in pages:
        why = caption_problem(book, p)
        if why:
            problems.append(f"{p['id']}: {why}")
        if p["layout"] in ("text", "divider"):  # no picture to draw, describe, or approve
            continue
        if p["layout"] == "comic":
            for n, x in enumerate(p.get("panels") or [], 1):
                if not x.get("image"):
                    problems.append(f"{p['id']} panel {n}: no image yet")
                if not x.get("alt"):
                    problems.append(f"{p['id']} panel {n}: needs alt, one sentence describing the picture")
            if not args.draft and p.get("status") != "approved":
                problems.append(f"{p['id']}: not approved yet (use --draft for a preview)")
            continue
        if not p.get("image"):
            problems.append(f"{p['id']}: no image yet")
        elif not args.draft and p.get("status") != "approved":
            problems.append(f"{p['id']}: not approved yet (use --draft for a preview)")
        if not p.get("alt"):
            problems.append(f"{p['id']}: needs alt, one sentence describing the picture")
    if problems:
        raise BookError("cannot build yet:\n- " + "\n- ".join(problems))
    composed = [(p, compose(book, p, notes)) for p in pages]
    slug = re.sub(r"[^\w]+", "-", book["title"].lower()).strip("-") or "book"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in formats:
        path = out / f"{slug}{'-draft' if args.draft or args.only else ''}.{f}"
        WRITERS[f](book, composed, path, notes)
        print(f"{path}: {len(pages)} pages, {path.stat().st_size / 1e6:.1f} MB")
    for n in dict.fromkeys(notes):
        print("-", n)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("book")
    c.set_defaults(run=cmd_check)
    s = sub.add_parser("sheet")
    s.add_argument("book", nargs="?")
    s.add_argument("--images", nargs="+")
    s.add_argument("--columns", type=int, default=5)
    s.add_argument("-o", "--out", default="sheet.png")
    s.set_defaults(run=cmd_sheet)
    g = sub.add_parser("pages", help="list each page's number in the finished file, its id, and its words")
    g.add_argument("book")
    g.set_defaults(run=cmd_pages)
    y = sub.add_parser("sync", help="copy the words from story.md into book.json and list what changed")
    y.add_argument("story")
    y.add_argument("book", nargs="?", help="default: book.json beside the story")
    y.add_argument("--dry-run", action="store_true", help="report only, write nothing")
    y.add_argument("--remove", action="store_true", help="allow removing pages that already have pictures")
    y.set_defaults(run=cmd_sync)
    b = sub.add_parser("build")
    b.add_argument("book")
    b.add_argument("--format", default="pdf")
    b.add_argument("--draft", action="store_true", help="include pages that are not approved")
    b.add_argument("--only", help="comma-separated page ids")
    b.add_argument("-o", "--out", default="out")
    b.set_defaults(run=cmd_build)
    args = ap.parse_args()
    try:
        return args.run(args)
    except BookError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
