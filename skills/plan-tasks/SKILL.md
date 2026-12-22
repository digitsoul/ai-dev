---
name: plan-tasks
description: Break a project build-plan milestone (docs/plans/<slug>/PLAN.md), spec, design doc, or conversation into a dependency-ordered vertical-slice task DAG (docs/plans/<slug>/tasks/M<N>-tasks.md or docs/tasks/<slug>.md) ready for /implement-tasks. Use for multi-task planning or /plan-tasks.
argument-hint: "[PLAN.md | spec] [M#]"
---
# Spec, Milestone & Conversation to Task DAG

Decompose a single `/plan-project` milestone, spec, design doc, or conversation into a dependency-ordered **task DAG** ready for `/implement-tasks` (or individually via `/implement-task`).

```text
Build Plan Milestone / Spec / Conversation ──▶ [1. Explore & Gate Prereqs] ──▶ [2. Seams & Context] ──▶ [3. Slices & DAG] ──▶ [4. User Quiz Gate] ──▶ [5. Write File(s)]
```

## Canonical Storage & Truth Rules

- **Build-plan milestone (`docs/plans/<slug>/PLAN.md`)**: Write the Task DAG to **`docs/plans/<slug>/tasks/M<N>-tasks.md`** (committed in git so it survives fresh sessions/VMs; becomes read-only historical record once `M<N>` is `done`).
- **Standalone (no parent `PLAN.md`)**: Default to **`docs/tasks/<slug>.md`** (or `<scratch_dir>/<slug>-tasks.md` only if the user explicitly asks for same-session ephemeral).
- **`<scratch_dir>`** is ephemeral, never-committed workspace: `.scratch/` in the repo root for Claude Code, Codex, and other CLIs (ensure it is in `.gitignore`), or `<artifact_dir>/scratch` in Antigravity.
- **Single-writer & DRY rule**: `PLAN.md` is the Single Source of Truth for product spec & milestones. Reference `PLAN.md#M<N>` in `Spec Context → Source` instead of re-copying the whole spec, and **never** mutate `PLAN.md` from `/plan-tasks` (if a spec change is needed, update `PLAN.md` via `/plan-project` Revise mode).

## 1. Gather Context & Explore (Read-Only)

- **Build Plan Milestone Intake** *(when pointed at a `/plan-project` file like `docs/plans/<slug>/PLAN.md`—or legacy `docs/plans/<slug>.md`—optionally with a milestone ID like `M2`)*:
  - Read **Section 1 (Product & Technical Spec)**, **Section 2 (Milestone Roadmap)**, and the target milestone section. Consult links in `Sources & References` on demand if deeper PRD/mockup/prototype details are needed for this milestone.
  - If no milestone ID is given, auto-select the **first unblocked** `not_started` or `in_progress` milestone (whose blocking milestones are all `done`). Scope the task DAG strictly to **one milestone** unless the user explicitly asks to combine milestones.
  - **Prerequisite & Open-Decision Check**:
    - Verify all blocking milestones are `done` (warn and confirm if any are incomplete).
    - Check `External / Manual` prerequisites: if any `[manual → /setup-wizard]` item is not yet provisioned, flag it and offer `/setup-wizard` (or confirm it is already ready).
    - Surface any `Risks & open decisions` listed on the milestone and resolve those needed to slice tasks cleanly (if a risky UI layout or state machine is still fuzzy, offer `/prototype` first).
- **Standalone Spec / Conversation**: Read the full spec/doc if provided; from conversation, synthesize decided points directly and ask only about genuine scope ambiguities.
- Read project context (`AGENTS.md` / `CLAUDE.md` / `GEMINI.md`, `docs/ARCHITECTURE.md` (legacy: `ARCHITECTURE_PLAN.md`), `docs/GLOSSARY.md`, `docs/decisions/`, `README`—whichever exist) first so task vocabulary matches the repo (use `docs/GLOSSARY.md` terms in task titles). If `PLAN.md` contradicts actual `main` code, flag the discrepancy explicitly.
- Inspect affected modules to identify:
  - **Existing testing seams** (public APIs, HTTP handlers, CLI entrypoints, UI shells)
  - **Prefactoring opportunities** (*"Make the change easy, then make the easy change"*)
  - **Shared hotspot files** (routers, registries, migrations/schemas, lockfiles) that constrain parallelism
  - **Project verification & E2E commands**: take them from the verification contract in `AGENTS.md` (`check` / `e2e` / `build`). If missing, add an early prefactor task that establishes them (and suggest `/project-context init`).

## 2. Spec Context & Testing Seams

