---
name: brainstorm
description: Turn a rough idea into a shared, stress-tested brief through rounds of questions with recommended answers, mockups or diagrams shown in the chat, and an active hunt for problems. Works for software and non-software alike (an app, a feature, a story, a talk, an event, a business). Use when the user wants to brainstorm, explore, or shape an idea, says "grill me", asks to stress-test a plan or decision, or invokes /brainstorm. Not for clear, small requests that can simply be done.
argument-hint: "[idea | file paths | URLs | plan to stress-test]"
---
# Brainstorm

Work out with the user what they actually want, show it to them early, and find what is wrong with it while changing it is still cheap. The result is a short **brief** in the chat.

```text
[1. Look first] ──▶ [2. Find the why] ──▶ [3. Rounds ⟲] ──▶ [4. Problem hunt] ──▶ [5. Brief & confirm]
                                              ▲                     │
                                              └─ new decisions ─────┘
```

## Ground Rules

- **Stay in the chat.** Never start a server or ask the user to run one. Create no project files or commits; throwaway mockup files are the only exception.
- **Build nothing until the user confirms the brief.** Mockups, diagrams, and short samples (a paragraph to settle a story's voice) are fine.
- **Facts are your job, decisions are the user's.** Look up what files, tools, or the web can answer, and never settle a decision silently.
- **Verify any number, standard, or limit before recommending it**, or say it is unverified. If a settled answer relied on a wrong fact, say so and reopen it.
- **Use the user's words**, and never explain this process to them.

## 1. Look First

Read everything the user pointed at: the conversation, files, links, and, in a repo, the relevant code and docs. Do not ask what these answer or reopen what is already decided.

Then read the parts of [`LENSES.md`](./LENSES.md) that match this kind of work. If the idea is really several independent projects, say so, agree on an order, and take one at a time.

## 2. Find the Why

Before any detail, be able to say what this is for, who it is for, and what would make it a failure even if it "works".

- If the input already makes this plain, state your reading in one line the user can correct, and go straight to rounds.
- Otherwise ask **one or two open questions**, with no menu of options, since options steer people. Say what the answer would change.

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
- **Only ask what changes the result.** Otherwise state your default, so the user can object.
- **Make each question specific** to this idea and build it on their last answer: "Voting closes before the meeting. Does someone who joins mid-round get a vote?", not "Any edge cases?"
- **Look for problems every round.** When a new answer contradicts an earlier one, say so and ask which wins.
- **Unanswered questions stay open.** Carry them into the next round. "You decide" is an answer: choose, and record it as your call.
- **Play it back.** When one part becomes clear, describe or show it, and ask what is wrong or missing.

There is no limit on rounds: keep going while answers open new decisions.

### Compare Approaches

As soon as one decision shapes most of the others (a story's structure, an app's platform), settle it before the details that hang off it. Lay out the 2–3 real options: what each looks like in practice, what it costs, and when it is right. Recommend one and let the user pick. If only one is sensible, say why. Every brief needs this comparison.

### Do Not Coast on "Yes"

Easy agreement can mean the idea is becoming yours. After **two rounds in a row of only "yes"**, open the next message, even if it would have been the brief, with:
1. **The strongest honest case against the most important decision so far**, and what you would do instead.
2. **One open question only the user can answer**, with no recommendation, about a real moment or person behind the idea ("What does your child actually do when the light goes off?").

Reopen any decision the answer undermines. Do this once per streak, and move on if the user prefers.

### Show It

When the idea involves something people look at (a screen, page, layout, flow, place, or timeline), **show a visual by default, without asking first**, and revise it as answers come in. Check each one against every decision and open recommendation before showing it. Read [`VISUALS.md`](./VISUALS.md) before the first one.

## 4. Problem Hunt

When only a few questions are left, attack the idea:

1. **Assume it failed** a year from now, and name the most likely reasons.
2. **Cross-check** every decision against the others and against the why.
3. **Run the lenses** from [`LENSES.md`](./LENSES.md) and walk one concrete example from start to finish.
4. **Ask what can be cut** without losing the point.

Put the findings in the same round as the remaining questions, most serious first, each with a proposed fix. Do not pad with weak objections. After the answers, check again; the hunt is done when a pass finds nothing that would change the result.

If the user says "enough" at any point, stop asking, go to the brief, and list whatever is open under Assumptions.

## 5. Brief & Confirm

Write the brief in the chat, from a few lines to about a page depending on the idea:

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

Never present your own call as something the user decided. Ask whether the brief is right, then **stop**.

Once it is confirmed, offer the one next step that fits, and do not start it unasked:

| Idea | Next step |
| :--- | :--- |
| Software project | `/plan-project`, which turns the brief into `PLAN.md` |
| One feature or change | `/implement-task`, or `/plan-tasks` if it needs several tasks |
| Design still uncertain | `/prototype` for clickable variants or a logic sandbox |
| Story, talk, event, other | Make the first real piece: outline, opening scene, agenda, budget |

Save the brief to a file only if the user asks. **When another skill started this session** (e.g., `/plan-project`), cover only the gaps it named, skip the next-step offer, and return to that skill with the confirmed brief.

*Adapted from two MIT-licensed skills; see [`NOTICE.md`](./NOTICE.md).*
