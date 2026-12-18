---
name: implement-tasks
description: Execute a task DAG (docs/plans/<slug>/tasks/M<N>-tasks.md or docs/tasks/<slug>.md) on an integration branch (sequential + parallel git worktrees via /implement-task), update originating PLAN.md milestone status if applicable, run E2E tests, and gate PR/CI/merge. Use for multi-task delivery or /implement-tasks.
---
# End-to-End Multi-Task Project Delivery

Deliver a multi-task project (or `/plan-project` milestone) on a single **integration branch**, executing each task via `/implement-task` across a dependency-ordered DAG frontier.

```text
Task File / Prompt
  ▼
[1. Intake, Exploration & Master DAG Plan] ──▶ (User Approves Plan & Mode)
  ▼
[2. Create Integration Branch, Plan Status & Progress Tracker]
  ▼
[3. DAG Frontier Loop] ◀──────────────────────────────────────────┐
  ├─ Single / conflicting ──▶ implement-task on integration       │
  └─ Independent parallel ─▶ git worktree + self subagent         │
        (implement-task) ──▶ sequential rebase/merge & cleanup ───┘
  ▼ (all tasks merged)
[4. Two-Axis Holistic Review, Full E2E Gate & Plan Completion]
  ▼ (100% green)
[5. Delivery Summary & Ship Gate] ──▶ (User Confirms Ship Option)
  ▼
[6. Push ──▶ Open PR ──▶ Wait for CI ──▶ Merge to Base ──▶ Drop Branch]
```

## Non-Negotiable Rules

1. **Respect both gates**: Never edit files before Phase 1 approval, and never push/open PR/merge/delete branches before Phase 5 confirmation.
2. **Sparse context pointers**: Pass subagents pointers (worktree path, shared `exploration.md`, task spec, owned files, prior commits)—never copy-paste codebase dumps.
3. **Serialize hotspot conflicts**: Never run parallel tasks touching overlapping files, shared routers/registries, migrations/schemas, or lockfiles (`go.mod`, `package-lock.json`).
4. **Verify before advancing**: Never merge untested work or ship with failing E2E/CI checks.
5. **Safe Git & Truth Hygiene**: Auto-detect the real default base branch (`master`/`main`), never force-push without approval, always clean up temporary worktrees, **never** commit ephemeral run scratch (`exploration.md`, `progress.md`) or throwaway `/prototype` files to the repo, and only update `PLAN.md` (`Status` + `Delivery record`) and the task DAG file on `<integration-branch>` so doc updates merge atomically with the PR.

## Phase 1 — Intake, Shared Exploration & Master Plan Gate

1. **Load Tasks & Milestone Link**: Read the task-DAG file completely (canonically `docs/plans/<slug>/tasks/M<N>-tasks.md` or `docs/tasks/<slug>.md`), or extract numbered tasks (`T01`, `T02`, ...) from the prompt. If `Spec Context → Source` references a `/plan-project` milestone (`docs/plans/<slug>/PLAN.md#M<N>` or `<plan-path>#M<N>`), read that milestone's `Prerequisites`, `Expected output`, and `Testing plan` (including `Exit gate / demo check`) so Phase 4 verifies the full milestone contract. Ask only about genuine product/scope ambiguities.
2. **Shared Exploration (Read-Only)**: Read project rules (`AGENTS.md`, `ARCHITECTURE_PLAN.md`, `README`). For medium/large sets, use a `research` subagent and save shared notes to `<artifact_dir>/scratch/<run-id>/exploration.md`. Flag any contradiction between `PLAN.md` and actual `<base>` code explicitly.
3. **Validate DAG & Ownership**: Confirm acyclicity, root causes (for bug tasks), explicit `owned_area` per task, serialization of shared hotspots, execution waves, base branch (`git symbolic-ref refs/remotes/origin/HEAD` or `gh repo view --json defaultBranchRef`), integration branch name (`feat/<slug>`), and full E2E commands.
4. **Gate — Wait for Approval**: Present the Task DAG table, branch name, E2E commands, originating build-plan milestone (if any), and execution mode:
   - **Autonomous per-task (Recommended)**: Master plan approval satisfies `/implement-task` Steps 1 & 3 so workers execute Steps 4–6 autonomously, escalating only on real ambiguity or repeated failure.
   - **Interactive per-task**: Pause for `/implement-task` Step 1/3 confirmation on each task.
   - **STOP** until the user approves.

