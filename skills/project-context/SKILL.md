---
name: project-context
description: Create and maintain a repo's agent context—AGENTS.md (rules + verification commands), CLAUDE.md pointer, docs/ARCHITECTURE.md, docs/GLOSSARY.md, docs/decisions/—and recommend skills and best-practice guidance for the stack. Use for `/project-context init` on a new or existing repo, `/project-context sync` after a milestone ships (called by /implement-tasks), or when context files are missing or stale.
argument-hint: "init | sync [milestone or diff range]"
---
# Project Context (Init & Sync)

Every planning and implementation skill starts by reading the project's context files. This skill creates them (`init`) and keeps them true as the code evolves (`sync`), so agents in any harness share one accurate picture of the repo.

```text
init: [1. Explore (read-only)] ──▶ [2. Skills & Best-Practice Scan] ──▶ [3. Draft Files] ──▶ [4. Approval Gate] ──▶ [5. Write]
sync: [1. Read diff + existing context] ──▶ [2. Detect drift] ──▶ [3. Minimal updates] ──▶ [4. Commit on current branch]
```

## Canonical Files

| File | Purpose | Rules |
| :--- | :--- | :--- |
| `AGENTS.md` | **Single source of agent rules**: project overview (3–5 lines), verification contract, conventions, recommended skills, guardrails | Read natively by Antigravity, Codex, Cursor. Keep under ~150 lines; link to docs instead of duplicating them. |
| `CLAUDE.md` | Pointer so Claude Code loads the same rules | Contains `@AGENTS.md` plus only genuinely Claude-Code-specific notes. Never duplicate rules. |
| `GEMINI.md` | *Optional* Antigravity-only overrides | Create only if a real Antigravity-specific rule exists; Antigravity already reads `AGENTS.md`. |
| `docs/ARCHITECTURE.md` | Module map, data flow, public seams, dependency categories, where tests observe behavior | Describe stable boundaries, not volatile file lists. Legacy name `ARCHITECTURE_PLAN.md`: read it, and offer to migrate it on `init`. |
| `docs/GLOSSARY.md` | Domain terms → precise meaning (and terms to avoid) | Shared vocabulary for plans, tasks, code, and `/codebase-design`. |
| `docs/decisions/NNNN-<slug>.md` | Short decision records (Context · Decision · Consequences · Status) | One per significant, hard-to-reverse decision; link back to `PLAN.md` where it was made. |

### `AGENTS.md` Template

```markdown
# <Project Name>

<3–5 line overview: what it is, who uses it, main stack.>

## Verification Contract
| Purpose | Command |
| :--- | :--- |
| `check` (format, lint, typecheck, unit) | `<cmd>` |
| `e2e` | `<cmd>` |
| `build` | `<cmd>` |
| `security` *(optional)* | `<cmd>` (e.g., `gitleaks git --redact && osv-scanner scan source -r .`) — used by `/security-check` |
| Dev server *(if any)* | `<cmd>` → `http://localhost:<port>` |

## Conventions
- <naming, layout, error handling, testing conventions that are not obvious from the code>

## Context Docs
- Architecture: `docs/ARCHITECTURE.md` · Glossary: `docs/GLOSSARY.md` · Decisions: `docs/decisions/` · Plans: `docs/plans/`

## Recommended Skills & Guidance
- `<skill or guide>` — <when to use it in this repo>

