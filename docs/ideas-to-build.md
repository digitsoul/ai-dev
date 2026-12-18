# Ideas to Build

Parked ideas for this skills workflow. Each entry records the problem, the proposed design, and open questions, so it can be picked up later without re-doing the analysis.

| # | Idea | Status |
| :--- | :--- | :--- |
| 1 | [Enforced approval gates](#1-enforced-approval-gates) | Parked (designed, not built) |
| 2 | [Other workflow gaps](#2-other-workflow-gaps) | Parked (not designed) |

---

## 1. Enforced Approval Gates

### Problem
Every "STOP and wait for approval" in the skills is an instruction the agent is asked to follow—nothing enforces it. Two observed failure modes:
- An environment's end-of-turn hook told the agent to commit and push even though the agent had promised to wait for the user.
- Permission rules alone are not a boundary: Claude Code's docs state that Bash rules match the command text, so a differently written command (e.g., `git -C . push`) can slip past a `Bash(git push *)` rule.

Any approval record the agent writes itself can also be faked by the agent. **Real enforcement needs something the agent cannot produce**: a prompt only the user can answer, a record created from the user's own message, or a server-side rule.

### Proposed Design: Three Layers
Installed per project by `/project-context init` (with user approval).

| Layer | Claude Code | Antigravity | What it guarantees |
| :--- | :--- | :--- | :--- |
| **A. Fixed permission rules** | `.claude/settings.json` — `ask`: `git push`, `gh pr merge`, merges via `gh api`, `wrangler deploy`, branch deletion; `deny`: force-push, reading `.env` and secrets | Terminal commands set to require review, with the same list as far as its settings allow | A confirmation prompt for the usual way of running each risky command |
| **B. Approval hook** | **UserPromptSubmit** hook: when the *user's* message approves a step ("approve", "go ahead", "ship it"…), it writes `.scratch/gates/approved.json` with a timestamp. Only user messages trigger it, so the agent cannot create the record. **PreToolUse** hook (`gate.mjs`): blocks push / merge / deploy / branch deletion unless a user approval exists from the last N minutes; otherwise forces Claude Code's permission prompt (`permissionDecision: "ask"`). | **PreToolUse** hook on `run_command` (configured in `.agents/hooks.json`) using the **same `gate.mjs`**, which reads both harnesses' input formats. If Antigravity has no prompt-submit hook event, fall back to always requiring review for those commands. | Shipping, deploying, and branch deletion cannot happen without the user, whatever the permission mode |
| **C. Server-side rule** | GitHub branch protection on `main`: changes only through a PR, the "Validate skills" check must pass, no force-pushes | Same | Nothing reaches `main` unchecked, whatever happens locally |

### Design Choices
- **Gate only risky actions by default**: push, merge, deploy, force-push, branch deletion, reading secrets. Locking every file edit until a plan is approved would get in the way, so that is an opt-in **strict mode** (edits blocked while a skill has marked the run "awaiting approval", until a user message approves it).
- **One script for both harnesses**: `gate.mjs` lives in `skills/project-context/guardrails/`; `init` copies it into `.claude/hooks/` and `.agents/hooks/`. It must check each part of a compound command (e.g., `cd app && git push`), as Claude Code's docs recommend.
- **Hooks never push the agent to ship**: installed hooks only block or ask; none tells the agent to commit or push.
- **Optional end-of-turn check**: a hook reminding the agent to run the `check` command before claiming "done" if files changed. Off by default.

### Open Questions (Verify Before Building)
- **Antigravity hook details**: exact config locations (docs mention `.agents/hooks.json` and `~/.gemini/config/hooks.json`; a guide mentions `~/.gemini/antigravity-cli/hooks.json`), the PreToolUse stdin schema (`toolCall` with `name` / `args`), and the **deny/ask output format**. Antigravity docs at `antigravity.google/docs/hooks` were not reachable from the cloud session where this was designed.
- **Antigravity prompt-submit hook**: does an equivalent of `UserPromptSubmit` exist? If not, layer B falls back to "always require review".
- **Terminal command policy names** in Antigravity settings (allow/deny lists, review mode).
- **Approval phrase detection**: which phrases count as approval, and how long an approval stays valid (proposal: 15 minutes, one ship action).
- **Branch protection**: set up by the user in GitHub → Settings → Branches (agent sessions may lack permission to change repo settings).

### Deliverables When Built
- `skills/project-context/guardrails/`: `gate.mjs`, `settings.claude.json` template, `hooks.antigravity.json` template, README.
- `project-context` `init`: offer to install guardrails (default: risky actions only; strict mode opt-in).
- README: a "Guardrails" section.
- Tests: feed sample Claude Code and Antigravity hook payloads to `gate.mjs` (compound commands, `git -C`, approvals present / expired / absent).

### References
- Claude Code permissions: https://code.claude.com/docs/en/permissions
- Claude Code hooks: https://code.claude.com/docs/en/hooks
- Claude Code settings: https://code.claude.com/docs/en/settings-reference
- Antigravity hooks: https://antigravity.google/docs/hooks
- Antigravity hooks guide: https://medium.com/google-cloud/a-developers-guide-to-agent-hooks-in-antigravity-cli-4c1440febd11

---

## 2. Other Workflow Gaps

Identified during the workflow gap analysis; not designed yet.

| Gap | Why it matters |
| :--- | :--- |
| **PR feedback loop** | `/implement-tasks` stops after merge or 2 CI auto-fixes; no step for working through human review comments, replying, and pushing fixes. |
| **Releases** | No versioning, changelog, tags, or release notes—merged milestones never become a versioned release. |
| **General deployment & rollback** | `/push-to-cloudflare` covers one platform and has no rollback step; nothing for staging vs production or other hosts. |
| **Database migrations** | No guidance for safe migrations (expand → migrate → contract), backfills, or rollback. |
| **Hotfix path** | A production bug must go through the full plan → integration-branch flow; no short path from fix to ship. |
| **Monitoring & logging** | No milestone asks "how will we know this works in production?"; no skill sets up error tracking or health checks. |
| **Dependency upkeep** | No routine for upgrading libraries and handling breaking changes. |
| **Project documentation** | Nothing updates user/API docs when a milestone ships. |
| **Skill behaviour tests** | `scripts/validate-skills.mjs` checks structure only; nothing confirms a skill stops at its gates or writes `PLAN.md` correctly (Claude Code's `claude plugin eval` could help). |
