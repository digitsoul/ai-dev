# Setup, First Run, and Improving It

For the person using the skill. The Gemini app does not need this file.

## What Is Here

| File | Where it goes | What it is |
| :--- | :--- | :--- |
| [`SKILL.md`](./SKILL.md) | The Gemini app, as a skill | The fixed steps and commands |
| [`drive/seeds.md`](./drive/seeds.md) | Google Drive, `AI/PictureBook/seeds.md` | Your list of stories to make |
| `drive/picturebook-rules/` | Google Drive, `AI/PictureBook/picturebook-rules/` | Everything that should improve over time |

The rule files are [`taste-rubric.md`](./drive/picturebook-rules/taste-rubric.md), [`anchors.md`](./drive/picturebook-rules/anchors.md), [`plan-rules.md`](./drive/picturebook-rules/plan-rules.md), [`style-rules.md`](./drive/picturebook-rules/style-rules.md), [`critique-checklist.md`](./drive/picturebook-rules/critique-checklist.md), [`made-so-far.md`](./drive/picturebook-rules/made-so-far.md), [`lessons.md`](./drive/picturebook-rules/lessons.md), and five sheets in `styles/`.

## Set Up Once

1. **Drive:** put `seeds.md` and the `picturebook-rules` folder, with its `styles` folder inside, into **`AI/PictureBook`** in My Drive. The skill reads only from there. It creates `AI/PictureBook/generated/` itself and saves each book in a folder inside it.

   ```text
   AI/PictureBook/
   ├── seeds.md
   ├── picturebook-rules/   (taste-rubric.md, anchors.md, …, styles/)
   └── generated/           (created by the skill)
   ```
2. **Gemini app:** on gemini.google.com open **Customize**, then **Skills**, then **Create**, then **Create manually**. If Customize is missing, look under **More**.
   - **Name:** `gemini-picturebook`
   - **Description:** the `description` line at the top of `SKILL.md`
   - **Instructions:** everything in `SKILL.md` below the second `---`
3. **Check that Google Drive is connected** to the Gemini app.

The menu names come from guides written in December 2026 and may differ on your account. Google's page on the change from Gems to skills is the place to confirm: <https://support.google.com/gemini/answer/18560919>.

## First Run: the 8-Page Pilot

The first run of a new setup exists to find where it breaks. One 8-page pilot has been run and mostly worked; run another after any larger change to the skill.

1. Edit the `pilot-umbrella` block in `seeds.md`: your own keywords and moral, `length: 8`.
2. Open a **new chat**. Type `/` and pick the skill (some accounts use `@`).
3. Send: `next`. It reads `AI/PictureBook/seeds.md` and saves to `AI/PictureBook/generated/`. To use another seeds file or folder once, name it in the same message.
4. At the one stop, read the topic, the plan, and the style. Reply `go`, or say what to change.
5. When it finishes, check these and note the answers:

| Question | What to do if the answer is no |
| :--- | :--- |
| Did it find `AI/PictureBook` and say which seed and rule files it read? | Bring the chat here |
| Did the files land in `AI/PictureBook/generated/<story name>/`? | Move them by hand for now, and say so here |
| Are the pictures inside `05-book`, and is there a `05-book.pdf` that reads well on your phone? | Write `feedback:` in the same chat, then bring the log here |
| Is there only one `05-book` and one `05-book.pdf`? | Same |
| Did the lead stay the same on all 8 pages? | Note which pages; this decides whether 16 pages in one chat is realistic |
| Did it stop only once? | Note where else it stopped |
| How many pictures did it draw, and did it hit a daily limit? | Note the number |
| Does `06-critique.md` list real flaws, or say everything is fine? | Compare with what you see |

## Each Book After That

A **new chat per book**: pick the skill and send `next`. To change a finished book, stay in its chat and write `feedback:` followed by what you want, or edit the document yourself and write "I edited the book, compare".

Each book is saved twice: `05-book`, a Google Doc for revising, and `05-book.pdf`, with phone-shaped pages for reading. The Doc is the master. After you edit it yourself, write `pdf` to rebuild the PDF from it.

## Improving It

The skill never rewrites its own rules. Improvement happens in three steps:

1. **Every change you ask for is recorded** in `feedback-log.md` in that book's folder: what you asked, what changed, and which step let the problem through.
2. **Bring the record back.** Export the chat, or download `feedback-log.md` and `06-critique.md`, and give them to Claude with this repository.
3. **The rule files are revised here**, each change gets a dated line in `lessons.md`, and you upload the changed files to Drive.

After about three books, look for these in the logs:

- **The same kind of feedback twice.** It becomes a rule in the file for the step that let it through.
- **Books that feel alike.** Check `made-so-far.md`, and whether the winning candidates share a shape.
- **A gate that keeps removing candidates you would have liked.** The gate is wrong, not the candidates.

`review rules` in any chat makes the skill propose a tidy-up of the rule files: duplicates, contradictions, and rules nothing has needed. It writes only after you say yes.

## Known Limits

- **Shown by the first run:** the app found `AI/PictureBook`, ran the whole chain for an 8-page book, and saved into `generated/<story name>/`. It needed one correction, to put the pictures inside `05-book`.
- **Not verified:** the phone PDF and the 4:5 picture shape; how many pictures the app allows per day; that one chat can hold a lead steady for 16 pages.
- **One stop per book** is the minimum. Topic and style are where taste is hardest to write down.
- **A model checking its own pictures is lenient.** The describe-first rule reduces this and does not remove it. Read `06-critique.md` against the pages for the first few books.
