# Logic Prototype

A single, zero-dependency self-contained HTML file (a **shareable interactive sandbox**) that lets anyone—engineer, designer, PM, or domain expert—stress-test a state model, reducer, workflow, or data shape by pressing buttons and watching state change.

Use this when the question is about **business logic, state transitions, invariants, or data contracts**. If the question is about layout, visual hierarchy, or motion, use [`UI.md`](./UI.md) instead.

## When This Is the Right Shape

- *"Does this state machine handle retries, cancellations, and out-of-order events?"*
- *"Does this data model actually represent edge case X without weird hacks?"*
- *"What should the public actions/events and error boundaries look like before we freeze `PLAN.md`?"*
- Anything that looks fine on paper but exposes hidden bugs the moment you click through real scenarios.

## Process

### 1. State the Question Visibly

Before writing code, write one crisp paragraph stating **what model and what specific question** this sandbox tests. Put it directly in the visible header of the HTML page (not buried in a code comment) so anyone opening it immediately knows what to judge.

### 2. Isolate a Pure, Liftable Logic Module

Place the entire domain logic inside a dedicated `<script>` block (clearly marked `// === LIFTABLE LOGIC MODULE ===`) written as a small, pure module with **zero DOM, `window`, `document`, or button-handler references**.

Pick the shape that genuinely fits the problem:
- **Pure reducer**: `(state, action) => { state, event?, error? }` — best for discrete events and a single state object.
- **Explicit state machine**: finite states + legal transitions + explicit rejection reasons — best when *"which actions are legal right now?"* is core to the question.
- **Pure transform functions** over plain data types — best for pricing, scheduling, permissions, or rule engines.
- **Small self-contained class/store** — only when internal state lifecycle genuinely calls for it.

The UI shell calls into this module; nothing flows the other direction. When the question is settled, this pure module becomes the decision-rich contract lifted straight into `docs/plans/<slug>/PLAN.md` (`Architecture & Key Decisions`) and later into production code.

### 3. Build the Self-Contained HTML Sandbox

One plain HTML/CSS/JS file—no framework, no bundler, no CDN dependency, no server required. Works identically in Antigravity `generative_ui`, double-clicked `file://` from Claude Code/Codex/Cursor, a sandboxed artifact iframe, or emailed to a collaborator.

Use **domain language**, never code jargon, for every visible label and button. Structure top-to-bottom:

1. **Question Banner**: Title + the one-paragraph question from Step 1 + a `Reset` button.
2. **Live State Panel**:
   - Render the full relevant state as **labelled, human-readable fields** (badges for current phase/status, structured lists/cards—never a raw JSON dump as the primary view).
   - **Highlight what just changed** after every action (subtle flash/marker on modified fields + a 1-line plain-language summary of the last action's effect or **why an illegal action was rejected**).
   - Include a compact collapsible `<details>` block for **Transition Log / Raw State JSON** so engineers can inspect exact payloads and event history.
3. **Free-Play Action Controls**:
   - One button (plus minimal inline inputs if an action takes parameters) for every action, **always clickable**—do not silently hide illegal actions unless testing disabled UX; letting users try an illegal transition and seeing the explicit rejection rule proves the guard rails work!
4. **Guided Walkthrough Tabs**:
   - **3–5 concrete scenarios**, one per tab:
     - Happy path
     - Tricky domain edge case
     - Retry / undo / out-of-order event
     - Attempt at an illegal transition
   - Selecting a tab resets the model to that scenario's known initial state, shows a 1–2 sentence plain-language setup ("what to watch for"), and provides ordered **step buttons** (clicking each step dispatches that real action and advances the indicator).

**Visual craft**: Restrained, calm, high-readability UI—system font stack, neutral surfaces, generous whitespace, one accent color, semantic status pills (ok/warn/blocked). No distracting animations or gimmicks competing with state legibility.

### 4. Deliver & Verify

- Deliver using the Cross-Harness rules in [`SKILL.md`](./SKILL.md) (Antigravity: `generative_ui` HTML artifact; Claude Code / Codex / other CLIs: `.scratch/prototypes/<slug>.html`).
- Verify JS syntax and logic transitions before handing over (e.g., extract/run a quick `node -e` smoke check, or a headless Playwright/browser check, so there are zero runtime errors).
- Hand over with: the question being tested, where to open it, and the 2–3 awkward scenarios worth clicking first.

### 5. Capture the Decision (`capture`)

Once the user says *"yes, this model is right"* (or after iterating on broken assumptions they discovered):
1. Summarize the **verdict** and any edge cases surfaced during playtesting.
2. Extract the **liftable contract** (trimmed to the decision-rich core: states, transitions, invariants, data shape—NOT the throwaway HTML shell) for `docs/plans/<slug>/PLAN.md` (`Architecture & Key Decisions`, noted as prototype-validated).
3. Record a pointer to the prototype artifact or `prototype/<slug>` branch under `Sources & References`. Never commit the throwaway HTML shell to `main`.

## Anti-Patterns

- **Adding tests or a database.** Keep state strictly in memory (unless the question specifically tests persistence semantics, in which case use an isolated clearly-marked scratch store).
- **Blurring logic and DOM.** If the logic block touches `document` or element IDs, it is no longer liftable.
- **Requiring a framework, bundler, or dev server.** One self-contained HTML file beats a Vite app every time for logic prototyping.
- **Silently swallowing invalid actions.** Show *why* an action was rejected—that's where spec bugs hide.
- **Shipping the HTML shell to production.** Lift only the validated logic/contract; throw away the shell.
