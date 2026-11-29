# Prompt 3: scene plan -> Manim code (Intuimation Studio)

Write `scenes/p{{NN}}_{{name}}.py` for this plan:

{{PASTE THE SCENE PLAN}}

Use the kit:
```python
from intuimation_studio.kit import *      # Manim + theme colours + mascots + widgets

class {{ClassName}}(TimedScene):
    def construct(self):
        self.until(0.0)    # planned time of the first sentence
        ...
        self.until(4.26)   # next sentence
        self.cue("ding")   # a meaningful sound right now
```
Available: colours BG INK DIM PRIMARY PRIMARY_DARK ACCENT WARN GOOD PANEL; `title_text(text, size, color)`;
`grid_axes(x_range, y_range, unit, grid, labels, numbers, y_unit)` -> (axes, grid, labels);
`MuBot(height)`, `NablaBot(height)` with `look`, `look_at`, `widen`, `glide`, `express(mouth=grin|flat|hmm|o,
brows=soft|determined|flat|one_up|up, look=DIR)`, `rock`, `hop_to`, and the one-call reactions
`pause(self)`, `ponder(self)`, `think(self)`, `move(self, point)`, `rest(self)`, `say(self, text)`, `unsay(self)`;
`colab_cell`, `Notebook`, `run_cell`, `code_block`, `type_line`, `mini_network`, `heat_image`, `picture(name)`.

Hard rules (each one cost real debugging time)
- Compute every number in code (loops, numpy), never type results by hand.
- Never animate a mascot's parts (`bot.eyes.animate`) or call `bot.animate.move_to`; use `glide`/`express`.
- Never wrap parts of a grouped object in `AnimationGroup`/`LaggedStart`/`FadeIn(VGroup(part, ...))`;
  pass plain lists of animations to `self.play`.
- `MathTex` parts are glyph lists in Manim CE 0.22; split strings into separate `MathTex` arguments
  when you need to colour a piece.
- Every animation must end before the next `until`. Keep run times explicit.
- End the scene with `self.until(<planned end>)` so the part is as long as its narration.
