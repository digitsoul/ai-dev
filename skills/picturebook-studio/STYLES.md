# Style Guide

Let the user choose the look by name, then turn that name into one fixed style block.

## Ask

1. **Show the whole menu below in the chat**, with the three styles that fit this story and reader best marked as recommended, each with a short reason. If your question tool holds only a few choices, put those three there and keep the full menu in the message.
2. Say that they can **pick one, mix two** ("watercolor with manga faces"), or **describe their own**, in words or with a sample picture.
3. If they already named a style, skip the menu and confirm it in one line.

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

## Turn It Into a Style Block

Write one or two sentences covering **medium, line, color, texture, and light**. Save it as `style_block` in `book.json` and use it word for word on every page. Starting points:

| Style | Style block | Watch for |
| :--- | :--- | :--- |
| Watercolor | Transparent watercolor on rough paper, soft wet edges, light pencil lines, airy light | Pale pages; keep one strong dark on each |
| Gouache storybook | Opaque matte gouache, visible dry brush, simplified shapes, warm even light | Few problems |
| Crayon and pencil | Wax crayon and colored pencil on textured paper, wobbly hand-drawn lines, uneven coloring | Faces drift; keep features very simple |
| Paper cutout | Layered cut paper, crisp edges, visible paper fiber, small soft shadows between layers | Fine expressions; use poses instead |
| Flat and minimal | Flat shapes without outlines, a limited palette, large empty areas, even light | Pages look alike quickly; vary scale boldly |
| Clay or 3D toy | Handmade clay figures with soft fingerprints, miniature set, soft studio light, shallow focus | Always the same toy-set camera; vary the angle |
| Manga | Black ink on white, varied line weight, gray dot shading, deep blacks, expressive eyes | See the note below |
| Anime color | Clean thin outlines, two-tone cel shading, saturated color, detailed painted backgrounds, glowing light | Generic faces; give the character distinct features |
| Western comic | Bold black outlines, flat strong color, hard shadows, dynamic poses | Lettering creeps in; ask for plain surfaces |
| Retro print | Mid-century printed illustration, four flat ink colors, slightly misaligned layers, paper grain, geometric shapes | State the exact colors and keep them |
| Pixel art | Low-resolution pixel art, crisp square pixels, limited palette, no smoothing | Pixel size changes between pages; compare on the sheet |
| Ink and wash | Loose dip-pen lines, a few transparent washes, much white paper | Faint on phones; keep the lines dark |
| East Asian brush painting | Ink brush on absorbent paper, few confident strokes, gray washes, mist and large empty space | Invented seals and writing; edit them away |
| Painterly oil | Oil paint with visible brushwork, rich shadows, warm focused light, soft grain | Dark pages; check brightness at phone size |

- **Manga here means the look, not the page format.** Each page is still one picture with a typeset caption and no speech balloons or drawn sound effects. Say this before the user chooses.
- **Black-and-white styles** cannot give each chapter its own color. Change the balance of black and white instead, or add one spot color.
- **Set `paper` and `ink`** in `book.json` to suit: white and near-black for manga and comics, warm cream for watercolor and gouache, deep blue with cream text for dark oil books.

## Keep It

The style is **locked once the character sheet is approved**. If the user wants a different style later, say that every finished page must be repainted, and give the number. When refreshing a finished book, keep its style unless the user asks to change it.
