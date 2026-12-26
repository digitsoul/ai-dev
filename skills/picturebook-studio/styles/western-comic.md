# Western Comic

American adventure comics in color. **Form: comic** (panels and balloons). The script draws the balloons and letters; the pictures hold none.

What makes a page read as a Western comic is, in order: **bold brush inking with solid black shadows, strong built figures in dynamic poses, and flat saturated color**.

## 1. Rendering

`style_block`, word for word in every prompt:

> American comic book art. Bold black brush-ink outlines that swell and taper, large solid black shadow shapes, and short tapered hatch strokes at the shadow edges. Flat saturated color under the ink with one darker tone. Strong directional light. Dynamic, energetic drawing.

- **Black does the shading.** Shadows are solid ink shapes placed for drama: half a face, the underside of an arm, a whole figure against light.
- **Lines have weight:** thick on the shadow side and for near things, thin for far things and inner details.
- **Color is flat and strong:** primaries for heroes, secondaries (green, purple, orange) for threats, a simple one- or two-color background.
- **Vintage option:** add "visible halftone dots in the color and slightly off-white newsprint" for an old printed look.
- `paper` white (`#ffffff`), `ink` black (`#111111`).

## 2. Character Design

`style_characters`, used on the character sheet and for every character in a prompt:

> American comic book character design: a strong, clearly built figure with defined shoulders, hands, and jaw; a face of firm planes with a distinct nose, defined brows, and medium-sized eyes; bold expressions shown with the brows, jaw, and whole body; hair as a solid inked shape with a few highlight streaks; clothing or costume in two or three flat strong colors with black fold shadows.

- **Proportions:** adults about 7.5 to 8 heads tall; children 4 to 5, sturdy and energetic. Say the number.
- **Poses are pushed:** weight on one leg, a twist in the body, a clear line of action from head to foot.
- **Costume as identity:** one main color and one emblem-free shape (a cape, a scarf, big boots) that reads in silhouette.
- **Funny-animal variant:** for a lighter book, rounder forms, big gloved hands, and elastic poses, with the same bold ink and flat color.

## 3. Camera and Composition

- **Foreshortening:** a fist, foot, or object thrust toward the reader, large and close.
- **Extreme angles:** low to make a figure tower, high to show a drop or a crowd.
- **Figures overlap the scene:** a near figure large at the panel's side, the action beyond.
- **One big panel per page** carries the main beat; the smaller ones lead into it.
- **Backgrounds come and go:** a detailed first panel, then flat color or speed streaks behind the action.

## 4. Signature Devices

Pick **at most one or two per picture**, by what the picture feels. Write the chosen one in the `device` field and in the prompt. Leave some pictures plain.

| Feeling or beat | Device, in prompt words |
| :--- | :--- |
| Impact | A jagged burst shape of white and yellow at the point of contact, short black lines flying outward |
| Speed | Bold straight streaks behind the figure and a tilted frame |
| Power, energy | A field of round black dots of varied size clustered around the figure, glowing color behind |
| Menace | The figure as a black silhouette with only the eyes and one edge lit, seen from below |
| Shock | Lines radiating from the head against a flat single-color background |
| Triumph | A low-angle full figure against a bright sunburst of rays |
| Tension, secrecy | Heavy black shadows with stripes of light across the face, as through window blinds |
| Reveal | A whole-page panel, the figure large and foreshortened, coming toward the reader |

## 5. Never

Say these as what **is** there, since naming a thing can make it appear.

| Keep out | Write instead |
| :--- | :--- |
| Sound-effect words, balloons, captions, logos | "One single picture filling the frame. All surfaces plain and unlettered. Open plain space at the [top left]" |
| Panel borders or several panels in one picture | "One single picture filling the frame" |
| Soft painted or airbrushed rendering | "Bold black ink with solid black shadows and flat color" |
| Manga faces and screentone | The `style_characters` block, every time |
| Existing heroes, costumes, or emblems | Describe the book's own character; "an original costume with no emblem" |
| Stiff standing poses | Name the action and the line of the body |

## Style Sheet

One image on white: the main character's head in five expressions, one full figure in a dynamic pose, a turnaround of the costume, three ink samples (solid black shadow on a face, tapered hatching, a burst shape), and the book's flat color chart.

## Style Check

Look at the first pictures at phone size. Redo before drawing more if any fails:

1. Solid black shadow shapes appear in every panel.
2. Outlines visibly swell and taper.
3. Color is flat, with at most one darker tone.
4. At least one panel per page has a pushed pose or foreshortening.
5. No letters, balloons, or borders inside any picture.
6. Next to the style sheet, the character is the same design and costume.

## Chapters

Give each chapter a background color scheme: warm yellow and orange by day, deep blue and violet by night, green and purple for the place of danger.
