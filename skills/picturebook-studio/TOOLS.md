# Tools Guide

Only image making differs between tools. Planning, checking, and building are the same everywhere, and `scripts/build_book.py` works offline.

`<SKILL_DIR>` is this skill's folder: `${CLAUDE_SKILL_DIR}` in Claude Code, the folder the skill was loaded from elsewhere.

## Making Images

| | Claude Code | Antigravity | Gemini app |
| :--- | :--- | :--- | :--- |
| Image maker | No built-in one. Use an image tool or MCP server if one is listed, otherwise the `gemini-api` command (below) | Built-in image generation | Built-in image generation |
| Needs | A Gemini API key in `GEMINI_API_KEY`. Never ask for the key in the chat | Nothing extra | Nothing extra |
| Formats to promise | PDF, HTML, EPUB | PDF, HTML, EPUB | PDF only, until a test shows the others can be downloaded |
| Unconfirmed, so test first | Nothing known | Whether reference images and the 9:16 shape are accepted | Whether the script can read images made in the chat |

**Installing in the Gemini app:** upload this folder as a .zip on the web or Mac app. Bundled Python can run there but has no internet access, so image making must use the app itself.

**`gemini-api` in Claude Code:** check the current options with `gemini-api image --help`. The usual calls:

```bash
# New page, with references
gemini-api image "<prompt>" -i sheets/pip.png --aspect-ratio 9:16 --image-size 2K --output-mime-type image/png --out art/p07-v1.png

# Fix one thing
gemini-api image "Change only the sky: make it empty and black. Keep everything else the same." -i art/p07-v1.png --aspect-ratio 9:16 --image-size 2K --output-mime-type image/png --out art/p07-v2.png
```

Image calls cost money. Before the first batch, tell the user how many pictures you plan to make, and make one page before making ten.

## Two-Page Test

Do this once per environment, before the storyboard:

1. Make a character image. Then make **two different scenes** using it as a reference, one 9:16 and one 3:4.
2. Is it recognizably the same character? Are the shapes right?
3. Put both in a small `book.json` and run `build --draft` in the promised format. Can the user open the file?

If references are ignored, repeat the full character description in each prompt and warn the user that the character will drift. If the script cannot reach the images, ask the user to save them and upload them again just before building, named `p01.png`, `p02.png`, and so on.

## The Book Folder

```text
<book>/
├── story.md      the story: every chapter's full text and its pages. The only place words are edited
├── book.json     every page: words (copied from story.md), storyboard, current image, status
├── continuity.md what must stay the same: minor characters, places, each prop's state per page
├── taste.md      only when the user's taste for this book is their own; see TASTE.md
├── references/   pictures the user gave, such as a sample of a style
├── sheets/       approved character, style, and setting sheets
├── art/          p07-v1.png, p07-v2.png … (never overwrite a version)
└── out/          finished files
```

In a tool without lasting files, give the user the whole folder as a zip at the end of every session, as [`MODES.md`](./MODES.md) describes, and ask for it back at the next one.

### `story.md`

```markdown
---
title: Pip and the Lamp
author:
language: en
reader: adult
form: illustrated story
taste: off
tone: slightly sad, slight hope
---

## Under-story
- **Question:** Can you keep a light you did not ask for?
- **Want:** … **Need:** … **Cost:** … **Returning image:** …

## Outline
…

# Chapter 1: The Box

The chapter's full text, in paragraphs.

## Pages

### p02 (panel)
She had not meant to keep the lamp.

> Sees: a box on a kitchen table, lid half open.

### t03 (text)
A paragraph of the full text.

The next paragraph.

### p04 (wordless)
> Sees: the street goes dark, one window at a time.
```

- **`taste`** is `funny-sad`, `funny-sad, quiet`, `own`, or `off`; see [`TASTE.md`](./TASTE.md). It stays in `story.md` and is not copied.
- **`# Chapter N: Title`** starts a chapter. A book without chapters uses one `# Story` heading. Every line that starts with `# ` is read as a chapter, so use that only for chapters.
- **The full text** is everything between the chapter heading and its first `## ` heading. Anything before the first chapter (under-story, outline) and any other `## ` section inside a chapter, such as `## Notes`, is for people and is not copied.
- **`## Pages`** holds the chapter's pages, each under **`### <id>`**. Ids are yours to choose, must be unique, and must not change once a page is drawn. Use `p…` for picture pages and `t…` for text pages.
- **A layout in brackets** sets the page's layout. Name it for `text`, `wordless`, and `divider` pages; elsewhere leave it out, so the storyboard can choose between `full`, `panel`, and `spot`.
- **Lines starting with `>`** say what changes visibly on the page. They are saved as `sees` and never printed.
- Everything else under a page is its words. A line break is kept on a picture page; on a `text` page a blank line starts a new paragraph.
- The cover has no words and is not listed. `sync` adds one to a new book.

