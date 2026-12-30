---
name: picturebook-studio
description: Turn a rough idea, a theme, or a finished story into a picture book, a chaptered illustrated story, or a comic or manga with panels and speech balloons, made for phones, for kids, teens, or adults. First builds a story with the user (premise, outline, chapters, pages), guided by a taste they can turn on or off, and saves it as an editable file, then draws it in a style the user picks (manga, watercolor, retro, or their own) from a full style definition, with varied pages, consistent characters, typeset text and balloons, and a finished PDF, HTML, or EPUB. Three modes: full (default), story (plan everything, draw nothing), and draw (draw a saved book folder or zip). Can also turn a captioned book into a comic, redraw only the pages a revision changed, and refresh a finished book whose pages look alike. Use when the user wants to write or create a picture book, storybook, illustrated story, comic, or manga, or says the pages of their book look too similar or do not look like the style they asked for.
argument-hint: "[full | story | draw] [idea | story text or file | saved book folder, zip, or story.md | finished book to refresh]"
---
# Picturebook Studio

Make a book with **a story worth reading without its pictures**, and pages that look **varied side by side, yet clearly belong together**. Finish the story first. Then plan the pictures as a whole book, and draw them.

```text
[1. Start] ─▶ [2. Story ⟲] ─▶ [3. Look] ─▶ [4. Storyboard ⟲] ─▶ [5. Draw ⟲] ─▶ [6. Build]
                 ✋  └─▶ may stop here      ✋              ✋                   ✋      (4–5 repeat per chapter)
```

