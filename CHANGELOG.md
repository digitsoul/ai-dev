# Changelog

Why each skill rule exists. `/lessons-learned improve-skills` adds one line per skill change, with the evidence that motivated it.

## 1.18.0
- `gemini-picturebook`: the book is now saved as a Google Doc with the pictures embedded and as a phone-shaped PDF, both built from one page list and both opened and checked after saving. A picture's shape now follows where the style puts the words: 4:5 for words under the picture, 9:16 for words over it or inside it. A new `pdf` command rebuilds the PDF from the Doc, which is the master. Evidence: the first real run (an 8-page pilot) saved `05-book` as Markdown with notes where the pictures belonged, because the skill said "one Google Doc" without saying how to build it and never checked the saved file. The fix in that chat built a `.docx` with embedded pictures and uploaded it, which is the method now written into the skill, and it left a second copy beside the first, hence the replace rule. The user also asked for a PDF for reading on a phone. The PDF build and the 4:5 shape have not been run yet.

## 1.17.1
- `gemini-picturebook`: the skill now works from one fixed Drive folder, `AI/PictureBook`, which holds `seeds.md`, `picturebook-rules/`, and a `generated/` folder where each story gets its own folder. `next` alone starts a run; a seeds file or folder named in the message wins for that run only. It finds files by path and stops if the folder or a rule file is missing. Reason: user request, so a run no longer needs the seeds file and target folder pointed out each time. Not yet run in the Gemini app, so whether it resolves a folder by path is unverified.

## 1.17.0
- `picturebook-studio`: a book can now read right to left, and manga does by default. A new `reads` setting in `story.md` makes the build script place the first panel of each row on the right, start unplaced balloons at the top right, and mark an EPUB's page turn as right to left; the guides reverse the eye path to match. The manga style gained three line variants (soft for shoujo and slice-of-life, bold for shounen, heavy for seinen) in place of one bold line, with soft as the default for quiet stories. Evidence: the user's daughter, who reads manga, pointed out that it reads right to left and has soft line art. The first is true of Japanese manga and most translations; the second is true of some genres, and the old style block described only the bold action look. The page order in a PDF is unchanged, since a phone reader swipes forward either way. Three new tests cover the layout, the EPUB, and a wrong value. The `gemini-picturebook` manga sheet has the same two changes. Neither has been tried on generated art yet.

## 1.16.0
- `picturebook-studio`: added a picture critique (`CRITIQUE.md`) and continuity notes (`continuity.md` in the book folder). Each picture is now described in writing before it is judged, then checked for conflicts inside the picture, against the pages beside it, and against the page's words. The notes record every minor character and place, each prop's state per page, gradual changes, and planned returns before drawing starts. Evidence: the skill's only per-picture check was one line, and its sheet check looks for pages that are too alike, not for things that should have stayed the same. Six of the user's finished books, read page by page, showed the errors the new table lists: props changing, a used-up thing coming back, a minor character drawn as six different people, a place rebuilt, a gradual fade stepping backward, and a repeated picture that did not match. Instructions only; the build script is unchanged, and the critique has not been tried on generated art yet.

## 1.15.0
- Added `gemini-picturebook`: a skill for the Gemini app that makes a picture book from one seed in a Google Drive file and records why each candidate won. The fixed steps are in `SKILL.md`; the taste rubric, example notes, page-plan and style rules, picture checklist, and five style sheets are plain files meant to live in Drive, so they can be revised from each book's `feedback-log.md` without editing the skill. Reason: user request to automate story and picture work in the Gemini app with as few interruptions as possible, agreed in a `/brainstorm` session. Evidence for the rules: six of the user's finished books were read page by page. The three gates and the scored criteria quote lines from them, and the picture checklist lists the errors found in them (quoted signs drawn blank, props and minor characters changing, repeated pictures that do not match). Gems were replaced by skills in the Gemini app in December 2026, so it is written as a skill. Nothing has been run in the Gemini app yet: saving into a named Drive folder, the daily picture allowance, and holding one character steady for 16 pages in one chat are all unverified, and `SETUP.md` makes the first run an 8-page pilot to test them.

