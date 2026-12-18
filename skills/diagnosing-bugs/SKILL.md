---
name: diagnosing-bugs
description: 'Disciplined debugging loop for hard, flaky, or performance bugs: build a red feedback loop, minimize, hypothesize, instrument, fix, and clean up. Use for tough bugs or /diagnosing-bugs.'
argument-hint: "[bug symptom]"
---
# Diagnosing Bugs

Use this 6-phase loop for hard, flaky, production, or performance bugs. Never jump straight to guessing before a tight, red-capable feedback loop exists.

```text
[1. Build Red Loop] ──▶ [2. Reproduce & Minimize] ──▶ [3. Rank Hypotheses] ──▶ [4. Instrument] ──▶ [5. Fix + Seam Test] ──▶ [6. Cleanup]
```

## Phase 1 — Build a Tight Red-Capable Feedback Loop

Spend disproportionate effort here. Construct the fastest deterministic pass/fail command that goes **red on the user's exact symptom**:
1. Failing unit/integration/E2E test at the relevant seam
2. `curl` / HTTP repro script against a running server
3. CLI run with fixture input compared against expected output
4. Headless browser script asserting DOM/console/network
5. Replay a captured request/trace/log payload in isolation
6. Throwaway harness calling the failing path directly
7. Stress/fuzz loop (for flaky bugs: loop 100×, parallelize, or add stress until reproduction rate is high enough to debug)
8. `git bisect run` harness (for regressions between known commits)
9. Differential loop (old vs new version/config)
10. Human-in-the-loop bash loop using bundled `scripts/hitl-loop.template.sh` (last resort)

**Tighten the loop**: make it fast (seconds, not minutes), sharp (asserts the exact symptom, not "didn't crash"), and deterministic (pin time/RNG/filesystem/network).

**Done when** you have run one concrete command that is **red-capable**, **deterministic**, and **fast**. If you genuinely cannot build a loop, stop, list what you tried, and ask the user for environment access, a redacted artifact/log/HAR, or permission for temporary instrumentation.

## Phase 2 — Reproduce & Minimize

- Confirm the loop triggers the **exact** symptom the user reported (not an adjacent failure).
- Shrink inputs, config, callers, and steps one at a time, re-running after each cut until **every remaining element is load-bearing**. A minimal repro shrinks the hypothesis space and becomes your regression test.

## Phase 3 — Hypothesize

- Generate **3–5 ranked, falsifiable hypotheses** before probing. Each must state a concrete prediction:
  > "If `<X>` is the cause, then `<changing Y>` will eliminate/worsen the symptom."
- Share the ranked list briefly with the user as a cheap checkpoint (do not block if running unattended).

## Phase 4 — Instrument

- Map every probe to one hypothesis and change **one variable at a time**.
- Prefer a debugger/REPL or targeted boundary logs over "log everything and grep".
- **Tag every temporary debug log** with a unique prefix like `[DEBUG-a4f2]` so cleanup is a single grep.
- **Performance regressions**: measure first (timing harness, profiler, query plan) and bisect; avoid guessing from logs.

## Phase 5 — Fix + Seam Regression Test

- Write a failing regression test **before** the fix at a **real seam** that exercises the actual bug pattern (if no sound seam exists, document that architectural gap explicitly).
- Verify red → apply minimal fix → verify green → re-run the original **un-minimized** Phase 1 feedback loop.

## Phase 6 — Cleanup

Before declaring done, verify:
- [ ] Original Phase 1 repro no longer fails
- [ ] Regression test passes (or missing seam is noted)
- [ ] All `[DEBUG-...]` instrumentation removed (`grep` the prefix)
- [ ] Throwaway repro scripts/harnesses removed
- [ ] Confirmed root cause is recorded in the commit/PR message