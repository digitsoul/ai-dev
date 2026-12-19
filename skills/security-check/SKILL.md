---
name: security-check
description: Portable security review for Claude Code, Antigravity, and other agents. Runs installed scanners (secrets, vulnerable dependencies, risky code patterns), then a reviewer (project-defined, harness-provided such as Claude Code /security-review, or the bundled checklist), and checks the plan's security considerations. Critical/high findings block shipping unless recorded as accepted risks. Use for /security-check, before shipping a milestone, or when a change touches auth, data, payments, secrets, or untrusted input.
argument-hint: "[diff [base] | full | deps]"
---
# Security Check

A layered security review that behaves the same in every harness: deterministic scanners first, an AI reviewer second, project-specific risks third. **Read-only**—it reports findings and never edits code unless the calling workflow (e.g., `/implement-task`) fixes them afterward.

```text
[1. Scope] ──▶ [2. Scanners] ──▶ [3. Reviewer] ──▶ [4. Project Risks] ──▶ [5. Triage vs Accepted Risks] ──▶ [6. Report & Verdict]
```

## Modes

| Mode | Scope | When |
| :--- | :--- | :--- |
| `diff [base]` *(default)* | Changes on the current branch vs `<base>` (auto-detect `main`/`master`) | Before shipping a task or milestone |
| `full` | Whole repository | Occasionally (e.g., every few milestones), or when adopting a repo |
| `deps` | Dependency manifests and lockfiles only | After adding or upgrading dependencies |

## 1. Scope

- Determine the changed files (`git diff --name-only <base>...HEAD`, plus staged/unstaged changes) or the whole repo for `full`.
- Read `AGENTS.md` (look for a `security` command in the verification contract and security guardrails), `docs/ARCHITECTURE.md` (trust boundaries, external integrations), the milestone's **Security considerations** in `PLAN.md` (if any), and `docs/security/accepted-risks.md`.

## 2. Scanners (Deterministic, Harness-Neutral)

If `AGENTS.md` defines a `security` command, run it first. Then run each scanner **only if it is installed** (`command -v <tool>`); never install tools without user approval. Record every skipped scanner in the report.

| Check | Preferred tools *(first available)* | Example (`diff` mode) |
| :--- | :--- | :--- |
| **Secrets** | `gitleaks`, `trufflehog` | `gitleaks git --log-opts="<base>..HEAD" --no-banner --redact` · staged only: `gitleaks git --staged --redact` |
| **Vulnerable dependencies** | `osv-scanner`, ecosystem auditors (`npm audit`, `pnpm audit`, `pip-audit`, `govulncheck`, `cargo audit`) | `osv-scanner scan source -r .` · `npm audit --audit-level=high` |
| **Risky code patterns** | `semgrep` | `semgrep scan --config auto --error --baseline-commit <base>` |

If no secrets scanner is installed, fall back to a quick pattern search over added lines and note the reduced coverage:
```bash
git diff <base>...HEAD | grep -nEi '^\+.*(AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|(api[_-]?key|secret|token|passw(or)?d)[[:space:]]*[:=])'
```

Never print full secret values—redact all but the first 4 characters.

## 3. Reviewer (AI Review of the Changes)

Pick the reviewer in this order:
1. **Project-defined**: a `security-review`/`security-check` skill in `.claude/skills/` or `.agents/skills/`, or security review rules in `AGENTS.md`.
2. **Harness-provided**: Claude Code's built-in `/security-review`. *(Antigravity has no built-in security reviewer at the time of writing—use option 3.)*
3. **Bundled checklist**: an independent read-only review subagent (Claude Code: `Agent` tool, `subagent_type: "Explore"` or a general-purpose agent told to stay read-only; Antigravity: `research` subagent) that reviews the changed code against [`CHECKLIST.md`](./CHECKLIST.md).

Even when option 1 or 2 runs, also check the **CI/CD, deployment, and dependency** sections of the checklist—harness reviewers often focus on application code only.

## 4. Project Risks

If the milestone has **Security considerations** (assets, trust boundaries, abuse cases), verify each abuse case is handled by the change (code path + test), or flag it as a gap.

## 5. Triage

- Classify each finding: `CRITICAL` · `HIGH` · `MEDIUM` · `LOW`, with confidence (`confirmed` / `likely` / `possible`) and file/line evidence. Drop findings you cannot tie to concrete code (no speculative "consider adding security").
- Compare against `docs/security/accepted-risks.md`:
  - A finding matching an **unexpired** accepted risk is reported as `accepted` and does not block.
  - An **expired** acceptance blocks again until renewed or fixed.

**Accepted-risk entry format** (added only with explicit user approval, never by an autonomous run such as `/auto-deliver`):
```markdown
## <short title>
- **Finding:** <scanner rule / checklist item + file:line>
- **Severity:** HIGH
- **Reason:** <why it is acceptable now>
- **Accepted by / on:** <user> / <YYYY-MM-DD>
- **Expires:** <YYYY-MM-DD>  *(max 90 days)*
```

## 6. Report & Verdict

Present:
1. **Verdict**: `PASS` · `PASS WITH WARNINGS` (only MEDIUM/LOW or accepted) · `BLOCKED` (any unaccepted CRITICAL/HIGH).
2. **Findings table**: `Severity | Confidence | Category | Location | Finding | Suggested fix`.
3. **Coverage**: scanners run vs skipped (with install hints), reviewer used, mode and scope.

**Blocking rule**: an unaccepted `CRITICAL` or `HIGH` finding blocks shipping (push, PR, merge, deploy) until it is fixed or the user explicitly accepts the risk (recorded as above). `MEDIUM`/`LOW` findings are reported and may be added to the plan's `Backlog`.

Write the full report to `<scratch_dir>/security/<date>-<mode>.md` (`.scratch/` in Claude Code; `<artifact_dir>/scratch` in Antigravity)—never commit raw scanner output, which can contain secrets.

## Integration Points

- `/implement-tasks` Phase 4 runs `/security-check diff <base>` as the review's **Security axis**; `BLOCKED` stops the ship gate.
- `/implement-task` Step 5 runs it when the task touches auth, permissions, user data, payments, secrets, file uploads, or other untrusted input.
- `/git-commit-and-push` runs the **secrets** check on staged files before committing.
- `/push-to-cloudflare` runs the **secrets** check on the assets directory during preflight.
- `/plan-project` adds **Security considerations** to milestones touching sensitive areas; `/project-context init` records an optional `security` command.
