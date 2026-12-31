---
name: implement-tasks
description: Execute (or resume) a task DAG (docs/plans/<slug>/tasks/M<N>-tasks.md or docs/tasks/<slug>.md) on an integration branch (sequential + parallel git worktrees via /implement-task), sync project context, update originating PLAN.md milestone status if applicable, run E2E tests, and gate a single push, PR, CI, and merge. Use for multi-task delivery or /implement-tasks.
argument-hint: "[tasks-file]"
disable-model-invocation: true
---
# End-to-End Multi-Task Project Delivery

Deliver a multi-task project (or `/plan-project` milestone) on a single **integration branch**, executing each task via `/implement-task` across a dependency-ordered DAG frontier.

```text
Task File / Prompt
  ▼
[0. Resume Check] ──▶ existing feat/<slug>? rebuild progress from git + task file
  ▼
[1. Intake, Exploration & Master DAG Plan] ──▶ (User Approves Plan & Mode)
  ▼
[2. Create Integration Branch, Plan Status & Progress Tracker]
  ▼
[3. DAG Frontier Loop] ◀──────────────────────────────────────────┐
  ├─ Single / conflicting ──▶ implement-task on integration       │
  └─ Independent parallel ─▶ git worktree + worker subagent       │
        (implement-task) ──▶ sequential rebase/merge & cleanup ───┘
  ▼ (all tasks merged)
[4. Two-Axis Review, Full E2E Gate, Context Sync & Plan Completion]
  ▼ (100% green)
[5. Delivery Summary & Ship Gate] ──▶ (User Confirms Ship Option)
  ▼
[6. Single Push ──▶ Open PR ──▶ Wait for CI ──▶ Merge to Base ──▶ Drop Branch]
```

## Non-Negotiable Rules

