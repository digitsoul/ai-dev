---
name: picturebook-studio
description: Turn a rough idea, a theme, or a finished story into a picture book or a chaptered illustrated story made for phones, for kids, teens, or adults. First builds a story with real depth together with the user (premise, outline, chapters, pages) and saves it as an editable story file, then draws it in a style the user picks (manga, watercolor, retro, or their own) with varied pages, consistent characters, typeset text, and a finished PDF, HTML, or EPUB. Can stop after the story, draw from a saved story later, redraw only the pages a revision changed, and refresh a finished book whose pages look alike. Use when the user wants to write or create a picture book, storybook, illustrated story, or simple one-picture-per-page comic, or says the pages of their book look too similar.
argument-hint: "[idea | story text or file | saved story.md | finished book to refresh]"
---
# Picturebook Studio

Make a book with **a story worth reading without its pictures**, and pages that look **varied side by side, yet clearly belong together**. Finish the story first. Then plan the pictures as a whole book, and draw them.

```text
[1. Start] ─▶ [2. Story ⟲] ─▶ [3. Look] ─▶ [4. Storyboard ⟲] ─▶ [5. Draw ⟲] ─▶ [6. Build]
                 ✋  └─▶ may stop here      ✋              ✋                   ✋      (4–5 repeat per chapter)
```

✋ = show the result and **stop until the user approves**. Never start the next chapter unasked.

## Ground Rules

- **Words live in `story.md`.** It is the only place they are edited. `sync` copies them into `book.json`, the record of every page.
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
| Reader: **kids**, **teen** (middle to high school), or **adult** | Ask. For kids, also ask the age and whether it is read aloud |
| Form: **picture book** (few words) or **illustrated story** (chapters, every word printed, some text-only pages) | Picture book for kids; suggest an illustrated story for teen and adult |
| Length | Agreed at the outline, with page and picture counts |
| Ending and tone | Propose one with the premise |
| Art style | Show the menu in [`STYLES.md`](./STYLES.md) with three marked as the best fit. The user picks, mixes, or describes their own |
| Format: PDF, HTML, EPUB, or several | PDF |

- **Idea or theme:** build the story in step 2.
- **Finished story:** keep the user's words and go to step 2's path for a finished story.
- **Saved `story.md`:** read it, say in a few lines what it holds, and go to step 3.
- **Finished book with dull or similar pages:** go to [Refresh a Finished Book](#refresh-a-finished-book).

Create one folder per book. Read [`TOOLS.md`](./TOOLS.md) for its layout. Settle how images will be made only when the user wants pictures now: **if this environment is new to the book, run the two-page test before promising anything.**

## 2. Story ✋

Read [`STORY.md`](./STORY.md) and follow its stages. Each ✋ is a stop:

1. **Material:** ask for the real moment, person, or feeling behind the idea.
2. **Under-story and premise ✋:** two or three premises, each with its question, want, need, cost, and returning image.
3. **Outline ✋:** chapters, with estimated words, pages, and pictures.
4. **Chapters ✋, one at a time:** write, run the depth and craft checks, show your honest notes, and revise with the user.
5. **Pages ✋:** split each approved chapter into pages.

A short book without chapters takes two stops: the premise, then the whole story with its pages.

Save every approved stage to `story.md` as you go, so nothing depends on the chat. After each change run:

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" sync <book-folder>/story.md
```

Fix what it reports. State the page and picture counts, cover included.

**The user may stop here.** Give them `story.md` and say that drawing can start from it at any time. Finish the whole story before any drawing.

## 3. Look ✋

Read [`PICTURES.md`](./PICTURES.md). Then make, in order:

1. **Style:** turn the chosen style into a style block using [`STYLES.md`](./STYLES.md), and give each chapter a color mood. If the user is unsure, offer the same scene painted in two or three styles.
2. **Character sheet:** front, side, and back views, expressions, *active* poses, costume, and props. Expect the first try to miss. Ask which way to move it: more cartoon, more painterly, cuter, more worn.
3. **Setting sheet**, only for places that appear on several pages.

A rejected design is replaced, not kept beside the new one. Say so.

## 4. Storyboard ✋

Plan the pictures of the whole short book, or of the next chapter, before drawing any of them. Start from each page's `sees` line, which says what changes visibly. Fill in the storyboard fields of every picture page in `book.json` (text-only pages have none), then run:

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

## Change the Story Later

The story can change at any time, even after pages are drawn.

1. Edit `story.md`, with the same checks as in step 2, and get the user's approval of the new text ✋.
2. Run `sync`. It lists the pages added, changed, and removed, and sends changed pages back for another look.
3. Look at each changed page with its new words. **Redraw only where the picture no longer fits**; a changed line often needs no new picture. Storyboard and draw the added pages, and run `check` again.
4. Tell the user which pages were redrawn, which kept their picture, and why. Then build again.

## Refresh a Finished Book

1. **See it whole.** Turn the pages into images and make a sheet with `sheet --images`. Group the look-alikes and show the user the groups with counts.
2. **Find the cause.** Copy the captions out exactly, straight into `book.json`: a refreshed book has no `story.md` unless the user also wants to rework the story. Usually the words are fine and the picture kept showing *where the character is* instead of *what the line means*.
3. **Choose what returns.** Keep the few pages where the repeated picture earns its place. Storyboard new ideas for the rest and get approval ✋.
4. **Agree how much to redo.** If captions were drawn into the old art, the new pages will not match. Offer: remove the old captions with image edits and typeset the whole book (recommended), or redraw everything. Pages that are not 9:16 can use the `panel` layout or be extended by an image edit.
5. Continue from step 5.
