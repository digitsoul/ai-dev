---
name: colab-operator
description: Operate Google Colab environments via the `colab` CLI (`google-colab-cli`). Use when asked to create or manage CPU, GPU, or TPU sessions, run Python/shell on a remote Colab VM, sync files, automate environment setup (packages, auth, Drive), or export session history.
---
# Skill: Colab Session Operator

Operate Google Colab environments via the `colab` CLI: provision CPU, GPU, or TPU sessions, run Python/shell on the VM, sync files, and capture work as notebooks.

## Setup & PATH
- Install with `uv tool install google-colab-cli` (installs to `$HOME/.local/bin/colab`).
- **`$HOME/.local/bin` may not be on `PATH` by default** (e.g., on Antigravity remote and minimal cloud/container shells). If `command -v colab` fails, export it before invoking `colab`:
  ```bash
  export PATH="$HOME/.local/bin:$PATH"
  ```
- Version check is a subcommand (`colab version`), not `--version`.

## When to activate
- Creating or managing CPU, GPU, or TPU sessions.
- Running Python or shell on a remote Colab VM.
- Syncing files between local and remote Colab runtimes.
- Automating environment setup (packages, Drive sync).
- Exporting session history as a Jupyter notebook.

## Mental model (read this first)
- **A session == a live Jupyter kernel on a rented VM.** `colab new` allocates a billable VM; `colab stop` releases it. Sessions stay alive as long as the kernel is active, with the Colab backend automatically maintaining liveness.
- **Kernel state PERSISTS across `colab exec` / `repl` calls in the same session.** Each invocation reattaches to the *same* kernel (the kernel ID is cached in local state) and only closes the websocket on exit — it does **not** shut the kernel down. So imports, variables, and defined functions survive between separate `exec` commands. (`stop` and `restart-kernel` reset it.)
- **Default working directory is `/content`.** Every `exec`/`repl`/`run` `cd`s there first; prefer absolute paths (`/content/...`) for file work. For `colab ls/rm/upload/download`, absolute `/content/...` paths work and the default `ls` path is `content` (VM root).
- **`colab` is fire-and-forget.** Each command authenticates, does one thing, and exits.
- **Global flags go *before* the subcommand.** When using ADC auth or an isolated config file, place `--auth=adc` and/or `--config <path>` immediately after `colab` (e.g., `colab --auth=adc sessions`).


