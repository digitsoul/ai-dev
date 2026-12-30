# ai-dev

Personal collection of portable AI engineering skills following the standard [`agentskills.io`](https://agentskills.io) `skills/<name>/SKILL.md` format—compatible with **Claude Code**, **Antigravity**, **Codex**, and **Cursor**.

## Core Delivery Workflow

```text
Idea / Discussion / Spec / Docs
  ├── (too raw?) /brainstorm (also offered by /plan-project) ──▶ confirmed brief: goal, decisions, approach, risks
  ├── (optional) /prototype                                ──▶ throwaway Logic sandbox or UI variants (never merged)
  ▼
/plan-project                    ──▶ docs/plans/<slug>/PLAN.md   (spec, milestones, backlog: single source of truth)
  ├── (new/unknown repo) /project-context init  ──▶ AGENTS.md, CLAUDE.md, docs/ARCHITECTURE.md, GLOSSARY, decisions
  ├── (manual prereqs)   /setup-wizard
  ▼  (one milestone at a time)
/plan-tasks <PLAN.md> [M#]       ──▶ docs/plans/<slug>/tasks/M<N>-tasks.md   (task DAG)
  ▼
/implement-tasks <M#-tasks.md>   ──▶ feat/<slug> branch + parallel worktrees (/implement-task per task)
                                     → spec + code + security review → full E2E → /project-context sync
                                     → PLAN.md marked done → single push → PR → CI → merge
                                     (or: merge into main locally → push main, no PR/CI)
  ▼
  (or, hands-off) /auto-deliver <M#… | M#/T## | all>  ──▶ /plan-tasks → /implement-tasks per milestone, no pauses;
                                     tested → committed → merged into main locally → pushed (no PR/CI);
                                     every gate answered by the agent + logged to docs/plans/<slug>/auto-runs/
  ▼
/lessons-learned M<N>            ──▶ evidence-based lessons → AGENTS.md / PLAN.md / skill feedback
  ▼
/project-status                  ──▶ where are we? drift, blockers, backlog → one next command
```

Supporting loops: `/security-check` before shipping (also run automatically by `/implement-tasks`), `/diagnosing-bugs` for hard bugs, `/codebase-design audit` for what to refactor next, `/confirm-diffs` when you want to approve every edit, and `/git-commit-and-push` / `/push-to-cloudflare` for shipping outside the milestone flow.

**Conventions shared by all skills**
- **Truth hierarchy**: code on `main` > `PLAN.md` > task files > scratch. Scratch (`.scratch/` in Claude Code, `<artifact_dir>/scratch` in Antigravity) is never committed.
- **Verification contract**: each project defines `check`, `e2e`, and `build` commands in `AGENTS.md`; every skill runs those instead of guessing.
- **Git is the progress record**: task commits are titled `<type>(M<N>/T<NN>): <summary>` (`<slug>` replaces `M<N>` for a standalone `docs/tasks/<slug>.md`), so interrupted runs resume from `git log` + the task file.
- **GitHub is for version control only**: no GitHub Issues. Bugs and ideas go into the plan's `Backlog` via chat.
- **Approval gates**: every skill that writes files or ships stops for your approval first, except under `/auto-deliver`, where the agent answers each gate itself through a two-pass decision protocol and logs every decision for audit.

## Hands-off Delivery (`/auto-deliver`)

Once `/plan-project` has written `PLAN.md`, `/auto-deliver` runs the rest of the flow without stopping for questions:

```text
/auto-deliver [PLAN.md] <M2 | M2..M4 | M3/T02,T05 | tasks-file | slug:M2 | all> [--ship merge|pr|local]
  for each milestone, in dependency order:
    /plan-tasks      (reused if an up-to-date task file exists)
    /implement-tasks (parallel tasks, TDD, spec + code + security review, context sync)
    full check / e2e / build + exit gate green → everything committed
    → merge --no-ff into main locally → push main  (no PR, no CI wait)
  → run report: delivered / stopped / skipped, decisions to review first, one next command
```

- **No questions.** Wherever a skill would stop for your approval, the agent decides itself in two passes: a first pick, then a second review against `PLAN.md`, the code, and project docs, with the best counter-argument and a check on whether the choice can be undone. It prefers what the plan says, then the skill's recommended option, then the smallest, most reversible change. The exception is a choice the plan left open that would be hard to undo: that is a hard stop.
- **Audit log.** Every decision (question, options, both passes, confidence, whether it can be undone) is written to `docs/plans/<slug>/auto-runs/<date>-<run-id>.md` and merged with the milestone. Decisions it was unsure about that can't be undone are listed under "Review first" in the run report.
- **Local tests are the release gate.** By default (`--ship merge`), nothing merges until the full verification contract and the milestone's exit gate pass and the security check isn't blocking. If `origin/main` moved, it rebases and retests before merging. It never force-pushes. If the push to `main` is refused, it pushes the milestone branch instead and stops. `--ship pr` opens a PR and watches CI without merging; `--ship local` merges locally without pushing.
- **Deploys only what the plan names.** A run deploys to production only if the milestone in `PLAN.md` says so and names the target. Otherwise it delivers the milestone and reports it as ready to deploy. Before any deploy, the run log and the tested commit are pushed first, so live code never exists only in a temporary workspace.
- **Hard stops, not questions.** An open decision that is hard to undo, tests still red after retries, a blocking security verdict (accepting risk stays your call), missing manual setup or secrets, unrelated uncommitted changes, or a refused push. The run stops that milestone and its dependents, logs what would unblock it, and continues with independent work. For an open decision, the report explains the problem, why it's hard to undo, the options with a recommendation, and what to do next.
- **Your own commands still ask.** When you run `/plan-tasks`, `/implement-tasks`, or `/implement-task` yourself, every approval gate stops as before. The automatic answers apply only inside an `/auto-deliver` run.

## Skills Catalog

### Planning & Design
| Skill | What it does | Typical use case |
| :--- | :--- | :--- |
| [`brainstorm`](./skills/brainstorm/SKILL.md) | Turns a rough idea, software or not, into a confirmed brief: finds the why, then runs rounds of up to about 4 questions with recommended answers, shows mockups or diagrams in the chat (no server), compares approaches, and hunts for problems until nothing new turns up. Writes no project files unless you ask. | *"I want to write a children's story about a lost robot"* or *"Grill me on this habit-tracker idea"* → `/brainstorm`. |
| [`plan-project`](./skills/plan-project/SKILL.md) | Turns a discussion, spec files, prototypes, or docs into `docs/plans/<slug>/PLAN.md`: spec, stack and architecture decisions, verification contract, vertical milestones (M1 = walking skeleton), and a backlog. Offers a `/brainstorm` interview when the idea is too raw, chooses the stack and architecture with you when they aren't settled, and stress-tests the whole proposal before drafting. Revise mode updates upcoming milestones and triages the backlog. | *"We've talked through a habit-tracker app. Write the build plan."* → `/plan-project`. Later: *"Add CSV export to the backlog"* or *"Re-plan M4 after what we learned"*. |
| [`prototype`](./skills/prototype/SKILL.md) | Builds throwaway prototypes that answer one design question: a Logic sandbox (state machine/reducer with edge-case walkthroughs) or 3–5 radically different UI variants behind a keyboard picker. `capture` copies the verdict into `PLAN.md`; `keep` promotes a variant into production code. | *"Not sure how the onboarding flow should feel"* → `/prototype onboarding step x4`, pick a variant, then `/prototype capture`. |
| [`plan-tasks`](./skills/plan-tasks/SKILL.md) | Breaks one milestone (or a standalone spec) into a dependency-ordered DAG of vertical-slice tasks with owned areas, blocking edges, parallel waves, and acceptance criteria, written to `docs/plans/<slug>/tasks/M<N>-tasks.md`. | *"M2 is next"* → `/plan-tasks docs/plans/habits/PLAN.md M2`, approve the task graph. |
| [`codebase-design`](./skills/codebase-design/SKILL.md) | Design discipline for deep modules, small interfaces, and clean testing seams. **Audit mode** finds and ranks refactoring candidates (shallow modules, leaky interfaces, churn/bug hotspots) and hands the chosen one to `/implement-task` or `/plan-tasks`. | *"The billing code keeps breaking—what should we refactor?"* → `/codebase-design audit src/billing`. |
| [`project-context`](./skills/project-context/SKILL.md) | `init` creates the repo's agent context: `AGENTS.md` (rules + verification contract), a `CLAUDE.md` pointer, `docs/ARCHITECTURE.md`, `docs/GLOSSARY.md`, `docs/decisions/`, and recommends skills and best-practice guidance for the stack. `sync` updates these after each milestone (run automatically by `/implement-tasks`). | Starting on an existing repo → `/project-context init`; after a big manual refactor → `/project-context sync`. |

### Implementation & Debugging
| Skill | What it does | Typical use case |
| :--- | :--- | :--- |
| [`implement-tasks`](./skills/implement-tasks/SKILL.md) | Delivers a whole task DAG on a `feat/<slug>` branch: runs independent tasks in parallel git worktrees via `/implement-task`, records progress in git, resumes interrupted runs, reviews (project → harness → fallback reviewer, plus a spec check), runs full E2E, syncs project context, marks the milestone done, then, after your OK, ships one of three ways: push, PR, wait for CI, merge; push and open a PR only; or merge into `main` locally and push `main` with no PR or CI. *Manual-only in Claude Code.* | `/implement-tasks docs/plans/habits/tasks/M2-tasks.md`. If the session dies, rerun the same command to resume. |
| [`auto-deliver`](./skills/auto-deliver/SKILL.md) | Hands-off delivery once `/plan-project` is done: takes one or more milestones or tasks (`M2`, `M2..M4`, `M3/T02`, `all`, `slug:M2`), orders them by dependency, and runs `/plan-tasks` → `/implement-tasks` for each without pausing. Each milestone is fully tested, committed, merged into `main` locally, and pushed (no PR, no CI wait) before the next one starts. Every gate question goes through a two-pass decision protocol and is logged to `docs/plans/<slug>/auto-runs/<run-id>.md`. Red tests, a `BLOCKED` security verdict, missing manual prerequisites, or a refused push stop only the affected milestone. See [Hands-off Delivery](#hands-off-delivery-auto-deliver). *Manual-only in Claude Code.* | *"Build M2 through M4 while I'm out"* → `/auto-deliver docs/plans/habits/PLAN.md M2..M4`, then review the run report's "Review first" decisions. |
| [`implement-task`](./skills/implement-task/SKILL.md) | One bug fix, feature, or refactor with gates: confirm root cause or plan and testing seams → red–green TDD → two-axis review → one tagged local commit. | *"The date picker shows the wrong week on Sundays—fix it"* → `/implement-task`. |
| [`security-check`](./skills/security-check/SKILL.md) | Security review that works the same in every harness: installed scanners (secrets via `gitleaks`, vulnerable dependencies via `osv-scanner`/ecosystem auditors, risky patterns via `semgrep`), then a reviewer (project-defined → Claude Code `/security-review` → bundled [`CHECKLIST.md`](./skills/security-check/CHECKLIST.md)), then the milestone's security considerations. Critical/high findings block shipping unless recorded in `docs/security/accepted-risks.md` with a reason and expiry. | Milestone adds login and file uploads → `/implement-tasks` runs it in Phase 4; or manually: `/security-check full` on a repo you just adopted. |
| [`diagnosing-bugs`](./skills/diagnosing-bugs/SKILL.md) | Six-phase loop for hard, flaky, or performance bugs: build a fast failing repro, minimize, rank hypotheses, instrument with tagged logs, fix with a regression test, clean up. | *"Checkout fails about 1 in 20 times in CI"* → `/diagnosing-bugs`. |
| [`confirm-diffs`](./skills/confirm-diffs/SKILL.md) | Requires showing the exact diff and waiting for explicit approval before any file is created, changed, moved, or deleted. | Sensitive repo or unfamiliar change: *"Use /confirm-diffs for this session."* |

### Status, Operations & Docs
| Skill | What it does | Typical use case |
| :--- | :--- | :--- |
| [`lessons-learned`](./skills/lessons-learned/SKILL.md) | Looks back at a shipped milestone using evidence (tagged commits, PR review comments, the `PLAN.md` delivery record and its friction summary), writes `docs/lessons/M<N>.md`, and routes each lesson to `AGENTS.md`, the plan, or a skill change proposal in `docs/lessons/skill-feedback.md`. In this repo, `improve-skills` mode turns repeated feedback (2+ milestones, or one incident) into approved skill updates logged in [`CHANGELOG.md`](./CHANGELOG.md). | After M3 ships with three CI fix attempts → `/lessons-learned M3`; later, in this repo → `/lessons-learned improve-skills <path>/docs/lessons/skill-feedback.md`. |
| [`project-status`](./skills/project-status/SKILL.md) | Read-only snapshot: milestone status per plan, in-flight runs and how to resume them, blockers, plan-vs-git drift, backlog size, context health, and exactly one recommended next command. | Monday morning: *"Where are we?"* → `/project-status`. |
| [`setup-wizard`](./skills/setup-wizard/SKILL.md) | Generates an interactive bash script that walks you through manual steps an agent can't do: third-party dashboards, API keys into `.env`, GitHub CI secrets, one-off cutovers. | M3 needs a Stripe key and an OAuth app → `/setup-wizard`, then run the script yourself. |
| [`git-commit-and-push`](./skills/git-commit-and-push/SKILL.md) | Stages and commits everything, pulls with rebase, resolves conflicts, and pushes (adds `[skip ci]` for docs-only commits on `main`; never force-pushes). | Quick docs or notes edits outside the milestone flow → *"commit and push"*. |
| [`push-to-cloudflare`](./skills/push-to-cloudflare/SKILL.md) | Deploys static sites or Workers to Cloudflare: preflight checks → staged preview version with a live Preview URL → promote to production only after your confirmation. *Manual-only in Claude Code.* | After a milestone merges → `/push-to-cloudflare`, check the Preview URL, confirm publish. |
| [`write-tutorial`](./skills/write-tutorial/SKILL.md) | Turns threads, slides, posts, videos, or docs into a long, verified, copy-pasteable step-by-step tutorial note (Markdown/Obsidian). | *"Turn this X thread about agent token savings into a tutorial note."* |
| [`colab-operator`](./skills/colab-operator/SKILL.md) | Operates Google Colab runtimes via the `colab` CLI (`google-colab-cli`) in both Claude Code (local OAuth or headless ADC) and Antigravity remote (ADC): provisions CPU/GPU/TPU sessions, runs Python/shell scripts or one-shot jobs, syncs files, handles Drive workarounds, and exports session logs as notebooks. | *"Run this training script on a Colab T4 GPU"* or *"Check my active Colab sessions"* → `/colab-operator`. |

### Creative
| Skill | What it does | Typical use case |
| :--- | :--- | :--- |
| [`picturebook-studio`](./skills/picturebook-studio/SKILL.md) | Turns a rough idea or a finished story into a picture book, a chaptered illustrated story, or a comic or manga with panels and speech balloons, for phones, for kids, teens, or adults. It first builds the story with you in stages (what the story is really about, premise options, outline with page counts, one chapter at a time, then pages) and saves it as an editable `story.md`. Three modes: **full** (default) goes from idea to finished book; **story** plans everything, down to what each page will show, and draws nothing; **draw** takes that saved plan, as one zip, and makes the book. For the pictures: a menu of 14 art styles (or your own) each with a full style definition (rendering, character design, camera, devices, and what to keep out), character and style sheets, a storyboard that is checked for look-alike pages before anything is drawn, batches you approve, a critique of every picture (described in writing first, then checked for conflicts inside it, against the pages beside it, and against its words, using continuity notes for props, minor characters, and places), and typeset text. A bundled offline script builds PDF, HTML, or EPUB, lays out comic panels and draws their balloons and sound effects, picks a font for the book's language, and after a story revision lists the pages that changed so only those are looked at again. Can also turn a captioned book into a comic and refresh a finished book whose pages look too similar. Needs an image generator for the pictures (built into Antigravity and the Gemini app; Claude Code needs an image tool or a Gemini API key). | *"Write an illustrated story for adults about my grandmother's kitchen"*, *"Make a manga about a monkey who wants the biggest corn"*, or *"Too many pages of my book look the same"* → `/picturebook-studio`. Plan now and draw later: `/picturebook-studio story <idea>`, then `/picturebook-studio draw the-chair.zip`. |
| [`gemini-picturebook`](./skills/gemini-picturebook/SKILL.md) | A skill for the **Gemini app** (gemini.google.com), not for a coding agent. From one seed in a Google Drive `seeds.md` (keywords, moral, audience, mode, length) it writes eight story candidates with their first and last pages, removes those that fail three gates (nobody is rescued, the moral is never said, a returning image), judges the rest two at a time with quoted evidence, plans the pages, picks a style from a library, stops once for approval, then draws each page and checks it by describing it first: conflicts inside the picture, drift from the pages beside it, and a checklist of errors found in real books. It saves the book and a record of every choice to a Drive folder. The taste rules, example notes, style sheets, and checklist live in Drive as plain files, so they can be revised from each book's `feedback-log.md`. See [`SETUP.md`](./skills/gemini-picturebook/SETUP.md). Not yet run end to end; the first run is an 8-page pilot. | In the Gemini app: pick the skill, then *"next"*. It works from the Drive folder `AI/PictureBook`. Later: *"feedback: the last page explains too much"*. |

## Installation

### Claude Code Plugin (local CLI and cloud sessions)
This repo is a Claude Code plugin marketplace. In Claude Code:
```
/plugin marketplace add digitsoul/ai-dev
/plugin install wenwei-skills@wenwei-skills-marketplace
```
For Claude Code on the web (cloud sessions), add the `digitsoul/ai-dev` marketplace and enable `wenwei-skills` at https://claude.ai/customize/plugins. Skills appear namespaced, e.g. `/wenwei-skills:plan-project`.

### Using `skills` CLI
```bash
# Install all skills
npx skills add digitsoul/ai-dev

# Or install a specific skill
npx skills add digitsoul/ai-dev --skill plan-project
```

### Manual Copy (Global or Per-Repo)
Clone this repository and copy the desired folder(s) from `skills/` into your agent's skills directory:
- **Claude Code:** `~/.claude/skills/` (global) or `.claude/skills/` (per-repo)
- **Antigravity:** `~/.gemini/config/skills/` (global; older builds use `~/.gemini/antigravity/skills/`) or `.agents/skills/` (per-repo; legacy `.agent/skills/` is still read)
- **Codex:** `~/.codex/skills/` (global) or `.agents/skills/` (per-repo)

Each skill folder is self-contained (no cross-folder file references), so you can install any subset. `auto-deliver` runs other skills, so install it together with `plan-tasks`, `implement-tasks`, `implement-task`, `security-check`, and `project-context`.

## Harness Compatibility

The skills are written in harness-neutral terms, with short **Harness Notes** inside the skills that need tool-specific instructions:

| Concept | Claude Code | Antigravity |
| :--- | :--- | :--- |
| Read-only exploration / review subagent | `Agent` tool, `subagent_type: "Explore"` | `research` subagent |
| Worker subagent (same model, fresh context) | `Agent` tool, general-purpose, `run_in_background: true` | `self` subagent, `Model: "inherit"` |
| Follow-up message to a worker | `SendMessage` | `send_message` |
| Web search / page read | `WebSearch` / `WebFetch` | `google_search` / `google_browse` |
| Visual page/image reading | Playwright or a browser MCP | `browser` subagent |
| File-editing tools | `Edit` / `Write` / `NotebookEdit` | `replace_file_content` / `write_to_file` |
| `<scratch_dir>` (never committed) | `.scratch/` (git-ignored) | `<artifact_dir>/scratch` |
| HTML prototype delivery | `.scratch/prototypes/<slug>.html` + open command | `generative_ui` artifact |
| Project rules files | `CLAUDE.md` containing `@AGENTS.md` (rules live in `AGENTS.md`) | `AGENTS.md` (optional `GEMINI.md` for overrides) |
| Code reviewer (after any project-defined review skill) | built-in `/code-review` | built-in code-review agent |
| Brainstorm mockups | HTML/SVG file rendered in the conversation, else a local file to open | `generative_ui` widget, or a generated image if a tool is available |
| Picture book art | An image tool if one is listed, else the `gemini-api` command with an API key | built-in image generation |
| Security reviewer (after scanners and any project-defined review) | built-in `/security-review` | bundled `CHECKLIST.md` via a review subagent |
| Bundled-script directory (`<SKILL_DIR>`) | `${CLAUDE_SKILL_DIR}` | folder the skill was loaded from |

Claude Code also reads the optional `argument-hint` (slash-command autocomplete) and `disable-model-invocation` frontmatter fields. `implement-tasks`, `auto-deliver`, and `push-to-cloudflare` set `disable-model-invocation: true`, so Claude Code runs them only when you type the command. Other harnesses ignore these fields.

## Validation

`scripts/validate-skills.mjs` (run in CI on every push and PR) checks that each `skills/<name>/SKILL.md` has valid `name`/`description` frontmatter with `name` matching its folder, that relative links resolve, that the README catalog lists every skill, and that no unmapped harness-specific term (e.g., `<artifact_dir>` or `self` subagent) appears outside a mapping table.

```bash
node scripts/validate-skills.mjs
```

## Ideas to Build

Parked ideas (e.g., enforced approval gates via hooks and branch protection) are designed in [`docs/ideas-to-build.md`](./docs/ideas-to-build.md).

## Credits

- [`brainstorm`](./skills/brainstorm/SKILL.md) adapts [`grilling`](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) by Matt Pocock and [`brainstorming`](https://github.com/obra/superpowers/blob/main/skills/brainstorming/SKILL.md) by Jesse Vincent (both MIT; notices in [`NOTICE.md`](./skills/brainstorm/NOTICE.md)).
- [`picturebook-studio`](./skills/picturebook-studio/SKILL.md) bundles three fonts under the SIL Open Font License: Source Serif Pro by Adobe ([license](./skills/picturebook-studio/fonts/OFL.txt)), Comic Neue by the Comic Neue Project Authors ([license](./skills/picturebook-studio/fonts/OFL-ComicNeue.txt)), and Bangers by the Bangers Project Authors ([license](./skills/picturebook-studio/fonts/OFL-Bangers.txt)).
