# UI Prototype

Build **genuinely divergent, high-craft versions** of a described UI piece—rendered full-size in realistic context behind a fixed visual picker ([`PICKER.md`](./PICKER.md))—so the user can flip through them live, react concretely (*"header from Editorial + density from Quiet"*), and pick or riff on a winner.

If the question is about state transitions, business rules, or data contracts rather than UI/layout/interaction, use [`LOGIC.md`](./LOGIC.md) instead.

## Operating Posture & Craft Bar

You are a senior design engineer running a real divergence exploration. Three tints of the same layout waste the picker; a sloppy variant fails on execution and teaches nothing about the direction it represents.

Hold **every** variant individually to a high craft bar:
- **Named divergence axes**: Each variant explores a genuinely different answer along a named axis—layout, information hierarchy, density, interaction model, motion story, or personality.
- **Real interactions & real copy**: Every button, tab, drawer, filter, or hover responds with realistic product-shaped copy, plausible names, and believable numbers. Zero lorem ipsum, zero dead controls, zero *"imagine this works."*
- **Motion discipline**: Use `ease-out` on entrances (never `ease-in`), keep UI transitions sub-300ms (modals, drawers, sheets, and toasts excepted), set deliberate `transform-origin`, prefer `transform`/`opacity` (clip-path and measured-height accordions excepted), and respect `prefers-reduced-motion`.
- **No shared `<Layout>` wrapper**: Sharing product tokens or an existing app header is great; forcing every variant through the same layout wrapper kills structural divergence.

## Workflow

### Phase 1 — Scope

One focused piece per run. If the request spans an entire app or multi-section dashboard, narrow it to the single highest-leverage surface/component, state which and why, and offer the rest as follow-up runs. Restate the brief in one sentence: what it is, where it lives, and what it must do.

### Phase 2 — Recon

Map the ground the variants must stand on before writing code:
- **Stack**: Framework, styling system (Tailwind, CSS Modules, vanilla CSS), motion library if any.
- **Tokens**: Project colors, radii, spacing, typography, shadows, easing/duration tokens. Variants *should* look native to the product—sharing tokens is not convergence.
- **Personality & frequency of use**: Calm daily-use power tool vs. expressive consumer moment? This bounds how bold a variant may go.
- **Surrounding context**: Background surface, neighboring elements, realistic container width.

If there is no existing project (greenfield/empty directory or pre-spec exploration), use a restrained default palette: crisp neutral grays, one accent color, and the system font stack.

### Phase 3 — Choose Divergent Directions

- Default **3 variants**; up to **5** when asked (`x5`) or when the design space is wide. More than 5 turns into noise.
- Give each variant a **descriptive direction name** (*Quiet*, *Editorial*, *Dense*, *Spatial*, *Command-First*, *Playful*) — **never** *"Variant A / B / C"* or *"Option 1 / 2 / 3"*.
- State each variant's **axis** in a crisp phrase before coding. No two variants may occupy the same axis position.
- **Anti-convergence check**: If two variants only differ in accent color, border radius, or copy, replace one with a genuinely different layout or interaction model. If two converged while building, cut one and say so honestly—two sharp directions beat three padded ones.

### Phase 4 — Choose Host Surface & Build the Picker Harness

Pick the host surface that gives the truest signal:

1. **In an existing app with a dev server**:
   - **Sub-shape A — Adjustment inside an existing page (preferred when a real host page exists)**: Mount variants on the real route gated behind `?v=` (or a dev-only check `process.env.NODE_ENV !== 'production'`). Keep the real header, sidebar, auth, and read data so variants are judged against real app density—not an empty vacuum. Stub all write mutations so nothing mutates real data.
   - **Sub-shape B — Isolated dev route (`/prototypes/<slug>`)**: Use for net-new top-level surfaces or standalone components (toast, command palette, pricing card, onboarding step). Put one file per variant plus a small harness file; nothing in production code imports from `/prototypes/`.