**A divider page** opens a chapter or closes the book. One line is a title. With two or more, the first is a small line, the second the title, and the rest a summary:

```markdown
### d02 (divider)
Chapter 2
The Dark Street
Every window goes out but one.

### end (divider)
The End
```

**A comic page** is a script of numbered panels. Each panel says what is seen, then who says what:

```markdown
### c02 (comic)
> Sees: Kip arrives hungry and rejects the first cob.

1. Close on Kip's belly, both hands pressed to it.
   - SFX: GRRROWL
   - Kip (thought): So hungry...
2. Kip holds up a small cob and frowns at it.
   - Narration: The first cob was neat and little.
   - Kip: Too small!
```

- **`1.`, `2.`, …** start a panel, followed by what the reader sees in it. A page holds 1 to 4 panels.
- **`- Name: words`** is a speech balloon, **`- Name (thought): words`** a thought balloon, **`- Narration: words`** a narration box, and **`- SFX: WORD`** a sound effect.
- Keep a balloon under 25 words and a panel to about 3 balloons. `check` reports more.

**Copy the words into `book.json` after every change to the story:**

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" sync <book-folder>/story.md [--dry-run]
```

It creates `book.json` if there is none, follows the story's page order, and lists the pages **added**, **changed**, and **removed**. Storyboard fields and pictures of the pages that stay are kept. A page whose words changed, or whose layout the story changed, goes from `approved` back to `drawn`, so `build` refuses it until someone has looked at it again.

`sync` **refuses to remove a page that already has a picture**, and writes nothing. That happens when a page was cut, when its id was renamed, or when a heading slip hides the pages. Check the story first; if the removal is intended, tell the user which pictures go and run it again with `--remove`. Never edit `caption` in `book.json` by hand, because the next `sync` overwrites it.

For an **illustrated story**, `sync` also compares each chapter's pages with its full text and reports any words the pages leave out, add, or reorder. `check` reports two text pages in a row, since that form needs a picture at least every second page. A **picture book** may shorten the full text, and `check` questions any text-only page in it.

### `book.json`

```json
{
  "title": "Pip and the Lamp",
  "author": "",
  "language": "en",
  "style": { "caption_size": 18, "paper": "#f7f1e3", "ink": "#2b2118" },
  "style_name": "oil",
  "style_block": "Oil painting with visible dry brush strokes and soft grain",
  "style_characters": "Rounded, slightly worn figures with small dark eyes",
  "approvals": { "look": true, "picture_plan": [1] },
  "chapters": { "1": "night blue, one warm lamp", "2": "first green" },
  "pages": [
    { "id": "p01", "layout": "cover", "image": "art/p01-v1.png", "status": "approved",
      "alt": "A small robot on a dark hill, holding up a lamp" },
    { "id": "p02", "chapter": 1, "layout": "full", "text_area": "top",
      "caption": "Still there?",
      "picture_idea": "The moon floats in a bowl of soup, seen from above",
      "subject": "bowl", "place": "table", "shot": "close", "angle": "straight down", "light": "lamp glow",
      "alt": "Two robot hands around a bowl of soup with the moon reflected in it",
      "image": "art/p02-v1.png", "status": "drawn" }
  ]
}
```

- `status`: `planned`, `drawn`, or `approved`. Only the user's approval sets `approved`.
- `style_name`: the style's file name in `styles/`, or `mix` or `own`. For those two, write all five parts of the definition into `continuity.md`.
- `approvals`: what the user approved before drawing. `look` is `true` or absent. `picture_plan` is `true` for the whole book, or a list of approved chapters. Set them only on the user's approval, and take one out when what it covers changes.
- `alt`: one sentence describing the picture, for readers who cannot see it. Required on every page with a picture.
- `caption`: the words on the page. `\n` forces a line break. On a `text` page, a blank line (`\n\n`) starts a new paragraph.
- A `text` page needs only `id`, `layout`, `caption`, and `chapter`: it has no picture to draw, describe, or approve.
- A `divider` page also has no picture or approval of its own. Set `"thumb": "p07"` to show that page's current picture on it; it follows every later fix to p07. Its words are part of the page image, and an illustrated story's word check skips them.
- `returns`: only on planned returns, see [`PICTURES.md`](./PICTURES.md).
- `style.font`: optional path to a font file, relative to `book.json`. Leave it out unless the user wants a particular font. See [Fonts](#fonts).
- `reads`: `left-to-right` (default) or `right-to-left`, set in the header of `story.md` and copied by `sync`. Right to left is the default for manga: panel 1 of each row is placed on the right, a balloon without a place starts at the top right, and an EPUB turns its pages right to left. The words themselves still run left to right.
- `language`: the book's language code, such as `en`, `zh`, `zh-TW`, `ja`, or `ko`. It also guides the font choice.
- `caption_size` is one size for the whole book, at least 16.
- A `comic` page holds `panels` instead of one picture. See [Comic pages](#comic-pages).
- You may add your own fields, such as `notes`. The script ignores them.

### Comic pages

`sync` writes each panel's `sees` and `lines` from the story. At the storyboard, add the rest:

```json
{ "id": "c02", "chapter": 1, "layout": "comic", "status": "drawn", "grid": "1/2", "heights": [2, 3],
  "panels": [
    { "sees": "Close on Kip's belly, both hands pressed to it.",
      "picture_idea": "Two small hands on a round belly, nothing else in frame",
      "subject": "belly", "place": "field", "shot": "extreme close", "angle": "eye level", "light": "noon",
      "image": "art/c02-1-v1.png", "alt": "A monkey's hands pressed to its belly",
      "lines": [
        { "kind": "sfx", "text": "GRRROWL", "at": "bottom-right", "turn": -8 },
        { "kind": "thought", "who": "Kip", "text": "So hungry...", "at": "top-left", "tail": [0.5, 0.6] } ] } ] }
