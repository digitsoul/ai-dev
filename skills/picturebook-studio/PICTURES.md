# Picture Guide

Consistency comes from the character sheet and the style block. **Everything else should vary.**

## Storyboard Fields

One short value each. Use the same word for the same thing, because `check` compares them.

| Field | Meaning | Examples |
| :--- | :--- | :--- |
| `picture_idea` | What makes this picture worth a page | "the moon floats in her soup" |
| `subject` | What the eye goes to first | Pip, hands, cup, empty hall |
| `place` | Where | kitchen, hill, map, dream |
| `shot` | How close | very wide, wide, full figure, medium, close, extreme close |
| `angle` | Camera position | eye level, low, high, straight down, over shoulder, from outside |
| `light` | Light and color mood | lamp glow, cold blue, morning gold |
| `layout` | Page design | see below |

**Neighboring pages differ in shot or angle, plus one other field.** Across the whole book, the same subject, place, and shot appear again only as a planned return.

## Find the Picture

First ask: *what does this line mean, beyond where the character is?*

Simple pages can go straight to drawing. **Think of three different ideas and drop the most obvious one** when:
- the picture would resemble an earlier page,
- the page is a turning point, a reveal, or the ending, or
- the obvious picture is "the character stands and looks".

| Way in | Example |
| :--- | :--- |
| An object tells it | A cooling cup beside an empty chair |
| Draw the comparison | "Quiet as snow" becomes a room filling with snow |
| A strange viewpoint | From inside the soil, looking up at a giant sprout |
| Reflection or shadow | A small plant casts the shadow of a tree |
| Time in one picture | Six small panels in which almost nothing changes |
| A document | The map, where the line stops short of the island |
| Before or after | The open door, not the leaving |
| Scale | One lit window in a huge dark city |
| Memory or wish | The place as it was, in warmer color |
| Outside looking in | A hand on the glass, seen from the cold side |

Let **about one page in four** leave the literal scene, and let some pages go without the main character. Each must still make sense with its caption. A clever picture that confuses the reader has failed.

## Pictures That Return

A returning picture works like a chorus: the reader **recognizes it and sees what changed**.

- Plan returns in the storyboard, only for the image the story turns on. Usually three to five in a long book, ending with the strongest.
- Keep the framing nearly identical and change **one** thing. A half-similar picture just looks repeated.
- Record it: `"returns": {"of": "p04", "change": "the tree is taller"}`.
- The cover and the last page may echo each other.

## Page Layouts

Pages are 9:16. Mix layouts by what the page needs, not in a fixed pattern.

| `layout` | Use for | Draw the art at |
| :--- | :--- | :--- |
| `full` | Short caption on full-screen art | 9:16, with calm space at the `text_area` (`top`, `middle`, or `bottom`) |
| `panel` | Longer caption under the picture | 3:4 for up to 4 lines of text, 4:5 or 1:1 for more |
| `spot` | A quiet beat: small picture, empty page | 1:1 on plain white |
| `wordless` | A big moment without a caption | 9:16 |
| `cover` | Front or back cover, title drawn in the art | 9:16 |
| `text` | A page of story text in an illustrated story, about 130 words in paragraphs | No picture |

A `text` page has no storyboard fields, picture, or `alt`. `check` compares the picture pages on either side of it as neighbors.

## Color

Give each chapter its own main color, and save one color for something important, so that its arrival means something (green comes with the first sprout). Dark books need bright pages too. Judge brightness on the sheet at phone size, because dim art disappears on a phone in daylight.

## Prompt Recipe

Only the first line is identical on every page. **Do not paste every character, the signature place, or one mood into every prompt.** That is what makes pages look alike and puts things where they do not belong.

```text
[STYLE BLOCK: medium, line, texture. Identical every time.]
Picture: [picture_idea, as a concrete scene]
Camera: [shot], [angle]. [Where the subject sits in the frame.]
In the scene: [only the characters and objects present, with their fixed descriptions]
Action and feeling: [what the body is doing]
Light and color: [this page's light, within the chapter's color]
Space: [top third] is calm and plain, such as [open sky / bare wall / soft shadow].
All surfaces are plain and unlettered. Vertical 9:16.
```

- **Say what is there, not what is missing.** "An empty black sky", not "no stars". Naming a thing often makes it appear.
- **Describe a style by its qualities** (loose ink, dry brush, soft grain), not by a living artist's name.

## Reference Images

| Reference | When |
| :--- | :--- |
| Character sheet | Every page where the character appears |
| Setting sheet | Only pages set there |
| Cover, or one approved page | For style only. Say: "Match the painting style and colors. Use a new composition." |
| The earlier page | Only for a planned return. Say what stays and what changes |

Sending the cover or a setting sheet with every page pulls every page toward its composition.

## Common Failures

| Seen | Do |
| :--- | :--- |
| Stray letters, numbers, or fake writing | Edit: replace that area with a plain surface |
| An object appears too early in the story | Take it out of the prompt and references, then edit it away |
| Character drifts | Regenerate from the character sheet, not from the last page |
| Character always stands and faces the side | Name a body action: crouching, reaching, half out of frame |
| Caption sits on busy art | Edit that area calmer, move `text_area`, or use `panel` |
| Page is good but resembles another | Redraw with a new idea |
