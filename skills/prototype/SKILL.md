---
name: prototype
description: Build throwaway Logic (self-contained state-machine/reducer HTML sandbox) or UI (radically divergent, high-craft variants behind a live visual picker) prototypes to validate ideas before freezing a spec (/plan-project) or writing production code. Portable across Antigravity (generative_ui artifacts) and Claude Code / Codex / CLI agents (self-contained .html files). Use when testing UX layouts, interaction models, motion, state transitions, or data shapes, or invoking /prototype.
argument-hint: "[description] [xN] | riff <variant> | capture | keep <variant>"
---
# Throwaway Prototype

A prototype is **throwaway code that answers one concrete design question** before locking a spec (`/plan-project`) or writing production code (`/implement-tasks`). The question decides the shape.

```text
Design Question ──▶ [1. Pick Branch & Scope] ──▶ [2. Recon] ──▶ [3. Build Throwaway] ──▶ [4. Verify & Hand Off] ──▶ [5. Riff / Capture / Keep]
```

## Invocation Variants

| Invocation | Behavior |
| :--- | :--- |
| `/prototype` *(no request)* | Ask what design question, UI piece, or state model to prototype (or whether it's a Logic or UI question). |
| `/prototype <description>` | Full flow: scope → pick branch → recon → build (default **3** UI variants or **1** Logic sandbox) → verify → wait for choice. |
| `/prototype <description> x<N>` | Same for UI prototypes with `N` variants (capped at **5**). |
| `/prototype riff <variant / mix>` | New round: keep the harness, generate a fresh set diverging around the named variant or mix (e.g., `riff Editorial` or `riff header from B + density from Quiet`). |
| `/prototype capture` | Distill the validated verdict & liftable contract for `/plan-project` (`docs/plans/<slug>/PLAN.md`), then remove or archive the throwaway surface on `prototype/<slug>` (never `main`). |
| `/prototype keep <variant>` | In an existing app: promote the chosen variant into production code (following repo conventions, tokens, and tests—rewriting prototype shortcuts properly) and delete the prototype surface. |
| `/prototype keep <variant>, leave the picker` | Promote into production, keeping the dev-only prototype surface around. |

## 1. Pick a Branch (Progressive Disclosure)

Identify which question is being answered and load the matching reference file **before building**:

- **Logic Prototype** (*"Does this state machine, reducer, workflow, or data model handle awkward edge cases?"*) → read [`LOGIC.md`](./LOGIC.md).
- **UI Prototype** (*"What should this screen, component, layout, interaction, or motion feel like?"*) → read [`UI.md`](./UI.md) **and** [`PICKER.md`](./PICKER.md).

If a request spans **both** an unvalidated state model and an undecided UI, state that explicitly and prototype **Logic first** to settle the model, then **UI** on top of the validated flow.

## 2. Universal Hard Rules

1. **One focused question per run.** If the prompt is too broad (*"prototype the whole dashboard"*), narrow to the single highest-leverage piece/model, say why, and offer the rest as follow-up runs.
2. **Throwaway from day one — never merge prototype shells to `main`.** Prototypes are non-authoritative exploration. Only the **validated verdict and distilled contract** become truth (in `docs/plans/<slug>/PLAN.md`, or rewritten cleanly into production code on `keep`).
3. **Skip production plumbing, NOT craft.** No unit tests, no real DB writes, no backend mutations, no speculative abstractions. **Never** use that as an excuse for dead buttons, lorem ipsum, broken layouts, or sloppy motion—a sloppy variant teaches nothing about the direction it represents.
4. **Never leak into production.** Dev-only in-app routes/switchers must be gated off production builds and deleted on `capture`/`keep` (optionally archived on a `prototype/<slug>` branch as primary source).
5. **Verify before handover.** Check syntax, flip through every variant/walkthrough yourself, and confirm zero runtime/console errors before showing the user. Use browser/DevTools/Playwright tooling if available (Antigravity: browser subagent; Claude Code: Playwright via Bash or a browser MCP); never claim visual checks you did not run.

## 3. Cross-Harness Delivery (Antigravity, Claude Code, Codex, Cursor)

Adapt how standalone HTML prototypes (all Logic prototypes + greenfield/static UI prototypes) and in-app UI prototypes are delivered based on the tools available in your current environment:

| Prototype Surface | Antigravity *(`generative_ui` available)* | Claude Code, Codex, Cursor & other CLIs |
| :--- | :--- | :--- |
| **Standalone self-contained HTML** *(Logic Branch & static/greenfield UI)* | Write one self-contained `.html` artifact to `<artifact_dir>/prototypes/<slug>.html` (`UserFacing: true`, `RequestFeedback: false`) following `generative_ui` so it previews directly in the UI. | Write one self-contained `.html` file to `.scratch/prototypes/<slug>.html` (ensure `.scratch/` is in `.gitignore`; if not in a repo, use `${TMPDIR:-/tmp}/prototypes/<slug>.html`). Verify it headlessly with Playwright if available. Report the exact path and one-liner to open it (`open <path>` on macOS / `xdg-open <path>` on Linux / `start <path>` on Windows / double-click—zero server required). In Claude Code cloud/desktop sessions, also send or render the file to the user if a file-sharing tool exists. |
| **In-app UI prototype** *(Existing repo with dev server — see `UI.md`)* | Mount dev-only route or host-page `?v=` switcher; start dev server as a daemon if needed, verify via browser tooling if available, and provide the preview URL + `?v=` keys. | Mount dev-only route or host-page `?v=` switcher; start the dev server in the background (Claude Code: Bash `run_in_background`), verify with Playwright/browser MCP if available, and report the exact dev command, `http://localhost:<port>/...` URL, and `?v=` keys. |

> **Portability guard:** Standalone `.html` files must have **zero external build steps or server dependencies** and must work identically under `http://`, double-clicked `file://`, and sandboxed `srcdoc` iframes (Antigravity `generative_ui`, Claude artifacts) (see the safe URL/hash fallback in [`PICKER.md`](./PICKER.md)).

## 4. Handoff & Next Steps

After verification, present the prototype honestly and **stop—the choice belongs to the user**:
- **UI**: Present the tradeoff table (`# | Variant | Axis | When it's the right choice | Its cost`) without pre-picking a favorite.
- **Logic**: State the question tested, the free-play actions, and the edge-case walkthrough scenarios to click through.
- Close with where to open/view it, keyboard controls (`1–N`, `←`/`→`, `R` for UI), and available follow-ups: `riff`, `capture` (distill into `/plan-project`), or `keep` (promote into codebase).