## Authentication
Choose the mode that matches the environment (see [Harness Notes](#harness-notes)):

- **Local CLI with OS keyring (default `--auth=oauth2`)** — e.g., Claude Code on macOS/Linux/WSL desktop:
  - Run `colab sessions` first; if already logged in, omit `--auth=adc` on all commands.
  - If not logged in, ask the user to complete the `colab` login flow interactively in their terminal (tokens persist in the OS keyring across commands). You can also use `--auth=adc` if ADC is already configured.
- **Headless / remote without OS keyring (`--auth=adc`)** — e.g., Antigravity remote, Claude Code on the web, or Linux containers:
  - **Always pass `--auth=adc` *before* the subcommand** (e.g., `colab --auth=adc sessions`).
  - **Why not default `--auth=oauth2`?** In `google-colab-cli` 0.8.1, `--auth=oauth2` prints a remote copy-paste URL (not a local browser flow), but environments without a working OS keyring (`keyring.backends.fail.Keyring`, priority 0) cannot persist tokens across commands.
  - **Check/prepare ADC credentials (non-interactive):**
    1. Check if `$HOME/.config/gcloud/application_default_credentials.json` already exists.
    2. If missing, check for a staged token file (e.g., `$HOME/upload/colab_token.json` on Antigravity remote, exported from a local keyring or ADC JSON). Convert it into ADC format without printing its contents:
       ```bash
       mkdir -p "$HOME/.config/gcloud"
       python3 -c '
       import json, pathlib, sys
       src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
       data = json.loads(src.read_text())
       data.setdefault("type", "authorized_user")
       dst.write_text(json.dumps(data, indent=2) + "\n")
       ' "$TOKEN_SRC" "$HOME/.config/gcloud/application_default_credentials.json"
       chmod 600 "$HOME/.config/gcloud/application_default_credentials.json"
       ```
       (On Antigravity remote, if `/home/antigravity/env-setup.sh` exists, you can run it instead.)
    3. If **both** are missing, do **not** run interactive `gcloud auth application-default login` or ask the user to paste tokens/codes into chat. Ask the user to provide/upload `colab_token.json` (or `application_default_credentials.json`) as a file, or configure ADC on their own machine.
- **Required scopes:** `openid`, `https://www.googleapis.com/auth/cloud-platform`, `https://www.googleapis.com/auth/userinfo.email`, and `https://www.googleapis.com/auth/colaboratory` (missing `colaboratory` or `userinfo.email` causes 401/403).
- **Verify auth in one shot:** `colab [--auth=adc] sessions` (read-only) or `colab [--auth=adc] whoami` (hidden debug command printing active email, scopes, audience, and expiry).
- **Never print, echo, or log token files.**
- **Do NOT confuse `colab auth` with CLI authentication.** `colab auth` injects *VM-side* GCP credentials into the running kernel (for in-VM BigQuery/GCS); it does not log the CLI into Google.

## Workflow
*Examples below write `colab <cmd>`. When using ADC auth (headless/remote), insert `--auth=adc` immediately after `colab` (before the subcommand), e.g., `colab --auth=adc new -s <name>`.*

### Provision
- `colab new -s <name>` (CPU). Add `--gpu A100` or `--tpu v6e1` for accelerators. **Always pass `-s <name>`** — an omitted name is auto-generated as a random 6-hex string.
- Supported `--gpu`: `T4`, `L4`, `G4`, `H100`, `A100`. Supported `--tpu`: `v5e1`, `v6e1`.
- **Gotcha**: an unrecognized `--gpu` value silently falls back to **A100** (which usually fails the next step). A `400` on `new` with an accelerator means no quota/entitlement on this account — fall back to `--gpu T4` or omit the flag for CPU.
- Accelerator availability is tier-gated; most accounts can only get CPU. Don't assume a GPU/TPU will allocate.

### Execute
- **Preferred**: `colab exec -s <name> -f <script.py>` runs a local script on the remote VM (read locally, sent to the kernel — no manual upload needed).
- **Piped code**: `echo "print(1)" | colab exec -s <name>` or `cat script.py | colab exec -s <name>`.

### Ephemeral one-shot jobs (`colab run`)
- `colab run [--gpu T4] [--tpu v6e1] [--keep] [-s NAME] script.py [args...]` = `new` + `exec` + `stop` in one command. It provisions a fresh VM, runs the script with `sys.argv` and `__name__ == "__main__"` set like native `python script.py args`, then tears the VM down (unless `--keep`).
- **Exit codes propagate**: an uncaught exception or `sys.exit(N)` makes `run` exit non-zero (CPython semantics).
- **Stream separation**: `run` writes `[colab] ...` chatter to **stderr** and script output to **stdout** — so `colab run job.py > out.txt` captures only stdout.
- A nonexistent script path exits non-zero **before** allocating a VM (no wasted compute).

### Automate & Drive workaround
- `colab install -s <name> pkg1 pkg2` — installs via `uv pip install --system`, falling back to `pip`. Also `colab install -s <name> -r requirements.txt`.
- `colab auth -s <name>` — VM-side GCP creds (interactive; not agent-runnable).
- `colab drivemount -s <name> [PATH]` — mounts Drive at `/content/drive` (interactive; not agent-runnable). **Workaround:** use a Google Drive CLI/integration available in the harness (see [Harness Notes](#harness-notes)) to transfer files between your host and Drive (e.g., the `Colab/` folder), and `colab upload` / `download` to sync with `/content` on the Colab VM.

### Inspect & report
- `colab help` (or `colab help <cmd>`) lists/explains commands.
- `colab sessions` lists server-side assignments and auto-prunes stale local entries. Orphans with no local record show as `[?]`.
- `colab status [-s <name>]` shows hardware, IDLE/BUSY, and last execution.
- `colab log -s <name> [-n 20] [-t TYPE]` shows recent structured events; useful when a task fails.
- `colab log -s <name> -o summary.ipynb` exports the session as a notebook (also `.md`, `.txt`, `.jsonl` by suffix).
- `colab url -s <name>` prints a browser URL attaching the Colab web UI to your existing CLI session.
- `colab skill` / `colab readme` print the bundled upstream skill and README.

## Safety
- **Always `colab stop -s <name>` when done** — idle VMs burn compute units. `colab run` (without `--keep`) self-cleans even if the script errors.
- Local state lives in `~/.config/colab-cli/sessions.json` (settings in `settings.json`, history in `history/*.jsonl`). Don't edit by hand.
- **Isolate parallel/agent runs** with `--config <path>` before the subcommand (e.g., `colab --config /tmp/agent.json new -s job`, or `colab --auth=adc --config /tmp/agent.json new -s job`).

## Recovery
- "Session not found" / 404 / 401 on exec: the backend pruned the VM or credentials expired. `exec`/`repl` clean up stale local state automatically — run `colab whoami` and `colab sessions`, then re-create with `colab new -s <name>`.
- Execution timeout or wedged kernel: `colab restart-kernel -s <name>` (keeps the VM, resets the kernel), or `stop` then `new`.

## Harness Notes

| Aspect | Claude Code | Antigravity |
| :--- | :--- | :--- |
| `PATH` for `colab` | `$HOME/.local/bin` usually on `PATH` locally; export if missing or in cloud sessions | Export `PATH="$HOME/.local/bin:$PATH"` before invoking `colab` |
| Default CLI auth | Local desktop: `--auth=oauth2` (OS keyring); cloud/headless: `--auth=adc` | Remote VM: always `--auth=adc` (no OS keyring) |
| Staged ADC token | `~/.config/gcloud/application_default_credentials.json` or a user-supplied path | `$HOME/upload/colab_token.json` (or `/home/antigravity/env-setup.sh`) |
| Drive sync workaround | Local Drive folder, `gdrive` CLI (if installed), or Drive MCP + `colab upload`/`download` | Connected `gdrive` CLI + `colab --auth=adc upload`/`download` |