---
name: plan-project
description: Synthesize a product/technical discussion, spec files, prototypes, or external docs into a finalized Spec & Milestone Build Plan (docs/plans/<slug>/PLAN.md) ready for milestone-by-milestone /plan-tasks execution, or revise an existing build plan mid-project. Use when finalizing a product build plan, defining milestones, or invoking /plan-project.
argument-hint: "[spec paths | URLs | PLAN.md to revise]"
---
# Project Spec & Milestone Build Plan

Synthesize a completed product, design, and technical discussion—and/or referenced files, prototypes, and external docs—into a living **Spec & Milestone Build Plan** (`docs/plans/<slug>/PLAN.md`), or revise an existing plan mid-project. Each milestone is sized for one `/plan-tasks` → `/implement-tasks` cycle.

```text
Inputs (Chat / Files / URLs / Prototypes / Existing Plan) ──▶ [1. Intake, Triage, Stack & Stress Test] ──▶ [2. Spec & Milestones] ──▶ [3. Approval Gate] ──▶ [4. Write Plan]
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
  - `/plan-project <url(s)>` — fetch external sources (Google Docs/Drive/Slides, or GitHub PRs/commits for context) via connected plugins, optionally combined with chat/files.
  - *GitHub is used for version control only: never read, create, or plan from GitHub Issues/Discussions. Bugs and ideas arrive via chat or files and are recorded in the plan's `Backlog`.*
- **Revise** *(`/plan-project docs/plans/<slug>/PLAN.md`)*: Read the existing build plan, repo state, and any new chat/file inputs. Keep `done` milestones immutable as historical record; revise upcoming (`not_started` / `blocked`) milestones, decisions, or scope, triage `Backlog` items (promote into a milestone, keep, or drop), and log major changes in `Revision Log`.
- **Capture to Backlog** *(`/plan-project docs/plans/<slug>/PLAN.md` + "add to backlog: …")*: Append the idea/bug to `## 4. Backlog` (with date and source) without re-planning, after showing the exact line to the user.

## 1. Multi-Source Intake, Exploration & Readiness Triage (Read-Only)

### Gather & Reconcile Inputs
- **Read all provided inputs**: conversation history, explicitly passed files/folders, prototypes, and referenced URLs/docs.
- **Decision recency & source precedence**:
  - Within a long conversation, later settled decisions override earlier abandoned ideas.
  - Across mixed sources, apply precedence: **latest explicit chat decisions > referenced specs/prototypes/external docs > existing codebase/repo docs**.
  - Never silently blend conflicting sources—flag genuine contradictions explicitly.
- **Explore existing codebase (if inside a repo)**: Read project context (`AGENTS.md` / `CLAUDE.md` / `GEMINI.md`, `docs/ARCHITECTURE.md` (legacy: `ARCHITECTURE_PLAN.md`), `docs/GLOSSARY.md`, `docs/decisions/`, `README`—whichever exist), and inspect existing public interfaces and test harnesses so plan vocabulary and testing seams match reality. Skip if greenfield with no repo yet.

### Readiness Triage (Be Explicit — Never Silently Fill Gaps)
Evaluate whether the gathered inputs settle three core pillars:
1. **Product goal & core user journeys** (problem, users, core flows)
2. **Stack & architecture**: every area `M1`–`M2` need is settled, checked against the list in [`STACK-AND-ARCHITECTURE.md`](./STACK-AND-ARCHITECTURE.md). Read that file now.
3. **Scope boundary** (what is in for this build vs. explicitly out of scope)

**Settled** means the user stated it, the user approved it, or the existing code already works that way. Anything an agent suggested and the user never answered is only *proposed*.

