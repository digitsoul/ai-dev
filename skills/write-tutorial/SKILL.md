---
name: write-tutorial
description: Write a detailed, step-by-step technical tutorial (Markdown/Obsidian note) from source material such as X/Twitter threads, screenshots, slide images, blog posts, videos, or official docs. Use when the user shares links or images on a topic and asks to "understand the content and write a tutorial/guide", "turn this into a step-by-step guide", or "write a note I can follow step by step".
argument-hint: "<source URLs | images> [topic/goal]"
---
# Write Tutorial

Turn source material (X posts, screenshot slides, articles, docs) into a verified, copy-pasteable, step-by-step tutorial note that a reader can follow end to end without the original source.

## Style Profile (what the user expects)

- **Goal-driven:** The tutorial is organized around the user's stated aim (e.g., "build agents *and save tokens*"). Every section should serve that aim; call out the "why it saves X / why it matters" explicitly.
- **Faithful + verified:** Capture *every* concrete fact from the source (numbers, model names, prices, flags, prompts, code), then verify APIs/CLI flags/prices against official docs. Prefer official docs when the source and docs disagree, and note the discrepancy.
- **Beginner → intermediate progression:** Concepts → setup → build piece by piece → full working example → advanced optimizations → troubleshooting → cheat sheet.
- **Copy-pasteable:** Complete runnable code (imports, schemas, helper functions, `main()`), exact shell commands, file trees, and ready-to-paste prompts. No pseudocode.
- **Scannable:** Comparison tables, numbered steps, Mermaid diagrams, and GitHub/Obsidian callouts (`> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`).
- **Long and thorough is fine:** Typical length is 500–950 lines. Detail beats brevity, but avoid filler.

## Workflow

### 1. Gather and Transcribe the Source

1. **X/Twitter or other web pages with images:** Obtain a **complete transcription** of every slide/image: headings, bullets, diagrams (nodes + arrows + labels), tables, numbers, code blocks, prompt boxes, footnotes/references, and the post caption.
   - **Antigravity:** delegate to the `browser` subagent (a fast model is fine) to open each `/photo/N` URL (or scroll the media carousel) and transcribe; ask it to report login walls clearly and spot-check its claims.
   - **Claude Code:** use a browser MCP (e.g., Claude in Chrome) or headless Playwright via Bash if available to open and screenshot each image, then read the screenshots; `WebFetch` (or a `web-fetch` agent) works for text-only pages.
   - **Login walls / blocked fetches** (common on X): stop and ask the user for screenshots or exported images instead of guessing.
2. **Images worth keeping** (cover, diagrams, charts): If they can be downloaded, save them into the note folder's `assets/` directory with descriptive kebab-case names (e.g., `assets/gemini4-neon-autoresearch-loop.jpg`) and embed them with relative paths. Otherwise recreate diagrams as Mermaid.
3. **Blogs/docs:** Read with the harness's page reader (Antigravity: `google_browse`; Claude Code: `WebFetch`).
4. In parallel, web-search the topic and key identifiers (model IDs, API params, CLI flags, prices) (Antigravity: `google_search`; Claude Code: `WebSearch`; library docs via Context7 if connected).

### 2. Verify Against Official Documentation

- Confirm: SDK method names and parameters, model IDs, default settings, limits (context, output caps), pricing (input / cached / output), required SDK versions, and known error conditions (e.g., HTTP 400 traps).
- Search with exact identifiers in quotes (e.g., `"previous_interaction_id" "interactions.create"`).
- Keep a mental list of facts that come from third-party benchmarks vs. official sources; attribute benchmark claims.

### 3. Inspect the Target Repository Conventions

- Read the project rules file(s) (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or similar) if present and follow them exactly (folder placement, naming, frontmatter, assets, no-commit rules).
- Skim 1–2 existing tutorials in the target folder to match tone, frontmatter fields, and section style.
- If no fitting folder exists, propose one and ask before creating it.