This is the full mode. See [Modes](#modes) for planning without drawing, and for drawing a saved plan.

✋ = show the result and **stop until the user approves**. Never start the next chapter unasked.

## Ground Rules

- **Words live in `story.md`.** It is the only place they are edited. `sync` copies them into `book.json`, the record of every page.
- **Words are typeset, never drawn.** Image models misspell, and every wording change would mean a new picture. That holds for captions and for a comic's balloons, boxes, and sound effects, which the script places. Only the cover title is drawn into the art.
- **A style is more than its rendering.** Character design and the style's own devices decide whether a book reads as the style it claims. Follow the full definition in [`STYLES.md`](./STYLES.md).
- **The user's words stay theirs.** Suggest at most a few precise edits to a finished story and apply only what they approve.
- **Taste is a switch the user holds.** Say when one is on, and never apply it silently. See [`TASTE.md`](./TASTE.md).
- **A tone the user sets is locked** (e.g., "slightly sad, slight hope"). Protect it in every later suggestion.
- **Every picture either returns on purpose or looks clearly different.** See [`PICTURES.md`](./PICTURES.md).
- **What should stay the same is checked, not assumed.** Describe each picture before judging it. See [`CRITIQUE.md`](./CRITIQUE.md).
- **A fault found once is looked for everywhere.** Whoever finds it, name its kind and check every page that shares the prop, place, or person before fixing any. See "Sweep" in [`CRITIQUE.md`](./CRITIQUE.md).
- **Say what is wrong before the user finds it.** Report flaws and unchecked items plainly.
- **Push back once**, with a reason and a stronger version of their idea, when a request would break something the book depends on. If they keep it, follow it fully.

## Modes

| Mode | Does | Ends with |
| :--- | :--- | :--- |
| **full** (default) | Steps 1 to 6 below | The finished book |
| **story** | Steps 1 and 2, then the look in words and the picture plan. Draws nothing | A book folder ready to draw, also as a zip |
| **draw** | Opens a saved book folder, confirms the style and open questions, draws, and builds | The finished book |

- **Take the mode from the request:** the word `story`, `draw`, or `full` in front, or plain words such as "only the story, no pictures yet" or "draw this one". "Story about a lost robot" is an idea, not a mode. A saved book folder, zip, or `story.md` means **draw**, unless the user wants to change the story. Anything else is **full**.
- **Say which mode you are in** in your first message, so the user can correct it.
- **For story and draw, read [`MODES.md`](./MODES.md)** and follow it. It says which steps below apply.

## 1. Start

Read what the user brought. Then ask only what changes the work, in one message, each with a recommended answer:

| Choice | Default |
| :--- | :--- |
| Reader: **kids**, **teen** (middle to high school), or **adult** | Ask. For kids, also ask the age and whether it is read aloud |
| Form: **picture book** (few words), **illustrated story** (chapters, every word printed, some text-only pages), or **comic** (panels and speech balloons) | Picture book for kids; suggest an illustrated story for teen and adult; comic when the look is manga or a comic. Manga reads right to left unless the user asks otherwise |
| Length | Agreed at the outline, with page and picture counts |
| Taste: *funny on the surface, sad underneath*, its quiet setting, or off | On for teen and adult, off for kids. Word it as [`TASTE.md`](./TASTE.md) shows. When it is off, offer two or three others that fit the topic, once |
| Ending and tone | The taste's, when one is on. Otherwise propose one with the premise |
| Art style | Show the menu in [`STYLES.md`](./STYLES.md) with three marked as the best fit. The user picks, mixes, or describes their own. **Ask now**, since manga and comic looks set the form |
| Format: PDF, HTML, EPUB, or several | PDF |

- **Idea or theme:** build the story in step 2.
- **Finished story:** keep the user's words and go to step 2's path for a finished story.
- **Saved book folder, zip, or `story.md`:** use draw mode in [`MODES.md`](./MODES.md).
- **Finished book with dull or similar pages:** go to [Refresh a Finished Book](#refresh-a-finished-book).
- **Finished captioned book that should be a comic, or the reverse:** follow "Changing the Form" in `STORY.md`. Say first how many pictures will be drawn again.

A comic costs more pictures, about three per page. Say so when the form is chosen.

Create one folder per book. Read [`TOOLS.md`](./TOOLS.md) for its layout. Settle how images will be made only when the user wants pictures now: **if this environment is new to the book, run the two-page test before promising anything.**

## 2. Story ✋

Read [`STORY.md`](./STORY.md) and follow its stages. **With a taste on, read [`TASTE.md`](./TASTE.md) and the taste's file too**, and follow what they change at each stage. Each ✋ is a stop:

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

**The user may stop here.** Offer to plan the pictures too, without drawing them (story mode, from its step 2). Either way, hand over the book folder as [`MODES.md`](./MODES.md) describes. Finish the whole story before any drawing.

## 3. Look ✋

Read [`PICTURES.md`](./PICTURES.md). Then make, in order:

1. **Style definition:** write out the chosen style's five parts using [`STYLES.md`](./STYLES.md) (rendering, character design, camera, devices, never), show them, and give each chapter a color mood. If the user is unsure, offer the same scene painted in two or three styles.
2. **Character sheet:** designed **by the style's character rules**, with front, side, and back views, expressions, *active* poses, costume, and props. Expect the first try to miss. Ask which way to move it: more cartoon, more painterly, cuter, more worn.
3. **Style sheet:** the one reference image `STYLES.md` describes, sent with every picture for style.
4. **Setting sheet**, only for places that appear on several pages: the empty place from two or three viewpoints, so its layout can be matched without copying one view.
5. **Continuity notes:** start `continuity.md` as [`CRITIQUE.md`](./CRITIQUE.md) describes: each main character's fixed points, one line for every other person, the layout of every place seen more than once, and any rule that holds for everyone.

A rejected design is replaced, not kept beside the new one. Say so.

Once the user approves the look, record it under `approvals` in `book.json`. Do the same for the picture plan in step 4.

## 4. Storyboard ✋

Plan the pictures of the whole short book, or of the next chapter, before drawing any of them. Start from each page's `sees` line, which says what changes visibly. Fill in the storyboard fields of every picture page in `book.json` (text-only pages have none), then run:

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" check <book-folder>/book.json
```

Fix every look-alike it reports: find another picture, or mark the page as a planned return and say what has changed. A clean check is necessary, not sufficient. Read the list of picture ideas and ask whether a reader would be curious to swipe on.

Add to `continuity.md` each prop's state on every page where it appears, who is where on each page, the stages of anything that changes gradually, and the planned returns.

Show the user a table: page, caption, picture in one line, layout, and "returns on purpose: *what changed*" where it applies. Mark the pages that leave the literal scene. If a cheap rough sketch of the pages is possible, show that too.

**Comic pages:** storyboard each page as a whole, following "Comic Panels" in `PICTURES.md`: the grid, each panel's fields and device, and where each balloon sits. `check` names the shape to draw each panel. Show the table by page and panel, with the lines each panel carries.

## 5. Draw ✋

1. **Cover first.** It sets palette and title lettering. Put the exact title in the prompt and read the result letter by letter.
2. **Then pages, in batches of 10 to 14 pictures at most** (a comic page is several pictures), using the prompt recipe in `PICTURES.md`. Save each try as a new file (`p07-v1.png`, `p07-v2.png`) and point `image` in `book.json` at the current one.
3. **Critique each picture** with the four steps in [`CRITIQUE.md`](./CRITIQUE.md): describe what is there, then check for conflicts inside the picture, against the pages beside it, and against the page's words. For a comic panel, then set each balloon's `tail` to the speaker's head.
4. **Run the style check** from `STYLES.md` on the first pictures of the book, before drawing more. Tell the user the result.
5. **Check all pages together.** Look at the sheet at phone size, earlier chapters included:
   ```bash
   python3 "<SKILL_DIR>/scripts/build_book.py" sheet <book-folder>/book.json -o <book-folder>/sheet.png
   ```
   If two pages look alike at a glance, redraw one with a different idea, even if both are good. Then read the sheet in order for the opposite fault: a character, prop, or place that should have stayed the same and did not. On comic pages, no balloon may cover a face or the point of its panel.
6. **Fix by editing first**, as "Editing a Picture" in `PICTURES.md` describes. Redraw only if the edit fails.
7. **Show the batch** with the sheet, one line per page, and your honest notes, including every critique step that still fails. Mark pages `approved` only when the user approves them.
8. **When the user names a fault**, run `pages` if they gave a page number, since the number in the file is not the id. Then sweep for the same kind of fault, and show every page fixed in one round.

Return to step 4 for the next chapter.

## 6. Build

First do the "Before Release" pass in [`CRITIQUE.md`](./CRITIQUE.md).

```bash
python3 "<SKILL_DIR>/scripts/build_book.py" build <book-folder>/book.json --format pdf -o <book-folder>/out
```

It refuses missing or unapproved pages, and captions that do not fit or contain characters the font lacks. Act on its notes about cropped, soft, or busy pictures until none are left, or tell the user which stay and why. Then **open the result and look at every page**: right order, right captions, nothing important cropped.

Deliver the file itself in the same message, with its page count. Offer to redo any single page, or to add another format. Both reuse the existing pictures.

## Change the Story Later

The story can change at any time, even after pages are drawn.

1. Edit `story.md`, with the same checks as in step 2, and get the user's approval of the new text ✋.
2. Run `sync`. It lists the pages added, changed, and removed, and sends changed pages back for another look.
3. Look at each changed page with its new words, and update `continuity.md`. **Redraw only where the picture no longer fits**; a changed line often needs no new picture. Storyboard and draw the added pages, and run `check` again.
4. Tell the user which pages were redrawn, which kept their picture, and why. Then build again.

## Refresh a Finished Book

1. **See it whole.** Turn the pages into images and make a sheet with `sheet --images`. Group the look-alikes and show the user the groups with counts.
2. **Find the cause.** Copy the captions out exactly, straight into `book.json`: a refreshed book has no `story.md` unless the user also wants to rework the story. Usually the words are fine and the picture kept showing *where the character is* instead of *what the line means*.
3. **Choose what returns.** Keep the few pages where the repeated picture earns its place. Storyboard new ideas for the rest and get approval ✋.
4. **Agree how much to redo.** If captions were drawn into the old art, the new pages will not match. Offer: remove the old captions with image edits and typeset the whole book (recommended), or redraw everything. Pages that are not 9:16 can use the `panel` layout or be extended by an image edit.
5. Continue from step 5.
