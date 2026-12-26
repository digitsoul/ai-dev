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
├── sheets/       approved character and setting sheets
├── art/          p07-v1.png, p07-v2.png … (never overwrite a version)
└── out/          finished files
```

In a tool without lasting files, give the user `book.json` at the end of every session and ask for it back at the next one.

### `story.md`

```markdown
---
title: Pip and the Lamp
author:
language: en
reader: adult
form: illustrated story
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

- **`# Chapter N: Title`** starts a chapter. A book without chapters uses one `# Story` heading. Every line that starts with `# ` is read as a chapter, so use that only for chapters.
- **The full text** is everything between the chapter heading and its first `## ` heading. Anything before the first chapter (under-story, outline) and any other `## ` section inside a chapter, such as `## Notes`, is for people and is not copied.
- **`## Pages`** holds the chapter's pages, each under **`### <id>`**. Ids are yours to choose, must be unique, and must not change once a page is drawn. Use `p…` for picture pages and `t…` for text pages.
- **A layout in brackets** sets the page's layout. Name it for `text` and `wordless` pages; elsewhere leave it out, so the storyboard can choose between `full`, `panel`, and `spot`.
- **Lines starting with `>`** say what changes visibly on the page. They are saved as `sees` and never printed.
- Everything else under a page is its words. A line break is kept on a picture page; on a `text` page a blank line starts a new paragraph.
- The cover has no words and is not listed. `sync` adds one to a new book.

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
  "style_block": "Oil painting with visible dry brush strokes and soft grain",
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
- `alt`: one sentence describing the picture, for readers who cannot see it. Required on every page with a picture.
- `caption`: the words on the page. `\n` forces a line break. On a `text` page, a blank line (`\n\n`) starts a new paragraph.
- A `text` page needs only `id`, `layout`, `caption`, and `chapter`: it has no picture to draw, describe, or approve.
- `returns`: only on planned returns, see [`PICTURES.md`](./PICTURES.md).
- `style.font`: optional path to a font file, relative to `book.json`. Leave it out unless the user wants a particular font. See [Fonts](#fonts).
- `language`: the book's language code, such as `en`, `zh`, `zh-TW`, `ja`, or `ko`. It also guides the font choice.
- `caption_size` is one size for the whole book, at least 16.
- You may add your own fields, such as `notes`. The script ignores them.

## Building

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" --help
```

Needs Python with Pillow. With `reportlab` installed, PDF captions stay sharp and selectable; without it they become part of the page image.

| Format | Good for | Limits |
| :--- | :--- | :--- |
| PDF | Sharing, opens almost anywhere | Picture descriptions (`alt`) are not included |
| HTML | One scrolling file with everything inside and no scripts | Some phones only preview attached HTML files |
| EPUB | Apple Books, Google Play Books | Kindle is unreliable, so do not promise it |

### Fonts

Never ask the user for a font file. The script chooses the font:

1. The bundled Source Serif Pro, when it has every character in the book.
2. Otherwise the best installed font that does, such as one for Chinese, Japanese, or Korean. The script prints the font it picked.
3. If `check` reports `no installed font has …`, download a free font for that language (Noto Serif or Noto Sans, both under the SIL Open Font License) into `<book>/fonts/` and set `style.font` to it. Without network access, tell the user which font to install.

A font over 3 MB, or a font collection file (`.ttc`), is not placed inside HTML or EPUB files. Those then use the reader's own font for the language, and line widths may differ slightly. PDF always carries the text as set.

**Not supported:** print files, facing pages, several comic panels with speech balloons, and writing that runs right to left or whose letters join or stack (Arabic, Hebrew, Hindi, Thai, and similar). Say so early.

*The bundled font, Source Serif Pro by Adobe, is under the SIL Open Font License; see [`fonts/OFL.txt`](./fonts/OFL.txt).*
