# Manga

Black-and-white Japanese comics. **Form: comic** (panels and balloons). The script draws the balloons and letters; the pictures hold none.

**Manga reads right to left.** Set `reads: right-to-left` in `story.md` unless the user asks for left to right. Then the first panel of each row sits on the right, and so does the first speaker's balloon. See [Reading Direction](#reading-direction).

What makes a page read as manga is, in order: **how the characters are designed, how emotion is shown, and how clean the tone work is**. Ink and dot shading alone give a Western cartoon in black and white.

## 1. Rendering

`style_block`, word for word in every prompt:

> Japanese manga illustration in black ink on pure white paper. [LINE: the chosen variant's words, from Line Variants below.] Shading is flat screentone: even dot patterns with crisp edges. Bright white paper left open. No color.

The line is not the same in all manga. **Choose a variant before the character sheet**, show it to the user with the style definition, and write its words into the `style_block`.

### Line Variants

| Variant | Suits | Words for `[LINE]` | Tone and black |
| :--- | :--- | :--- | :--- |
| **Soft** (shoujo, slice-of-life) | Quiet stories, friendship, school, feelings, small gestures | "Thin, delicate, even pen lines with a light touch and very little weight change. Fine separate strands in the hair." | One or two light tones, a lot of open white; solid black only for dark hair and night |
| **Bold** (shounen) | Action, comedy, adventure, loud feelings | "Clean confident pen lines, thick on outer contours and thin on inner details, with sharp tapered ends." | Two or three tones; large areas of solid black for hair, deep shadow, and night |
| **Heavy** (seinen, drama) | Dark, adult, or realistic stories | "Firm detailed pen lines with strong weight, textured hatching in the shadows, and closely observed backgrounds." | Dense tone and heavy black; white kept for light sources |

Without a wish from the user, use **soft** for a quiet or sad story and **bold** for a funny or active one.

- **Soft changes the characters too:** slimmer figures, larger and more detailed eyes with several highlights, smaller mouths. Add this to `style_characters`.
- **Soft changes the devices too:** prefer flower and sparkle tones, a dropped background, and silent panels. Use speed lines, impact bursts, and the vein mark rarely.

- Form is shown by **tone shapes and black areas**, with only a few hatch lines for texture or emphasis.
- Fur, hair, and grass are **outlined in a few tufts** and filled with flat tone or solid black, not drawn strand by strand.
- `paper` white (`#ffffff`), `ink` near-black (`#111111`).

## 2. Character Design

`style_characters`, used on the character sheet and for every character in a prompt:

> Manga character design: a large head on a small simple body, big expressive eyes set low on the face with large dark irises and one or two white highlights, a thick upper lash line, a tiny nose drawn as a dot or short tick, a small mouth that opens very wide when shouting or laughing, a smooth simple face with few lines, hair or head fur in a few bold pointed clumps with a solid black or toned fill and a white shine band, a clear readable silhouette.

- **Animals** follow the same rules: the eyes and face of a manga character, a simple smooth muzzle, fur shown only as tufts at the cheeks, head, and tail tip.
- **Proportions:** about 3 heads tall for a small child or cute animal, 5 to 6 for a teen, 7 for an adult. Say the number.
- **The sheet must include** a calm face, a shouting face, a crying or despairing face, a small super-deformed version (about 2 heads tall, dot eyes) for comic beats, and the white-eyed shocked face.

## 3. Camera and Composition

- **Change distance hard** between neighboring panels: a wide scene, then an extreme close-up of eyes or a hand.
- **Angles carry feeling:** low angle for triumph or threat, high angle for smallness, a tilted frame for unease.
- **Drop the background** on emotional panels. Show the place in one detailed establishing panel, then put the character on plain white, flat tone, or an emotion pattern.
- **Crop boldly:** part of a face, a figure cut by the frame, a foreground object large and close.
- **Quiet panels:** a small panel of sky, a leaf, or the empty place gives a pause between loud ones.

## 4. Signature Devices

Pick **at most one or two per panel**, by what the panel feels. Write the chosen one in the panel's `device` field and in its prompt. Leave some panels plain.

| Feeling or beat | Device, in prompt words |
| :--- | :--- |
| Fast movement | Speed lines: many straight parallel streaks behind the figure, following its direction |
| Shock, reveal, sudden focus | Focus lines: straight lines radiating from the edges of the frame toward the subject, on white |
| Joy, wonder, wanting | Background of soft sparkles and small bubbles in light tone; star-shaped highlights in the eyes |
| Gloom, defeat | Dark gradient tone falling from the top, thin vertical lines over the head, the figure small and slumped |
| Anger | A cross-shaped vein mark at the temple, sharp jagged shadow, flame shapes of tone behind |
| Embarrassment, worry | One large sweat drop beside the head; diagonal blush lines across the cheeks |
| Stunned, blank | Eyes drawn as empty white ovals, mouth a flat line, a plain white background |
| Comic beat | The character in super-deformed form, tiny and simple, on plain white |
| Impact | A jagged starburst shape of white at the point of contact, short lines flying out |
| Determination | Strong upward light, hard black shadow on half the face, tight close-up of the eyes |
| Night, loss, the end of something | A panel nearly all solid black, one small light shape |

## 5. Never

Say these as what **is** there, since naming a thing can make it appear.

| Keep out | Write instead |
| :--- | :--- |
| Color, gray paint washes, soft airbrush | "Flat dot screentone with crisp edges, black ink, white paper" |
| Dense cross-hatching, realistic fur | "Fur as a few outlined tufts with flat tone" |
| Western cartoon faces: bulging muzzle, rubbery limbs, heavy brows | The `style_characters` block, every time |
| 3D render or photo look | "Hand-drawn pen line" |
| Letters, sound words, balloons, panel borders in the art | "One single picture filling the frame. All surfaces plain and unlettered. Open plain space at the [top left]" |

## Style Sheet

One image, made once and approved: on white paper, the main character's head five times with the faces listed in part 2, one full figure, the super-deformed version, three screentone swatches (light dots, dark dots, a gradient), and one small background sample with speed lines. Prompt it with the `style_block`, the `style_characters` block, and the character's own description.

## Style Check

Look at the first panels at phone size. Redo before drawing more if any fails:

1. The eyes are the largest and most detailed feature of each face.
2. Gray areas are dot screentone with crisp edges, not paint or pencil.
3. Each page has at least one area of solid black and one of open white.
4. The line matches the chosen variant: thin and even for soft, clearly heavier outer contours for bold, firm with hatching for heavy.
5. About one panel in two or three uses a device from part 4, and the devices differ.
6. At least one panel on most pages has a dropped background.
7. No letters, balloons, or borders inside any picture.
8. Next to the style sheet, the character is the same design.
9. In a book read right to left, each page's first panel is at the top right, and figures look and move toward the left.

## Reading Direction

Japanese manga, and most translations of it, read right to left: the top-right panel first, then leftward, then down. Comics drawn in English in a manga style, and Korean webtoons, often read left to right. Ask only if the user has not said; right to left is the default for this style.

With `reads: right-to-left`:

- **Panels:** write them in reading order as always. The script places panel 1 of each row on the right.
- **Balloons:** the first speaker's balloon sits higher or further **right** than the reply. A line without a place starts at the top right.
- **Eye path:** figures look, walk, and point toward the **left**, where the next panel is. Speed lines trail to the right of a figure moving left.
- **Pages:** the order of pages in the file does not change; on a phone the reader still swipes to the next page. In an EPUB the page turn is marked right to left.
- **Tell the reader.** Put one line of narration in the first panel of the first page: "This book reads right to left."

## Chapters

There is no color to change between chapters. Change the **balance of black and white** (a bright open chapter, a chapter heavy with black) and the tone density.
