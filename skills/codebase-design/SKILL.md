---
name: codebase-design
description: Shared discipline for deep modules, minimal interfaces, and clean testing seams, plus an audit mode that finds and ranks refactoring (deepening) candidates. Use when designing or refactoring module boundaries, looking for what to refactor next, or invoking /codebase-design or /codebase-design audit.
argument-hint: "[module or area] | audit [area]"
---
# Codebase Design

Design **deep modules**: rich behavior behind a small, honest interface placed at a clean seam, testable through that interface. Aim for caller leverage, maintainer locality, and refactor-proof tests.

## Core Vocabulary

Use these terms consistently:
- **Module**: Any scale-agnostic unit with an interface and implementation (function, package, service, or vertical slice).
- **Interface**: Everything a caller must know—types, invariants, ordering constraints, error modes, configuration, and performance expectations.
- **Implementation**: The body inside a module.
- **Depth**: Caller leverage per unit of interface learned (deep = small interface + substantial logic hidden inside; shallow = pass-through wrapper where interface rivals implementation).
- **Seam**: The location where a module's interface lives—where behavior can be altered or tested without editing the caller.
- **Adapter**: A concrete implementation filling a slot at a seam (e.g., production DB/HTTP adapter vs in-memory test adapter).
- **Leverage & Locality**: Depth gives callers **leverage** (more capability per learned concept) and maintainers **locality** (changes and fixes concentrate in one place).

## Principles

- **Depth belongs to the interface, not line count**: Don't pad code; simplify methods, narrow parameters, and hide complexity behind clear defaults.
- **The deletion test**: Imagine deleting the module. If complexity vanishes, it was a shallow pass-through; if complexity reappears across N callers, it earns its keep.
- **The interface is the test surface**: Callers and tests cross the same seam. Wanting to test *past* the interface signals a misshaped module.
- **One adapter = hypothetical seam; two adapters = real seam**: Don't add a port/interface unless at least two adapters are justified (e.g., production + test).

## Designing Testable Interfaces

1. **Inject dependencies** instead of instantiating external clients internally.
2. **Return values over mutating state** when feasible—pure results are trivial to assert.
3. **Keep surface area small**: fewer methods and parameters mean fewer, cleaner tests.

## Modes

- **Design (default)** — `/codebase-design [module or area]`: apply the principles above while designing or reshaping a module's interface.
- **Audit** — `/codebase-design audit [area]`: read-only discovery of the highest-payoff deepening candidates, ranked for the user to pick from. Follow [`AUDIT.md`](AUDIT.md).

## Bundled References (Load On Demand)

- [`AUDIT.md`](AUDIT.md) — Signals (shallow modules, leaky interfaces, churn/bug hotspots, change coupling), ranking table, and hand-off routes for the audit mode.

- [`DEEPENING.md`](DEEPENING.md) — Dependency categories (in-process, local-substitutable, remote owned, true external) and replace-don't-layer testing when deepening shallow modules.
- [`DESIGN-IT-TWICE.md`](DESIGN-IT-TWICE.md) — Parallel subagent pattern for exploring 3+ radically different interface designs and comparing depth, locality, and seam placement.