1. **Respect both gates & push once** *(under `/auto-deliver`, the agent answers every gate and question in this skill itself, using that skill's Gate Overrides and Decision Protocol, and logs each answer; everything else here still applies. When a user invokes `/implement-tasks` directly, every gate stops)*: Never edit files before Phase 1 approval, and never push/open PR/merge/delete branches before Phase 5 confirmation. The integration branch (or `<base>`, for the Merge to base & push option) is pushed **exactly once**, in Phase 6, after all tasks are done and verified—no per-task or checkpoint pushes. The one exception is `/auto-deliver`'s push before a production deploy.
2. **Sparse context pointers**: Pass subagents pointers (worktree path, shared `exploration.md`, task spec, owned files, prior commits)—never copy-paste codebase dumps.
3. **Serialize hotspot conflicts**: Never run parallel tasks touching overlapping files, shared routers/registries, migrations/schemas, or lockfiles (`go.mod`, `package-lock.json`).
4. **Verify before advancing**: Never merge untested work or ship with failing E2E/CI checks.
5. **Safe Git & Truth Hygiene**: Auto-detect the real default base branch (`master`/`main`), never force-push without approval, always clean up temporary worktrees, **never** commit ephemeral run scratch (`exploration.md`, `progress.md`) or throwaway `/prototype` files to the repo, and only update `PLAN.md` (`Status` + `Delivery record`), the task DAG file, project context docs (via `/project-context sync`), and any `/auto-deliver` audit log on `<integration-branch>` so doc updates merge atomically with the PR.
6. **Git is the progress record**: every task commit is titled `<type>(M<N>/T<NN>): <summary>` (for a standalone `docs/tasks/<slug>.md`, use `<slug>` in place of `M<N>` in every tag and commit title: `(<slug>/T<NN>)`). One commit per task, with two exceptions for tasks run in sequence: they changed the same hunks and can't be split cleanly (also record it in the Friction notes), or they are small and change together, so one commit is easier to review and revert. A shared commit is tagged with every task it contains, e.g. `feat(M11/T01-T04): …` (or `(M<N>/T<a>,T<b>)` if not consecutive), with the reason in the commit body. A task commit is never left untagged. Then the task file's per-task `Status` is updated to `done (<sha>)` on `<integration-branch>` as tasks merge. `progress.md` is only a cache that can always be rebuilt.

## Phase 0 — Resume Check (Always First)

Before planning, detect an interrupted run for the same task file:
1. Derive `<integration-branch>` (`feat/<slug>`) and look for it locally (`git branch --list`) and remotely (`git ls-remote --heads origin feat/<slug>`).
2. **No branch** → fresh run; go to Phase 1.
3. **Branch exists** → rebuild state without trusting scratch files:
   - Done tasks = task-file entries marked `done (<sha>)` ∪ commits on the branch matching the rule 6 tags (`git log <base>..<integration-branch> --oneline`); a combined tag counts for every task it names. Flag any mismatch.
   - Inspect leftover worktrees and temp branches (`git worktree list`, `git branch --list '<integration-branch>--*'`): if a worker's worktree holds finished, tested commits, offer to merge them via the Phase 3 merge procedure; otherwise remove it (`git worktree remove --force` + `git branch -D`) after confirming with the user.
   - Re-initialize `progress.md` from this state.
4. Present a **resume summary** (done / remaining tasks, recovered or discarded worktrees, next frontier) and ask the user to approve resuming. On approval, skip Phase 2's branch creation (check out the existing branch instead) and continue at Phase 3 with the remaining tasks. The original Phase 1 approval and mode carry over unless the user changes them.

> **Durability note:** with a single push at the end, an interrupted run can be resumed only where its local branch still exists. In ephemeral cloud sessions, say so at the Phase 1 gate so the user knows work lives only on this machine until Phase 6.

## Phase 1 — Intake, Shared Exploration & Master Plan Gate

1. **Load Tasks & Milestone Link**: Read the task-DAG file completely (canonically `docs/plans/<slug>/tasks/M<N>-tasks.md` or `docs/tasks/<slug>.md`), or extract numbered tasks (`T01`, `T02`, ...) from the prompt. If `Spec Context → Source` references a `/plan-project` milestone (`docs/plans/<slug>/PLAN.md#M<N>` or `<plan-path>#M<N>`), read that milestone's `Prerequisites`, `Expected output`, and `Testing plan` (including `Exit gate / demo check`) so Phase 4 verifies the full milestone contract. Ask only about genuine product/scope ambiguities.
2. **Shared Exploration (Read-Only)**: Read project context (`AGENTS.md` / `CLAUDE.md` / `GEMINI.md`, `docs/ARCHITECTURE.md` (legacy: `ARCHITECTURE_PLAN.md`), `docs/GLOSSARY.md`, `docs/decisions/`, `README`—whichever exist). For medium/large sets, use a read-only exploration subagent (see [Harness Notes](#harness-notes)) and save shared notes to `<scratch_dir>/runs/<run-id>/exploration.md`. Flag any contradiction between `PLAN.md` and actual `<base>` code explicitly.
3. **Validate DAG & Ownership**: Confirm acyclicity, root causes (for bug tasks), explicit `owned_area` per task, serialization of shared hotspots, execution waves, base branch (`git symbolic-ref refs/remotes/origin/HEAD`, or `gh api repos/{owner}/{repo} --jq .default_branch`), integration branch name (`feat/<slug>`), and full E2E commands (from the `check` / `e2e` / `build` verification contract in `AGENTS.md`; if missing, flag it and suggest `/project-context init`).
4. **Gate — Wait for Approval**: Present the Task DAG table, branch name, E2E commands, originating build-plan milestone (if any), the durability note (if in an ephemeral session), and execution mode:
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
3. Initialize `<scratch_dir>/runs/<run-id>/progress.md` (ephemeral — never commit) tracking base/integration branches, originating milestone (`<plan-path>#M<N>`, if any), mode, exploration notes path, and each task's status (`pending` | `in_progress` | `merged` | `blocked` | `failed`), worktree path, commit SHA, and test summary. Update on every transition. Keep a **Friction** section: one line per gate rejection or user correction, task split/redo, `CRITICAL` review or security finding, CI auto-fix attempt, or resume (input for `/lessons-learned`).
4. **Plan & Task File Tracking**:
   - If the task-DAG file lives in the repo (`docs/plans/<slug>/tasks/M<N>-tasks.md` or `docs/tasks/<slug>.md`) and is not yet committed, commit it onto `<integration-branch>`. Don't start Phase 3 until it's committed: the plan goes on record before the first code commit.
   - If `Source` references a repo-tracked build plan (`docs/plans/<slug>/PLAN.md#M<N>`), update `M<N>`'s status to `in_progress` in both the Roadmap table and Milestone section on `<integration-branch>` and commit it cleanly (so no worker edits `PLAN.md`).

## Phase 3 — DAG Frontier Execution Loop

Repeat until all tasks are `merged` (or skipped/aborted):

1. **Ready Frontier**: Pick `pending` tasks whose `blocked_by` are all `merged`. Double-check disjoint file ownership; cap parallel workers at **3–4**.
2. **Single / Sequential Task**: Run `/implement-task` on `<integration-branch>` (Steps 4–6 in Autonomous mode; delegate large tasks to a fresh worker subagent for context hygiene). Record commit SHA, mark `merged`, and record progress in git (task file `done (<sha>)`, as in step 4).
3. **Parallel Batch (≥2 disjoint tasks)**:
   - For each task `<tid>`, create an isolated worktree from `<integration-branch>`:
     ```bash
     WORKTREE_DIR="${TMPDIR:-/tmp}/wt-<run-id>-<tid>"
     git worktree add -b "<integration-branch>--<tid>" "${WORKTREE_DIR}" "<integration-branch>"
     ```
     *(Symlink/prepare untracked local config or `node_modules` if needed without mutating shared state; assign distinct TCP ports if tests bind ports.)*
   - Spawn a fresh worker subagent (same model, fresh context, run in the background; see [Harness Notes](#harness-notes)) with sparse pointers (`WORKTREE_DIR` — all edits/commands stay inside it, task spec, owned/forbidden files, `exploration.md`, and instruction to run `/implement-task` Steps 4–6 locally without pushing, titling the commit `<type>(M<N>/T<NN>): <summary>` and never editing the task file or `PLAN.md`).
   - Wait for completion notifications (do not poll or sleep).
4. **Sequential Merge & Cleanup**:
   - As each worker finishes, verify clean status and owned-file scope, rebase onto `<integration-branch>` (`git -C "${WORKTREE_DIR}" rebase <integration-branch>`), fast-forward merge (`git merge --ff-only <integration-branch>--<tid>`), resolve any conflicts + re-test, then remove the worktree and temp branch:
     ```bash
     git worktree remove --force "${WORKTREE_DIR}" && git branch -d "<integration-branch>--<tid>"
     ```
   - **Record progress in git**: check that the commit title names every task it contains (amend it now if not, before its SHA is recorded), then set the merged task(s) to `done (<sha>)` in the task file and commit it on `<integration-branch>` (`chore(M<N>): mark T<NN> done`; batch all tasks merged in the same wave into one commit). Only the orchestrator edits the task file. Tick an acceptance criterion only after its check has been run and passed, and name that test or command beside the tick, or write `by eye` if nothing automated covers it; leave any other unticked, with the reason beside it, for the Phase 4 Spec Axis to resolve.
   - Update `progress.md` and dispatch newly unblocked frontier tasks.
5. **Failure Handling**: Never merge failing code. Allow at most one targeted recovery message to the same worker (see [Harness Notes](#harness-notes)); if still blocked, mark `failed`/`blocked`, pause dependents, and ask the user.

## Phase 4 — Two-Axis Holistic Review, Full E2E Gate, Context Sync & Plan Completion

1. Run `git worktree prune` and verify clean `git status -s` (and confirm no throwaway `/prototype` routes or scratch files leaked into the branch).
2. **Parallel Two-Axis Review** on `git diff <base>..HEAD`. Pick the reviewer in this order:
   1. **Project-defined review**: a `code-review` skill in `.claude/skills/` or `.agents/skills/`, or review rules in `AGENTS.md`—instruct the reviewer to follow it.
   2. **Harness-provided reviewer**: Claude Code's built-in `/code-review` skill, or Antigravity's code-review agent.
   3. **Fallback**: two independent read-only review subagents in parallel, one per axis below.

   Options 1–2 cover the **Standards & Integration** axis only—they do not know the plan. **Always run the Spec axis** with a separate read-only subagent (or yourself) against the task file and milestone contract:
   - **Spec Axis**: Verify every task's acceptance criteria (and, if linked to `<plan-path>#M<N>`, the milestone's `Expected output` and `Exit gate / demo check`) are met; flag missing behavior, wrong logic, or unrequested scope creep.
   - **Standards & Integration Axis**: Audit cross-task seams, duplicate helpers across parallel workers, project rules (`AGENTS.md`, `docs/ARCHITECTURE.md`), and test quality.
   - **Security Axis**: run `/security-check diff <base>` (installed scanners + security reviewer + the milestone's `Security considerations`). A `BLOCKED` verdict must be resolved—fixed, or the risk explicitly accepted by the user in `docs/security/accepted-risks.md`—before Phase 5.
   - Fix all `CRITICAL`/`IMPORTANT` issues in a clean commit on `<integration-branch>`.
   - **Look for copies**: for each finding fixed, search the whole codebase (not just the diff) for the same pattern, and fix or report every match. List unfixed matches in the Phase 5 summary.
3. **Full E2E & Verification Suite**: Run the verification contract (`check`, `e2e`, `build`)—all static checks, unit/integration suites, builds, and the full **E2E suite**—plus the milestone's exit gate check, if applicable. Fix, commit, and re-run until 100% green.
4. **Context Sync**: Run `/project-context sync` on `<integration-branch>` against `git diff <base>..HEAD` so `docs/ARCHITECTURE.md`, `docs/GLOSSARY.md`, `docs/decisions/`, and `AGENTS.md` reflect what this milestone changed (it commits nothing if nothing drifted).
5. **Plan & Task Completion Commit**: Once 100% green:
   - If the task-DAG file is repo-tracked (`docs/plans/<slug>/tasks/M<N>-tasks.md` or `docs/tasks/<slug>.md`), mark its header `Status: done` (and completed task statuses) so it serves as accurate read-only history.
   - If sourced from `<plan-path>#M<N>`, update `<plan-path>` on `<integration-branch>`: set `M<N>`'s `Status` to `done` (in both the Roadmap table and Milestone section), populate `Delivery record` with the date, branch, key commit(s), verification summary, the `/security-check` verdict with the commit it covered, and a one-line **Friction** summary from `progress.md` (counts of gate rejections, redone tasks, critical findings, CI fix attempts, resumes) so the evidence survives after scratch is gone.
   - Commit these doc updates cleanly on `<integration-branch>` so they merge atomically with the milestone's PR (never committing directly to `<base>`).

## Phase 5 — Delivery Summary & Ship Gate

Present: (1) task-to-commit summary table with clickable links, (2) holistic review findings resolved, (3) the `/security-check` verdict (with any accepted risks), and (4) exact verification/E2E commands and results. Never offer a ship option while the security verdict is `BLOCKED` or missing. A check that wasn't run is not a pass: run it now.

**STOP** and ask the user to choose:
1. **Full ship (Recommended)**: Push → open PR → wait for CI → merge to `<base>` → drop remote & local branch.
2. **Push & PR only**: Push, open PR, and watch CI (leave merge/cleanup to user).
3. **Merge to base & push (no PR/CI)**: Merge `<integration-branch>` into `<base>` locally (`--no-ff`) and push `<base>`. The local Phase 4 verification is the only gate. This is the default under `/auto-deliver`.
4. **Keep local only**.

## Phase 6 — Push, PR, CI, Merge & Branch Cleanup

**Merge to base & push** (option 3) skips the PR and CI steps below:
1. Check that the working tree is clean and everything is committed. Run `git fetch --prune`; if `origin/<base>` moved, rebase `<integration-branch>` onto it and re-run the full Phase 4 verification.
2. `git checkout <base> && git merge --ff-only origin/<base> && git merge --no-ff <integration-branch> -m "Merge M<N>: <title>"`. Confirm the result is exactly the tested tree with `git diff --quiet <integration-branch> HEAD`; if it differs, re-run verification.
3. `git push origin <base>`, the run's only push. If it's rejected as non-fast-forward, reset local `<base>` to `origin/<base>` and repeat steps 1–3. If it's rejected by protection rules, push `<integration-branch>` instead and report. Never force-push.
4. `git branch -d <integration-branch>`, then report the merge SHA and verification results.

Otherwise, execute only the confirmed steps using the `gh` CLI. If `gh pr` / `gh run` porcelain is unavailable (e.g., Claude Code cloud sessions allow only `gh api`), use the equivalent REST calls via `gh api` (`repos/{owner}/{repo}/pulls`, `.../actions/runs`, `.../pulls/{n}/merge`) or a connected GitHub MCP server:

1. **Sync Check**: `git fetch --prune`; if `origin/<base>` moved (`git rev-list --count HEAD..origin/<base>` > 0), rebase onto `origin/<base>` and re-run E2E before pushing.
2. **Push (the run's only push)**: `git push -u origin <integration-branch>`.
3. **Open PR**: `gh pr create --base <base> --head <integration-branch> --title "..." --body "..."` with:
   - **Summary**: Concise overview (+ smallest diagram/table if helpful), completed task checklist, and originating milestone reference (`<plan-path>#M<N>`) if applicable.
   - **Evidence**: Concrete test, build, and E2E pass output (or before/after screenshots for visual changes).
   - **Merge Danger**: One-way vs two-way door call + blast radius / rollout notes.
   - Surface the PR URL to the user (Antigravity: also bookmark it as a `UserFacing: true` `.url.json` artifact).
4. **Wait for CI**: Monitor workflow run(s) (`gh run list --branch <integration-branch>` + `gh run watch <id> --exit-status`, falling back to `gh run view --json status,conclusion,jobs` on transient 403/502, or `gh api repos/{owner}/{repo}/actions/runs?branch=<integration-branch>` where porcelain is unavailable). In Claude Code, prefer PR-activity subscriptions or a background `Monitor` over sleep loops when available. On failure, inspect `--log-failed`, fix via `/implement-task`, push, and re-watch (max **2 auto-fix cycles** before asking the user). Never merge unless CI passes (or confirm explicitly if repo has no CI).
5. **Merge** *(if full ship approved)*: `gh pr merge <pr> --merge --delete-branch` (or `--squash` if requested) and verify state `MERGED`.
6. **Drop Local Branch & Sync Base**:
   ```bash
   git checkout <base> && git pull --ff-only && git branch -d <integration-branch> && git fetch --prune && git status -sb
   ```
   Report final merged SHA and PR URL. If sourced from `<plan-path>#M<N>`, also highlight the next newly unblocked milestone(s) in `<plan-path>` (e.g., `/plan-tasks <plan-path> M<next>`, noting any `[manual → /setup-wizard]` prerequisites or `/prototype` items), suggest `/lessons-learned M<N>` (standalone: `/lessons-learned docs/tasks/<slug>.md`) to capture what to improve, and `/project-status` for the full picture.

## Harness Notes

This skill is harness-neutral. Map its generic terms to your agent's tools:

| Term in this skill | Claude Code | Antigravity |
| :--- | :--- | :--- |
| Read-only exploration / review subagent | `Agent` tool with `subagent_type: "Explore"` (or a general-purpose agent told to stay read-only) | `research` subagent |
| Worker subagent (same model, fresh context) | `Agent` tool, general-purpose, `run_in_background: true` | `self` subagent with `Model: "inherit"` |
| Recovery message to a running worker | `SendMessage` to the worker's agent ID | `send_message` |
| `<scratch_dir>` (ephemeral, never committed) | `.scratch/` in the repo root (ensure it is in `.gitignore`) | `<artifact_dir>/scratch` |
| Project rules files | `CLAUDE.md` → `@AGENTS.md` | `AGENTS.md` (optional `GEMINI.md`) |
| Harness code reviewer | built-in `/code-review` | built-in code-review agent |

Use plain `git worktree` commands (as above) in every harness so branch naming and the rebase/fast-forward merge sequence stay under this skill's control.
