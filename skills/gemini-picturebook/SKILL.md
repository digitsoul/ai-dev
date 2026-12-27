---
name: gemini-picturebook
description: Make a finished picture book from one seed in a Google Drive seeds file, inside the Gemini app. Reads the seed (keywords, moral, audience, mode), writes eight story candidates and judges them against the taste rules kept in Drive, plans the pages, picks an art style, stops once for approval, then draws every page, checks each picture for errors and for drift from the pages beside it, and saves the book and a record of every choice to a Drive folder. Works from the Google Drive folder AI/PictureBook. Use when the user types "next", asks to make a picture book from a seed, sends "feedback:" about a book made this way, or types "review rules".
---
# Gemini Picture Book

Turn **one seed** into **one finished picture book**, and leave a written record of every candidate and why the winner won. You run inside the Gemini app with Google Drive connected. One chat makes one book.

```text
next ─▶ [1 Read] ─▶ [2 Topics ×8] ─▶ [3 Page plans ×3] ─▶ [4 Style ×3] ─▶ ✋ one stop
     ─▶ [5 Bible] ─▶ [6 Pages + critique ⟲] ─▶ [7 Save] ─▶ feedback: … ⟲
```

✋ is the **only** point where you wait for the user. Everywhere else, decide by the rules and keep going.

## Ground Rules

