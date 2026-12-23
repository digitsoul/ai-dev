---
name: picturebook-studio
description: Turn an idea, a theme, or a finished story into an illustrated picture book or chaptered storybook made for phones, in a style the user picks (manga, watercolor, retro, or their own), with varied and imaginative pages, consistent characters, typeset captions, and a finished PDF, HTML, or EPUB. Also refreshes a finished book by finding look-alike pages and redrawing them. Use when the user wants to create a picture book, storybook, illustrated story, or simple one-picture-per-page comic, or says the pages of their book look too similar.
argument-hint: "[idea | story text or file | finished book to refresh]"
---
# Picturebook Studio

Make a book whose pages look **varied side by side, yet clearly belong together**. Plan the pictures as a whole book first, then draw them.

```text
[1. Start] ─▶ [2. Story] ─▶ [3. Look] ─▶ [4. Storyboard ⟲] ─▶ [5. Draw ⟲] ─▶ [6. Build]
                 ✋             ✋              ✋                   ✋      (4–5 repeat per chapter)
```

✋ = show the result and **stop until the user approves**. Never start the next chapter unasked.

## Ground Rules

- **Captions are typeset, never drawn.** Image models misspell, and every wording change would mean a new picture. Only the cover title is drawn into the art. No sound effects or other lettering.
- **The user's words stay theirs.** Suggest at most a few precise edits to a finished story and apply only what they approve.
- **A tone the user sets is locked** (e.g., "slightly sad, slight hope"). Protect it in every later suggestion.
- **Every picture either returns on purpose or looks clearly different.** See [`PICTURES.md`](./PICTURES.md).
- **Say what is wrong before the user finds it.** Report flaws and unchecked items plainly.
- **Push back once**, with a reason and a stronger version of their idea, when a request would break something the book depends on. If they keep it, follow it fully.

## 1. Start

Read what the user brought. Then ask only what changes the work, in one message, each with a recommended answer:

| Choice | Default |
| :--- | :--- |
| Reader (age, read alone or aloud) | Ask, since it sets words and length |
| Length | The fewest pages that carry the story |
| Ending and tone | Propose one |
| Art style | Show the menu in [`STYLES.md`](./STYLES.md) with three marked as the best fit. The user picks, mixes, or describes their own |
| Format: PDF, HTML, EPUB, or several | PDF |

- **Theme only:** propose a premise with a main character who wants something, and one image that can return with a change.
- **Finished story:** go to the story check in step 2.
- **Finished book with dull or similar pages:** go to [Refresh a Finished Book](#refresh-a-finished-book).
- **Idea still vague:** offer `/brainstorm` if it is installed.

Read [`TOOLS.md`](./TOOLS.md) now and settle how images will be made here. **If this environment is new to the book, run its two-page test before promising anything.** Create one folder per book with a `book.json`, the record of every page.

## 2. Story ✋

Read [`STORY.md`](./STORY.md). Write or check the story, then split it into pages with one beat and one caption each. Run the story check, fix what it finds, and state the page count, cover included.

For a long story, offer the text as a document the user can edit. When it comes back, flag small logic or continuity slips. After approval the text is **locked**.

## 3. Look ✋

Read [`PICTURES.md`](./PICTURES.md). Then make, in order:

1. **Style:** turn the chosen style into a style block using [`STYLES.md`](./STYLES.md), and give each chapter a color mood. If the user is unsure, offer the same scene painted in two or three styles.
2. **Character sheet:** front, side, and back views, expressions, *active* poses, costume, and props. Expect the first try to miss. Ask which way to move it: more cartoon, more painterly, cuter, more worn.
3. **Setting sheet**, only for places that appear on several pages.

A rejected design is replaced, not kept beside the new one. Say so.

## 4. Storyboard ✋

Plan the pictures of the whole short book, or of the next chapter, before drawing any of them. Fill in each page's storyboard fields in `book.json`, then run:

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" check <book-folder>/book.json
```

Fix every look-alike it reports: find another picture, or mark the page as a planned return and say what has changed. A clean check is necessary, not sufficient. Read the list of picture ideas and ask whether a reader would be curious to swipe on.

Show the user a table: page, caption, picture in one line, layout, and "returns on purpose: *what changed*" where it applies. Mark the pages that leave the literal scene. If a cheap rough sketch of the pages is possible, show that too.

## 5. Draw ✋

1. **Cover first.** It sets palette and title lettering. Put the exact title in the prompt and read the result letter by letter.
2. **Then pages, in batches of 10 to 14 at most**, using the prompt recipe in `PICTURES.md`. Save each try as a new file (`p07-v1.png`, `p07-v2.png`) and point `image` in `book.json` at the current one.
3. **Check each page alone:** character, props, setting, story facts, stray letters or numbers, and calm space where the caption goes.
4. **Check all pages together.** Look at the sheet at phone size, earlier chapters included:
   ```bash
   python3 "<SKILL_DIR>/scripts/build_book.py" sheet <book-folder>/book.json -o <book-folder>/sheet.png
   ```
   If two pages look alike at a glance, redraw one with a different idea, even if both are good.
5. **Fix by editing first:** change the one wrong thing and keep the rest. Redraw only if the edit fails.
6. **Show the batch** with the sheet, one line per page, and your honest notes. Mark pages `approved` only when the user approves them.

Return to step 4 for the next chapter.

## 6. Build

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" build <book-folder>/book.json --format pdf -o <book-folder>/out
```

It refuses missing or unapproved pages, and captions that do not fit or contain characters the font lacks. Act on its notes about cropped, soft, or busy pictures. Then **open the result and look at every page**: right order, right captions, nothing important cropped.

Deliver the file itself in the same message, with its page count. Offer to redo any single page, or to add another format. Both reuse the existing pictures.

## Refresh a Finished Book

1. **See it whole.** Turn the pages into images and make a sheet with `sheet --images`. Group the look-alikes and show the user the groups with counts.
2. **Find the cause.** Copy the captions out exactly. Usually the words are fine and the picture kept showing *where the character is* instead of *what the line means*.
3. **Choose what returns.** Keep the few pages where the repeated picture earns its place. Storyboard new ideas for the rest and get approval ✋.
4. **Agree how much to redo.** If captions were drawn into the old art, the new pages will not match. Offer: remove the old captions with image edits and typeset the whole book (recommended), or redraw everything. Pages that are not 9:16 can use the `panel` layout or be extended by an image edit.
5. Continue from step 5.
