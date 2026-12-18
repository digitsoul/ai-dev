---
name: plan-project
description: Synthesize a product/technical discussion, spec files, prototypes, or external docs into a finalized Spec & Milestone Build Plan (docs/plans/<slug>/PLAN.md) ready for milestone-by-milestone /plan-tasks execution, or revise an existing build plan mid-project. Use when finalizing a product build plan, defining milestones, or invoking /plan-project.
argument-hint: "[spec paths | URLs | PLAN.md to revise]"
---
# Project Spec & Milestone Build Plan

Synthesize a completed product, design, and technical discussion—and/or referenced files, prototypes, and external docs—into a living **Spec & Milestone Build Plan** (`docs/plans/<slug>/PLAN.md`), or revise an existing plan mid-project. Each milestone is sized for one `/plan-tasks` → `/implement-tasks` cycle.

```text
Inputs (Chat / Files / URLs / Prototypes / Existing Plan) ──▶ [1. Intake & Readiness Triage] ──▶ [2. Spec & Milestones] ──▶ [3. Approval Gate] ──▶ [4. Write Plan]
```

## Canonical Storage & Truth Rules

Enforce this 4-tier source-of-truth hierarchy across `/prototype`, `/plan-project`, `/plan-tasks`, and `/implement-tasks`:

| Tier | Artifact | Canonical Path | Authority & Ownership |
| :--- | :--- | :--- | :--- |
| **0. Ground Truth** | Code & tests on `main` | Repo source | Current implemented reality. If `PLAN.md` disagrees with `main`, flag it explicitly. |
| **1. Product & Roadmap Truth** | Build Plan (`PLAN.md`) | `docs/plans/<slug>/PLAN.md` *(committed to `main`; fallback `<scratch_dir>/plans/<slug>/PLAN.md` if no repo exists)* | **Single Source of Truth** for product spec, decisions, contracts, milestones & status. Owned by `/plan-project`; `/implement-tasks` only updates milestone `Status` & `Delivery record` atomically on the milestone PR. |
| **2. Tactical Execution Plan** | Milestone Task DAG | `docs/plans/<slug>/tasks/M<N>-tasks.md` *(standalone: `docs/tasks/<slug>.md`)* | Subordinate to `PLAN.md#M<N>`. Owned by `/plan-tasks`; read-only history once `M<N>` ships. |
| **3. Throwaway Scratch** | Prototypes & run logs | `<scratch_dir>/prototypes/<slug>.html` or a `prototype/<slug>` branch; run logs in `<scratch_dir>/runs/<run-id>/` | **Non-authoritative — never merge to `main`.** Only validated decisions/contracts distilled into `PLAN.md` become truth. |

`<scratch_dir>` is ephemeral, never-committed workspace: `.scratch/` in the repo root for Claude Code, Codex, and other CLIs (ensure it is in `.gitignore`; outside a repo use `${TMPDIR:-/tmp}/scratch`), or `<artifact_dir>/scratch` in Antigravity.

## Modes & Invocation

- **Create (default)**:
  - `/plan-project` — distill from the current conversation.
  - `/plan-project <path(s)>` — read local/uploaded files or folders (PRDs, RFCs, schemas, mockups, prototypes, exported transcripts), optionally combined with current conversation.
  - `/plan-project <url(s)>` — fetch external sources (Google Docs/Drive/Slides, GitHub Issues/Discussions/PRs) via connected plugins, optionally combined with chat/files.
- **Revise** *(`/plan-project docs/plans/<slug>/PLAN.md`)*: Read the existing build plan, repo state, and any new chat/file inputs. Keep `done` milestones immutable as historical record; revise upcoming (`not_started` / `blocked`) milestones, decisions, or scope, and log major changes in `Revision Log`.

## 1. Multi-Source Intake, Exploration & Readiness Triage (Read-Only)

### Gather & Reconcile Inputs
- **Read all provided inputs**: conversation history, explicitly passed files/folders, prototypes, and referenced URLs/issues/docs.
- **Decision recency & source precedence**:
  - Within a long conversation, later settled decisions override earlier abandoned ideas.
  - Across mixed sources, apply precedence: **latest explicit chat decisions > referenced specs/prototypes/external docs > existing codebase/repo docs**.
  - Never silently blend conflicting sources—flag genuine contradictions explicitly.