Act transparently based on maturity:
- **Ready** *(all three pillars settled)*: Run the [stress test](#stack-architecture--stress-test), then proceed to Step 2 → Approval Gate. Do **not** re-interview on settled questions.
- **Partial** *(1–3 specific blocking gaps or source contradictions)*: **Explicitly list what is missing or conflicting** (with exact source references), explain why it matters, and ask the user whether to resolve each item now (via a focused [brainstorm interview](#requirements-interview-brainstorm) scoped to those items) or record it as an explicit assumption/open decision before drafting. **Exception:** a stack or architecture gap that `M1`–`M2` need can't become an assumption; [decide it with the user](#stack-architecture--stress-test).
- **Too raw** *(major fundamentals undecided, e.g., a bare one-line idea with no spec/discussion)*: **STOP.** Do **not** fabricate a spec and do **not** silently switch into an interview. Explicitly tell the user which pillars are missing and offer: (a) a [brainstorm interview](#requirements-interview-brainstorm) now *(Recommended)*, (b) pointing to existing spec files/docs, or (c) clarifying informally here.
- **Prototype Trigger (`/prototype`)**: If a risky UI layout, complex user flow, or non-trivial state machine/data model is still fuzzy on paper, explicitly recommend running **`/prototype`** (Logic or UI branch) before locking the spec—or, if it belongs to a later milestone (`M3+`), record `Validate with /prototype before starting` under that milestone's `Risks & open decisions`.

*(Details in later milestones `M3+` that legitimately depend on learnings from `M1`–`M2` are not blockers—capture them in those milestones' `Risks & open decisions`.)*

### Requirements Interview (Brainstorm)
When the user accepts an interview:
1. **Invoke `/brainstorm`**, scoped to the missing pillars/gaps. Pass along what is already settled so it is not reopened.
2. **If `brainstorm` is not installed**, interview directly: work in rounds of about 4 numbered questions, each with your recommended answer, asking only what does not depend on another open question. Look up facts yourself, leave decisions to the user, show a sketch when a question is visual, and point out contradictions and edge cases as you find them. Continue until nothing that would change the plan is open, then summarize and ask the user to confirm.
3. **Return here**: once the user confirms the brief, re-run Readiness Triage on the enriched inputs and continue below. Never jump straight to writing the plan.

### Stack, Architecture & Stress Test
Follow [`STACK-AND-ARCHITECTURE.md`](./STACK-AND-ARCHITECTURE.md), after any product gaps are closed:
1. **Decide together** *(only if a stack or architecture area needed now isn't settled)*: ask about limits, compare 2–3 complete stacks with a recommendation, then draw the chosen architecture and walk one user journey through it.
2. **Stress-test the whole proposal** *(always, even when the user arrived with everything settled)*: check that spec, stack, and architecture fit together, and report only real problems, each with a fix.

Continue to Step 2 once the user has answered both.

## 2. Draft Spec & Vertical Milestones

### Distill, Stay DRY & Preserve Traceability
- **Distill key decisions** into Section 1 rather than copy-pasting bulky PRDs, docs, or prototypes.
- If a `/prototype` settled a decision, lift only its **validated verdict and decision-rich contract** (state machine, reducer, schema, or winning layout mix) into `Architecture & Key Decisions` (marking it as prototype-validated) and never commit the throwaway shell to `main`.
- Always include a **`Sources & References`** block linking back to original local files, Google Docs/Slides, GitHub PRs/commits, brainstorm briefs, or prototypes (or noting `"Distilled from conversation"`).

### Granularity & Slicing Rules
- **1 Milestone = 1 demoable vertical checkpoint = 1 `/plan-tasks` → `/implement-tasks` cycle** (roughly one shippable PR delivering end-to-end value, expanding to ~3–10 tasks later).
- **Vertical slices by default**: Each milestone cuts a complete, observable path across layers—never horizontal "DB only" or "UI only" phases.
- **Greenfield Walking Skeleton**: When starting from scratch, make `M1` a walking skeleton—minimal repo/tooling/CI plus one thin end-to-end path proving all layers connect and test cleanly. `M1`'s `What to build` must cover this checklist (adapted to the stack):
  - Repo layout, `.gitignore` (including `.scratch/`), runtime/version pinning, and dependency manifest + lockfile
  - Formatter + linter (+ typechecker where the language has one)
  - Unit/integration test runner with one real passing test at a public seam
  - E2E harness with one smoke test over the thin end-to-end path
  - CI workflow running **exactly the same commands** as local verification
  - Project context files via `/project-context init` (`AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/GLOSSARY.md`, `docs/decisions/`)
- **Verification Contract**: Every plan names the project's canonical commands—**`check`** (format/lint/typecheck/unit), **`e2e`**, and **`build`** (e.g., `npm run check`, `make e2e`)—in `Testing Strategy & Seams`, and `M1` records them in `AGENTS.md`. `/plan-tasks`, `/implement-task`, and `/implement-tasks` use these commands instead of guessing. For an existing repo lacking them, add a prefactor milestone or task to establish them.
- **Wide Refactors (Expand–Contract)**: For mechanical repo-wide migrations where vertical slices cannot land green, sequence milestones as **Expand** → **Migrate** → **Contract**.

### Boundary with `/plan-tasks` (Keep It High-Level)
- Specify **capabilities, external behavior, boundaries, and verification**, NOT task checklists, volatile file paths, or code dumps (leave file ownership, task slicing, and parallel waves to `/plan-tasks`).
- **Exception**: Inline a concise, decision-rich contract (data schema, API payload, state machine, or core type shape from a finalized design or `/prototype`) when prose alone would be ambiguous.

### Prerequisites, Testing & Progressive Sharpness
- **Prerequisites**: Separate **Blocking Milestones** (acyclic DAG edges) from **External / Manual Prerequisites** (cloud accounts, API keys, DNS, OAuth apps, datasets, third-party setup). Tag manual human setup steps with `[manual → /setup-wizard]`.
- **Testing Plan**: Anchor every milestone to the highest, fewest **public testing seams** (consult `/codebase-design` if module boundaries are unclear), key automated scenarios (happy path + critical edge/negative cases), and a concrete **Exit gate / demo check**.
- **Security considerations**: for milestones touching auth, permissions, personal data, payments, secrets, file uploads, or other untrusted input, add a short block: assets to protect, trust boundaries (where untrusted input enters), and 2–4 abuse cases. `/security-check` verifies them before shipping.
- **Progressive sharpness**: `M1`–`M2` should be sharp and ready for `/plan-tasks`; later milestones may carry explicit `Risks & open decisions` (including `/prototype` spikes) to resolve before starting them.

## 3. Approval Gate (Wait for Confirmation)

Present concisely:
1. **Product & Technical Spec Summary**: Sources, Problem, Solution, Primary Testing Seams, Out of Scope.
2. **Stack & Architecture**: the decision table and architecture diagram from the template. Below them, list separately the **agent's picks** and any **open decisions that are hard to undo**.
3. **Milestone Overview Table**: `Milestone`, `Title`, `Status`, `Blocked By`, `Manual Prereqs`, `Demoable Output`.
4. **Mermaid `flowchart LR`** showing milestone dependencies.
5. **Target File Path**: Canonical `docs/plans/<slug>/PLAN.md` committed in the repo (or `<scratch_dir>/plans/<slug>/PLAN.md` if no repo exists yet).

Confirm with the user:
- **Spec, sources & testing seams** accurate and complete?
- **Stack & architecture**: is this what you want to build on, including each of the agent's picks?
- **Open, hard-to-undo decisions** *(if any)*: decide now, or leave open? `/auto-deliver` stops at a milestone that needs one.
- **Milestone granularity & ordering** (split, merge, or reorder any milestones?)
- **Prerequisites & target path** correct?
- **Production deploys**: name each milestone marked `Deploys to production: Yes` and its target. Approving it lets `/auto-deliver` deploy it without asking again.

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
| Decision | Choice | Why | Rejected | Decided by | Hard to undo? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| <stack, architecture, domain, or UX decision> | <choice + major version> | <brief reason> | <option, or —> | `User` \| `Existing code` \| `Agent's pick` | Yes / No |

```mermaid
flowchart LR
  Client["<client>"] --> Service["<service>"] --> Store[("<data store>")]
```

- **Who owns what:** <component> — <responsibility and the data it owns>
- *(Inline concise schema / API contract / state machine ONLY when prose is ambiguous; note if validated via `/prototype`. Avoid volatile file paths or code dumps.)*

### Testing Strategy & Seams
- **Primary public seams:** <highest, fewest public boundaries where behavior is verified>
- **Verification layers:** <unit/integration/E2E strategy and test environment expectations>
- **Verification contract:** `check`: `<cmd>` · `e2e`: `<cmd>` · `build`: `<cmd>` *(recorded in `AGENTS.md`)*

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
  - **Deploys to production:** No *(or `Yes → <target>`; `/auto-deliver` deploys only if this says yes)*
- **Testing plan:**
  - **Seams:** <public boundaries verified>
  - **Automated tests:** <key happy-path, edge, and negative scenarios>
  - **Exit gate / demo check:** <concrete verification step(s) proving the milestone is shippable>
- **Security considerations:** None *(or assets · trust boundaries · abuse cases—required when the milestone touches auth, data, payments, secrets, or untrusted input)*
- **Risks & open decisions:** None *(or decisions/assumptions to resolve—e.g. via `/prototype`—before `/plan-tasks` starts this milestone; for an open decision, add `hard to undo: yes — <why>` or `hard to undo: no`)*
- **Delivery record:** *(populated by `/implement-tasks` on completion: branch/commit summary + verification result + friction summary; lessons in `docs/lessons/M<N>.md` via `/lessons-learned`)*

---

## 4. Backlog
> Unscheduled ideas and bugs captured from chat/files (never GitHub Issues). Triage in Revise mode: promote into a milestone, keep, or drop.

- `<YYYY-MM-DD>` — <idea or bug> *(source: chat | <file>)*

---

## 5. Revision Log
- `<YYYY-MM-DD>`: Initial finalized build plan.
```

## 5. Handoff

Report a clickable link to the written file and note the exact next step:
- If the repo has no project context files yet (`AGENTS.md`, `docs/ARCHITECTURE.md`), suggest `/project-context init` (for greenfield, it is part of `M1`).
- If the next ready milestone has `[manual → /setup-wizard]` prerequisites or an open `/prototype` item, call that out first.
- Point to `/plan-tasks docs/plans/<slug>/PLAN.md M1` (or the next ready milestone in Revise mode) to generate `docs/plans/<slug>/tasks/M1-tasks.md` for `/implement-tasks`.