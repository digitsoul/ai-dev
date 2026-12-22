---
name: implement-task
description: 'Gated single-task workflow (bug, feature, or refactor): confirm root cause/plan & seams, red-green TDD, two-axis review, atomic commit. Use for single tasks or /implement-task.'
argument-hint: "[task description | issue]"
---
# Single-Task Implementation Workflow

Follow this gated 7-step workflow for any individual bug fix, feature, or refactor. Never skip a user-approval gate unless the user combines steps (or `/implement-tasks` invokes this skill in Autonomous mode after master DAG approval, which satisfies Steps 1 & 3; under `/auto-deliver`, any remaining question is answered and logged through its Decision Protocol rather than asked).

```text
Bug     ──▶ [1. Confirm Root Cause] ──▶ (User Agrees) ──┐
                                                        ▼
Feature ──▶ [2. Explore Codebase] ────▶ [3. Plan & Seams Gate] ──▶ (User Approves)
                                                                         ▼
[7. Summary] ◀── [6. Atomic Commit] ◀── [5. Two-Axis Review & Fix] ◀── [4. Red→Green TDD]
```

## Step 1 — Bug Path: Confirm Root Cause

- Trace the exact failing code path from architecture docs and source files. For hard, flaky, or performance bugs where cause isn't obvious from reading code, invoke `/diagnosing-bugs` first to build a tight repro loop.
- Present **only the root cause** with clickable file/line links and concrete evidence.
- **STOP** and wait for root-cause agreement before proposing a fix plan *(unless the user explicitly asked for a fix proposal upfront)*.

## Step 2 — Feature / Refactor Path: Explore Codebase

- Inspect project context (`AGENTS.md` / `CLAUDE.md` / `GEMINI.md`, `docs/ARCHITECTURE.md` (legacy: `ARCHITECTURE_PLAN.md`), `docs/GLOSSARY.md`, `docs/decisions/`, `README`—whichever exist), existing patterns, types, seams, and test conventions, then proceed to Step 3.

## Step 3 — Plan & Testing Seams Gate

Present a concise plan:
- **Target Files**: Existing links + new files to create.
- **Approach**: Concrete changes and edge cases (consult `/codebase-design` if designing or reshaping module interfaces).
- **Testing Seams**: Public boundary/interface(s) where tests observe behavior (prefer highest/fewest existing public seams), with a one-line note on what each catches and skips.
- **Verification**: Exact test, lint/vet, typecheck, and build commands (prefer the `check` / `e2e` / `build` verification contract in `AGENTS.md`).
- **Open Choices** *(if any)*: Genuine UX or design tradeoffs.

**STOP** — do not modify any files until the user approves.

## Step 4 — Red → Green TDD Slices & Verify

1. **Red → Green, One Vertical Slice at a Time**:
   - **Bugs**: Write a failing seam test reproducing the bug first (confirm red), then apply the minimal fix to turn it green.
   - **Features/Refactors**: One behavioral slice at a time — write one failing seam test → confirm **red** → write minimal code to turn **green** → repeat. Avoid horizontal bulk tests before implementation.
   - Defer structural refactoring to Step 5. *(Exception: pure config, CI, docs, or CSS-only edits may skip red→green and verify via schema/lint/build/visual checks.)*
2. **Test & Mocking Discipline**:
   - Test **observable behavior through public interfaces** only — never private helpers, call counts, or DB side-channels when a public read exists.
   - **No tautological assertions**: expected values come from independent literals/specs, not recomputed with the implementation's formula. Include negative/regression assertions.
   - **Mock at system boundaries only** (external APIs, clock/RNG, external processes); prefer real test DBs and real internal collaborators.
3. **Verify**: Run typechecks, linters/vet, test suites, and builds for all touched layers until green.

## Step 5 — Two-Axis Subagent Review, Refactor & Fix

1. Check `git status -s` to ensure no unintended edits.
2. **Two-axis review of the task diff.** Pick the reviewer in this order:
   1. **Project-defined review**: a `code-review` skill in `.claude/skills/` or `.agents/skills/`, or review rules in `AGENTS.md`—instruct the reviewer to follow it.
   2. **Harness-provided reviewer**: Claude Code's built-in `/code-review` skill, or Antigravity's code-review agent.
   3. **Fallback**: an independent read-only review subagent (Claude Code: `Agent` tool, `subagent_type: "Explore"` or a general-purpose agent told to stay read-only; Antigravity: `research` subagent) using the rubric below.

   Options 1–2 cover the **Standards** axis only—they do not know the task spec. **Always run the Spec axis yourself** (or via a separate fallback subagent) against the approved plan / acceptance criteria. Classify findings as `CRITICAL`, `IMPORTANT`, `NIT` with file/line refs:
   - **Spec Axis**: Missing requirements, wrong behavior, or unrequested scope creep.
   - **Standards & Test Quality Axis**: Edge cases, races, state leaks, refactoring/simplification opportunities, repo conventions, and test anti-patterns (implementation-coupled mocks, tautological assertions, missing negative cases).
3. **Security axis (when relevant)**: if the task touches auth, permissions, user data, payments, secrets, file uploads, or other untrusted input, run `/security-check diff <base>` (scanners + security reviewer). Treat its `CRITICAL`/`HIGH` findings as `CRITICAL`.
4. Fix all `CRITICAL` and `IMPORTANT` findings (plus clean `NIT` refactors), add seam regression tests, and re-run all checks. For each finding fixed, search the codebase for the same pattern: fix matches inside the task's owned area, and report the rest in Step 7.

## Step 6 — Atomic Local Commit (If Git-Managed)

- If inside a git repo, stage **only** task files (`git add <paths>`, never `git add -A`) and commit locally with a clear message. Never push unless asked.
- **Commit title**: `<type>(M<N>/T<NN>): <summary>` when the task comes from a task DAG (e.g., `feat(M2/T03): add invoice export`; for a standalone `docs/tasks/<slug>.md`, `<type>(<slug>/T<NN>): <summary>`), so `/implement-tasks` and `/project-status` can rebuild progress from `git log`; otherwise `<type>: <summary>` following repo style.

## Step 7 — Final Summary

Report concisely with clickable links: (1) changed/created files, commit SHA, and Step 5 review fixes; (2) exact verification commands and pass/fail counts; (3) **friction** worth remembering, if any (plan rejected or corrected at a gate, unexpected rework, critical review findings)—`/implement-tasks` copies it into its run notes for `/lessons-learned`.