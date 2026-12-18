---
name: confirm-diffs
description: Require presenting proposed file diffs to the user and waiting for explicit approval before creating, modifying, renaming, or deleting any file. Use when the user asks to confirm, preview, or review diffs before applying file edits, or requests approval-gated changes.
---
# Diff Review Before File Edits

When this skill is active, you MUST NOT create, modify, rename, move, or delete any file in the workspace without prior explicit user approval of the exact proposed diff.

## Workflow

1. **Read & Analyze (Read-Only)**:
   - Inspect target file(s) and surrounding context using read-only tools and commands only.
   - Do not run commands with filesystem side effects (e.g., formatters, code generators, `sed -i`, `mv`, `rm`, or dependency commands that modify manifests/lockfiles) before approval.

2. **Present the Exact Diff**:
   - Briefly state the intent, then show the exact proposed changes for every affected file:
     - **Modifications**: Present a standard unified diff (`diff` fenced code block) with the target file path, hunk headers (`@@ ... @@`), and ~3 lines of surrounding context.
     - **New files**: Show the target file path and the full proposed contents (as a unified diff from `/dev/null` or a clearly labeled new-file diff).
     - **Deletions / Renames / Moves**: Explicitly list the affected path(s) and target destination(s).
   - For multi-file changes, group all related diffs clearly in a single response so the user can review the full change set together.

3. **Wait for Explicit Approval**:
   - Stop immediately after presenting the diff and ask the user to approve or request changes.
   - **Never** apply the edit in the same turn that you propose it.

4. **Apply Exactly What Was Approved (or Iterate)**:
   - Execute file-modifying tools **only** after the user explicitly approves: Claude Code `Edit` / `Write` / `NotebookEdit`; Antigravity `replace_file_content` / `multi_replace_file_content` / `write_to_file`; or any file-altering shell command.
   - If the user approves only part of a multi-file change set, apply only the approved files.
   - If the user requests revisions, present an updated diff and wait for explicit approval again before modifying any file.
   - Apply **only** the approved changes—do not introduce extra unapproved edits, refactors, or reformatting.
   - If an edit cannot be applied cleanly (e.g., file contents changed), re-read the file and present a fresh diff for approval instead of improvising.

5. **Subsequent Edits**:
   - Approval covers only the specific diff shown. If follow-up fixes (e.g., after running tests or builds) require further file changes, repeat this workflow unless the user explicitly waives diff confirmation.

## Harness Tips

- **Claude Code**: Plan mode, or a permission mode that asks before edits, adds a harness-level safety net on top of this skill. This skill still applies in auto-accept modes: the gate is the user's approval of the diff, not the permission prompt.
- **Antigravity**: Prefer a review-before-apply / request-review agent setting where available; this skill still governs when you may call the edit tools.
