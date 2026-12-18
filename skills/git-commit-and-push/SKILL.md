---
name: git-commit-and-push
description: Stage and commit all changed files, sync with the remote branch (pull/rebase), resolve any merge or rebase conflicts, and push to GitHub. Use when the user asks to commit all changes and push, sync and push to GitHub, save and push their work, or commit/pull/resolve conflicts/push.
argument-hint: "[commit message hint]"
---
# Git Commit, Sync, and Push

Safely stage and commit all local changes, synchronize with the remote repository on GitHub, resolve any conflicts, and push the resulting commits.

## Workflow

### 1. Inspect Repository State

1. Identify the target git repository (default to the current workspace repo).
2. Run:
   ```bash
   git status -sb
   git log -n 5 --oneline
   ```
3. Check for blocking conditions before proceeding:
   - **In-progress rebase/merge**: If `git status` shows an unfinished rebase or merge, resolve or abort it (ask the user if unclear) before starting a new commit.
   - **Detached HEAD**: Stop and ask the user which branch they want to commit and push to.
   - **No local changes**: If `git status --porcelain` is empty:
     - Check if the branch has unpushed local commits (`git status -sb` shows `ahead`). If so, skip Step 2 and proceed to Step 3.
     - Otherwise, inform the user that the working tree is clean and already up-to-date, then stop.
   - **Sensitive or unwanted files**: Scan untracked/modified files for secrets (`.env`, credentials, private keys, tokens) or unintended artifacts. Warn the user and ask before staging if anything looks sensitive.
   - **Secret scan (after staging in Step 2)**: run the secrets check from `/security-check` on staged changes—`gitleaks git --staged --redact --no-banner` if installed, else its fallback pattern search. If anything is found, unstage it, show the redacted finding, and ask the user before continuing.

### 2. Stage and Commit Local Changes

Commit local changes *before* syncing with remote so work is safely recorded in git history.

1. Stage all changes (respecting `.gitignore`):
   ```bash
   git add -A
   ```
2. Inspect what is staged:
   ```bash
   git diff --cached --stat
   ```
   (Run `git diff --cached` for details if needed to write an accurate message.)
3. **Decide whether to skip CI (when on `main` or `master`)**:
   - If pushing directly to `main` or `master` and the repo has CI workflows (e.g., `.github/workflows/`), inspect the staged files:
     - **Skip CI** (append `[skip ci]` to the commit message): changes are strictly non-code/non-CI files that cannot affect builds or tests (e.g., documentation/Markdown, agent skill/rule folders such as `.agents/`, `.claude/skills/`, or `skills/` in a skills-only repo, or notes).
     - **Run CI** (do not add `[skip ci]`): changes touch source code, tests, dependencies/lockfiles, build/deploy scripts, runtime data/config, or `.github/workflows/`.
     - **If unsure** (mixed changes, config/data tweaks, or ambiguous impact): **ask the user** whether to skip CI before committing.
4. Write a clear, concise commit message that matches the repository's existing commit style (from `git log -n 5 --oneline`), summarizes what changed and why, and includes `[skip ci]` if decided in step 3.
5. Commit:
   ```bash
   git commit -m "<commit message>"
   ```

### 3. Sync with Remote

1. Fetch the latest remote refs:
   ```bash
   git fetch --prune
   ```
2. Check if the current branch has an upstream tracking branch:
   ```bash
   git rev-parse --abbrev-ref --symbolic-full-name @{u}
   ```
   - If **no upstream exists** (brand-new local branch), skip pulling and push with `-u origin <branch>` in Step 5.
3. Check whether the remote branch has new commits:
   ```bash
   git rev-list --count HEAD..@{u}
   ```
   - If `0`: the branch is already up-to-date with remote; proceed to Step 5.
   - If `> 0`: pull remote changes using rebase to keep history clean (since local commits have not been pushed yet):
     ```bash
     git pull --rebase
     ```
     *(If the user prefers merge commits or if rebasing is inappropriate for a shared branch, use `git pull --no-rebase` instead.)*

### 4. Resolve Conflicts (If Any)

If `git pull --rebase` (or `git pull --no-rebase`) stops due to conflicts:

1. List all conflicted files:
   ```bash
   git status --short
   ```
2. For each conflicted file:
   - Open and inspect the conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`).
   - Understand both sides (remote/upstream changes and local changes).
   - Resolve the conflict cleanly, preserving the intended behavior/content from both sides wherever possible.
   - If a conflict is genuinely ambiguous or involves critical business logic/data loss where intent is unclear, **stop and ask the user** before finalizing the resolution.
   - Verify no conflict markers remain in the file.
   - Stage the resolved file:
     ```bash
     git add <file>
     ```
3. Continue the sync operation:
   - For rebase:
     ```bash
     GIT_EDITOR=true git rebase --continue
     ```
     Repeat conflict resolution if subsequent commits also conflict.
   - For merge:
     ```bash
     git commit --no-edit
     ```
4. Confirm the working tree is clean with `git status -sb`.

### 5. Push to GitHub

1. Push to remote:
   - If upstream is configured:
     ```bash
     git push
     ```
   - If no upstream was configured:
     ```bash
     git push -u origin <current-branch>
     ```
2. Handling push failures:
   - **Non-fast-forward / rejected because remote updated**: Loop back to Step 3 (`git fetch` + `git pull --rebase` + conflict resolution) and retry `git push`.
   - **Never force-push** (`--force` or `--force-with-lease`) unless the user explicitly requests or approves it.
   - **Authentication / permission failure**: Report the exact error and stop (do not attempt interactive login).

### 6. Verify and Report

Run `git status -sb` and `git log -n 2 --oneline`, then report a concise summary to the user:
- Repository and branch pushed
- Commit hash and commit message
- Files committed (summary)
- Sync status (whether remote changes were pulled, and a brief note on any conflicts resolved)
- CI status (note if `[skip ci]` was used on `main`/`master`)