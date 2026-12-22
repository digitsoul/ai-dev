---
name: lessons-learned
description: Look back at a shipped milestone using evidence (git history, PR review comments, the PLAN.md delivery record, friction notes), write a short lessons note, and route each lesson to the right place—project rules, the plan, or a proposed skill change. In the skills repo, the improve-skills mode turns repeated skill feedback into approved skill updates. Use after a milestone ships, when asking "what can we do better", or invoking /lessons-learned.
argument-hint: "[M# | PLAN.md M# | tasks-file] | improve-skills [feedback paths]"
---
# Lessons Learned

Close the loop: learn from each shipped milestone and make the next one smoother. Lessons are **evidence-based** (no memory-based guesses), **cheap** (most data is already in git and the plan), and **never auto-applied**—every change goes through the user's approval.

```text
Project:      [1. Gather Evidence] ──▶ [2. Find Patterns] ──▶ [3. Route Lessons] ──▶ [4. Approval Gate] ──▶ [5. Write & Apply]
Skills repo:  improve-skills: [Collect Feedback] ──▶ [Filter by Evidence] ──▶ [Propose Skill Diffs] ──▶ [Approval] ──▶ [PR]
```

## Modes

| Mode | Where | What |
| :--- | :--- | :--- |
| `/lessons-learned [M#]` *(default)* | Any project | Review one shipped milestone (default: the most recent `done` milestone without a lessons note) |
| `/lessons-learned docs/tasks/<slug>.md` | Any project | Review one delivered standalone task file (no parent `PLAN.md`) |
| `/lessons-learned improve-skills [paths]` | This skills repo (`ai-dev`) | Turn collected skill feedback into proposed skill updates |

---

## Project Mode

### 1. Gather Evidence (Read-Only)
For milestone `M<N>` of `docs/plans/<slug>/PLAN.md`:
- **Plan**: the milestone's spec, `Expected output`, `Exit gate`, and **`Delivery record`** (including its `Friction` summary).
- **Task file**: `docs/plans/<slug>/tasks/M<N>-tasks.md`—tasks planned vs delivered, splits or additions.
- **Git**: commits tagged `(M<N>/T<NN>)` on the merged branch; fix-up commits, reverts, and commits after the first review (`git log --oneline <merge-base>..<merge-commit>`).
- **PR**: review comments and CI runs for the milestone PR (GitHub is version control only—never Issues): `gh api repos/{owner}/{repo}/pulls/<n>/comments`, `.../pulls/<n>/reviews`, `.../actions/runs?branch=<branch>`.
- **Run notes** *(if still present)*: `<scratch_dir>/runs/<run-id>/progress.md` friction section (`.scratch/` in Claude Code; `<artifact_dir>/scratch` in Antigravity). Treat as optional—scratch may be gone.
- **Security**: `/security-check` verdicts and any accepted risks added during the milestone.

For a **standalone task file** (`docs/tasks/<slug>.md`), there is no plan or delivery record: use the task file, commits tagged `(<slug>/T<NN>)`, the PR, and run notes. Everywhere below, `<slug>` replaces `M<N>`, so the note is `docs/lessons/<slug>.md`.

### 2. Find Patterns
Compute a few numbers, then explain them:

| Metric | Source |
| :--- | :--- |
| Tasks planned → delivered (added / split / dropped) | Task file vs tagged commits |
| Rework commits (fix-ups, reverts, post-review fixes) | Git log |
| CI auto-fix attempts | Delivery record friction / CI runs |
| Review findings by severity (spec, code, security) | Delivery record friction / PR reviews |
| Approval-gate rejections or user corrections | Delivery record friction / run notes |
| Plan drift (scope added or deferred) | `PLAN.md` revision log vs milestone spec |

Identify **what worked** (keep doing) and **what didn't** (with root cause, not symptoms). Ignore one-off noise unless it was severe.

### 3. Route Each Lesson
| Root cause | Destination | How |
| :--- | :--- | :--- |
| Project convention, missing guardrail, wrong command | `AGENTS.md` (via `/project-context sync`) | Minimal rule edit |
| Architecture or vocabulary gap | `docs/ARCHITECTURE.md` / `docs/GLOSSARY.md` / `docs/decisions/` | Via `/project-context sync` |
| Scope, sequencing, or estimation | `PLAN.md` (Revise mode or `Backlog`) | Via `/plan-project` |
| **The workflow skill itself** (unclear step, missing check, bad default) | `docs/lessons/skill-feedback.md` | A skill change proposal (format below) |

**Skill change proposal format** (append to `docs/lessons/skill-feedback.md`):
```markdown
## <YYYY-MM-DD> · <skill-name> · <short title>
- **Project / milestone:** <repo> / M<N> *(or the standalone task file path)*
- **Evidence:** <what happened, with commit/PR links and numbers>
- **Root cause in the skill:** <which step or rule caused or allowed it>
- **Proposed change:** <exact wording or diff for the skill>
- **Severity:** minor | major | incident
```

### 4. Approval Gate
Present: the metrics table, what worked / what didn't, and each routed lesson with its exact proposed edit. **STOP** until the user approves (they may approve a subset).

### 5. Write & Apply
- Write `docs/lessons/M<N>.md` (template below) and append approved skill proposals to `docs/lessons/skill-feedback.md`.
- Apply approved project-level edits (`AGENTS.md`, docs, `PLAN.md`) via their owning skills.
- Do not commit unless asked (suggest `/git-commit-and-push`).
- Tell the user how to bring skill feedback back: run `/lessons-learned improve-skills <path-to>/docs/lessons/skill-feedback.md` in the skills repo, or paste the entries there.

**Lessons note template** (`docs/lessons/M<N>.md`, keep under ~60 lines):
```markdown
# Lessons Learned: M<N> <title>

- **Date:** <YYYY-MM-DD> · **Plan:** `docs/plans/<slug>/PLAN.md#M<N>` · **PR:** <link>

## Numbers
| Metric | Value |
| :--- | :--- |

## What Worked
- <keep doing>

## What Didn't (Root Cause → Action)
- <problem> → <root cause> → <action and where it went>

## Skill Feedback
- <link to entries added to skill-feedback.md, or "None">
```

---

## improve-skills Mode (Skills Repo Only)

1. **Collect**: read feedback entries from the given paths (`docs/lessons/skill-feedback.md` files from projects) or from pasted text. Never fetch from other repositories without the user's go-ahead.
2. **Filter by evidence**: group entries by skill and root cause. Propose a change only when backed by **≥2 entries from different milestones, or 1 entry marked `incident`**. Keep the rest as "watching" in the report.
3. **Propose**: for each qualifying group, show the exact skill diff, the evidence, and the expected effect. Check it does not contradict other skills or break harness portability (run `node scripts/validate-skills.mjs`).
4. **Approval Gate**: **STOP** until the user approves each change.
5. **Apply**: edit the skills, add a one-line entry per change to `CHANGELOG.md` (why the rule exists, with the evidence link), bump `.claude-plugin/plugin.json` version, and hand off to the normal commit → PR flow (`/git-commit-and-push` or the user's PR process).

## Rules
- Evidence over opinion: every lesson cites a commit, PR comment, number, or plan entry.
- Never edit skills from project mode; only propose them.
- Blameless: describe process and rule gaps, not people.