## Phase 2 — Integration Branch, Plan Status & Progress Tracker

1. Verify clean working tree (`git status --porcelain`; ask if unrelated edits exist — note if the task-DAG file itself is untracked/modified in `docs/plans/.../tasks/` or `docs/tasks/` so it can be cleanly committed onto `<integration-branch>`).
2. Sync base and branch:
   ```bash
   git fetch --prune && git checkout <base> && git pull --ff-only
   git checkout -b <integration-branch>
   ```
3. Initialize `<artifact_dir>/scratch/<run-id>/progress.md` (ephemeral — never commit) tracking base/integration branches, originating milestone (`<plan-path>#M<N>`, if any), mode, exploration notes path, and each task's status (`pending` | `in_progress` | `merged` | `blocked` | `failed`), worktree path, commit SHA, and test summary. Update on every transition.
4. **Plan & Task File Tracking**:
   - If the task-DAG file lives in the repo (`docs/plans/<slug>/tasks/M<N>-tasks.md` or `docs/tasks/<slug>.md`) and is not yet committed, commit it onto `<integration-branch>`.
   - If `Source` references a repo-tracked build plan (`docs/plans/<slug>/PLAN.md#M<N>`), update `M<N>`'s status to `in_progress` in both the Roadmap table and Milestone section on `<integration-branch>` and commit it cleanly (so no worker edits `PLAN.md`).

## Phase 3 — DAG Frontier Execution Loop

Repeat until all tasks are `merged` (or skipped/aborted):

1. **Ready Frontier**: Pick `pending` tasks whose `blocked_by` are all `merged`. Double-check disjoint file ownership; cap parallel workers at **3–4**.
2. **Single / Sequential Task**: Run `/implement-task` on `<integration-branch>` (Steps 4–6 in Autonomous mode; delegate large tasks to a fresh `self` subagent for context hygiene). Record commit SHA and mark `merged`.
3. **Parallel Batch (≥2 disjoint tasks)**:
   - For each task `<tid>`, create an isolated worktree from `<integration-branch>`:
     ```bash
     WORKTREE_DIR="${TMPDIR:-/tmp}/agy-wt-<run-id>-<tid>"
     git worktree add -b "<integration-branch>--<tid>" "${WORKTREE_DIR}" "<integration-branch>"
     ```
     *(Symlink/prepare untracked local config or `node_modules` if needed without mutating shared state; assign distinct TCP ports if tests bind ports.)*
   - Spawn a fresh `self` subagent (`Model: "inherit"`) with sparse pointers (`WORKTREE_DIR` — all edits/commands stay inside it, task spec, owned/forbidden files, `exploration.md`, and instruction to run `/implement-task` Steps 4–6 locally without pushing).
   - Wait reactively (do not poll).
4. **Sequential Merge & Cleanup**:
   - As each worker finishes, verify clean status and owned-file scope, rebase onto `<integration-branch>` (`git -C "${WORKTREE_DIR}" rebase <integration-branch>`), fast-forward merge (`git merge --ff-only <integration-branch>--<tid>`), resolve any conflicts + re-test, then remove the worktree and temp branch:
     ```bash
     git worktree remove --force "${WORKTREE_DIR}" && git branch -d "<integration-branch>--<tid>"
     ```
   - Update `progress.md` and dispatch newly unblocked frontier tasks.
5. **Failure Handling**: Never merge failing code. Allow at most one targeted recovery turn (`send_message`) per worker; if still blocked, mark `failed`/`blocked`, pause dependents, and ask the user.

## Phase 4 — Two-Axis Holistic Review, Full E2E Gate & Plan Completion

