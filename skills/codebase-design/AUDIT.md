# Audit: Find & Rank Deepening Candidates

Read-only discovery of where the codebase would benefit most from deepening. Uses the vocabulary in [SKILL.md](SKILL.md) (**module**, **interface**, **depth**, **seam**, **adapter**, **leverage**, **locality**) and the dependency categories in [DEEPENING.md](DEEPENING.md).

```text
[1. Scope] ──▶ [2. Collect Signals] ──▶ [3. Shortlist & Classify] ──▶ [4. Rank & Present] ──▶ (User Picks) ──▶ [5. Hand Off]
```

## 1. Scope

- Invocation: `/codebase-design audit [area]`. With no area, audit the whole repo but report at most **5** candidates.
- Read project context first (`AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/GLOSSARY.md`, `docs/decisions/`) so candidates respect deliberate decisions.
- This mode **never edits files**. For large repos, fan out read-only exploration subagents per top-level area (Claude Code: `Agent` with `subagent_type: "Explore"`; Antigravity: `research` subagent).

## 2. Collect Signals

Gather evidence, not impressions:

| Signal | How to find it | Why it matters |
| :--- | :--- | :--- |
| **Shallow / pass-through modules** | Functions or classes that mostly forward calls; interfaces nearly as large as their implementation | Fails the deletion test—complexity is spread across callers |
| **Leaky interfaces** | Callers repeating the same setup, ordering rules, or error handling around a module | Knowledge that belongs inside the module |
| **Testing past the interface** | Tests mocking internals, asserting call counts, or reaching into private state | The seam is in the wrong place |
| **Duplicated logic** | Near-identical helpers across modules (often from parallel task workers) | Missing shared module; changes need N edits |
| **Change hotspots** | `git log --since=6.months --name-only --format= \| sort \| uniq -c \| sort -rn \| head -30` | High churn × poor depth = highest payoff |
| **Bug clusters** | `git log --since=6.months --oneline -i --grep='fix'` mapped to files | Defects concentrate where interfaces are unclear |
| **Change coupling** | Files that repeatedly change together across commits | A hidden module boundary |

## 3. Shortlist & Classify

For each candidate, record:
- **Modules involved** and the current interface callers must learn.
- **Deepening idea** in one sentence (what would move behind a smaller interface).
- **Dependency category** (in-process / local-substitutable / remote owned / true external) per [DEEPENING.md](DEEPENING.md), which decides the testing strategy.
- **Evidence** (signals above, with file links and numbers).

Drop candidates that contradict a recorded decision in `docs/decisions/` unless the evidence argues for revisiting it—then say so explicitly.

## 4. Rank & Present (Gate)

Present a ranked table and **stop**:

| # | Candidate | Leverage gain | Locality gain | Cost | Risk | Dependency category | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

- Rate gains/cost/risk as Low / Med / High with a one-line reason each.
- Rank by (leverage + locality) relative to (cost + risk); give your recommendation and why.
- Ask the user which candidate (if any) to pursue.

## 5. Hand Off

For the chosen candidate:
1. Optionally explore alternative interfaces with [DESIGN-IT-TWICE.md](DESIGN-IT-TWICE.md).
2. Route by size:
   - **Small, local** (one module, few callers) → `/implement-task` as a refactor.
   - **Wide or multi-step** → `/plan-tasks` using the Expand → Migrate → Contract pattern (or `/plan-project` Revise to add a refactor milestone).
3. If the audit uncovered a significant architectural decision, record it via `/project-context sync` (decision record) once the refactor lands.
