# Stack, Architecture & Stress Test

How `/plan-project` settles the stack and architecture with the user, then checks the whole proposal before drafting.

## What Counts as Settled

A decision is **settled** only if one of these is true:
- **The user stated it**, in chat or in a spec they provided.
- **The user approved it** after seeing it named. Silence, or moving on to another topic, is not approval.
- **The existing code on `main` already works that way**, and nobody asked to change it.

Everything else is **proposed**, including anything an agent suggested earlier in the conversation. If you can't tell who decided, treat it as proposed.

## Checklist

An area is covered when you can fill in its right-hand column from settled decisions. Skip areas that don't apply, and say which you skipped.

| Area | What must be known |
| :--- | :--- |
| Platform | Where people use it: web, iOS, Android, desktop, CLI, API |
| Language & framework | Names and major versions |
| Data | Which store, the main entities, and which component owns each |
| Login & access | How people sign in and who can see or change what, or "none" |
| Hosting & deploys | Where it runs and how a release gets there |
| Outside services | Each API, AI model, or paid service, and what users see when it is down |
| Components | The main parts, what each is responsible for, and how they talk to each other |
| Limits | Budget, expected use, privacy or legal rules, offline use, deadline, and what the user can maintain |

- **Existing repo**: read the answers from the code and docs. Ask only about what the new work adds or changes.
- **Needed now**: every area `M1`–`M2` depends on, plus any later choice that `M1`–`M2` would lock in (offline sync in `M4` shapes the data model in `M1`). These must be settled before drafting and can't be recorded as assumptions.
- **Can wait**: anything else. Record it under that milestone's `Risks & open decisions`, and say whether it is hard to undo.

## Decide Together

Run this when an area needed now isn't settled. Wait for the user after each step, and skip steps whose answers are already known. For a small project (one component, no login, no paid service), put all three steps in one message.

1. **Limits first.** Ask at most 4 questions, only ones whose answer would change the choice, each with your recommended answer. Typical ones: what they already know, monthly budget, expected number of users, where it must run.
2. **Compare whole stacks.** Show 2–3 complete options, not one menu per layer, and include the simplest one that would work. Look up versions, limits, and prices in current docs, or mark them unverified. Recommend one, with a reason tied to the user's limits. If only one is sensible, say why and name what you ruled out.

   | | A: <name> *(Recommended)* | B: <name> |
   | :--- | :--- | :--- |
   | Stack | <framework, data store, login, hosting> | |
   | Good at | | |
   | Costs you | <money, complexity, lock-in> | |
   | Right when | | |

3. **Draw the architecture.** For the chosen stack, show a Mermaid diagram of the components and say which one owns each kind of data. Walk the most important user journey through it, naming the component and data used at each step. Ask what is wrong or missing.

Repeat until every area needed now is settled. "You decide" is an answer: choose, and record it as the agent's pick. If the user prefers something you advised against, say why once, then use their choice.

## Stress Test

Run this once everything needed now is settled, **including when the user arrived with a complete proposal**. In Revise mode, test only the parts being changed.

| Check | Question |
| :--- | :--- |
| Coverage | Does every step of every core journey have a component and data behind it? Is there a component no journey uses? |
| Conflicts | Do the spec, stack, architecture, and limits contradict each other? (Offline use, but every read goes to a server.) |
| Vague words | Can "fast", "secure", or "simple" be tested? If not, propose a number or an example. |
| Failure | What does the user see when an outside service is slow or down, or an action stops halfway? |
| Facts | Do current docs confirm the versions, limits, and prices the plan relies on? |
| Simplicity | What could be removed without losing a core journey? |
| Hard to undo | For each hard-to-undo choice, what would changing it later cost, and is there an easier-to-undo option that is good enough? |
| Biggest risk | Which assumption would sink the project if wrong, and what is the cheapest test? Put technical risks in `M1`; send UI or state-machine risks to `/prototype`. |

**Report only real problems**: ones that would change the spec, stack, architecture, or milestone order. List the most serious first, usually no more than 5:

```
⚠️ **<the problem in one line>**
- **Where:** <the decisions or spec lines involved>
- **If left:** <what goes wrong, and when>
- **Fix:** <recommended change>
```

If there are none, say so in one line that names what you checked. Never pad the list or reopen a settled decision on taste alone.

Wait for the user's answers, then re-check only what changed. If they keep a choice you flagged, it stands: record the risk under the affected milestone and don't raise it again.