1. Run `git worktree prune` and verify clean `git status -s` (and confirm no throwaway `/prototype` routes or scratch files leaked into the branch).
2. **Parallel Two-Axis Review** on `git diff <base>..HEAD`: if the workspace provides a `code-review` skill (e.g. `.agents/skills/code-review`), look it up and run it; otherwise launch two independent `research` subagents in parallel:
   - **Spec Axis**: Verify every task's acceptance criteria (and, if linked to `<plan-path>#M<N>`, the milestone's `Expected output` and `Exit gate / demo check`) are met; flag missing behavior, wrong logic, or unrequested scope creep.
   - **Standards & Integration Axis**: Audit cross-task seams, duplicate helpers across parallel workers, project rules (`AGENTS.md`, `ARCHITECTURE_PLAN.md`), and test quality.
   - Fix all `CRITICAL`/`IMPORTANT` issues in a clean commit on `<integration-branch>`.
3. **Full E2E & Verification Suite**: Run all static checks, unit/integration suites, builds, and the full **E2E suite** (plus the milestone's exit gate check, if applicable). Fix, commit, and re-run until 100% green.
4. **Plan & Task Completion Commit**: Once 100% green:
   - If the task-DAG file is repo-tracked (`docs/plans/<slug>/tasks/M<N>-tasks.md` or `docs/tasks/<slug>.md`), mark its header `Status: done` (and completed task statuses) so it serves as accurate read-only history.
   - If sourced from `<plan-path>#M<N>`, update `<plan-path>` on `<integration-branch>`: set `M<N>`'s `Status` to `done` (in both the Roadmap table and Milestone section), populate `Delivery record` with the date, branch, key commit(s), and verification summary.
   - Commit these doc updates cleanly on `<integration-branch>` so they merge atomically with the milestone's PR (never committing directly to `<base>`).

## Phase 5 — Delivery Summary & Ship Gate

Present: (1) task-to-commit summary table with clickable links, (2) holistic review findings resolved, and (3) exact verification/E2E commands and results.

**STOP** and ask the user to choose:
1. **Full ship (Recommended)**: Push → open PR → wait for CI → merge to `<base>` → drop remote & local branch.
2. **Push & PR only**: Push, open PR, and watch CI (leave merge/cleanup to user).
3. **Keep local only**.

## Phase 6 — Push, PR, CI, Merge & Branch Cleanup

Execute only the confirmed steps (using `gh` CLI / `github` skill):

1. **Sync Check**: `git fetch --prune`; if `origin/<base>` moved (`git rev-list --count HEAD..origin/<base>` > 0), rebase onto `origin/<base>` and re-run E2E before pushing.
2. **Push**: `git push -u origin <integration-branch>`.
3. **Open PR**: `gh pr create --base <base> --head <integration-branch> --title "..." --body "..."` with:
   - **Summary**: Concise overview (+ smallest diagram/table if helpful), completed task checklist, and originating milestone reference (`<plan-path>#M<N>`) if applicable.
   - **Evidence**: Concrete test, build, and E2E pass output (or before/after screenshots for visual changes).
   - **Merge Danger**: One-way vs two-way door call + blast radius / rollout notes.
   - Bookmark the PR URL as a `UserFacing: true` `.url.json` artifact.
4. **Wait for CI**: Monitor workflow run(s) (`gh run list --branch <integration-branch>` + `gh run watch <id> --exit-status`, falling back to `gh run view --json status,conclusion,jobs` on transient 403/502). On failure, inspect `--log-failed`, fix via `/implement-task`, push, and re-watch (max **2 auto-fix cycles** before asking the user). Never merge unless CI passes (or confirm explicitly if repo has no CI).
5. **Merge** *(if full ship approved)*: `gh pr merge <pr> --merge --delete-branch` (or `--squash` if requested) and verify state `MERGED`.
6. **Drop Local Branch & Sync Base**:
   ```bash
   git checkout <base> && git pull --ff-only && git branch -d <integration-branch> && git fetch --prune && git status -sb
   ```
   Report final merged SHA and PR URL. If sourced from `<plan-path>#M<N>`, also highlight the next newly unblocked milestone(s) in `<plan-path>` (e.g., `/plan-tasks <plan-path> M<next>`, noting any `[manual → /setup-wizard]` prerequisites or `/prototype` items).