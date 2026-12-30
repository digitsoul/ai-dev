# Story Mode and Draw Mode

Story mode plans the whole book and draws nothing. Draw mode takes that plan and makes the book. Between them, everything travels in one **book folder**, so nothing may depend on the chat. Step numbers refer to [`SKILL.md`](./SKILL.md).

## Story Mode

No picture is made, so it needs no image tool and no API key. Do not ask for one, and skip the two-page test and the question about file formats.

1. **Story ✋:** do steps 1 and 2 as written, with every stop. Ask about the look in step 1 as usual, since it can set the form.
2. **Look, in words ✋:** this replaces step 3. Write, then show:
   - **The style definition**, all five parts, from [`STYLES.md`](./STYLES.md). If the user is unsure, describe one scene from the story in two or three styles. Say that the style can still change until drawing starts.
   - **Every main character**, by the style's character rules, in enough detail to draw without asking again: age, build, face, hair, clothes, colors, props, how they move, and the fixed points.
   - **`continuity.md`**, as [`CRITIQUE.md`](./CRITIQUE.md) describes.
3. **Picture plan ✋:** do step 4 for every chapter and the cover, until `check` reports nothing and the user approves the table. Show a long book one chapter at a time.
4. **[Hand over the book folder](#hand-over-the-book-folder)**, then stop. Do not start drawing unasked.

If the user wants to stop earlier, hand over what exists and say what is not planned yet.

## Hand Over the Book Folder

First make sure the files hold every decision:

| File | Holds |
| :--- | :--- |
| `story.md` | All words, under-story, taste, tone, reader, form |
| `book.json` | Style name, style block, character rules, chapter colors, picture plan, and `approvals` (see [`TOOLS.md`](./TOOLS.md)) |
| `continuity.md` | Character looks, places, props, rules, and the full style definition when it is a mix or the user's own |
| `references/` | Pictures the user gave, each with a line in `continuity.md` saying what it is for |

Then run `sync` and `check` once more, and pack the folder from the folder above it:

```bash
python3 -m zipfile -c the-chair.zip the-chair/
python3 -m zipfile -l the-chair.zip
```

Read the list to confirm that everything is inside. Give the user **each of the three files and the zip**, and tell them:

- **To draw later, upload only the zip** and ask to draw it. If an app does not accept a zip, upload the files separately.
- **After editing a file, upload it together with the zip.** The separate file is used.
- **Download now** if this workspace is temporary.
- Which of their own pictures are inside, if any.

The same steps save a book that is partly drawn: the zip then holds `sheets/` and `art/` too.

## Draw Mode

1. **Open it.** Accept a folder, a zip, or separate files. Unpack a zip into a new folder, never over an existing one. If this workspace already has the same book, ask which one is current. A file uploaded beside the zip replaces the copy from the zip.
2. **Check it.** Run `sync`, then `check`. Pages that `sync` reports as added or changed need their plan looked at again, even in an approved plan. Then fill the gaps:

   | Missing | Do |
   | :--- | :--- |
   | `continuity.md` | Rebuild it from the story and the picture plan, and have the user check it ✋ |
   | `book.json` | `sync` recreates the pages. Then do steps 2 and 3 of [Story Mode](#story-mode) |
   | `story.md` | Ask for it. Without it, draw from `book.json`, and say that the words cannot be revised |
   | Chapters or pages | Finish the story first, with step 2 of `SKILL.md` |
   | An approval | Show that part and get it approved ✋ |

3. **Confirm in one message ✋:** what the book is (title, reader, form, taste, tone, style, pages, pictures), what was missing or changed, and only the questions still open, each with a recommended answer: keep the style, the file format, and how the pictures will be made. Do not reopen the story or an approved plan. If `story.md` names a taste, read it as [`TASTE.md`](./TASTE.md) says, since it also guides the pictures.
4. **Draw the sheets ✋:** run the two-page test if this environment is new to the book. Then draw the character sheet, the style sheet, and the setting sheets as step 3 describes, from the saved descriptions. Where an approved sheet differs from the words, correct the words in `continuity.md`.
5. **Draw and build:** steps 5 and 6. Where step 5 returns to step 4 for the next chapter, go straight on to drawing it once the user agrees, since its plan is approved. If a planned picture does not work when drawn, propose another and update the plan.

**A partly drawn book** continues where it stopped. Keep every approved page and sheet, show pages marked `drawn` for approval, and go on with the `planned` ones.

### Changing the Style First

| Change | Do |
| :--- | :--- |
| To another style in the same form | Rewrite the style definition and character looks. Recheck devices, shots, and chapter colors in the picture plan. Get both approved again ✋ |
| Between captioned pages and a comic | The pages are split again and the picture plan is redone. Say so first, then follow "Changing the Form" in [`STORY.md`](./STORY.md) |
| After pictures exist | Every finished picture must be repainted. Give the number first |