- **Explore existing codebase (if inside a repo)**: Read project rules (`CLAUDE.md`, `GEMINI.md`, `AGENTS.md`—whichever exist), `ARCHITECTURE_PLAN.md`, `README`, glossary/ADRs, and inspect existing public interfaces and test harnesses so plan vocabulary and testing seams match reality. Skip if greenfield with no repo yet.

### Readiness Triage (Be Explicit — Never Silently Fill Gaps)
Evaluate whether the gathered inputs settle three core pillars:
1. **Product goal & core user journeys** (problem, users, core flows)
2. **Architecture & technical direction** (stack, core data/API boundaries, integrations—at least settled enough for `M1`–`M2`)
3. **Scope boundary** (what is in for this build vs. explicitly out of scope)

Act transparently based on maturity:
- **Ready** *(all three pillars settled)*: Synthesize directly and proceed to Step 2 → Approval Gate. Do **not** re-interview on settled questions.
- **Partial** *(1–3 specific blocking gaps or source contradictions)*: **Explicitly list what is missing or conflicting** (with exact source references), explain why it matters, and ask the user whether to resolve each item now or record it as an explicit assumption/open decision before drafting.
- **Too raw** *(major fundamentals undecided, e.g., a bare one-line idea with no spec/discussion)*: **STOP.** Do **not** fabricate a spec and do **not** silently switch into an interview. Explicitly tell the user which pillars are missing and ask how they want to proceed (e.g., run a structured Q&A interview first (or `/grill-me` if installed), point to existing spec files/docs, or explicitly ask to clarify them here).
- **Prototype Trigger (`/prototype`)**: If a risky UI layout, complex user flow, or non-trivial state machine/data model is still fuzzy on paper, explicitly recommend running **`/prototype`** (Logic or UI branch) before locking the spec—or, if it belongs to a later milestone (`M3+`), record `Validate with /prototype before starting` under that milestone's `Risks & open decisions`.

