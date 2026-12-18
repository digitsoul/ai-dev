---
name: setup-wizard
description: Generate an interactive bash setup script that walks a human through manual steps (infra, third-party dashboards, .env, GitHub CI secrets, or cutovers). Use for manual setup flows or /setup-wizard.
argument-hint: "[procedure to script]"
---
# Interactive Setup Wizard Generator

Build a step-by-step bash script that guides a human through manual procedures an agent cannot run alone (third-party dashboards, credential/SSH provisioning, `.env` population, GitHub CI secrets, or one-off cutovers).

The terminal UX is already solved in bundled [`template.sh`](template.sh) (screen-clearing progress headers, URL opening, masked secret prompts, idempotent `.env` upserts, `gh secret`/`gh variable` writes, and summary). Never hand-edit the library above the `STAGES` marker—only author the stages below it.

Wizards are ephemeral by default (save to scratch or `scripts/` and delete after use); commit only when the user wants a repeatable team onboarding/setup script.

## Process

### 1. Scope the Procedure
Read the repo first (`.env*`, `README`, `docker-compose*`, config templates, `.github/workflows/*` for every `secrets.*`/`vars.*` reference, and any migration/deploy scripts).

Present the ordered stage list to the user and confirm before writing code. For each captured value, establish:
- **Source**: where the human gets it
- **Destination**: `.env`, GitHub secret/variable, both, or action-only
- **Sensitivity**: secret (`ask_secret`) vs public (`ask`)

### 2. Map Exact Human Steps
For each stage, document the exact URL and UI navigation path (e.g., `Settings → Secrets and variables → Actions → New repository secret`). If a third-party UI path or command is uncertain, check docs or ask—never invent steps.

### 3. Author the Script
- Copy bundled [`template.sh`](template.sh) to the target path (`chmod +x`).
- Set `TOTAL_STAGES` and author one focused `stage` per step in dependency order using library helpers: `stage`, `say`/`step`, `open_url`, `ask`/`ask_secret`, `write_env`, `set_secret`/`set_var`, `pause`/`confirm`.
- Open the URL *before* prompting for its value, mask every secret with `ask_secret`, only push values CI actually references to `set_secret`, and gate every irreversible action with `confirm`.
- Keep each stage to one screenful so instructions never scroll away.

### 4. Static Verification & Handoff
- Run `bash -n <script>` (and `shellcheck <script>` if installed).
- Do **not** execute the wizard end-to-end yourself (it opens browsers and blocks on human input). Instead, statically verify every captured variable reaches its intended `.env` key or `secrets.*` name in CI.
- Tell the user the exact command to run it (and link it from `README` if committed for reuse).