## 1.14.0
- `picturebook-studio`: all 14 menu styles now have a full five-part definition in `styles/`, where only manga had one. Each file gives the rendering block, a character-design block, camera habits, devices matched to feelings, a never-list with the words to write instead, a style sheet, and a style check. Evidence: the user asked for the same depth for every style after the one-line manga block had produced a Western cartoon in black and white. The definitions draw on web research into each style's documented traits (cel shading, pre-separated spot-color printing, pixel-art grid and palette rules, ink wash brushwork) and on general illustration practice. For the five styles that are media and not schools (watercolor, gouache, crayon, ink and wash, oil), the character design is this skill's chosen default with named variants. None of the 14 has been tested on generated art yet.

## 1.13.0
- `picturebook-studio`: added a third form, comic, with several panels per page and speech balloons. Pages are written in `story.md` as panel scripts; each panel is its own picture; the build script arranges the panels and draws speech and thought balloons, narration boxes, and sound effects, so the words are always spelled as written. The form must be known before the pages are split, so the look is asked at the start, and a story can be moved to another form from its full text. Evidence: a book made in the manga style came out as one picture per page with a caption underneath, which the user said does not read as manga; the skill had ruled panels and balloons out. Checked with a comic script built on placeholder panels, not with generated art.
- `picturebook-studio`: a style is now defined in five parts (rendering, character design, camera, signature devices, and what it never contains), with a style sheet sent with every picture and a style check after the first pictures. Manga is written out in full in `styles/manga.md`; the other 13 styles keep a rendering line that the skill expands. Evidence: the same book followed the one-line manga block (black ink, dot shading) and still looked like a Western cartoon in black and white, because nothing described manga character design or its ways of showing feeling. The manga definition has not been tested on generated art yet.

## 1.12.0
- `picturebook-studio`: the story step is now a staged method built with the user: the real moment behind the idea, an under-story (question, want, need, cost, returning image) with premise options, an outline with page and picture counts, one chapter at a time with depth and craft checks, then pages. It asks for one of three reader levels (kids, teen, adult) and one of two forms (picture book, or illustrated story with every word printed and text-only pages). Reason: user feedback that the stories were too simple and shallow, and that asking only about children's ages left out teen and adult readers. A split into a story skill and a drawing skill was considered and rejected, because the story step has to stay aware of the pictures and the split added a handoff for little gain. The method has not been tried on a real story yet.
- `picturebook-studio`: the words live in `story.md`, and the new `sync` command copies them into `book.json` and lists the pages added, changed, and removed. A changed page that was approved needs another look before the book builds, so the story can be revised after pages are drawn and only those pages are redrawn. Reason: user request to keep the story on file for revising; the text used to be locked after approval.
- `picturebook-studio`: the build script gained a text-only page layout (137 words of sample prose fit at the default size), checks for the two forms, automatic choice of an installed font when the bundled one lacks the book's language, and tests that run in CI. Reason: user request not to be asked for a font file. Checked with sample stories in English and Chinese using placeholder pictures, not with generated art.

## 1.11.0
- `auto-deliver`: deploys to production only when the milestone in `PLAN.md` says so and names the target; otherwise it reports the milestone as ready to deploy. `plan-project` records that statement under `Expected output` and lists such milestones at its approval gate. Reason: user request, after the 1.10.0 review found that the skill never said whether a run may deploy without asking.

## 1.10.0
The source project is private, so the evidence is described without names or links.
- `auto-deliver`, `implement-tasks`: before a production deploy, commit the run log and push the tested commit, then deploy exactly that commit. Evidence: a run replaced a production Worker about 15 minutes before its code reached the remote, and the worker process restarted in between. Nothing was lost. Applied as an approved exception to the two-milestone rule (one entry, severity major).
- `implement-tasks`, `auto-deliver`: small tasks that change together may share one commit tagged with all of them, and the tag is checked before progress is recorded. Evidence: two milestones each landed in one untagged commit, so a search by task tag found nothing and a resume could not tell what was done. An earlier run also shared a commit between tasks (see 1.5.0).

## 1.9.0
- Added `colab-operator`: adapted from the local Antigravity skill into a portable skill for Claude Code and Antigravity remote covering Google Colab operations via the `colab` CLI (`google-colab-cli`) — local OS-keyring OAuth and headless `--auth=adc` auth, CPU/GPU/TPU session lifecycle, script execution and one-shot `run` jobs, Drive file-sync workarounds, notebook export, and a `Harness Notes` mapping table. Reason: user request, so the skill is tracked on GitHub and shared across agents.

