# ai-dev

Personal collection of portable AI engineering skills following the standard [`agentskills.io`](https://agentskills.io) `skills/<name>/SKILL.md` format—compatible with **Antigravity**, **Claude Code**, **Codex**, and **Cursor**.

## Core Delivery Workflow

```text
Discussion / Spec / Docs
  ├── (optional) /prototype      ──▶ Throwaway Logic sandbox or divergent UI variants (off main)
  ▼
/plan-project                    ──▶ docs/plans/<slug>/PLAN.md (Single Source of Truth)
  ├── (if manual prereqs) /setup-wizard
  ▼  (one milestone at a time)
/plan-tasks <PLAN.md> [M#]       ──▶ docs/plans/<slug>/tasks/M<N>-tasks.md (Task DAG)
  ▼
/implement-tasks <M#-tasks.md>   ──▶ Integration branch + parallel worktrees (/implement-task)
                                     + atomic PLAN.md status update → PR → CI → Merge
```

## Skills Catalog

### Product Design & Planning
| Skill | Summary |
| :--- | :--- |
| [`prototype`](./skills/prototype/SKILL.md) | Build throwaway Logic (interactive state-machine/reducer HTML sandbox) or UI (radically divergent, high-craft variants behind a fixed visual picker) prototypes before locking a spec or writing production code. |
| [`plan-project`](./skills/plan-project/SKILL.md) | Synthesize a product/technical discussion, spec files, prototypes, or external docs into a finalized Spec & Milestone Build Plan (`docs/plans/<slug>/PLAN.md`), or revise an existing plan mid-project. |
| [`plan-tasks`](./skills/plan-tasks/SKILL.md) | Break a build-plan milestone, spec, or conversation into a dependency-ordered vertical-slice task DAG (`docs/plans/<slug>/tasks/M<N>-tasks.md` or `docs/tasks/<slug>.md`). |
| [`codebase-design`](./skills/codebase-design/SKILL.md) | Shared discipline for deep modules, minimal interfaces, and clean testing seams (`DESIGN-IT-TWICE.md`, `DEEPENING.md`). |

### Implementation & Debugging
| Skill | Summary |
| :--- | :--- |
| [`implement-tasks`](./skills/implement-tasks/SKILL.md) | Execute a task DAG on an integration branch (sequential + parallel git worktrees via `/implement-task`), update originating `PLAN.md` milestone status atomically, run E2E checks, and gate PR/CI/merge. |
| [`implement-task`](./skills/implement-task/SKILL.md) | Gated single-task workflow (bug, feature, or refactor): confirm root cause/plan & seams, red–green TDD, two-axis review, and atomic commit. |
| [`diagnosing-bugs`](./skills/diagnosing-bugs/SKILL.md) | Disciplined debugging loop for hard, flaky, or performance bugs: build a red repro loop, minimize, hypothesize, instrument, fix, and clean up. |
| [`confirm-diffs`](./skills/confirm-diffs/SKILL.md) | Require presenting proposed file diffs and waiting for explicit approval before creating, modifying, renaming, or deleting any file. |

### Operations, Deployment & Docs
| Skill | Summary |
| :--- | :--- |
| [`setup-wizard`](./skills/setup-wizard/SKILL.md) | Generate an interactive bash setup script (`template.sh`) that walks a human through manual steps (infra, third-party dashboards, `.env`, GitHub CI secrets, or cutovers). |
| [`git-commit-and-push`](./skills/git-commit-and-push/SKILL.md) | Stage and commit changes, sync with the remote branch (pull/rebase), resolve conflicts, and push to GitHub. |
| [`push-to-cloudflare`](./skills/push-to-cloudflare/SKILL.md) | Deploy static-asset or Worker web projects to Cloudflare Workers with preflight checks and Preview URL verification before publishing to production. |
| [`write-tutorial`](./skills/write-tutorial/SKILL.md) | Write a detailed, step-by-step technical tutorial (Markdown/Obsidian note) from threads, screenshots, docs, posts, or videos. |

## Installation

### Claude Code Plugin (local CLI and cloud sessions)
This repo is a Claude Code plugin marketplace. In Claude Code:
```
/plugin marketplace add digitsoul/ai-dev
/plugin install wenwei-skills@wenwei-skills-marketplace
```
For Claude Code on the web (cloud sessions), add the `digitsoul/ai-dev` marketplace and enable `wenwei-skills` at https://claude.ai/customize/plugins. Skills appear namespaced, e.g. `/wenwei-skills:plan-project`.

### Using `skills` CLI
```bash
# Install all skills
npx skills add digitsoul/ai-dev

# Or install a specific skill
npx skills add digitsoul/ai-dev --skill plan-project
```

### Manual Copy (Global or Per-Repo)
Clone this repository and copy the desired folder(s) from `skills/` into your agent's skills directory:
- **Claude Code:** `~/.claude/skills/` (global) or `.claude/skills/` (per-repo)
- **Antigravity:** `~/.gemini/skills/` (global) or `.agents/skills/` (per-repo)
- **Codex:** `~/.codex/skills/` (global) or `.agents/skills/` (per-repo)