2. **Standalone / no dev server / pre-spec exploration**:
   - Build **one self-contained `.html` file** (inline CSS/JS, zero bundler/server) and deliver per the Cross-Harness rules in [`SKILL.md`](./SKILL.md): `<artifact_dir>/prototypes/<slug>-ui.html` via `generative_ui` in Antigravity, or `.scratch/prototypes/<slug>-ui.html` in Claude Code / Codex / other CLIs.

**Harness requirements (all surfaces):**
- Load [`PICKER.md`](./PICKER.md) and implement its floating pill picker **verbatim** (never restyle it with project tokens; switch to `data-position="top"` only if a variant sits at bottom-center).
- Render **one variant at a time, full size, inside realistic surrounding context** (a toast needs a page behind it, a card needs siblings, a button needs a form). Never render side-by-side postage-stamp thumbnails.
- **Variant switching is instant** (zero crossfade/transition on the stage—flipping is a 100+/session action). Only the picker's highlight pill slides.

### Phase 5 — Verify & Hand Off

Before showing the user:
1. Run or inspect the harness, flip through **every** variant, trigger its interactions and replay (`R`), and confirm zero JS/console errors.
2. If browser/DevTools/Playwright tooling is available (Antigravity: browser subagent; Claude Code: Playwright via Bash or a browser MCP), verify visually (and screenshot each variant if helpful). Never claim a visual check you did not run.

Present the tradeoff table and **stop — do not pre-pick a favorite**:

| # | Variant | Axis | When it's the right choice | Its cost |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Quiet | Minimal motion, borders over shadows | Daily-use tool where speed beats flair | Least memorable |
| 2 | Editorial | Generous whitespace, strong typographic hierarchy | High-stakes moment that deserves focus | Uses more vertical space |
| 3 | Dense | High information density, inline actions | Power users scanning many items at once | Busier first impression |

*(If the user asks which you'd pick, answer based on product personality and frequency of use—not aesthetics alone.)*

Close with:
- Where to view it (artifact preview, `.scratch/prototypes/<slug>-ui.html` + `open`/`xdg-open`, or `http://localhost:<port>/...`).
- Controls: `1–N`, `←`/`→`, and `R` (if replayable motion exists).
- Next commands: `riff <variant>`, `capture` (distill into `/plan-project`), or `keep <variant>`.

### Phase 6 — `riff`, `capture`, or `keep`

- **`riff <variant / mix>`**: Keep the harness intact, run Phase 3 again diverging *around* the direction (or hybrid mix) the user gravitated toward, and rebuild.
- **`capture`** *(pre-spec / `/plan-project` flow)*: Summarize the winning direction/mix and structural decisions (layout hierarchy, interaction model, key motion/density rules) to distill into `docs/plans/<slug>/PLAN.md` (`Architecture & Key Decisions` + `Sources & References`). Remove throwaway code from the working tree (or commit in-repo prototypes to a throwaway branch `prototype/<slug>`, never `main`).
- **`keep <variant>`** *(in-app promotion)*: Integrate the winning direction cleanly into its real production location using project conventions, tokens, error handling, and tests (never copy prototype shortcuts blindly—hand off complex wiring to `/implement-task` if appropriate). Delete the prototype surface and picker (unless `leave the picker` was requested) so nothing production imports from it, and run the project's checks.

## Anti-Patterns

- **Color/copy-only variants.** Real variants disagree on structure, hierarchy, or interaction model.
- **Side-by-side thumbnail grids.** Distorts scale, typography, and spacing; always render one variant full-size in realistic context.
- **Wiring real mutations.** Stub all writes; prototypes test feel, not backend persistence.
- **Merging prototype shells or picker chrome to `main`.** Always clean up or isolate on a throwaway branch.
- **Restyling the picker.** The picker is fixed harness chrome ([`PICKER.md`](./PICKER.md)), never a design contestant.