*(Details in later milestones `M3+` that legitimately depend on learnings from `M1`–`M2` are not blockers—capture them in those milestones' `Risks & open decisions`.)*

## 2. Draft Spec & Vertical Milestones

### Distill, Stay DRY & Preserve Traceability
- **Distill key decisions** into Section 1 rather than copy-pasting bulky PRDs, docs, or prototypes.
- If a `/prototype` settled a decision, lift only its **validated verdict and decision-rich contract** (state machine, reducer, schema, or winning layout mix) into `Architecture & Key Decisions` (marking it as prototype-validated) and never commit the throwaway shell to `main`.
- Always include a **`Sources & References`** block linking back to original local files, Google Docs/Slides, GitHub issues/PRs, or prototypes (or noting `"Distilled from conversation"`).

### Granularity & Slicing Rules
- **1 Milestone = 1 demoable vertical checkpoint = 1 `/plan-tasks` → `/implement-tasks` cycle** (roughly one shippable PR delivering end-to-end value, expanding to ~3–10 tasks later).
- **Vertical slices by default**: Each milestone cuts a complete, observable path across layers—never horizontal "DB only" or "UI only" phases.
- **Greenfield Walking Skeleton**: When starting from scratch, make `M1` a walking skeleton—minimal repo/tooling/CI plus one thin end-to-end path proving all layers connect and test cleanly.
- **Wide Refactors (Expand–Contract)**: For mechanical repo-wide migrations where vertical slices cannot land green, sequence milestones as **Expand** → **Migrate** → **Contract**.

### Boundary with `/plan-tasks` (Keep It High-Level)
- Specify **capabilities, external behavior, boundaries, and verification**, NOT task checklists, volatile file paths, or code dumps (leave file ownership, task slicing, and parallel waves to `/plan-tasks`).
- **Exception**: Inline a concise, decision-rich contract (data schema, API payload, state machine, or core type shape from a finalized design or `/prototype`) when prose alone would be ambiguous.

### Prerequisites, Testing & Progressive Sharpness
- **Prerequisites**: Separate **Blocking Milestones** (acyclic DAG edges) from **External / Manual Prerequisites** (cloud accounts, API keys, DNS, OAuth apps, datasets, third-party setup). Tag manual human setup steps with `[manual → /setup-wizard]`.
- **Testing Plan**: Anchor every milestone to the highest, fewest **public testing seams** (consult `/codebase-design` if module boundaries are unclear), key automated scenarios (happy path + critical edge/negative cases), and a concrete **Exit gate / demo check**.
- **Progressive sharpness**: `M1`–`M2` should be sharp and ready for `/plan-tasks`; later milestones may carry explicit `Risks & open decisions` (including `/prototype` spikes) to resolve before starting them.

## 3. Approval Gate (Wait for Confirmation)

Present concisely:
1. **Product & Technical Spec Summary**: Sources, Problem, Solution, Key Decisions, Primary Testing Seams, Out of Scope.
2. **Milestone Overview Table**: `Milestone`, `Title`, `Status`, `Blocked By`, `Manual Prereqs`, `Demoable Output`.
3. **Mermaid `flowchart LR`** showing milestone dependencies.
4. **Target File Path**: Canonical `docs/plans/<slug>/PLAN.md` committed in the repo (or `<scratch_dir>/plans/<slug>/PLAN.md` if no repo exists yet).

Confirm with the user:
- **Spec, sources & testing seams** accurate and complete?
- **Milestone granularity & ordering** (split, merge, or reorder any milestones?)
- **Prerequisites & target path** correct?

**STOP** until the user approves.

## 4. Write Approved Build Plan

Write the plan to the approved path using this canonical template (keep `### M<N>:` headings exact so `/plan-tasks` and `/implement-tasks` can reference `docs/plans/<slug>/PLAN.md#M<N>`):

```markdown
# Build Plan: <Product / Project Title>

> Single Source of Truth for spec & milestone roadmap. Expand one milestone at a time with `/plan-tasks docs/plans/<slug>/PLAN.md <M#>` (writes `docs/plans/<slug>/tasks/<M#>-tasks.md`) and ship with `/implement-tasks`.

## 1. Product & Technical Spec

### Sources & References
- <links/paths to originating PRD, Google Doc, GitHub issue, mockups, `/prototype` artifact/branch, or "Distilled from conversation">

### Problem & Solution
- **Problem:** <user or system problem>
- **Solution:** <end-to-end outcome from the user/system perspective>

### Core User Journeys
1. As a <actor>, I want <capability>, so that <benefit>.

### Architecture & Key Decisions
- <settled architectural, domain, UX, or stack decision + brief rationale>
- *(Inline concise schema / API contract / state machine ONLY when prose is ambiguous; note if validated via `/prototype`. Avoid volatile file paths or code dumps.)*

### Testing Strategy & Seams
- **Primary public seams:** <highest, fewest public boundaries where behavior is verified>
- **Verification layers:** <unit/integration/E2E strategy and test environment expectations>

### Out of Scope
- <explicit exclusions for this build plan>

---

## 2. Milestone Roadmap

```mermaid
flowchart LR
  M1["M1: <title>"] --> M2["M2: <title>"]
  M2 --> M3["M3: <title>"]
```

| Milestone | Title | Status | Blocked By | Manual Prereqs | Demoable Output |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `M1` | <Title> | `not_started` | None | None | <one-line demoable outcome> |
| `M2` | <Title> | `not_started` | `M1` | <item (`/setup-wizard`) or None> | <one-line demoable outcome> |

---

## 3. Milestones

### M1: <Milestone Title>
- **Status:** `not_started` *(values: `not_started` | `in_progress` | `done` | `blocked`)*
- **Prerequisites:**
  - **Milestones:** None *(or `M1`)*
  - **External / Manual:** None *(or `<credential/infra item> [manual → /setup-wizard]`)*
- **What to build:**
  - <high-level user/system capabilities and boundaries delivered by this milestone>
  - **Not in this milestone:** <explicit deferrals to later milestones>
- **Expected output:**
  - <concrete, observable/demoable state or artifact when this milestone lands>
- **Testing plan:**
  - **Seams:** <public boundaries verified>
  - **Automated tests:** <key happy-path, edge, and negative scenarios>
  - **Exit gate / demo check:** <concrete verification step(s) proving the milestone is shippable>
- **Risks & open decisions:** None *(or decisions/assumptions to resolve—e.g. via `/prototype`—before `/plan-tasks` starts this milestone)*
- **Delivery record:** *(populated by `/implement-tasks` on completion: branch/commit summary + verification result)*

---

## 4. Revision Log
- `<YYYY-MM-DD>`: Initial finalized build plan.
```

## 5. Handoff

Report a clickable link to the written file and note the exact next step:
- If the next ready milestone has `[manual → /setup-wizard]` prerequisites or an open `/prototype` item, call that out first.
- Point to `/plan-tasks docs/plans/<slug>/PLAN.md M1` (or the next ready milestone in Revise mode) to generate `docs/plans/<slug>/tasks/M1-tasks.md` for `/implement-tasks`.