# Visual style

## Colour roles (theme `intuimation`: black, blue, yellow)

| Role | Hex | Use it for |
| --- | --- | --- |
| bg | #000000 | background |
| ink | #FFFFFF | text, formulas |
| primary | #58C4DD | the main object: curves, MuBot, the thing being explained |
| accent | #F5C451 | the one thing to look at now: the step size, a highlight, NablaBot |
| warn | #FC6255 | errors, divergence, "no", red stamps |
| good | #83C167 | results, the minimum, "yes" |
| dim | #8A9AA6 | axes, secondary labels |

Use roles in code (`PRIMARY`, `ACCENT`, `color="accent"`), never raw hex, so a project can switch to
`paper` or `chalkboard` (or your own theme file) and everything follows.

One accent at a time: if everything is yellow, nothing is.

## Type

- Maths and labels: LaTeX (`Tex`, `MathTex`).
- Titles, thumbnails, reels: heavy sans (`title_text`, Inter Display Heavy by default).
- Code: Colab-style dark cells (`colab_cell`, `Notebook`), VS Code Dark+ colours.

## Layout

- Keep a 0.5-unit margin from every edge; check the contact sheet (`istudio check`) for anything clipped.
- Graphs: `grid_axes` gives equal scale on both axes and a faint grid, so circles look like circles and
  slopes look like what they are. Pass `y_unit` only when the curve would otherwise be unreadably tall.
- Labels never sit on top of curves or other labels. If they collide, move the label, not the maths.
- Leave space for the mascot only when the mascot is on screen.

## Mascots

- **MuBot** (blue μ, soft brows): curious, asks "but why?". **NablaBot** (yellow ∇, firm brows): driven,
  wants to step downhill. Two characters let you show a question and an answer instead of narrating both.
- They appear briefly inside lessons (a reaction, a question, a celebration) and then leave. Never in every frame.
- Use `express`, `ponder`, `think`, `move`, `pause`, `rest`, `say`; never animate their parts directly.
- Keep their look simple: plain eyes, no glossy eyes or blush.

## Thumbnails

- Few big words (3-6), one picture story, high contrast. Title on the left, the picture on the right.
- A real plot beats decoration: draw the actual function on a square grid.
- A mascot with an expression that matches the title's tone (skeptical for "did it really?", amazed for a reveal).
- Render at 4K (`istudio thumbnail --4k`) and check it at phone size.