## 1.8.0
- `picturebook-studio`: added `STYLES.md`, a menu of 14 named art styles the user can pick from, mix, or replace with their own, each with a starting style block and known pitfalls. Reason: user request; the skill asked for an art style but offered no names to choose from. The style blocks have not been tested on generated art yet.

## 1.7.0
- Added `picturebook-studio`, a rework of the user's own picture book skill. Evidence: in a finished 55-page book, 16 pages showed the same character beside the same window, captions drawn into the art shrank to about 10 points on a phone, and one page had stray digits in the picture. So it storyboards the whole book and checks it for look-alikes before drawing, plans which pictures return and what changes, keeps only the style identical between prompts, and typesets captions with a bundled offline script. The picture rules have not been tested on newly generated art yet.

## 1.6.0
- Added `brainstorm`: combines Matt Pocock's `grilling` and superpowers' `brainstorming` into one interview for software and non-software ideas. It shows visuals in the chat without a server, hunts for problems with per-domain checklists, and ends in a confirmed brief. Reason: user request.
- `brainstorm`: refined after one trial session, before release. It challenges a streak of "yes" answers, checks visuals against decisions and facts before recommending, compares approaches inside the rounds, and runs the problem hunt alongside the last questions. Evidence: the user accepted all 12 recommendations unchallenged, a storyboard contradicted a recommendation in the same message, and a wrong page count was accepted before it was corrected.
- `plan-project`: removed the vendored `GRILLING.md`. The interview now runs through `/brainstorm`, with a short inline fallback when it is not installed. An installed `grill-me`/`grilling` skill is no longer preferred.

## 1.5.0
Each change below comes from a single feedback entry, applied as an approved exception to the two-milestone rule. The source projects are private, so the evidence is described without names or links.
- `implement-tasks`, `implement-task`: after fixing a review finding, search the codebase for the same pattern. Evidence: a review fixed a double-click-confirms-delete flaw in one screen, but two other screens shipped with the same flaw and were fixed later.
- `plan-tasks`, `implement-tasks`, `implement-task`, `lessons-learned`, `project-status`: standalone task files use the tag `(<slug>/T<NN>)` and the note `docs/lessons/<slug>.md`, and `/lessons-learned` accepts a task file path. Evidence: a standalone run had no `M<N>`, so its commit tag and note name were invented.
- `auto-deliver`: says when a PR is still needed because the base is not the default branch. Evidence: a run "delivered" three milestones to a session branch, and they reached `main` only through a later PR.
- `implement-tasks`, `auto-deliver`, `project-status`: allow a combined commit tag when tasks share hunks. Evidence: in the same run, two tasks edited the same lines of two files and shared one commit.

## 1.4.0
- Added `auto-deliver`: runs `/plan-tasks` → `/implement-tasks` for milestones or tasks back to back without pausing. The agent answers each gate through a two-pass decision protocol, and the decisions are logged to a committed audit file. By default (`--ship merge`), each milestone is fully tested, committed, merged into the base branch locally with `--no-ff`, and pushed, with no PR or CI wait, so the next milestone starts from it. Hard stops (red tests, `BLOCKED` security verdict, missing manual prerequisites, a refused push) halt only the affected milestone.
- `implement-tasks`: new ship option "Merge to base & push (no PR/CI)".
- `plan-tasks`, `implement-tasks`, `implement-task`, `project-context`, `security-check`: say how their gates behave under `/auto-deliver`. Invoked directly, they still stop at every gate.

## 1.3.0
- Added `security-check`: layered security review (scanners → reviewer → milestone security considerations) that blocks shipping on unaccepted critical/high findings.
- Added `lessons-learned`: evidence-based lessons after each milestone, with `improve-skills` mode for updating these skills from repeated feedback.
- `implement-tasks` records a friction summary in the `PLAN.md` delivery record.

## 1.2.0
- Added `project-context` and `project-status`; grilling interview, backlog, walking-skeleton checklist and verification contract in `plan-project`; resumable runs with task-tagged commits; reviewer order with the spec check always kept; `codebase-design` audit mode.

## 1.1.0
- Made all skills portable across Claude Code and Antigravity (harness notes, `<scratch_dir>`, per-harness tool mappings); added `scripts/validate-skills.mjs` and CI.

## 1.0.0
- Initial 12 skills packaged as a Claude Code plugin marketplace.