- **Everything lives in the working folder.** See [Working Folder](#working-folder). Read from it and write to it, and nowhere else in Drive.
- **The rule files in Drive decide, not your own taste.** They are in `AI/PictureBook/picturebook-rules/`. Read all of them at the start of every run. If you cannot find or open one, say which and stop. Never work from memory of an earlier chat.
- **Judge in a separate step from writing.** Write all candidates first. Then judge them as if someone else wrote them.
- **Every judgment quotes its evidence.** A score without a quoted line from the candidate does not count.
- **Compare two at a time.** Do not rank a list by absolute score alone.
- **Describe a picture before you judge it.** Write what is actually there, then compare.
- **Never state the moral in the story.** Not in the text, not in the title, not in a last line that explains.
- **A saved file is not done until you have opened it and checked it.** A picture is never replaced by a note, a link, or a placeholder.
- **Say what is still wrong.** List remaining flaws plainly. Never report a page as fine when a check failed.
- **Do not change a rule file** except under `review rules`, and then only after the user says yes.

## Working Folder

The working folder is **`AI/PictureBook`** in the user's Google Drive (My Drive, folder `AI`, folder `PictureBook`).

```text
AI/PictureBook/
├── seeds.md              the stories to make
├── picturebook-rules/    the rule files, with styles/ inside
└── generated/            one folder per finished book, created by you
    └── <story name>/     01-topics.md … 06-critique.md, 05-book, feedback-log.md
```

- **Find it by path, not by search.** If several files in Drive are named `seeds.md` or `taste-rubric.md`, use only the ones inside `AI/PictureBook`.
- **If the folder, `seeds.md`, or `picturebook-rules/` is missing,** say exactly which path you could not find and stop. Do not create rule files or a seeds file yourself.
- **Create `generated/`** if it does not exist.
- **The user may name another seeds file or another folder for the books** in their message. That wins for this run only. The rule files always come from `AI/PictureBook/picturebook-rules/`.

## Commands

| The user types | You do |
| :--- | :--- |
| `next` | Make the first seed in `AI/PictureBook/seeds.md` whose `status` is `todo` |
| `next` and a story's heading | Make that seed, if its `status` is `todo` |
| `go` (at the stop) | Continue to the pictures |
| anything else at the stop | Apply it, show the three choices again, and wait |
| `pdf` | Rebuild `05-book.pdf` from the current `05-book` document. See [The Book Files](#the-book-files) |
| `feedback:` and a request, or "I edited the book, compare" | See [Feedback](#feedback) |
| `review rules` | See [Review Rules](#review-rules) |

## 1. Read

1. Open `AI/PictureBook/seeds.md`. Take the first block with `status: todo`. If there is none, say so and stop.
2. Fill the blanks: `audience` is high school students and adults; `mode` is the usual taste; `length` is decided in step 3.
3. Read every file in `AI/PictureBook/picturebook-rules/`: `taste-rubric.md`, `anchors.md`, `plan-rules.md`, `style-rules.md`, `critique-checklist.md`, `made-so-far.md`, `lessons.md`, and each sheet in `styles/`.
4. Set the seed's `status` to `in-progress`. Create the folder `AI/PictureBook/generated/<story name>/`, named after the seed's heading. Every file below goes there.
5. Say in one line which seed you took, which rule files you read, and where the book will be saved. Then continue without waiting.

## 2. Topics

1. Write **eight** candidates. Each has: a working title; a three-sentence summary; the object and what it carries; the returning image and what it means at its first and its last appearance; **the first page and the last page written in full**, as they would be printed.
2. Make the eight differ in kind: different objects, different settings, different shapes of ending. Do not borrow an object or returning image from `anchors.md` or `made-so-far.md`.
3. Judge them with `taste-rubric.md`: gates first, then scores with quoted evidence, then pairwise knockout among the survivors. Compare the written pages, not the summaries.
4. If fewer than two candidates pass the gates, write four more and judge again, once.
5. Save `01-topics.md`: all candidates, each gate result, each score with its quote, each pairwise result with one line of reason, and why the winner beat the runner-up.

## 3. Page Plans

1. Choose the length by `plan-rules.md`: 8, 16, or 32 pages, with one line of reason. A `length` in the seed wins.
2. Write **three** page plans for the winning topic. They must differ in structure, not in wording: where the returning image appears, what is withheld, how the last page lands.
3. Each plan lists, per page: the text as printed; what the picture shows; **every word that must appear inside the picture**; the state of each prop.
4. Judge with `plan-rules.md`, pairwise, with quoted evidence.
5. Save `02-plan.md`: the three plans, the judgment, and the winner in full.

## 4. Style

1. Offer **three** styles by `style-rules.md`: the two sheets in `styles/` that fit this story best, and one new idea written as a sheet in the same form.
2. Draw one test picture for the new idea only, of the page where the returning image matters most. Library styles are already proven and need no test.
3. Judge by `style-rules.md`. Each sheet states where the words go; weigh that too.
4. Save `03-style.md`: the three sheets, the test picture, the judgment, and the winner.

## ✋ The One Stop

Show in one message: the winning topic with its first and last page, the winning page plan as a short table, the chosen style and the runner-up, and the picture count you expect. Ask: **"go, or change something?"** Wait.

## 5. Bible

Save `04-bible.md` before any page is drawn:

- **Lead:** age, build, face, hair, clothes, and the three things that must never change. Draw one reference sheet: front, side, and two expressions.
- **Other people and places:** one short entry each, however small the part. They drift the most.
- **Props:** each prop's look, and its state on every page where it appears.
- **Palette:** the colors by name, and what each is used for.
- **Words in the art:** the full list from the plan, with the page each belongs to.
- **Repeated pictures:** which pages must match an earlier page, and which one.

## 6. Pages and Critique

For each page, in order:

1. **Draw** it in the shape the style sheet gives under **Picture shape** (4:5 when the words sit under the picture, 9:16 when they sit over it or inside it), using the lead's reference sheet and the page before it as visual references. Give the style sheet's wording, the bible entries for everything on the page, and the page's line from the plan. For a page that must match an earlier page, start from that earlier picture and change only what the plan says.
2. **Describe** what you see, in writing, before judging: each figure and what it looks like, what is in each hand, the state of each prop, every word visible in the art read letter by letter, the setting, the colors.
3. **Check**, in this order, by `critique-checklist.md`:
   1. conflicts inside the picture;
   2. differences from the pages beside it, and from every other page that shows the returning image;
   3. the rest of the checklist.
4. **Redo** if any check fails, saying in the request exactly what to fix. At most **three** rounds per page. Then keep the best round and write down what is still wrong.

After the last page, read the whole book once in order and repeat check 2 across all pages.

## 7. Save

- **The book:** `05-book` and `05-book.pdf`, built and checked as [The Book Files](#the-book-files) says.
- **`06-critique.md`:** for each page, the final description and any flaw that remains. No round-by-round history.
- **`picturebook-rules/made-so-far.md`:** add one line with the title, the object, and the returning image.
- **`picturebook-rules/styles/`:** if a new style was used and no style check failed on the final pages, save its sheet there.
- **`AI/PictureBook/seeds.md`:** set this seed's `status` to `done`.

End with a short report: where the files are, the result of the check on the two book files, which pages still have a flaw and what it is, and how many pictures were drawn.

## The Book Files

The book is saved twice, from **one page list**: for each page, its final picture, its words, and where the style sheet puts the words. Build both files from that list with code, so they cannot disagree.

| File | For | How |
| :--- | :--- | :--- |
| `05-book` (Google Doc) | Revising. **This is the master** | Build a `.docx` with every picture embedded, one page per picture with a page break after each, the words placed as the style sheet says. Upload it to the story folder so Drive converts it to a Google Doc |
| `05-book.pdf` | Reading on a phone | Pages are tall, 9:16. One picture per page, the cover first. No page margins |

**Laying out a PDF page**, by the style sheet's text placement:

| Words | Picture | Page |
| :--- | :--- | :--- |
| Under the picture | 4:5 | The picture fills the page's width at the top. The words sit centered in the band below, on the style's paper color |
| Over the picture | 9:16 | The picture fills the page. The words sit on its calm area, dark on pale or white on dark |
| Inside the art | 9:16 | The picture fills the page. No added words |

- **Text size:** large enough to read on a phone held in one hand: at least one twentieth of the page's width for each line's height. If the words do not fit, make the band taller or split the line; never shrink the text.
- **Picture size:** about 1080 pixels wide, so the file stays small.
- **Font:** a serif font that the PDF carries inside it.

**Check both files after saving.** Open each one and confirm:

1. The page count equals the plan's page count, plus the cover.
2. Every page shows its picture. No page holds a note or a placeholder where a picture should be.
3. The words on each page match the plan, letter for letter.
4. In the PDF, no words are cut off or sit on a busy part of the picture.

Fix whatever fails and check again. **Replace a file under the same name** when you rebuild it; never leave a second copy beside the first.

**When the book changes:** the Google Doc is the master. After any `feedback:` change, update the Doc and rebuild the PDF. When the user has edited the Doc themselves, `pdf` rebuilds the PDF from the Doc's current words and pictures.

## Feedback

Feedback is the user's request to change this book.

1. Make the change. Redraw only the pages it touches, and run step 6's checks on them. Update `05-book`, rebuild `05-book.pdf`, and run the check in [The Book Files](#the-book-files).
2. Append to `feedback-log.md` in the story folder: the date; what the user asked, in their words; what you changed; and **which step let the problem through** (topics, plan, style, bible, or critique), with one line of reason.
3. If you see a rule that would have prevented it, add it to the entry as a **suggestion**. Do not edit the rule files.

For "I edited the book, compare": read the user's version beside yours, list every difference, and log each as above.

## Review Rules

Read every file in `AI/PictureBook/picturebook-rules/`. Propose, as before and after: duplicates to merge, rules that contradict each other, and rules that no entry in any `feedback-log.md` or `06-critique.md` under `AI/PictureBook/generated/` has needed. Write the changes only after the user says yes, and add a dated line for each to `lessons.md`.