- **Seams**: Prefer the highest, fewest existing public seams where external behavior is verifiable without coupling to internals (consult `/codebase-design` if module boundaries are unclear). When sourced from a build plan milestone, inherit its **Testing plan** (seams, automated scenarios, and exit gate).
- **Spec summary** *(pointer to `PLAN.md#M<N>` when sourced from a build plan; concise synthesis from conversation otherwise)*: Problem, Solution, Key Decisions (inline a concise schema/type/state-machine only when prose is ambiguous; avoid volatile code dumps), and **Out of Scope** (including the milestone's `Not in this milestone` deferrals).

## 3. Slice Tasks & Build the DAG

- **Default — Vertical Tracer Bullets**: Each task delivers a narrow, complete, independently verifiable behavior across layers (never horizontal "DB only / API only / UI only" slices) sized for one fresh context window. Put prefactoring in an early blocking task.
- **Exception — Wide Refactors (Expand–Contract)**: For mechanical repo-wide changes (column rename, shared type change), sequence as: **Expand** (add new beside old, green) → parallel **Migrate** batches by disjoint package/directory (blocked by Expand) → **Contract** (delete old, blocked by all Migrate batches).
- **Blocking Edges (`blocked_by`)**:
  - `logical`: Task B requires schema, API, module, or prefactor produced by Task A.
  - `shared-hotspot`: Two tasks touch the same hotspot file (router, migration, lockfile, shared registry). Serialize them with an explicit edge—or extract shared wiring into a small setup/final task—so parallel worktrees in `/implement-tasks` never collide.
- Number tasks in topological order (`T01`, `T02`, ...), verify the graph is **acyclic**, and group into **Execution Waves** (`Wave 1`: no blockers, `Wave 2`: unblocked after Wave 1, etc.).

## 4. Quiz Gate (Wait for Approval)

Present:
1. Concise **Spec Context & Testing Seams** *(plus milestone prerequisite & open-decision status when sourced from a build plan)*.
2. **DAG Overview Table**: `ID`, `Title`, `Type`, `Wave`, `Blocked By` (`logical` / `shared-hotspot`), `Owned Area`, `What it delivers`.
3. **Mermaid `flowchart LR`** showing waves and edges.

Confirm with the user before writing files:
- **Granularity** (split/merge any tasks?)
- **Seams & blocking edges** (genuine dependencies, safe parallel waves?)
- **Target output path**:
  - From a build plan: **`docs/plans/<slug>/tasks/M<N>-tasks.md`** *(Recommended)*
  - Standalone: **`docs/tasks/<slug>.md`** *(Recommended)*, `<scratch_dir>/<slug>-tasks.md` (same-session ephemeral), or chat-only.

**STOP** until the user approves. *(Only exception: when `/auto-deliver` runs this skill, the agent answers this gate itself through that skill's Decision Protocol, logs the answer, and writes to the Recommended path. When a user invokes `/plan-tasks` directly, it always stops here.)*

## 5. Write Approved Task DAG

Use the template below (keep `Owned area` as a lightweight hint for parallel worktree isolation; workers verify exact paths on disk):

```markdown
# Tasks: <Project / Feature / Milestone Title>

- **Status:** `active` *(marked `done` by `/implement-tasks` on completion; read-only history thereafter)*

## Spec Context
- **Source:** `docs/plans/<slug>/PLAN.md#M<N>` | <spec path or conversation summary>
- **Problem / Solution:** <user/system problem → end-to-end outcome>
- **Testing Seams:** <highest public seams to test at>
- **Key Decisions:** <key architectural, schema, or contract decisions>
- **Out of Scope:** <explicit exclusions and milestone deferrals>
- **E2E Verification:** `<check / e2e / build commands from AGENTS.md + milestone exit gate>`
- **Commit tag:** `(M<N>/T<NN>)` — every task commit is titled `<type>(M<N>/T<NN>): <summary>` so progress can be rebuilt from `git log` *(standalone file: write `(<slug>/T<NN>)` here instead, with the `<slug>` of `docs/tasks/<slug>.md`)*

## Dependency Graph & Waves
```mermaid
flowchart LR
  T01["T01: <title>"] --> T02["T02: <title>"]
  T01 --> T03["T03: <title>"]
  T02 --> T04["T04: <title>"]
  T03 --> T04
```

| Wave | Tasks | Notes |
| :--- | :--- | :--- |
| Wave 1 | `T01` | Foundation / prefactor |
| Wave 2 | `T02`, `T03` | Disjoint owned areas (parallel-safe) |
| Wave 3 | `T04` | Final wiring / integration |

## Tasks

### T01: <Task Title>
- **Type:** `feature` | `bug` | `refactor`
- **Status:** `ready` | `blocked` | `done (<commit-sha>)` *(set to `done` by `/implement-tasks` as each task merges)*
- **Blocked by:** None (can start immediately) | `T01 (logical | shared-hotspot: <reason>)`
- **Owned area:** `<module/dir or expected files>`
- **What to build:** <end-to-end behavior from the user/system perspective>
- **Acceptance criteria:**
  - [ ] <observable, verifiable criterion>
- **Verification:** `<targeted test command(s)>`
```

Report clickable link(s) to the written file and note that `/implement-tasks <path>` can execute the DAG end-to-end (including in a fresh session).