## Guardrails
- <things agents must never do here, e.g., edit generated files, touch migrations without a plan>
```

## `init` — Create Context for a Repo

### 1. Explore (Read-Only)
- Read existing `README`, any existing `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` / `ARCHITECTURE_PLAN.md`, manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, …), CI workflows, test/E2E setup, and `docs/plans/*/PLAN.md` decisions.
- Identify the **verification contract**: the real `check`, `e2e`, and `build` commands (from scripts and CI). If one is missing or local and CI commands disagree, record it as a gap—never invent a command.
- Map modules, public seams, and external dependencies for `docs/ARCHITECTURE.md`; harvest domain terms for `docs/GLOSSARY.md`; list settled decisions worth a decision record.
- Use a read-only exploration subagent for large repos (Claude Code: `Agent` with `subagent_type: "Explore"`; Antigravity: `research` subagent).

### 2. Skills & Best-Practice Scan
Find skills and guidance that would raise development quality for **this** stack, and recommend—never install—them:
1. **Already available**: list the skills the agent can use now (its skill list), including this repo's workflow skills, and map each relevant one to when it applies here (e.g., `/diagnosing-bugs` for the flaky E2E suite).
2. **Discoverable**: search for skills/plugins matching the detected stack and practices (framework, language, testing, accessibility, security, performance, deployment target):
   - *Claude Code*: installed plugin marketplaces (`/plugin` → Discover), skill search tools if present (e.g., `SearchSkills`), and project/global `.claude/skills/`.
   - *Antigravity*: the Customizations panel (skills, rules, plugins), `.agents/skills/`, and `~/.gemini/config/skills/`.
   - *Any harness*: the `npx skills` registry and official framework docs (via Context7 or web search) for current best practices.
   - *Security tooling*: check which scanners `/security-check` can use (`gitleaks`, `osv-scanner` or the ecosystem auditor, `semgrep`) and recommend installing missing ones; propose a `security` command for the verification contract.
3. **Guidance to record**: distill stack-specific best practices that the code already follows (or should, per official docs) into `AGENTS.md → Conventions`, citing sources. Prefer a few high-signal rules over generic advice.
4. Present recommendations as a table: `Skill / Guide | Source | Why it helps here | Action (install / reference / skip)`. Install anything only after explicit user approval, using the harness's normal mechanism.

### 3. Draft Files
- Draft every missing file from the templates above; for existing files, draft **minimal diffs** that preserve the user's content.
- `CLAUDE.md` → `@AGENTS.md` (+ Claude-specific notes only). If `CLAUDE.md` already holds rules, move them into `AGENTS.md` and leave the pointer.
- If `ARCHITECTURE_PLAN.md` exists, propose moving it to `docs/ARCHITECTURE.md` (git `mv` + reference updates).
- Ensure `.gitignore` contains `.scratch/`.

### 4. Approval Gate
Present: files to create/modify (with paths), the verification contract (and any gaps), the skills & guidance table, and the decision records proposed. **STOP** until the user approves (they may approve a subset).

### 5. Write & Report
Write the approved files only. Do not commit unless asked (suggest `/git-commit-and-push`). Report links to each file, verification gaps to fix (e.g., "no E2E harness → add a prefactor task"), and recommended skills awaiting installation.

## `sync` — Keep Context True After Changes

Called by `/implement-tasks` Phase 4 (before the plan-completion commit), or manually after significant changes. Runs on the **current branch** so doc updates merge atomically with the code.

1. **Inputs**: the diff (`git diff <base>..HEAD`), the milestone/task spec, and all canonical files.
2. **Detect drift** only where the diff changed reality:
   - new/renamed/removed modules, seams, or external dependencies → `docs/ARCHITECTURE.md`
   - new domain terms or renamed concepts → `docs/GLOSSARY.md`
   - a significant, hard-to-reverse decision made during delivery → new `docs/decisions/NNNN-*.md`
   - changed verification commands, conventions, or guardrails → `AGENTS.md`
3. **Minimal updates**: edit only affected sections; never rewrite files wholesale or restate code. If nothing drifted, change nothing and say so.
4. **Commit** the doc updates as one clean commit on the current branch (`docs: sync project context for <milestone>`). When called standalone, show the diff and wait for approval first (when `/implement-tasks` calls it, including under `/auto-deliver`, it commits directly).

## Rules
- Context files describe **stable truth**; plans (`docs/plans/`) describe intent. Never copy `PLAN.md` content into them—link it.
- Never invent commands, conventions, or decisions; mark unknowns as gaps.
- Never include secrets, tokens, or internal hostnames.
