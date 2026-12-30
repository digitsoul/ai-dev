# Picture Guide

Consistency comes from the character sheet, the style sheet, the style definition (see [`STYLES.md`](./STYLES.md)), and the continuity notes (see [`CRITIQUE.md`](./CRITIQUE.md)). **Everything else should vary.**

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
| `device` | Optional: the style's own device for this picture's feeling | focus lines, sweat drop, dropped background |

On a comic page, each **panel** has these fields, not the page.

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
| `comic` | A page of 1 to 4 panels with balloons | One picture per panel, in the shape `check` names |
| `divider` | Opens a chapter, or closes the book with "The End" | No picture of its own; `thumb` shows another page's picture |

A `text` or `divider` page has no storyboard fields, picture, or `alt`. `check` compares the picture pages on either side of it as neighbors.

## Comic Panels

Read the page's script, then storyboard **the page as a whole** before its panels.

- **Grid:** choose how the panels sit (`grid`, `heights` in [`TOOLS.md`](./TOOLS.md)). Give the page's key moment the largest panel. Vary the grid from page to page; three equal rows on every page is the comic version of look-alike pages.
- **Shots:** neighboring panels differ in shot or angle, and the page mixes distances: one that shows the place, one close on a face or hand. The same character in the same place is normal in a comic, so `check` does not report it between panels.
- **Balloon space:** decide each line's place (`at`) before drawing, and ask for plain, calm art in that part of the panel. The first speaker's balloon sits higher or further left than the reply (further right in a book read right to left).
- **Eye path:** the reader goes left to right, top to bottom, or right to left in a book with `reads: right-to-left` (the default for manga). Let figures look and move toward the next panel.
- **After drawing a panel**, look at it and set each balloon's `tail` to where the speaker's head is. Then view the whole page with `sheet`: balloons must not cover a face or the thing the panel is about. Move a balloon with `at`, or redraw with more open space.
- **A whole-page panel** (one panel, few words or none) is for the reveal, the turn, and the ending.

## Color

Give each chapter its own main color, and save one color for something important, so that its arrival means something (green comes with the first sprout). Dark books need bright pages too. Judge brightness on the sheet at phone size, because dim art disappears on a phone in daylight.

## Prompt Recipe

Only the first line is identical on every page. **Do not paste every character, the signature place, or one mood into every prompt.** That is what makes pages look alike and puts things where they do not belong.

```text
[STYLE BLOCK: the style's rendering. Identical every time.]
Picture: [picture_idea, as a concrete scene]
Camera: [shot], [angle]. [Where the subject sits in the frame.]
In the scene: [only the characters and objects present, with their fixed descriptions and each prop's state on this page, drawn as: STYLE_CHARACTERS]
Action and feeling: [what the body is doing]
Style device: [the one device chosen for this picture, in the style's own words; leave the line out for a plain picture]
Light and color: [this page's light, within the chapter's color]
Space: [top third] is calm and plain, such as [open sky / bare wall / soft shadow].
All surfaces are plain and unlettered. Vertical 9:16.
```

For a **comic panel**, end with the panel's own shape and space instead: `One single picture filling the frame. Open plain space at the [top left] for a speech balloon. All surfaces plain and unlettered. [Shape from check, such as 4:3].`

- **Say what is there, not what is missing.** "An empty black sky", not "no stars". Naming a thing often makes it appear. If something unwanted still comes back, exclude it by name **on that page only** ("the staircase has no handrail"), and keep the full list of what never belongs in `continuity.md`, where it is checked and not drawn.
- **Rows and repeats:** a row of candles, posts, or windows tends to break where a figure stands in front of it. Ask for "one unbroken row from the left edge to the right edge, passing behind the figures".
- **Give positions as a viewer could measure them:** "the mask floats a hand's width above her head", not "a high mask". For a person's own side, write "her left, on the right of the picture when she faces us".
- **Describe a style by its qualities** (loose ink, dry brush, soft grain), not by a living artist's name.

## Reference Images

| Reference | When |
| :--- | :--- |
| Character sheet | Every page where the character appears |
| Style sheet | Every picture. Say: "Match the drawing style, line, and shading of this sheet. Use a new composition." |
| Setting sheet | Every page set there, since words alone do not hold a room's layout. Say: "Same place, same layout. New camera position." If the first approved picture of the place differs from the sheet, correct the sheet to match it |
| Cover, or one approved page | For style only. Say: "Match the painting style and colors. Use a new composition." |
| The earlier page | Only for a planned return. Say what stays and what changes |

Sending the cover or a setting sheet with every page pulls every page toward its composition.

## Editing a Picture

- **Send the current picture and name one change:** "Change only [the thing]. Keep everything else exactly the same."
- **The rest is not guaranteed to stay.** Put the old and new version side by side with `sheet --images old.png new.png`, then open both at full size and look for what else moved.
- **Dust, smoke, weather, light, and texture** are edited by the image tool. Shapes painted on with code look pasted on.
- **Code may** crop, resize, or clean a small flat smudge. **Mirror a picture only if nothing in it has a side:** no lettering, no one-sided pocket, scar, or ear, and no fixed place such as stairs on the left.

## Common Failures

| Seen | Do |
| :--- | :--- |
| Stray letters, numbers, or fake writing | Edit: replace that area with a plain surface |
| An object appears too early in the story | Take it out of the prompt and references, then edit it away |
| Character drifts | Regenerate from the character sheet, not from the last page |
| A prop, a minor character, or a place changed between pages | Edit it back to its line in `continuity.md`; see [`CRITIQUE.md`](./CRITIQUE.md) for the full list |
| The look is right but not the named style (a manga book that reads as a Western cartoon) | The character design is wrong for the style: redo the character sheet from part 2 of the style definition, then run the style check |
| Balloons, letters, or panel borders drawn inside a comic panel | Edit them out; ask for "one single picture filling the frame", plain and unlettered |
| A gap in a row that should be unbroken | Edit it in, and check every page with that row |
| Furniture, people, or walls the place does not have | Edit them away; check the place's "never here" list on its other pages |
| Character always stands and faces the side | Name a body action: crouching, reaching, half out of frame |
| Caption sits on busy art | Edit that area calmer, move `text_area`, or use `panel` |
| Page is good but resembles another | Redraw with a new idea |
