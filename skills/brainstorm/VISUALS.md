# Visuals

A visual exists to get a reaction, so make it early, make it cheap, and expect to replace it. Nothing here needs a server.

## Pick the Lightest Form That Answers the Question

| Question | Form |
| :--- | :--- |
| Rough layout, a short flow, before/after | Text sketch in the message |
| How a screen looks or feels; options that differ visually | HTML mockup, options side by side and labeled A / B / C |
| Steps, states, or structure too big for a text sketch | HTML/SVG diagram, or Mermaid where the chat renders it |
| Story: who relates to whom, what happens when, where things are | Character map, timeline with a tension curve, or scene map as HTML/SVG |
| Mood, illustration, a place, a cover | Generated image if a tool is available, otherwise an SVG composition or a palette-and-type board |
| Physical layout: a room, a stall, seating | Top-down plan to scale, as SVG |
| Real interaction, 3+ polished variants, or tricky state logic | Hand over to `/prototype` if installed; otherwise a small clickable HTML mockup |

A question about a visual topic is not always a visual question. "Do we need a dashboard at all?" is text.

## Deliver It

| Form | Claude | Antigravity |
| :--- | :--- | :--- |
| Text sketch | In the message, inside a code block | Same |
| HTML/SVG | Use the first that is available: (1) a tool that renders a file or visual in the conversation; (2) otherwise report the full file path and the command to open it (`open`, `xdg-open`, or `start`) | Follow the built-in `generative_ui` skill: compact widgets inline, larger ones in the side panel |
| File location | `.scratch/mocks/<slug>.html` if `.scratch/` is already git-ignored, otherwise the session's scratch directory or `${TMPDIR:-/tmp}/mocks/` | `<artifact_dir>/scratch`, or wherever `generative_ui` puts it |
| Generated image | No built-in image generator: draw with HTML/SVG | Use an image-generation tool if one is listed; otherwise draw with HTML/SVG |

- **Do not edit `.gitignore` or publish to a URL just to show a mockup.** Publish only if the user asks for a link.
- **Image services that need a key or cost money** are used only if the user agrees first.
- **Do not put mockups in a question picker's option previews.** Some clients cut them off or drop them. Show the visual in the conversation, then ask.

## Make It Useful

- **One question per visual.** Say in one line what to look at and what you want to know.
- **Options must really differ** in structure or idea, not only in color. Two or three are enough.
- **Use believable content** taken from the user's idea, never lorem ipsum. Include an awkward case: a long name, an empty list, a zero.
- **Match the fidelity to the decision.** Keep it plain and gray while deciding structure, and add color and type only when the look is the question. In an existing product, follow its current style.
- **Self-contained:** one HTML file with inline CSS and JS, no CDN, no build step, readable on a phone and in light and dark mode.
- **Check it against the decisions.** Compare every part, captions included, with what is settled and with what you are recommending in the same message. Fix mismatches first.
- **Check that it renders.** Open it if you have a browser tool and look for overlaps, cut-off text, and errors. If you could not check it, say so.
- **Revise in place.** After feedback, update the same mockup and say what changed. Go back to several options only when the direction itself is rejected.
- **Mark mockups as throwaway.** They settle decisions and are not the start of the product code.
