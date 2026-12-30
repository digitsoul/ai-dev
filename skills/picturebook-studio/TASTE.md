# Taste Guide

A **taste** says what kind of story to aim for: how it is funny, what it is sad about, how it may end. [`STORY.md`](./STORY.md) makes a story sound; a taste gives it a character. It is a switch the user holds, and it is never applied without their knowing.

| Taste | In one line | File |
| :--- | :--- | :--- |
| `funny-sad` | Funny on the surface, sad underneath; the ending rescues no one | [`tastes/funny-sad.md`](./tastes/funny-sad.md) |
| `own` | The user's own, for this book | `taste.md` in the book folder |
| `off` | No taste: the general checks in `STORY.md` only, after [one offer of others that fit](#when-it-is-off) | |

The setting is one line in the header of `story.md`, so it travels with the book: `taste: funny-sad`, `taste: funny-sad, quiet`, `taste: own`, or `taste: off`.

## Ask Once, at the Start

Put it in the first message with the other choices, as one line with your recommendation:

> **Taste:** *Funny on the surface, sad underneath* is **on**: deadpan words, one ordinary object, and an ending that rescues no one. Say **quiet** for the same without jokes, or **off** for this book.

| Situation | Recommend |
| :--- | :--- |
| Teen or adult reader | On |
| Kids | Off, and say why: this taste refuses the safe ending young readers usually get. If the user turns it on, one maybe must be visible on the last page, and nothing may frighten |
| The user asked for something it contradicts (a warm bedtime story, a happy ending, an adventure) | Off. Say so in one line |
| A finished story by the user | Off. Offer a [taste check](#words-the-user-can-say-anytime) that changes nothing |
| Drawing a saved book | What `story.md` says. If it says nothing, off |

If they answer the other questions and skip this one, use what you recommended and say so once. Never ask again in the same book.

### When It Is Off

A story with no taste drifts toward the usual one. So when the taste is off, **offer two or three others made for this topic, once**, each in one line: a name, how it feels, and how it ends. For a bear who cannot sleep, age 4:

> **No taste is set.** These could suit this story. Pick one, mix them, describe your own, or say **none**:
> 1. **Cozy and ceremonious** *(my pick)*: tiny worries handled like state business. Ends warm, with one worry still awake.
> 2. **Quiet wonder:** few words and a very big night. Ends on something small he notices.
> 3. **The joke that grows:** one wrong idea, repeated until it is enormous. Ends on a twist.

- **Make them from the topic, reader, and mood the user gave,** and make them differ in feeling and in ending. Do not copy these three.
- **When:** in the first message, if you recommend off and the topic is known. If the user turns the taste off in their reply, put the offer above the premises and write each premise in a different one, so it costs no extra stop.
- **If they pick one,** write a short `taste.md` in the book folder and set `taste: own`: the brief, the tone line, four or five rules, the voice, what breaks it, and two or three gates. Show it in a few lines with the next step. A short taste has no seed, so premises keep the five under-story parts.
- **If they say none or do not answer,** keep `taste: off` and go on. Do not remind them again.
- **Skip the offer** for a finished story and in draw mode.

## What It Changes

With a taste on, read its file before the premises. Where it differs from `STORY.md` or `PICTURES.md`, the taste wins. **The user's own words win over both.**

| Step | With the taste on |
| :--- | :--- |
| **Material** | The open question stays the same. Listen for an object |
| **Premise ✋** | Fill in the taste's seed for each premise and show it as a short table in place of the five under-story parts. Every premise passes the gates. They differ in object and in at least two dials |
| **Outline ✋** | Name the pages where the image returns, where the clock shows, and which rule is broken on purpose |
| **Chapters ✋** | After the depth and craft checks, run the taste check and show its result with your notes |
| **Pages ✋** | Give the words one layer and the `sees` line the other, as the taste says |
| **Look and picture plan ✋** | Follow its part on words and pictures. Mark the returning image as a planned return in `book.json` |
| **Last look** | Run the taste check once more on the whole book, pictures included |

The seed is the under-story in other words: the **surface** is the want, what the words avoid is the need, "nothing is restored" is the cost, and the **image** is the returning image. Record both in `story.md` under `## Under-story`.

**Your own habits to resist:** a warm ending, a helper who arrives, a lesson, a named memory, an explanation of why the figure keeps going.

## Show the Taste Check Briefly

One line for each gate and question, with the quote that earns it. Then what fails, with a fix. For example:

```
Gates: ✅ nobody rescued · ✅ moral unsaid · ❌ image returns only twice (p03, p16)
✅ Object: "the umbrella with one bent rib", p02 and p16
❌ Clock: nothing runs down → the forecast could lose a day each page
Broken on purpose: rule 3, there are two figures
```

A gate that fails is fixed before the chapter is shown, or shown as failing with the reason.

## Words the User Can Say Anytime

| They say | Do |
| :--- | :--- |
| "taste off" / "taste on" | Change the line in `story.md` and use it from here on. Approved text stays as it is: list what the change would touch, and revise only what they pick. If pages are drawn, say how many pictures that affects |
| "quieter" / "funnier" | Switch the quiet setting on or off, in the same way |
| "taste check" | Run the check on any story and report. Change nothing |
| "make this ending kinder" | Do it. Ask once whether to record it as the rule broken on purpose or to turn the taste off |
| "this is not my taste" / "change my taste" | Ask which line is wrong and what they would write there. Then follow [Changing a Taste](#changing-a-taste) |

## Changing a Taste

- **For this book:** copy the taste's file to `taste.md` in the book folder, edit it there, and set `taste: own`. It then goes into the zip with everything else.
- **For every book:** an installed skill's files are replaced when it updates, so do not edit them in place. Show the exact lines to change in the skill's own repository, and change them there only when the user asks.
- **A new taste** has the same parts as [`tastes/funny-sad.md`](./tastes/funny-sad.md): brief and tone line, seed, rules with tests, voice, words and pictures, dials, traps, and a check with gates. Build it with the user from two or three books they love and one they do not, asking what each did right or wrong.
- **When a book is finished,** give the user the line to add under "Already used": its object and its returning image.
