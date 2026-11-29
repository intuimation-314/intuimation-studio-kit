# Manim pitfalls (each one cost real debugging time)

- **Never animate a mascot's parts** (`bot.eyes.animate...`) and never use `bot.animate.move_to(...)`:
  Manim detaches the part or suspends updaters, and the blink stops. Use `glide`, `look`, `express`,
  `hop_to` and the reactions; they animate the whole bot with `UpdateFromAlphaFunc(..., suspend_mobject_updating=False)`.
- **Never wrap parts of a grouped object in `AnimationGroup`, `LaggedStart`, `Succession` or
  `FadeIn(VGroup(part, ...))`.** Manim adds the new group to the scene and pulls the parts out of their
  parent: draw order breaks (a cell box covers its own code). Pass plain lists: `self.play(*reveal_cell(c))`.
- Animating individual children of a stacked group draws them on top of later siblings during the
  animation. For effects over many children, animate the parent with `UpdateFromAlphaFunc`.
- Typewriter text: toggle glyph opacity in an `UpdateFromAlphaFunc` (`type_line`), not `FadeIn` per character.
- Manim CE 0.22: `MathTex` parts are glyph lists. To colour one piece, pass it as its own argument:
  `MathTex("x - ", r"\eta", r"\cdot 2x")` then `[1].set_color(ACCENT)`.
- Code width: about 0.165 units per character at font 20 in `Code`. Keep lines under ~35 characters or
  let `colab_cell` shrink them.
- `Text` strips trailing spaces: build spacing with `arrange(buff=...)`.
- Anything long across the top right collides with mascots or panels: anchor panels by their left edge.
- `Text(..., weight=...)` takes Manim weight names (`BOLD`, `HEAVY`, `ULTRAHEAVY`), not CSS names.
- Setup: `manimpango` needs `libpango1.0-dev`; LaTeX needs `dvisvgm`, `standalone`, `preview`.
