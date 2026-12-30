# Picture Critique

A model that checks a picture it just drew tends to say it looks fine. So **describe first, then check**, and compare each page with its neighbors on paper, not from memory.

The sheet check in step 5 asks whether pages look **too alike**. This file asks the opposite: whether things that should stay the same **did**.

## Continuity Notes

Write `continuity.md` in the book folder during the Look and Storyboard steps, before any page is drawn. Keep it short.

| Part | Contains |
| :--- | :--- |
| **Style** | Only for a mix or the user's own style: all five parts of its definition |
| **Character looks** | For each main character, the full description used in prompts: age, build, face, hair, clothes, colors |
| **Fixed points** | For each main character, the three things that must never change (hair shape, one garment, one mark) |
| **Other people** | One line for everyone who appears, however small the part: age, build, hair, clothes. They drift the most |
| **Places** | For every place seen more than once: what stands where, what is higher or lower, where people can be, and **what is never here**. Its state per page too: crowded or empty, clean or dusty |
| **Who is where** | For each page, who is present and where, including anyone who should still be there in the background |
| **Rules for everyone** | Anything true of all figures, such as "every guest wears a full mask". It holds for the smallest figure at the back |
| **Props** | Each prop's look, with the parts that get lost counted and placed ("three slats, post to post, no armrests"), and its **state on every page** where it appears: full or empty, whole or broken, held or dropped, present or gone |
| **Gradual changes** | Anything that fades, drains, burns down, or ages across the book, with its stage on each page in words that can be seen ("half height", not "lower") |
| **Planned returns** | Which pages repeat an earlier picture, which one, and what changes |

Update it when the story or storyboard changes. Use it in every prompt: give the fixed descriptions of what is on the page, and the prop states for that page.

## Check Each Picture

Run all four steps on every picture. For a comic, run them on each panel, and step 3 also across the panels of the page.

### 1. Describe

Write what is actually in the picture, **without looking at the storyboard**:

- Each figure: age, build, hair, face, clothes, colors. Include the small ones in the background: zoom in.
- Each hand: what it holds, and how many fingers show.
- Each prop: where it is and what state it is in.
- Any letters, numbers, or writing-like marks.
- The place, the time of day, and what is in the background.

Keep the description. The next page is compared with it.

### 2. Conflicts Inside the Picture

- **Anatomy:** extra or missing fingers, limbs, or eyes; a hand that joins the wrong arm; animal hands drawn as human hands.
- **Objects:** merged, floating, or impossible. A chair with five legs. A stack that could not stand.
- **Space:** does the viewpoint make sense? Could the figure be where it is? A character inside and outside at once.
- **Reflections, shadows, and light:** does a reflection match what it reflects? Does the light come from one place?
- **Stray writing:** letters, numbers, or fake script anywhere.

### 3. Against the Pages Beside It

Compare this description with the one before, the one after once it exists, and **every page that shares a planned return or a gradual change**.

- **Main characters:** same age, build, face, hair, and clothes, unless the story changes them.
- **Other people and places:** match their line in `continuity.md`.
- **Props:** same shape, color, and size; in the state listed for this page. Nothing eaten, broken, or lost has come back.
- **Presence:** nobody is somewhere they have not reached yet, nobody has vanished, and a crowded place is still crowded, unless the story says so.
- **Time and light:** day stays day unless the story moves it.
- **Gradual changes:** each page is further along than the one before. It never steps backward.
- **Planned returns:** the view, distance, and layout match the earlier page, except for what was meant to change.
- **Style:** same line, palette, and way of drawing faces.

### 4. Against the Page's Words

- **The words and the picture agree.** If the text says the freezer, the picture shows the freezer. If it says she laughed, we can see it.
- **Nothing the story has not reached yet** is in the picture.
- **Quoted writing:** when the text quotes a sign or a note, the picture keeps that surface out of focus, turned away, or out of frame. A blank sign in the middle of the picture reads as a mistake.
- **The point is visible.** The thing the page is about is where the eye lands first.
- **Calm space** where the caption or balloon goes.

## After the Check

- **Fix by editing first.** Say exactly what to change and what to keep. Redraw only if the edit fails.
- **Check the fixed picture again**, from step 1.
- **Tell the user what is still wrong**, page by page, when showing the batch. Never report a page as fine when a step failed.

## Sweep

One fault usually means more of the same kind, because the same prompt words or reference caused it. When a check or the user finds one:

1. **Name the kind, not the page:** "the bench loses its backrest", not "p31 is wrong".
2. **List every page** that shares that prop, place, person, or angle, using `continuity.md`.
3. **Look at each one**, side by side with `sheet --images`, then at full size.
4. **Fix the cause** in `continuity.md` and the prompt wording, then edit all the faulty pages in one round.
5. **Tell the user** the kind, the pages checked, and the pages fixed.

## Before Release

The checks above go page by page. Before building the final file, go **line by line through `continuity.md`** instead: take one prop, place, person, or rule, and follow it through the whole book. Then check:

- Each page's words sit on its own picture, with no two swapped, and no words cover the point of the art.
- Every picture edited since the last look was opened at full size.
- `check` reports nothing.

## Errors Seen in Finished Books

Check for these by name.

| Error | Example |
| :--- | :--- |
| A prop changes | A cat changed color; a mask went from wood to white; a mirror from round to oval |
| Something used up comes back | A pizza was whole again after a slice was eaten |
| A main character changes age or build | A teenager drawn as a small child on one page |
| A minor character is a different person each time | A troop leader appeared as six different women |
| A place is rebuilt | A well had small bricks on one page and large blocks on the next |
| A gradual change steps backward | A dress went grey, then salmon, then grey again |
| A planned return does not match | A last page meant to repeat the cover showed a different room |
| The words and the picture disagree | "The logo appeared" over a blank screen |
| A quoted sign is drawn blank | A strike sign and a note, both quoted in the text, shown empty and in plain view |
| Paired features swap sides | Two differently colored antenna tips changed places |
| A prop loses a part | A bench lost its backrest; a staircase gained a handrail |
| A row breaks | Footlights stopped behind the figures in front of them |
| Someone is on the wrong side or level | A character sat down in the pit before the page where they walk down to it |
| A full place empties | A ballroom full of dancers stood empty in a later wide view |
| A rule fails in the background | Tiny dancers at the back had bare faces at a masked ball |
| A fix breaks something else | A page redrawn to change one detail came back with a new wall and door |
