# Changelog

Why each skill rule exists. `/lessons-learned improve-skills` adds one line per skill change, with the evidence that motivated it.

## 1.4.0
- Added `auto-deliver`: runs `/plan-tasks` → `/implement-tasks` for milestones or tasks back to back without pausing. The agent answers each gate through a two-pass decision protocol, and the decisions are logged to a committed audit file. By default (`--ship merge`), each milestone is fully tested, committed, merged into the base branch locally with `--no-ff`, and pushed, with no PR or CI wait, so the next milestone starts from it. Hard stops (red tests, `BLOCKED` security verdict, missing manual prerequisites, a refused push) halt only the affected milestone.
- `implement-tasks`: new ship option "Merge to base & push (no PR/CI)".
- `plan-tasks`, `implement-tasks`, `implement-task`, `project-context`, `security-check`: say how their gates behave under `/auto-deliver`. Invoked directly, they still stop at every gate.

## 1.3.0
- Added `security-check`: layered security review (scanners → reviewer → milestone security considerations) that blocks shipping on unaccepted critical/high findings.
- Added `lessons-learned`: evidence-based lessons after each milestone, with `improve-skills` mode for updating these skills from repeated feedback.
- `implement-tasks` records a friction summary in the `PLAN.md` delivery record.

## 1.2.0
- Added `project-context` and `project-status`; grilling interview, backlog, walking-skeleton checklist and verification contract in `plan-project`; resumable runs with task-tagged commits; reviewer order with the spec check always kept; `codebase-design` audit mode.

## 1.1.0
- Made all skills portable across Claude Code and Antigravity (harness notes, `<scratch_dir>`, per-harness tool mappings); added `scripts/validate-skills.mjs` and CI.

## 1.0.0
- Initial 12 skills packaged as a Claude Code plugin marketplace.