```

- **`grid`**: panels per row, top to bottom. `"1/2"` is one wide panel above two side by side. Left out, every panel gets its own row. **`heights`** gives the rows' relative heights.
- **Each panel is its own picture** with its own storyboard fields, `image`, and `alt`. `check` tells the shape to draw each undrawn panel, such as `c02 panel 1: draw it about 1:1`.
- **`at`** places a line in its panel: `top-left`, `top`, `top-right`, `left`, `center`, `right`, `bottom-left`, `bottom`, or `bottom-right`. Left out, lines take the corners in order.
- **`tail`** is where the speaker's mouth or head is, as two numbers from 0 to 1 across and down the panel. Set it after looking at the drawn panel. Without it the balloon has no tail.
- **`turn`** tilts a sound effect, in degrees from -90 to 90. **`size`** sets one line's letter size (10 to 80), for a shout on a whole-page panel.
- `style.balloon_size` (default 13) and `style.sfx_size` (default 26) set the lettering sizes for the book, and `style.balloon` the fill color of balloons (default white).
- The script draws the balloons and letters, so the words are always spelled as written. On a comic page they are part of the page image; the page's description for readers who cannot see it holds each panel's `alt` and its words.
- `sync` keeps each panel's picture, storyboard, and balloon placement when the script changes. It follows a panel by its unchanged description and a line by its unchanged words, and otherwise by position, so reword a panel and move it in two separate syncs. It refuses to drop a drawn panel without `--remove`.

## Building

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" --help
```

**Page numbers are not ids.** The cover, text pages, and dividers all count, so page 45 of the file is rarely `p45`. `pages` lists each number with its id and words, and `sheet` prints both. Find the id this way before changing a page the user named by number.

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" pages <book-folder>/book.json
```

Needs Python with Pillow. With `reportlab` installed, PDF captions stay sharp and selectable; without it they become part of the page image.

| Format | Good for | Limits |
| :--- | :--- | :--- |
| PDF | Sharing, opens almost anywhere | Picture descriptions (`alt`) are not included |
| HTML | One scrolling file with everything inside and no scripts | Some phones only preview attached HTML files |
| EPUB | Apple Books, Google Play Books | Kindle is unreliable, so do not promise it |

### Fonts

Never ask the user for a font file. The script chooses the font:

1. The bundled fonts, when they have every character in the book: Source Serif Pro for captions and text pages, Comic Neue for balloons, Bangers for sound effects.
2. Otherwise the best installed font that does, such as one for Chinese, Japanese, or Korean. The script prints the font it picked.
3. If `check` reports `no installed font has …`, download a free font for that language (Noto Serif or Noto Sans, both under the SIL Open Font License) into `<book>/fonts/` and set `style.font` to it. Without network access, tell the user which font to install.

A font over 3 MB, or a font collection file (`.ttc`), is not placed inside HTML or EPUB files. Those then use the reader's own font for the language, and line widths may differ slightly. PDF always carries the text as set.

**Not supported:** print files, facing pages, more than 4 panels on a page, and writing that runs right to left or whose letters join or stack (Arabic, Hebrew, Hindi, Thai, and similar). Say so early.

*The bundled fonts are under the SIL Open Font License: Source Serif Pro by Adobe ([`fonts/OFL.txt`](./fonts/OFL.txt)), Comic Neue for balloons ([`fonts/OFL-ComicNeue.txt`](./fonts/OFL-ComicNeue.txt)), and Bangers for sound effects ([`fonts/OFL-Bangers.txt`](./fonts/OFL-Bangers.txt)).*
