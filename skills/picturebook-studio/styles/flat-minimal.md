# Flat and Minimal

A few flat shapes and a few colors. **Form: picture book.** This style has fewer rules than the others, and they are strict.

What makes a page read as flat and minimal is, in order: **how much is left out, a palette of three or four colors used the same way on every page, and shapes built from circles, rectangles, and triangles**.

## 1. Rendering

`style_block`, word for word in every prompt:

> Flat minimal illustration built from simple geometric shapes: circles, rounded rectangles, triangles. Solid even color with no outlines, no gradients, no texture, and no shadows. A strict palette of four colors on a plain background. Large areas of empty space. Only what the picture needs is shown.

- **The palette is the style.** Name four colors with their codes in `book.json` and state them in every prompt: a background, a main color, a dark, and one accent used sparingly.
- **One color, one meaning:** the character's color is theirs alone; the accent marks the thing the page is about.
- **Shapes touch or overlap cleanly**; where two shapes of one color meet, a thin gap of background separates them.
- **Nothing decorative:** no pattern, no grain, no extra objects.
- `paper` the palette's background color, `ink` the palette's dark.

## 2. Character Design

`style_characters`, used on the character sheet and for every character in a prompt:

> Minimal geometric character design: the body is one simple shape such as a rounded rectangle or a bean, the head a circle or part of the same shape, two small dots for eyes, no nose, a mouth only when the feeling needs one, limbs as simple straight or curved bars, no fingers, no outlines, each part one flat color.

- **Identity is shape plus color:** the tall blue rectangle, the small red circle. A reader must tell characters apart as silhouettes.
- **Feeling shows in tilt, distance, and size:** leaning toward or away, standing apart, shrinking.
- **The eyes carry direction:** two dots moved to one side show where the character looks.
- **Animals** are reduced to their one telling feature: ears, a tail, a beak.

## 3. Camera and Composition

- **Scale is the main tool.** The same shapes look alike quickly, so change size boldly: a dot in a huge field, then a shape too large for the page.
- **Flat, straight-on views** with a clear horizon or none at all.
- **Position means something:** low and small is weak, high and large is strong, the edge of the page is leaving.
- **Use the page turn:** a shape cut by the right edge is completed on the next page.

## 4. Signature Devices

Pick **at most one or two per picture**, by what the picture feels. Write the chosen one in the `device` field and in the prompt. Leave some pictures plain.

| Feeling or beat | Device, in prompt words |
| :--- | :--- |
| Loneliness | One small shape in a very large empty field of the background color |
| Togetherness | Two shapes touching or overlapping, their colors forming a third where they cross |
| Fear, something big | A dark shape so large it fills most of the page, the small shape at its edge |
| Change of mood | The background switches to the dark color for one page, shapes shown in light |
| Movement | The shape repeated three times in fading tints along its path |
| Surprise | The accent color appears for the first time, on one small thing |
| Growth | The same shape, larger on each page, until it meets the page edge |

## 5. Never

Say these as what **is** there, since naming a thing can make it appear.

| Keep out | Write instead |
| :--- | :--- |
| Outlines, gradients, shadows, texture | "Solid flat color, shapes with clean edges" |
| More than four colors | State the four colors by name in every prompt |
| Detailed faces, fingers, hair strands | "Two dots for eyes, simple bar limbs" |
| Filled backgrounds and extra props | "Large empty space, only what the picture needs" |
| Corporate stock-illustration people | "A picture-book character made of one or two simple shapes" |
| Letters and icons | "Plain shapes, unlettered" |

## Style Sheet

One image on the background color: the palette as four swatches, the main character in four poses, each other character beside it for comparison of shape, and one tiny scene.

## Style Check

Look at the first pictures at phone size. Redo before drawing more if any fails:

1. Only the four palette colors appear.
2. No outlines, gradients, shadows, or texture.
3. Each character is recognizable as a silhouette.
4. At least a third of each picture is empty.
5. Neighboring pages differ clearly in scale or placement.
6. The accent color appears only where it matters.

## Chapters

Keep the main character's color and change the background color for each chapter.
