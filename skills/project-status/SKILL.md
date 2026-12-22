---
name: project-status
description: Read-only report of where the project stands—milestones and status per docs/plans/*/PLAN.md, in-flight /implement-tasks runs and how to resume them, blockers, plan-vs-git drift, backlog size, missing project context—ending with exactly one recommended next command. Use when asking "where are we", "what's next", "project status", or invoking /project-status.
argument-hint: "[PLAN.md path or plan slug]"
---
# Project Status & Next Step

Give a fast, trustworthy snapshot of the delivery workflow and recommend **one** next command. This skill is strictly **read-only**: it never edits files, switches branches, fetches with side effects beyond `git fetch`, or pushes.

```text
[1. Collect (read-only)] ──▶ [2. Reconcile plan vs git] ──▶ [3. Report] ──▶ [4. One next command]
```

## 1. Collect (Read-Only)

- **Plans**: every `docs/plans/*/PLAN.md` (or the one given). From each: Roadmap table (milestone, status, blocked-by, manual prereqs), each milestone's `Risks & open decisions`, and the `Backlog` item count. Also note standalone task files in `docs/tasks/`.
- **Task DAGs**: `docs/plans/<slug>/tasks/M<N>-tasks.md` — header `Status` and per-task `Status` (`ready` / `blocked` / `done`).
- **Git** (safe, read-only commands):
  ```bash
  git fetch --prune --quiet        # refresh remote refs only
  git status -sb
  git branch -a --list 'feat/*' '*feat/*'
  git worktree list
  git log --oneline -n 20 --grep='([[:alnum:]._-]\+/T[0-9]\+'   # task-tagged commits: (M2/T03), (<slug>/T03), (M2/T02-T03)
  ```
  For each `feat/<slug>` branch: whether it exists locally/remotely, commits ahead of base, and whether it is merged into base.
- **Open PRs** *(optional; GitHub is version control only—never read Issues)*: `gh pr list --state open` or `gh api repos/{owner}/{repo}/pulls?state=open`. Skip silently if unavailable.
- **Lessons**: `docs/lessons/M<N>.md` notes (standalone task files: `docs/lessons/<slug>.md`) and `docs/lessons/skill-feedback.md` entries.
- **Scratch progress** *(cache only)*: `<scratch_dir>/runs/*/progress.md` if present (`.scratch/` in Claude Code; `<artifact_dir>/scratch` in Antigravity).
- **Project context**: whether `AGENTS.md`, `CLAUDE.md` (pointer), `docs/ARCHITECTURE.md` (legacy `ARCHITECTURE_PLAN.md`), and `docs/GLOSSARY.md` exist, and whether `AGENTS.md` defines the verification contract (`check` / `e2e` / `build`).

## 2. Reconcile Plan vs Git (Flag Drift)

Ground truth is git + code on the base branch. Flag every mismatch:
- `PLAN.md` says `in_progress`, but no `feat/<slug>` branch exists locally or remotely → likely abandoned or lost run.
- A `feat/<slug>` branch is merged into base, but its milestone is not `done` → missing plan-completion commit.
- Task file marks tasks `done` that have no matching `(M<N>/T<NN>)` commit (standalone: `(<slug>/T<NN>)`), or vice versa. A combined tag such as `(M<N>/T02-T03)` counts for every task it names.
- Stale worktrees (`git worktree list`) or temp branches `<integration-branch>--T<NN>` left behind.
- A milestone is `not_started` but all its blockers are `done` → ready to plan.

## 3. Report

Keep it to one screen:

1. **Plans overview** — per plan: a table `Milestone | Title | Status | Blocked by | Manual prereqs | Notes`, plus a one-line progress bar (`3/7 milestones done`).
2. **In-flight work** — active `feat/*` branches with done/total tasks (from task file + tagged commits), unpushed commits, open PRs, and the exact resume command (`/implement-tasks <tasks-file>` resumes from git + task file).
3. **Blockers** — unprovisioned `[manual → /setup-wizard]` prereqs, open decisions, pending `/prototype` spikes.
4. **Drift warnings** — from Step 2, each with the command that fixes it.
5. **Backlog** — item count per plan (and the 3 oldest items).
6. **Lessons** — shipped milestones without a `docs/lessons/M<N>.md` note, `done` standalone task files without a `docs/lessons/<slug>.md` note, and the number of entries in `docs/lessons/skill-feedback.md` not yet taken to the skills repo.
7. **Context health** — missing context files or verification contract; accepted risks in `docs/security/accepted-risks.md` that are expired or expire within 14 days; suggest `/codebase-design audit` if ≥3 milestones shipped since the last audit noted in `docs/decisions/` or `PLAN.md`.

## 4. One Recommended Next Command

End with exactly one recommendation, chosen by this priority:
1. Resume an interrupted run → `/implement-tasks <tasks-file>`
2. Fix drift that corrupts truth (e.g., finish plan-completion for a merged milestone)
3. Unblock the next milestone → `/setup-wizard` (manual prereqs) or `/prototype` (open UI/state question)
4. Missing context or verification contract → `/project-context init`
5. Next ready milestone with no task file → `/plan-tasks docs/plans/<slug>/PLAN.md M<N>`
6. Ready task file not yet executed → `/implement-tasks docs/plans/<slug>/tasks/M<N>-tasks.md`
7. Shipped milestone without `docs/lessons/M<N>.md` → `/lessons-learned M<N>`, or `done` standalone task file without `docs/lessons/<slug>.md` → `/lessons-learned docs/tasks/<slug>.md`
8. No plan yet, or all milestones done → `/plan-project` (create, or Revise to triage the backlog)

Format: `➡️ Next: <command> — <one-line reason>`. Mention runner-up options only if the choice is genuinely close.
