# Gouache Storybook

Opaque matte paint in solid shapes. **Form: picture book or illustrated story.** The default below is the classic painted picture book; one variant follows it.

What makes a page read as gouache is, in order: **flat, matte, opaque shapes; pattern and color doing the work that shading does elsewhere; and the dry brush showing at the edges**.

## 1. Rendering

`style_block`, word for word in every prompt:

> Opaque matte gouache painting in simplified solid shapes. Each shape is one flat color with a slightly uneven hand-painted edge. Dry-brush strokes add texture to fur, grass, and wood. Light details are painted over dark ones. Almost no blended shading: form is shown by shape, overlap, and a second flat tone. Warm even light, a chosen palette of five or six colors.

- **Shape before line:** things are painted silhouettes, with details added on top in a smaller brush.
- **Light over dark:** pale flowers, stars, and patterns sit on top of darker color, which transparent paint cannot do.
- **Pattern as texture:** leaves, bricks, waves, and cloth are rows of small repeated brush marks.
- **A fixed palette:** name five or six colors and reuse them on every page; one of them is a dark, one a cream.
- `paper` cream (`#f7f0e0`), `ink` dark brown (`#2e2622`).

## 2. Character Design

`style_characters`, used on the character sheet and for every character in a prompt:

> Painted storybook character design: built from simple solid shapes, a large rounded head, small dot eyes, a tiny nose mark, round flat-colored cheek spots, a simple curved mouth, hair as one solid shape with a few brush strokes, clothing as flat color with a painted pattern, short simple limbs, no outline or only a thin darker painted edge.

- **Proportions:** about 3 heads tall for children and animals, 4 to 5 for adults. Keep hands as simple mitten shapes.
- **Give each character one pattern or color of their own** (striped scarf, mustard coat) so they are found at once on a busy page.
- **Animals** are a clear silhouette with a painted face and a few dry-brush strokes for fur.
- **Variant, soft modeled:** rounder forms with gentle painted shading and richer light, for older readers. Add "soft painted shading on rounded forms" and drop "almost no blended shading".

## 3. Camera and Composition

- **Stage-like scenes:** figures seen whole, from the side or three-quarters, on a clear ground.
- **Flattened space:** tilt the ground up, stack far things above near ones, and let sizes follow importance.
- **Busy and quiet:** alternate a page full of small things to find with a page of one big shape on plain color.
- **Cutaways:** a house or burrow shown in section, every room visible, is at home in this style.

## 4. Signature Devices

Pick **at most one or two per picture**, by what the picture feels. Write the chosen one in the `device` field and in the prompt. Leave some pictures plain.

| Feeling or beat | Device, in prompt words |
| :--- | :--- |
| Coziness | A warm cream and mustard interior, small patterned objects on every shelf, one lamp as a flat yellow shape |
| Wonder | A deep flat night sky filled with small pale painted stars and one large pale moon |
| Busyness, fun | A whole scene seen from above with many small figures each doing something different |
| Loneliness | One small figure low on a large field of a single flat color |
| Journey, time passing | A winding path across the picture with the same figure painted small at several points |
| Danger | A large dark silhouette shape filling most of the picture, the small figure in a patch of light color |
| Seasons, change | The same place repainted with a different three-color palette |

## 5. Never

Say these as what **is** there, since naming a thing can make it appear.

| Keep out | Write instead |
| :--- | :--- |
| Glossy, airbrushed, or 3D shading | "Flat matte opaque color, form shown by shape and overlap" |
| Transparent watery washes | "Solid opaque paint that covers the paper" |
| Realistic faces and anatomy | The `style_characters` block, every time |
| A new palette on every page | Name the book's colors in every prompt |
| Thick black outlines | "No outline, or a thin darker painted edge" |
| Letters or signatures in the art | "All surfaces plain and unlettered" |

## Style Sheet

One image on cream: the main character's head in four expressions, one full figure, the book's palette as six painted swatches, three texture samples (dry-brush fur, a leaf pattern, light dots over dark), and one small scene with flattened space.

## Style Check

Look at the first pictures at phone size. Redo before drawing more if any fails:

1. Shapes are flat and matte, with no gloss and no smooth gradients.
2. Every picture uses only the book's named colors.
3. Dry-brush or pattern texture is visible somewhere in each picture.
4. Faces are a few simple marks.
5. At least one light detail sits on top of a darker color.
6. Next to the style sheet, the character is the same design.

## Chapters

Keep the palette's dark and cream through the book and change the two or three colors between them for each chapter.
