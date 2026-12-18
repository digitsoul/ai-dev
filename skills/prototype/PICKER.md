# The Picker

The picker's appearance is **not a design decision** — it is this fixed spec. Copy the markup, CSS, and behavior verbatim; only the variant names, count, and optional replay button change per run. Keeping it identical across every project guarantees it always reads as harness chrome, never as part of the UI being evaluated. Do **not** restyle it with project fonts, brand colors, or theme switching.

It is a fixed dark frosted-glass pill at bottom-center, designed to stay legible over both light and dark pages.

## Markup

Place the sliding highlight span first, one button per named variant, then (only when at least one variant has entrance or state motion worth replaying) a hairline divider and replay button:

```html
<nav class="proto-picker" aria-label="Prototype variants">
  <span class="proto-picker-highlight" aria-hidden="true"></span>
  <button class="proto-picker-item" data-active aria-current="true">Quiet</button>
  <button class="proto-picker-item">Editorial</button>
  <button class="proto-picker-item">Dense</button>
  <span class="proto-picker-divider" aria-hidden="true"></span>
  <button class="proto-picker-item proto-picker-replay" aria-label="Replay animation (R)">↻</button>
</nav>
```

In a framework (React, Vue, Svelte, etc.), keep the exact class names, structure, and CSS below; only adapt the rendering syntax and gate the picker off production builds (`process.env.NODE_ENV !== 'production'`).

## Styles (Verbatim)

```css
.proto-picker {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 2147483647;
  display: flex;
  align-items: center;
  gap: 2px;
  padding: 4px;
  border-radius: 999px;
  background: rgba(10, 10, 10, 0.82);
  -webkit-backdrop-filter: blur(12px) saturate(1.4);
  backdrop-filter: blur(12px) saturate(1.4);
  box-shadow:
    0 0 0 1px rgba(255, 255, 255, 0.08) inset,
    0 8px 24px rgba(0, 0, 0, 0.24),
    0 2px 6px rgba(0, 0, 0, 0.12);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 13px;
  line-height: 1;
  -webkit-font-smoothing: antialiased;
  user-select: none;
  -webkit-user-select: none;
}

.proto-picker-highlight {
  position: absolute;
  top: 4px;
  left: 0;
  height: 28px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
}

/* Slide activates only after first paint (data-ready), so initial load does not animate. */
.proto-picker[data-ready] .proto-picker-highlight {
  transition:
    transform 250ms cubic-bezier(0.23, 1, 0.32, 1),
    width 250ms cubic-bezier(0.23, 1, 0.32, 1);
}

@media (prefers-reduced-motion: reduce) {
  .proto-picker[data-ready] .proto-picker-highlight { transition: none; }
}

.proto-picker-item {
  position: relative;
  display: flex;
  align-items: center;
  height: 28px;
  padding: 0 12px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: rgba(255, 255, 255, 0.55);
  font: inherit;
  white-space: nowrap;
  cursor: pointer;
  transition:
    color 150ms ease-out,
    transform 160ms cubic-bezier(0.23, 1, 0.32, 1);
}

@media (hover: hover) and (pointer: fine) {
  .proto-picker-item:hover {
    color: rgba(255, 255, 255, 0.85);
  }
}

.proto-picker-item:active {
  transform: scale(0.97);
}

.proto-picker-item:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.proto-picker-item[data-active] {
  color: #fff;
}

.proto-picker-divider {
  width: 1px;
  height: 16px;
  margin: 0 4px;
  background: rgba(255, 255, 255, 0.12);
}

.proto-picker-replay {
  padding: 0 10px;
  font-size: 14px;
}

.proto-picker[data-position="top"] {
  bottom: auto;
  top: 24px;
}
```

## Rules

- **Verbatim.** Do not restyle with project fonts, colors, or themes.
- **Highlight slides; variant swap is instant.** The pill highlight slides (`250ms cubic-bezier(0.23, 1, 0.32, 1)`) for spatial feedback on the picker, while the stage swaps variants with **zero transition**.
- **One allowed placement change:** If a variant occupies bottom-center (toast stack, bottom sheet, mobile dock), set `data-position="top"` on `.proto-picker` so it never overlaps the UI being judged.
- **Conditional replay:** Render `.proto-picker-divider` and `.proto-picker-replay` only when at least one variant has entrance/state motion worth re-triggering.

## Behavior Contract