### 4. Write the Tutorial

Use **Title Case with spaces** filename + `.md` (e.g., `Build Token-Efficient Agents with Gemini 4 Neon, Hydrogen, and Carbon.md`). Follow this skeleton:

```markdown
---
title: "<Full Title>"
source: "<original URL>"
author:
  - "[[@handle or Author]]"
published: YYYY-MM-DD   # if known
created: YYYY-MM-DD
description: "<one-sentence summary of what the reader will build/learn>"
tags:
  - <category>
  - <topic-1>
  - tutorial
---

# <Full Title>

> **Source & Context:** Based on [<source title>](<url>) by `@handle`, verified against [<official docs>](<url>). <One line on what extra (e.g., starter code) this note adds.>

<Optional cover image: ![...](assets/<name>.jpg)>

<2–3 paragraph hook: the common mistake/pain → the core idea/pattern → the payoff.>

## What You Will Build        (numbered list of concrete deliverables)

## Contents                   (numbered anchor links to every ## section)

---

## 1. <Core Concept / Architecture>
   - Mermaid diagram of the flow
   - Comparison table of components/options (roles, defaults, limits, pricing)
   - > [!NOTE] on why the pattern beats naive alternatives

---

## 2. <Shared Rules / Key Concepts>   (numbered rules with bolded leads)

---

## 3. Step 1: Environment Setup (Prerequisites, install, env vars with placeholders, 30-second sanity check)

---

## 4.–6. Step 2..N: Build Each Component
   - "Why this matters / why this saves X" subsection
   - Complete code block(s) with explicit language tags
   - Tables for tuning knobs (e.g., setting → when to use → why)
   - > [!IMPORTANT] / > [!WARNING] callouts for gotchas

---

## 7. Step N+1: Full Working Implementation (Copy-Pasteable)
   - Numbered summary of what the script does
   - One complete runnable file (+ how to run it)
   - Built-in measurement where relevant (cost/token ledger, scores, timings)

---

## 8. Advanced Techniques / Ready-to-Paste Starters

---

## 9. Measure Results, Common Mistakes & Troubleshooting
   - Worked example with numbers (state assumptions)
   - Table: Symptom / Error | Root Cause | Fix

---

## 10. Quick Reference / Cheat Sheet
   - Commands, selection matrix table, ready-to-use prompt templates (```text blocks)
```

### 5. Writing Rules

- Numbered `##` sections separated by `---`; `###` for sub-steps (`Option A` / `Option B`, `Step 2.5`, etc.).
- Every code fence has a language tag (`python`, `bash`, `text`, `json`, `yaml`, `markdown`, `mermaid`).
- Preserve source prompts verbatim in ```text blocks, labeled with the model/setting they target.
- Never include real secrets; use placeholders like `<YOUR_API_KEY>` and `export VAR="<...>"`.
- **Dollar signs:** inside backticks or code blocks write a bare `$` (never `\$`); in prose/tables outside code, escape as `\$` so Obsidian doesn't render math.
- **Mermaid:** quote labels with special characters; don't reuse a node ID as a subgraph ID; avoid HTML in labels.
- Bold the key term at the start of bullets and table cells for scannability.
- State assumptions for any cost/performance estimate.

### 6. Review Before Finishing

1. Re-read the whole file: check anchors in Contents match headings, code is syntactically valid, and no `\$` remains inside backticks (`rg '`' file.md | rg '\\\$'`).
2. Confirm every fact from the source transcription appears somewhere (or was intentionally corrected with a note).
3. Remove any scratch files from the repo; delete orphaned assets.
4. **Do not commit or push** unless the user asks (they typically follow up with `/git-commit-and-push`). Commit message style: `Add <Topic> tutorial ...`.

### 7. Report to the User

Keep it concise: link the note, a small table or bullet list of the key takeaways from the source, a numbered outline of what the guide covers (with links to key code symbols), and a note that the file is uncommitted.