# Pixel Art

Pictures made of visible square pixels, like a video game of the late 1980s and 1990s. **Form: picture book.**

What makes a page read as pixel art is, in order: **one pixel size everywhere, a small fixed palette, and hard edges with no blur**. Mixed pixel sizes and smooth gradients break it at once.

## 1. Rendering

`style_block`, word for word in every prompt:

> Low-resolution pixel art, like a 16-bit video game. The picture is drawn on a grid about 180 pixels wide, and every pixel is the same size and perfectly square. Hard edges with no blur, no smoothing, and no gradients. A fixed palette of about 24 colors. Shading in two or three flat steps per color, with small checkerboard dithering only between neighboring steps.

- **State the grid** in every prompt: the same width in pixels for every picture of the book. A panel-sized or spot picture uses the same pixel size, so its grid is smaller.
- **Color ramps:** each material has a dark, a middle, and a light step, shifted slightly in hue (cooler darks, warmer lights).
- **Outlines are one pixel wide** and dark, or a darker shade of the shape's own color.
- **Clusters, not noise:** pixels form clean groups. Lone stray pixels and fuzzy edges are errors.
- **Fixing size drift:** if a picture comes back with finer or coarser pixels, reduce it to the book's grid and enlarge it again by a whole number with no smoothing.
- `paper` near-black (`#1b1b26`) with light text (`ink` `#f2f0e6`), or white for a bright book.

## 2. Character Design

`style_characters`, used on the character sheet and for every character in a prompt:

> Pixel-art game character design: a small sprite-like figure about 3 heads tall with a large head, eyes as two dark pixels or small blocks with one light pixel, no nose, a mouth of one or two pixels, hair as a clear blocky shape in three color steps, simple block limbs, a one-pixel dark outline, and a bold readable silhouette.

- **Identity is silhouette and two colors:** a hat shape, a hair shape, a cape, in the character's own pair of colors.
- **Expression has few pixels:** show feeling with the whole body (jump, slump, arms up) and with the devices below.
- **Close-ups use a larger portrait** of the same character: the same colors and hair shape, with eyes of several pixels and visible brows. Design it on the sheet.
- **Animals and creatures** are sprites too: one telling shape, bright eyes, three color steps.

## 3. Camera and Composition

- **Game views:** side-on like a platform game, top-down at a tilt like an adventure map, or a straight-on room. Change the view between pages.
- **Layered scrolling depth:** a near dark layer, the play layer, and far layers in paler, bluer colors.
- **The world is built of blocks:** ground, walls, and trees repeat as tiles, with a few unique landmark pieces.
- **Wide scenes with a small figure** are the default; a portrait close-up or a full-screen scene marks a big moment.

## 4. Signature Devices

Pick **at most one or two per picture**, by what the picture feels. Write the chosen one in the `device` field and in the prompt. Leave some pictures plain.

| Feeling or beat | Device, in prompt words |
| :--- | :--- |
| Surprise | A small exclamation-shaped block of light pixels above the head, the sprite lifted one step off the ground |
| Sadness | The sprite slumped, a few blue pixel drops beside the face, the palette cooled |
| Magic, treasure | Small cross-shaped sparkle pixels around the object, a glow drawn in two flat steps |
| Night | A dark blue sky in three flat bands with single-pixel stars and a blocky moon |
| Danger | The palette shifted toward red and black, the threat as a large sprite with bright eye pixels |
| Triumph | A full-screen scene with rays in two alternating flat colors behind the raised-arm sprite |
| Travel | A tilted top-down map view with the sprite tiny on a winding path |
| Heat, cold | The same scene with its color steps swapped for warm or icy ones |

## 5. Never

Say these as what **is** there, since naming a thing can make it appear.

| Keep out | Write instead |
| :--- | :--- |
| Blur, smooth gradients, soft glow | "Hard-edged square pixels, flat color steps" |
| Pixels of different sizes in one picture | "Every pixel the same size, on one grid" and state the grid width |
| High-resolution drawing with a pixel filter look | "Drawn at low resolution, about 180 pixels wide" |
| Hundreds of colors | "A fixed palette of about 24 colors" |
| Game interface: score, hearts, menus, text boxes | "Only the scene; no interface elements, unlettered" |
| Existing game characters | Describe the book's own sprite |

## Style Sheet

One image on a plain dark ground: the main character sprite facing four ways, in four poses, and as a larger portrait in four expressions; the palette as a grid of swatches grouped in three-step ramps; and one small scene tile set (ground, tree, house).

## Style Check

Look at the first pictures at phone size. Redo before drawing more if any fails:

1. Every pixel is square and the same size, in every picture.
2. Pixel size matches between pages when seen side by side on the sheet.
3. No blur, glow, or smooth gradient anywhere.
4. Colors come from the fixed palette.
5. The sprite matches the sheet in size, colors, and silhouette.
6. No interface elements or letters.

## Chapters

Give each chapter its own area palette, as game worlds do: green field, orange desert, blue ice cave, purple castle.
