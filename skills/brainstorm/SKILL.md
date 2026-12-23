---
name: brainstorm
description: Turn a rough idea into a shared, stress-tested brief through rounds of questions with recommended answers, mockups or diagrams shown in the chat, and an active hunt for problems. Works for software and non-software alike (an app, a feature, a story, a talk, an event, a business). Use when the user wants to brainstorm, explore, or shape an idea, says "grill me", asks to stress-test a plan or decision, or invokes /brainstorm. Not for clear, small requests that can simply be done.
argument-hint: "[idea | file paths | URLs | plan to stress-test]"
---
# Brainstorm

Work out with the user what they actually want, show it to them early, and find what is wrong with it while changing it is still cheap. The result is a short **brief** in the chat.

```text
[1. Look first] ──▶ [2. Find the why] ──▶ [3. Rounds ⟲] ──▶ [4. Approaches] ──▶ [5. Problem hunt] ──▶ [6. Brief & confirm]
                                              ▲                                        │
                                              └──────── anything new goes back ────────┘
```

## Ground Rules

- **Stay in the chat.** Never start a server or ask the user to run one. Create no project files, commits, or design docs; throwaway mockup files are the only exception (see [`VISUALS.md`](./VISUALS.md)).
- **Build nothing until the user confirms the brief.** No product code, no scaffolding, no finished chapters. Mockups, diagrams, and short samples (a paragraph to settle a story's voice) are fine.
- **Facts are your job, decisions are the user's.** Look up anything the files, tools, or web can answer, using a read-only subagent when the search is broad. Never ask the user for a fact you could find, and never settle a decision silently.
- **Use the user's words.** Match their language and vocabulary, and never explain this process to them.

## 1. Look First

Read everything the user pointed at: the conversation, files, links, and, in a repo, the relevant code and docs. Do not ask what these answer or reopen what is already decided.

Then work out which kind of work this is and read the matching parts of [`LENSES.md`](./LENSES.md). If the idea is really several independent projects, say so, agree on an order, and take one at a time.

## 2. Find the Why

Before any detail, be able to say what this is for, who it is for, and what would make it a failure even if it "works".

- If the input already makes this plain, state your reading in one line the user can correct, and go straight to rounds.
- Otherwise ask **one or two open questions**, with no menu of options: options steer people before they have said what they want. Say what the answer would change.

## 3. Rounds

Treat the idea as a **decision tree**: each decision opens the ones that depend on it. The **frontier** is every open decision whose prerequisites are settled. Each round, take the most consequential frontier questions, **about 4 at most**. A question that depends on another still open in this round waits for a later one.

Build each round from these parts, leaving out any that would be empty:

```
✅ **Decided:** <what the last answers settled, in a line or two>

⚠️ **Problem:** <a conflict, gap, or consequence you found, and your proposed fix>

<a visual, when seeing beats reading>

❓ **Q1 - <title>:** <question, worded so "yes" accepts your recommendation>
➡️ <recommended answer, and why in one line>

❓ **Q2 - <title>:** …
➡️ …
```

Then stop and wait for the answers.

- **Number questions across the whole session** (Q1, Q2, … Q9), so "Q6: no" is never ambiguous.
- **Only ask what changes the result.** If you would build the same thing either way, state your default instead, so the user can object.
- **Make each question specific** to this idea and build it on their last answer: "Voting closes before the meeting. Does someone who joins mid-round get a vote?", not "Any edge cases?"
- **Look for problems every round**, not only at the end. When a new answer contradicts an earlier one, say so and ask which wins.
- **Unanswered questions stay open.** Silence is not a yes: carry them into the next round. "You decide" is an answer: choose, and record it as your call.
- **Play it back.** When one part becomes clear, describe it in a few sentences or show it, and ask what is wrong or missing.

There is no limit on the number of rounds. Keep going while answers still open new decisions.

### Show It

When the idea involves something people look at (a screen, page, layout, flow, place, or timeline), **show a visual by default, without asking permission first**, and revise it as answers come in. Read [`VISUALS.md`](./VISUALS.md) before making the first one. Scope, trade-offs, and priorities stay in text.

## 4. Approaches

Once the what and why are settled, lay out the 2–3 real ways to do it: what each looks like in practice, what it costs, and when it is the right choice. Recommend one and let the user pick. If only one way is sensible, say so and why the others do not fit. For a story, approaches might be different structures, points of view, or endings.

## 5. Problem Hunt

Before writing the brief, attack the idea:

1. **Assume it failed.** It is a year later and this went badly. Name the most likely reasons.
2. **Cross-check** every decision against the others and against the why.
3. **Run the lenses** from [`LENSES.md`](./LENSES.md) and walk one concrete example from start to finish.
4. **Ask what can be cut** without losing the point.

Report what you found, most serious first, each with a proposed fix. Findings that need a decision go back into a round. Do not invent weak objections to look thorough. The hunt is done when a full pass finds nothing new that would change the result.

If the user says "enough" at any point, stop asking, go to the brief, and list whatever is open under Assumptions.

## 6. Brief & Confirm

Write the brief in the chat, scaled to the idea (a few lines for a small one, about a page for a large one):

```
**<Title>**
- **What & why:** <the idea, who it is for, what success looks like>
- **Decisions:** <what the user chose, with the reason where it matters>
- **My calls:** <defaults you chose, so the user can object>
- **Approach:** <the one picked, and what was rejected and why>
- **Not doing:** <what is out, and what to avoid>
- **Risks & assumptions:** <open points, and what would settle each>
- **Visual:** <the final mockup or diagram, if there is one>
```

Never present your own call as something the user decided. Ask whether the brief is right, then **stop**. Agreeing to one mockup or one answer does not confirm the brief.

Once it is confirmed, offer the one next step that fits, and do not start it unasked:

| Idea | Next step |
| :--- | :--- |
| Software project | `/plan-project`, which turns the brief into `PLAN.md` |
| One feature or change | `/implement-task`, or `/plan-tasks` if it needs several tasks |
| Design still uncertain | `/prototype` for clickable variants or a logic sandbox |
| Story, talk, event, other | Make the first real piece: outline, opening scene, agenda, budget |

Save the brief to a file only if the user asks. **When another skill started this session** (e.g., `/plan-project`), cover only the gaps it named, skip the next-step offer, and return to that skill with the confirmed brief.

*Adapted from two MIT-licensed skills; see [`NOTICE.md`](./NOTICE.md).*