- **Keyboard**: `1`–`N` jumps to variant; `←`/`→` cycles (wrapping around); `R` replays current variant. Ignore keydowns when focus is inside `<input>`, `<textarea>`, `<select>`, or `[contenteditable]`, or when `metaKey`, `ctrlKey`, or `altKey` is held.
- **State**: Clicking an item activates it; exactly one button carries `data-active` and `aria-current="true"`, and the highlight slides to match its position and width.
- **Persistence (portable across `http://`, `file://`, and sandboxed iframes)**: Read initial variant from `?v=2` (or `#v=2` fallback), defaulting to `1`. Persist selection via `history.replaceState` inside a `try/catch`, falling back gracefully to `#v=` or in-memory state when running under `file://` or a sandboxed `srcdoc` iframe (Antigravity `generative_ui`, Claude artifacts).
- **Re-mount**: Switching or pressing `R` re-mounts the variant cleanly so entrance animations re-run. Initial load positions the highlight without animating (`data-ready` added after first paint).

## Reference Wiring (Standalone HTML — Safe Everywhere)

Use this verbatim for standalone `.html` prototypes (works in Antigravity `generative_ui`, Claude artifacts, double-clicked `file://` from Claude Code/Codex/Cursor, and `http://localhost`). In a framework, preserve the exact contract using framework state, a keyed remount, and a layout effect for highlight measurement.

```js
// `variants` is an array of render functions (returning HTML strings or mounting into `stage`) in picker order.
const stage = document.getElementById('stage');
const picker = document.querySelector('.proto-picker');
const highlight = picker.querySelector('.proto-picker-highlight');
const items = [...picker.querySelectorAll('.proto-picker-item:not(.proto-picker-replay)')];
const replay = picker.querySelector('.proto-picker-replay');
let current = 0;

function moveHighlight() {
  const el = items[current];
  if (!el) return;
  highlight.style.width = el.offsetWidth + 'px';
  highlight.style.transform = `translateX(${el.offsetLeft}px)`;
}

function mount(i) {
  stage.innerHTML = '';
  // Clear first, render next frame so entrance animations re-run cleanly.
  requestAnimationFrame(() => {
    const out = variants[i](stage);
    if (typeof out === 'string') stage.innerHTML = out;
  });
}

function persistVariant(oneBased) {
  try {
    if (location.protocol === 'http:' || location.protocol === 'https:') {
      const url = new URL(location.href);
      url.searchParams.set('v', String(oneBased));
      history.replaceState(null, '', url);
      return;
    }
  } catch (_) {
    // Sandboxed iframe (e.g. Antigravity generative_ui or artifact srcdoc) or restricted origin.
  }
  try {
    location.hash = `v=${oneBased}`;
  } catch (_) {
    // Pure in-memory fallback when hash writes are blocked.
  }
}

function readRequestedVariant() {
  const fromQuery = parseInt(new URLSearchParams(location.search).get('v'), 10);
  if (fromQuery >= 1 && fromQuery <= variants.length) return fromQuery - 1;
  const hashMatch = location.hash.match(/(?:^|[#&])v=(\d+)/);
  const fromHash = hashMatch ? parseInt(hashMatch[1], 10) : NaN;
  if (fromHash >= 1 && fromHash <= variants.length) return fromHash - 1;
  return 0;
}

function setActive(i) {
  if (i < 0 || i >= variants.length) return;
  current = i;
  items.forEach((el, j) => {
    el.toggleAttribute('data-active', j === i);
    if (j === i) el.setAttribute('aria-current', 'true');
    else el.removeAttribute('aria-current');
  });
  moveHighlight();
  persistVariant(i + 1);
  mount(i);
}

items.forEach((el, i) => el.addEventListener('click', () => setActive(i)));
replay?.addEventListener('click', () => mount(current));
window.addEventListener('resize', moveHighlight);

document.addEventListener('keydown', (e) => {
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable) return;
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const num = parseInt(e.key, 10);
  if (num >= 1 && num <= variants.length) setActive(num - 1);
  else if (e.key === 'ArrowRight') setActive((current + 1) % variants.length);
  else if (e.key === 'ArrowLeft') setActive((current - 1 + variants.length) % variants.length);
  else if ((e.key === 'r' || e.key === 'R') && replay) mount(current);
});

setActive(readRequestedVariant());
// Enable the highlight slide only after first paint, so initial load does not animate.
requestAnimationFrame(() => requestAnimationFrame(() => picker.setAttribute('data-ready', '')));
```
