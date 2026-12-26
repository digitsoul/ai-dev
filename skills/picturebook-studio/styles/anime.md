# Anime Color

The look of Japanese animated film in color. **Form: picture book or illustrated story** by default; it also suits the comic form.

What makes a page read as anime is, in order: **the character design (eyes, hair, simple face), flat cel shading with hard-edged shadow shapes, and a painted background lit like a real place**. Bright color on a Western cartoon face is not anime.

## 1. Rendering

`style_block`, word for word in every prompt:

> Japanese anime film still. Characters are drawn with clean thin dark outlines and cel shading: flat base colors with one hard-edged shadow tone and small crisp highlights. Backgrounds are detailed and painterly, with soft natural light, glowing skies, and atmospheric depth. Saturated but harmonious color.

- **Two treatments in one picture:** flat-shaded characters in front of a painted, softly lit background. This contrast is the look.
- **Shadows are shapes:** one darker tone with a clean edge, placed under the hair, under the chin, and on the side away from the light.
- **Light is specific:** say the time of day and where the light comes from; add rim light on hair and shoulders.
- **Line color** may shift from black to a dark brown or blue to sit in the scene.
- `paper` white (`#ffffff`), `ink` near-black (`#1a1a1f`).

## 2. Character Design

`style_characters`, used on the character sheet and for every character in a prompt:

> Anime character design: a simple smooth face with a small pointed chin, large tall eyes with a thick upper lash line, detailed irises in several tones and two crisp white highlights, a tiny nose shown by a short line or small shadow, a small mouth, hair drawn as large distinct locks with a clear silhouette and a fixed band-shaped highlight, slim simplified body, flat cel-shaded coloring with one shadow tone.

- **Give the face something of its own**, since the base design is generic: eye shape (round, sharp, drooping), eyebrow thickness, a hair silhouette recognizable in black.
- **Proportions:** about 4 to 5 heads tall for children, 6 to 7 for teens and adults. Say the number.
- **The hair highlight is part of the design:** the same shape on every page, whatever the light.
- **Animals and creatures** take the same large glossy eyes and simplified muzzle, with fur as a few pointed tufts on a clean silhouette.

## 3. Camera and Composition

- **Establishing views:** wide scenes where the place dominates and the figure is small, with deep space and a big sky.
- **Film framing:** low angles looking up at a figure against sky, over-the-shoulder views, a close-up of eyes or a hand.
- **Layers of depth:** a dark soft foreground element, the figure, then a bright distant background.
- **Quiet cutaways:** a kettle, a train crossing, clouds. One such picture between busy pages sets mood.

## 4. Signature Devices

Pick **at most one or two per picture**, by what the picture feels. Write the chosen one in the `device` field and in the prompt. Leave some pictures plain.

| Feeling or beat | Device, in prompt words |
| :--- | :--- |
| Wonder | A vast sky of towering sunlit clouds, the figure small from behind, wind moving hair and clothes |
| Nostalgia, late day | Low golden light, long shadows, lens flare, drifting dust motes in the light |
| Resolve | Close-up of the eyes with sharp highlights, wind lifting the hair, a low camera |
| Joy | Petals or leaves carried across the picture by wind, bright rim light on the hair |
| Sadness | Rain on a window with blurred lights behind, the face partly in flat shadow, eyes hidden by the hair |
| Shock | Small shrunken irises in wide eyes, a hard shadow across the upper face, a plain dark background |
| Magic, night | A deep blue sky dense with stars and a glowing band of light, small light particles floating upward |
| Embarrassment | A flat pink blush band across the cheeks and nose, eyes turned aside |

## 5. Never

Say these as what **is** there, since naming a thing can make it appear.

| Keep out | Write instead |
| :--- | :--- |
| Soft airbrushed or 3D-rendered characters | "Flat cel shading with one hard-edged shadow tone" |
| Western cartoon faces: big nose, heavy jaw, small eyes | The `style_characters` block, every time |
| Flat, empty backgrounds on scene pages | "A detailed painted background with natural light and depth" |
| The same generic face for everyone | Name each character's eye shape, brows, and hair silhouette |
| Gray, muddy color | "Saturated, harmonious color; state the time of day" |
| Subtitles, signs, logos | "All surfaces plain and unlettered" |

## Style Sheet

One image on white: the main character's head in five expressions (calm, laughing, crying, shocked, determined), one full figure, a color chart of base and shadow tone for skin, hair, and clothes, and one small painted background sample at golden hour.

## Style Check

Look at the first pictures at phone size. Redo before drawing more if any fails:

1. The eyes are the most detailed part of each face, with crisp highlights.
2. Character shadows are flat shapes with clean edges.
3. Backgrounds are painted with real light and depth.
4. Hair has a clear silhouette and the same highlight shape as on the sheet.
5. Each main character is recognizable in silhouette.
6. The time of day is readable in every scene.

## Chapters

Give each chapter a time of day and its light: clear morning blue, golden late afternoon, violet dusk, deep starry night.
