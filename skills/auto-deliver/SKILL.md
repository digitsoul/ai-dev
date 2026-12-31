---
name: auto-deliver
description: Hands-off delivery after /plan-project. Takes one or more milestones or tasks (across one or more PLAN.md files), then runs /plan-tasks and /implement-tasks for each in dependency order without pausing. Each milestone is fully tested, committed, merged into the base branch locally, and pushed (no PR, no CI wait) before the next one starts. Every gate question is answered by the agent through a two-pass decision protocol and written to an audit log. Use when the user invokes /auto-deliver or asks to run milestones end-to-end without confirmations.
argument-hint: "[PLAN.md] <M# | M#..M# | M#/T## | tasks-file | slug:M# | all>... [--ship merge|pr|local]"
disable-model-invocation: true
---
# Autonomous Milestone & Task Delivery

Run the build-plan workflow for the requested items with **no pauses for questions**: `/plan-tasks` → `/implement-tasks` (review, full test suite, context sync), then **merge into `<base>` locally and push it**, one milestone at a time. Each gate in those skills is answered by **you**, using the [Decision Protocol](#decision-protocol), and every answer goes into a committed **audit log**.

```text
/auto-deliver <items>
  ▼
[0. Preflight] ──▶ resolve items → milestone queue (topological) → open audit log
  ▼
┌─▶ [1. Plan]      /plan-tasks M<N>       (skip if an active task file already exists)
│     ▼
│   [2. Deliver]   /implement-tasks M<N>-tasks.md   (subset if task items were given)
│     ▼
│   [3. Ship]      full verification green → commit → merge into <base> → push <base> (no PR/CI)
│                  → next milestone starts from the updated base
│     ▼
└── next milestone  (a hard stop skips this milestone and its dependents only)
  ▼
[4. Run Report] ──▶ delivered / stopped / skipped · decisions to review first · next command
```

## Contract

1. **Never ask the user.** Don't use question tools (Claude Code: `AskUserQuestion`), don't end a turn waiting for an answer, and don't word a status update as a question. When a sub-skill says **STOP**, **confirm**, **ask**, or **offer**, apply the [Gate Overrides](#gate-overrides): settle it with the Decision Protocol, log it, and carry on.
2. **Only this skill's run is autonomous.** The overrides apply only to sub-skills this run invokes. When a user invokes `/plan-tasks`, `/implement-tasks`, `/implement-task`, `/project-context`, or `/security-check` directly, every gate still stops, as each skill says.
3. **Deciding is not the same as overriding safety.** Some situations would need permission the user hasn't given or facts you can't get. Others are choices the plan left open that would be hard to undo. Both are [Hard Stops](#hard-stops), not questions. Record the stop and keep going with whatever doesn't depend on it.
4. **Sub-skills stay in charge of their steps.** Follow their phases, storage rules, commit tags, single push (plus the [pre-deploy push](#before-a-production-deploy) when it applies), and Non-Negotiable Rules exactly. This skill only replaces *who answers the gates*.
5. **Invoking this skill is the user's authorization** to merge each finished milestone into `<base>` locally and push `<base>` to the remote (the default `--ship merge`; see [Phase 3](#phase-3--test-commit-merge--push)). It doesn't wait for CI, so **local verification is the gate**: the full verification contract and the exit gate must pass, and `/security-check` must have run and not be `BLOCKED`, before merging. It also authorizes pushing the tested integration branch before a production deploy, but the deploy itself only when [`PLAN.md` names it](#before-a-production-deploy). It never authorizes force-pushes, rewriting pushed history (rebasing or resetting this run's own unpushed branches is fine), deleting branches other than the run's own integration and temp branches, or accepting security risks.

## Inputs

| Form | Meaning |
| :--- | :--- |
| `M2` | One milestone of the plan (the plan is the first argument, or the only `docs/plans/*/PLAN.md`) |
| `M2 M4`, `M2..M4` | Several milestones; ranges include both ends |
| `all` | Every milestone not yet `done`, in roadmap order |
| `M3/T02`, `M3/T02,T05` | Only these tasks of `M3` (their unfinished `blocked_by` tasks are added automatically and logged) |
| `docs/plans/<slug>/tasks/M3-tasks.md`, `docs/tasks/<slug>.md` | An existing task DAG: skip planning, deliver it |
| `<slug>:M2`, `docs/plans/<slug>/PLAN.md#M2` | A milestone of a specific project, for runs that span several plans |
| `--ship merge` *(default)* · `pr` · `local` | How each milestone ships (see [Phase 3](#phase-3--test-commit-merge--push)) |

Don't ask about anything that can't be resolved. Pick the reading that best fits the repo, log it as a decision, and continue. For example: `M2` with two plans and no slug → the plan whose `M2` isn't `done` and was most recently changed in git. If no reading fits at all, that's a hard stop for that item.

## Phase 0 — Preflight (Read-Only Until the Log Is Opened)

1. **Resolve items** into a queue of `(plan, milestone, task-subset?)`. Drop milestones already `done` (log as `skipped: already done`). Add a missing blocking milestone **only if** it is `not_started`/`in_progress` and the user asked for a range or `all`. Otherwise its dependents become `skipped: blocked by M<k>` (no scope is quietly added beyond what the user asked for).
2. **Order** the queue topologically by each plan's `Blocked By` edges, using roadmap order for ties; for multiple projects, keep the order given.
3. **Git & environment checks**: clean working tree (`git status --porcelain`), base branch detected, verification contract (`check` / `e2e` / `build`) found in `AGENTS.md`, remote reachable and `<base>` pushable (`git push --dry-run origin <base>`) for `--ship merge`, plus `gh` for `--ship pr`. If `<base>` is not the repository's default branch (compare as in `/implement-tasks` Phase 1), it's not a stop: note that work will land on `<base>` only and a PR is still needed to reach the default branch. Missing contract → not a stop: `/plan-tasks` adds the prefactor task its rules require. Unrelated uncommitted edits → [hard stop](#hard-stops) for the whole run (nothing has changed yet).
4. **Resume detection**: an existing `feat/<slug>` branch or active task file means an interrupted run. Continue it (the `/implement-tasks` Phase 0 resume is approved by the protocol) rather than starting over.
5. **Scan for open decisions**: check every queued milestone for [open decisions that are hard to undo](#open-decisions-that-are-hard-to-undo), so the user gets all of them in one report. Each milestone that needs one is a hard stop, and its dependents are skipped. If nothing is left to run, don't open a log; go straight to the [Run Report](#phase-4--run-report).
6. **Open the audit log** (see [Audit Log](#audit-log)) and write the run header: inputs as given, resolved queue, ship mode, base branch (plus `PR still needed: <base> → <default>` when they differ), start time, and the Phase 0 decisions.

## Phase 1 — Plan the Milestone (`/plan-tasks`)

- **Skip** when `docs/plans/<slug>/tasks/M<N>-tasks.md` exists with `Status: active` and still matches `PLAN.md#M<N>`. Log `reused task file`. If it's stale (for example the milestone was revised after it was written), re-plan and log why.
- Otherwise run `/plan-tasks <plan> M<N>` with these gates answered by the protocol:
  - **Prerequisite check**: blocking milestone not `done` → this milestone is `skipped`. An unprovisioned `[manual → /setup-wizard]` item → hard stop for this milestone (generate the `/setup-wizard` script under `<scratch_dir>` so the user has it ready, but never run its manual steps).
  - **Open decisions / risks**: one that is [hard to undo](#open-decisions-that-are-hard-to-undo) → hard stop for this milestone. Settle each of the others through the protocol. A fuzzy UI or state machine noted as `Validate with /prototype` → choose the simplest option that fits the spec, and record that it wasn't prototype-validated as a `Revisit if` note.
  - **Quiz Gate** (granularity, seams, edges, path): first re-check the DAG yourself (vertical slices, real blocking edges, hotspots serialized, acyclic), fix what the second pass finds, and write to the **Recommended** path.
- Write the task file. Don't commit it yet: `/implement-tasks` Phase 2 commits it onto the integration branch, along with the audit log.

## Phase 2 — Deliver the Milestone (`/implement-tasks`)

Follow `/implement-tasks` from Phase 0 to Phase 6, with these overrides:

| Gate in `/implement-tasks` | Autonomous answer |
| :--- | :--- |
| Phase 0 resume summary | Approve resuming. Merge a leftover worktree's commits only if its tests pass when re-run. Otherwise discard it (only `<integration-branch>--*` temp branches) and re-run the task |
| Phase 1 plan & mode | **Autonomous per-task** mode. Approve the DAG after your own validation pass. A task subset → deliver only those tasks plus their unfinished blockers; the milestone stays `in_progress` and the task file stays `active` |
| Phase 1 "ask about product/scope ambiguities" | Decide using the protocol (the spec and `PLAN.md` come first) |
| Phase 2 unrelated edits | Hard stop (Phase 0 should have caught this) |
| Phase 3 worker failure | One recovery message as the skill allows, then **one** fresh worker retry with the failure notes. Still red → mark the task `failed`, skip its dependents, finish the independent tasks, then stop this milestone before Phase 5 (no partial ship) |
| Phase 4 review findings | Fix every `CRITICAL`/`IMPORTANT`. Settle a disputed finding through the protocol (fixing it is the default) |
| Phase 4 security `BLOCKED` | Fix the findings and re-run `/security-check`. Still `BLOCKED` → hard stop. **Never** add entries to `docs/security/accepted-risks.md` |
| Phase 4 `/project-context sync` | Commit the sync without the standalone diff-approval step (it's running inside a delivery) |
| Phase 5 ship gate | Pick the `--ship` mode (default `merge`: the skill's **Merge to base & push** option) |
| Phase 6 | `merge`: follow [Phase 3](#phase-3--test-commit-merge--push) below instead of PR and CI. `pr`: Phase 6 steps 1–4; CI still red after **2** auto-fix cycles → hard stop with the PR left open |

Also:
- `/implement-task` Steps 1 & 3 are already covered by the approved master plan (Autonomous mode). For a **bug** task, the root cause is confirmed through the protocol: evidence plus a reproducing failing test stand in for the user's agreement.
- Tasks may share one commit with a combined tag only where `/implement-tasks` rule 6 allows it, and only with a logged decision.
- In the Phase 4 `Delivery record` friction summary, add: `auto-decisions: <n> (low-confidence: <k>, one-way: <j>), log: <audit-log path>`.

## Phase 3 — Test, Commit, Merge & Push

The default `--ship merge` lands every milestone on `<base>` **as soon as its `/implement-tasks` run finishes**, so the next milestone starts from a base that already contains it. No PR is opened and CI isn't waited on, so the local checks below **are** the release gate. Run them for real; never assume they pass.

1. **Well tested**: on `<integration-branch>`, the full verification contract (`check`, `e2e`, `build`) and the milestone's `Exit gate / demo check` are 100% green, and `/security-check` ran on this milestone's diff and returned `PASS` or `PASS WITH WARNINGS`. No verdict means it was skipped: run it now (all of this is from `/implement-tasks` Phase 4). Red → fix and re-run. Still red after the allowed attempts → [hard stop](#hard-stops), nothing merged.
2. **Committed**: every task commit, the review fixes, the context sync, the task file, the `PLAN.md` status and delivery record, and the audit log are committed on `<integration-branch>`. `git status --porcelain` is empty, and no scratch or prototype files are tracked.
3. **Sync with the remote base**: `git fetch --prune origin`. If `origin/<base>` has commits that `<integration-branch>` doesn't, rebase onto `origin/<base>` (`git rebase origin/<base>`; if the integration branch was already pushed, `git merge origin/<base>` instead), resolve conflicts while keeping both sides' tested behavior, and **re-run step 1 in full**.
4. **Merge locally**:
   ```bash
   git checkout <base> && git merge --ff-only origin/<base>
   git merge --no-ff <integration-branch> -m "Merge M<N>: <milestone title>"
   git diff --quiet <integration-branch> HEAD   # tree must equal the tested tree
   ```
   `--no-ff` keeps each milestone as one merge commit, which is easy to find and to revert (`git revert -m 1 <sha>`). If the tree differs from the tested tree, re-run the verification contract on `<base>` before pushing.
5. **Push `<base>`** (the run's only push for this milestone, apart from a pre-deploy push): `git push origin <base>`. The integration branch is not pushed otherwise.
   - **Rejected as non-fast-forward** (someone pushed in the meantime): move local `<base>` back to `origin/<base>` (only this run's unpushed merge commit is dropped; the work is safe on `<integration-branch>`), then repeat steps 3–5. Do this at most **2** times, then hard stop.
   - **Rejected by protection rules or permissions**: hard stop. Push `<integration-branch>` instead so the work isn't lost, and report it as `pushed-branch-only` with the reason. Never force-push and never change repo settings.
6. **Clean up & record**: `git branch -d <integration-branch>`, and delete its remote copy if this run created one. In the audit log, record the merge SHA and the verification commands and results at that SHA. The milestone is `delivered`.

| `--ship` | After milestone `M<N>` | Next milestone starts from |
| :--- | :--- | :--- |
| `merge` *(default)* | Steps 1–6: tested → committed → merged into `<base>` locally → `<base>` pushed. No PR, no CI wait | Updated `<base>` |
| `pr` | Push the branch → PR → CI watched, not merged (`/implement-tasks` "Push & PR only") | `M<N>`'s integration branch (stacked). Logged |
| `local` | Steps 1–4 only (merged into local `<base>`, nothing pushed) | Updated local `<base>` |

A stopped milestone is never merged, so its dependents are skipped rather than built on top of red work.

### Before a Production Deploy

The workspace can disappear at any moment, so **live code and the decisions behind it must be on the remote before they go live**. This applies whenever a milestone replaces something in production (a site, Worker, service, or live data).

**Deploy only if the plan says so.** The milestone's section in `PLAN.md` (or the standalone task file) must state, as approved by the user, that it deploys to production and to which target. That is the user's go-ahead, including for a deploy skill's confirmation step. A vague "ship it" or "release" doesn't count, the Decision Protocol can't stand in for it, and this run never adds the statement itself.
- **Not named** → don't deploy. Deliver the milestone as usual and report it as `ready to deploy`, with the exact commit and command. If its exit gate can't pass without the deploy, that's a [hard stop](#hard-stops).
- This covers deploys the run performs itself. If pushing `<base>` triggers a deploy automatically, that is part of the push the user authorized; note it in the audit log.

When the deploy is named:

1. Finish steps 1–3, and commit the audit log, including the decision to deploy.
2. Push the tested commit: `git push origin <integration-branch>`, or the branch this session is allowed to push to. If the deploy can wait until after step 5, the pushed `<base>` already covers this.
3. Confirm it arrived: `git ls-remote origin <branch>` shows the SHA of `HEAD`. Push refused, or `--ship local` → [hard stop](#hard-stops), no deploy.
4. Deploy exactly that commit. Right after, log the SHA, the deployed version, the time, and the version it replaced (for rollback), then commit and push the log.

If the code changes after the deploy (a fix, or a merge from `origin/<base>`), repeat all four steps so production and the remote match again.

## Decision Protocol

Use this for **every** question a gate, a sub-skill, or your own uncertainty would otherwise put to the user, except a [hard stop](#hard-stops). It isn't a formality: the second pass is where you catch a wrong first instinct.

1. **Frame**: write the question and the realistic options (2–4), including the sub-skill's **Recommended** option if there is one.
2. **First pass**: pick an option and give the reason in one or two sentences.
3. **Second pass (think twice)**: before you commit to it:
   - Re-read the evidence that matters: `PLAN.md` (spec, key decisions, milestone, out-of-scope), the task file, `AGENTS.md` / `docs/ARCHITECTURE.md` / `docs/decisions/`, and the actual code.
   - Make the strongest case for the best alternative.
   - Check whether the choice can be undone (two-way door) or not (one-way: schema/data migrations, public API/contract changes, deletions, merges, external side effects).
   - Keep or switch, and say why.
4. **Choose by this order of precedence**:
   1. What `PLAN.md` / the spec / settled decisions already say. Never contradict them; a needed spec change is logged as a **Revise-mode proposal** for `/plan-project` in the run report, never edited into `PLAN.md`.
   2. The sub-skill's **Recommended** option.
   3. Existing repo conventions and the smallest change that meets the acceptance criteria.
   4. Between one-way doors: the most conservative, reversible option (additive over destructive, behind an existing seam, no new dependencies unless the plan names them).
5. **Rate confidence**: `high` (evidence decides it), `medium` (a judgment call between reasonable options), `low` (a real guess). `low` + one-way door → take the conservative option **and** add the decision to "Review first" in the run report.
6. **Log** the entry before acting on it.

## Hard Stops

These aren't questions to settle. They're situations where continuing would need permission the user hasn't given or facts you can't get. Don't ask: **stop the affected milestone (and skip its dependents), log the reason and what would unblock it, keep going with independent items, and report.**

- Tests, E2E, build, or the exit gate still red after the allowed recovery attempts (this is the merge gate under `--ship merge`); for `--ship pr`, CI still red after 2 auto-fix cycles.
- A push to `<base>` refused by protection rules or permissions, or still non-fast-forward after 2 re-sync attempts.
- An exit gate that needs a production deploy `PLAN.md` doesn't name, or a named deploy whose tested commit can't be pushed first.
- Security verdict still `BLOCKED` after fixing (accepting risk belongs to the user).
- An [open decision that is hard to undo](#open-decisions-that-are-hard-to-undo) and that the milestone needs.
- Missing manual prerequisites, credentials, secrets, paid services, or access the agent can't provision.
- Unrelated uncommitted changes in the working tree (stops the whole run before anything changes).
- Anything that would need a force-push, history rewrite, deleting work you didn't create in this run, or changing repo settings or branch protection.
- A merge conflict with `origin/<base>` that can't be resolved while keeping both sides' tested behavior.
- A requested item that doesn't match any plan, milestone, or task.

### Open Decisions That Are Hard to Undo

Stop when all three are true:
1. **It's open**: `PLAN.md` lists it as open, or the milestone needs a choice of stack, data store, login, hosting, or paid service that neither the plan nor the existing code settles.
2. **The milestone needs it**: the work can't be finished without choosing.
3. **It's hard to undo**: `PLAN.md` says so, or changing it later would mean migrating live data, breaking a public API or other people's integrations, moving users' accounts, paying to leave a vendor, or rewriting most of the milestone.

Everything else still goes through the Decision Protocol, including one-way steps that carry out a decision the plan already made. If you find such a decision mid-milestone, stop there: keep the finished commits on `<integration-branch>` and merge nothing.

Look for every such decision the milestone needs before you stop, not only the first. Write each one up so the user can decide without opening the code:

```markdown
### S01 · M4 · Which login provider should accounts use?
- **Problem:** M4 adds accounts. `PLAN.md` lists the provider as open, and every M4 task depends on it.
- **Why it's hard to undo:** user accounts and password hashes would live with the provider. Switching later means migrating every user, and some would have to reset their password.
- **Options:** A) <option>: <main benefit, main cost> · B) <option>: <main benefit, main cost>
- **Recommendation (not applied):** A, because <reason tied to the plan's limits>
- **Affects:** M4 stopped; M5 skipped because it needs M4
- **Next actions:**
  1. Choose A or B, or <what would settle it, such as a price check or a `/prototype`>.
  2. Record it: `/plan-project docs/plans/<slug>/PLAN.md` with "M4 login: A".
  3. Resume: `/auto-deliver docs/plans/<slug>/PLAN.md M4..M5`.
```

## Audit Log

- **Path**: `docs/plans/<slug>/auto-runs/<YYYY-MM-DD>-<run-id>.md` (for a standalone task file: `docs/auto-runs/<YYYY-MM-DD>-<run-id>.md`; for a run across several plans: one log per plan). Write it to the working tree **as you go**. It's committed on each milestone's integration branch together with the task file (Phase 2) and the completion commit (Phase 4), so it lands on `<base>` with the milestone's merge and stays in history. The next milestone's branch starts from the updated base, which already has the log, and appends to it.
- It's an allowed integration-branch doc next to `PLAN.md`, the task file, and the context docs. Never write secrets, tokens, or personal data in it.

```markdown
# Auto-deliver run <run-id> — <YYYY-MM-DD>

- **Invocation:** `/auto-deliver <args as given>`
- **Queue:** M2 → M3 (M3/T02,T05 + blocker T01) · **Ship:** merge · **Base:** main
- **Outcome:** *(filled at the end)* delivered M2 (merged into main as abc123, pushed); M3 stopped (e2e red)

## Decisions

### D01 · Preflight · Which plan does `M2` refer to?
- **Where:** Phase 0 / item resolution
- **Options:** A) `docs/plans/habits/PLAN.md` · B) `docs/plans/admin/PLAN.md`
- **First pass:** A — only `habits` has `M2` not done.
- **Second pass:** checked that `admin` M2 is `done` (Delivery record 2026-11-02); no counter-evidence. Keep A.
- **Decision:** A · **Confidence:** high · **Door:** two-way
- **Revisit if:** the user meant to re-open `admin` M2.

## Hard stops
- *(none | milestone · reason · what would unblock it; for an open decision, the full S01 write-up shown under Hard Stops)*
```

## Phase 4 — Run Report

At the end of the run (or once nothing runnable is left), finish the log's **Outcome** and report:
1. A table: item → status (`delivered` / `pushed-branch-only` / `pr-open` / `local` / `stopped` / `skipped`) → merge SHA on `<base>` (or branch / PR URL), plus the verification result at that SHA. If `<base>` is not the default branch, say so directly above the table: `delivered` means merged into `<base>`, and a PR `<base>` → `<default>` is still needed.
2. **Review first**: low-confidence or one-way decisions (IDs and one-line summaries, linked to the log).
3. **Decisions needed from you**: the full write-up of each [open decision that is hard to undo](#open-decisions-that-are-hard-to-undo) (problem, why it's hard to undo, options, recommendation, what it affects, next actions). Put it in the report itself, not only in the log.
4. Anything `ready to deploy` (commit, target, and command), other hard stops, each with what would unblock it, and any Revise-mode proposals for `/plan-project`.
5. Decision counts, the audit log link (if one was opened), and exactly **one** next command (for example `/auto-deliver M4`, `/lessons-learned M3`, `/setup-wizard` for a blocked prerequisite, or `/plan-project <PLAN.md>` to record a decision).

## Harness Notes

| Term in this skill | Claude Code | Antigravity |
| :--- | :--- | :--- |
| Invoke a sub-skill | `Skill` tool. `implement-tasks` sets `disable-model-invocation: true`, so read its `SKILL.md` from the sibling skill folder (`${CLAUDE_SKILL_DIR}/../implement-tasks/SKILL.md`, or the installed plugin/skills directory) and follow it | Load the skill from the folder it was installed in |
| Question tool to never call | `AskUserQuestion` | Any prompt-the-user tool |
| Worker / review subagents, `<scratch_dir>` | As in `/implement-tasks` Harness Notes | As in `/implement-tasks` Harness Notes |
| Waiting for background workers (or CI with `--ship pr`) | Completion notifications, PR-activity subscriptions, or `Monitor` (no sleep loops). Keep working in the same run, without ending the turn to "check back" | Task notifications |

If a sub-skill isn't installed, that's a hard stop for the whole run, reported at Preflight. Never improvise a replacement workflow.
