# Style Guide

Let the user choose the look by name, then turn that name into a **style definition** that every picture follows. A name and a line about the medium are not enough: a book drawn with only "black ink and dot shading" came out as a Western cartoon in black and white, not as manga.

## Ask

1. **Show the whole menu below in the chat**, with the three styles that fit this story and reader best marked as recommended, each with a short reason. If your question tool holds only a few choices, put those three there and keep the full menu in the message.
2. Say that they can **pick one, mix two** ("watercolor with manga faces"), or **describe their own**, in words or with a sample picture.
3. If they already named a style, skip the menu and confirm it in one line.
4. **Manga and Western comic are comics by nature**: several panels a page, with speech balloons. Choosing one means the comic form (see [`STORY.md`](./STORY.md)), so this must be known before the story is split into pages. Say so when the user picks one, and ask about the look early if they seem to want it.

| # | Style | Looks like | Suits |
| :--- | :--- | :--- | :--- |
| 1 | Watercolor | Soft washes, paper showing through | Gentle, nature, bedtime |
| 2 | Gouache storybook | Solid matte color, visible brush | Classic picture books, most ages |
| 3 | Crayon and pencil | Hand-drawn, a little messy | Small children, funny, everyday life |
| 4 | Paper cutout | Layered paper shapes with small shadows | Small children, simple stories |
| 5 | Flat and minimal | Big simple shapes, few colors | Small children, clear messages |
| 6 | Clay or 3D toy | Rounded models, like stop-motion film | Playful, cozy |
| 7 | Manga | Black ink, gray dot shading, strong emotion | Action, drama, older children and up |
| 8 | Anime color | Clean lines, bright cel shading, glowing skies | Adventure, fantasy, friendship |
| 9 | Western comic | Bold outlines, strong flat color | Heroes, humor, action |
| 10 | Retro print | 1950s–60s look: few colors, print grain | Warm, witty, nostalgic |
| 11 | Pixel art | Small square pixels, like an old video game | Games, quests, humor |
| 12 | Ink and wash | Loose pen lines, light gray or color washes | Quiet, witty, thoughtful |
| 13 | East Asian brush painting | Few brush strokes, mist, empty space | Legends, nature, poetry |
| 14 | Painterly oil | Rich light and shadow, brush texture | Dramatic, older readers, science fiction |

## Settle Unclear Words

- **"Retro"** can mean 1950s print, 1980s neon, or pixel games. **"Cartoon"** and **"cute"** are just as wide. Offer two or three concrete meanings and ask which.
- **An artist, studio, film, or series by name:** ask what they love about it, then describe those qualities (line, color, light, shapes) in your own words. Do not put the name in the prompt or copy its characters.
- **A sample picture:** describe its style back to the user, and use it for style only.

## Try Before Choosing

If the user is unsure, offer to paint **one scene from their story in two or three styles**. Use the same scene and composition each time, so only the style differs. Say how many pictures that is first.

## Define the Style

A style is five things. Write all five for the chosen style before the character sheet, and show them to the user:

| Part | What it settles | Where it is used |
| :--- | :--- | :--- |
| **1. Rendering** | Medium, line, color, texture, light | `style_block` in `book.json`, word for word in every prompt |
| **2. Character design** | Proportions, eyes, face, hair, how animals are drawn | `style_characters` in `book.json`: on the character sheet and for every character in a prompt |
| **3. Camera and composition** | The framing habits of the style | Guides the storyboard |
| **4. Signature devices** | The style's own ways to show motion and feeling | One or two chosen per picture, by what it feels; recorded as `device` |
| **5. Never** | What breaks the style, each with the words to write instead | Checked on every picture |

- **Each of the 14 menu styles has its own file** in [`styles/`](./styles/), listed below. Read the chosen style's file and use it; do not work from memory of the style.
- **A mix** ("watercolor with manga faces") takes part 1 from one file and part 2 from the other. Read both, and write the combined five parts out for the user.
- **The user's own style:** write the five parts yourself in the same shape as the files. Part 2 matters most: decide how a face, a body, and an animal look in this style, in words an image tool can follow.
- **Styles that are media, not schools** (watercolor, gouache, crayon, ink and wash, oil) have no single correct character design. Their files give this skill's default and one or two variants; offer the variants when the default does not fit the story.

Then make two things, in this order:

1. **A style sheet ✋:** one image on plain white with the main character's head in several expressions, one full figure, a few texture or tone swatches, and one small background sample. No scene. The user approves it, and it is sent **with every picture, for style only**.
2. **A style check** after the first pictures: compare them with the sheet and the five parts at phone size, and redo what fails before drawing more. Report the result to the user.

The style files:

| Style | Full definition | Watch for |
| :--- | :--- | :--- |
| Watercolor | [`styles/watercolor.md`](./styles/watercolor.md) | Pale pages; keep one strong dark on each |
| Gouache storybook | [`styles/gouache.md`](./styles/gouache.md) | A new palette on every page; name the colors |
| Crayon and pencil | [`styles/crayon.md`](./styles/crayon.md) | Faces drift; keep features very simple |
| Paper cutout | [`styles/paper-cutout.md`](./styles/paper-cutout.md) | Fine expressions; use poses instead |
| Flat and minimal | [`styles/flat-minimal.md`](./styles/flat-minimal.md) | Pages look alike quickly; vary scale boldly |
| Clay or 3D toy | [`styles/clay.md`](./styles/clay.md) | Always the same toy-set camera; vary the angle |
| Manga | [`styles/manga.md`](./styles/manga.md) | Western cartoon faces; gray paint in place of dot tone; the wrong line weight for the story. A comic by nature, read right to left, with soft, bold, and heavy line variants |
| Anime color | [`styles/anime.md`](./styles/anime.md) | Generic faces; give the character distinct features |
| Western comic | [`styles/western-comic.md`](./styles/western-comic.md) | Lettering creeps in; ask for plain surfaces. A comic by nature |
| Retro print | [`styles/retro-print.md`](./styles/retro-print.md) | Extra colors; state the exact inks and keep them |
| Pixel art | [`styles/pixel-art.md`](./styles/pixel-art.md) | Pixel size changes between pages; compare on the sheet |
| Ink and wash | [`styles/ink-and-wash.md`](./styles/ink-and-wash.md) | Faint on phones; keep the lines dark |
| East Asian brush painting | [`styles/brush-painting.md`](./styles/brush-painting.md) | Invented seals and writing; edit them away |
| Painterly oil | [`styles/oil.md`](./styles/oil.md) | Dark pages; check brightness at phone size |

- **In a comic, the script draws the balloons, boxes, and sound effects.** The pictures hold no letters and no panel borders. Each panel is its own picture.
- **If the user wants a comic look on single captioned pictures**, it can be done, but say first that it will read as an illustration style and not as a comic.
- **Black-and-white styles** cannot give each chapter its own color. Change the balance of black and white instead, or add one spot color.
- **Set `paper` and `ink`** in `book.json` to suit: white and near-black for manga and comics, warm cream for watercolor and gouache, deep blue with cream text for dark oil books.

## Keep It

The style is **locked once the character sheet is approved**. If the user wants a different style later, say that every finished page must be repainted, and give the number. When refreshing a finished book, keep its style unless the user asks to change it.
