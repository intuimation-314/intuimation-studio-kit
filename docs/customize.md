# Customise it

The quickest way: `istudio new my-video` asks for your channel name, handle, tagline, look, mascot, music
mood and sound-effect density, and writes `studio.yaml` (plus `my_theme.yaml` if you chose custom colours).
Without questions: `istudio new my-video --yes --channel "Prime Time" --handle @primetime --theme chalkboard
--mascot custom --glyph '\pi' --mood curious --density light`.

## Brand presets

`brand: intuimation` loads the Intuimation channel's name, handle, wordmark and logo (used by the example).
Override pieces with `brand: {preset: intuimation, handle: "@me"}`. For your own channel, fill in `brand:` yourself.

## Your own theme

Make `my_theme.yaml` in the project and set `theme: my_theme.yaml`:
```yaml
base: intuimation          # start from a preset, change only what you need
bg: "#0B1020"
primary: "#7AA2F7"
accent: "#E0AF68"
title_font: "Montserrat"
title_weight: HEAVY
```
Presets: `intuimation` (black/blue/yellow), `paper` (light), `chalkboard` (green board).
Every colour in scenes, mascots, thumbnails, banners and reels comes from the theme.

## Your own mascot

Easiest: in studio.yaml set `mascots: {custom: {glyph: '\pi', color: primary}}` and use `@custom` in your
wordmark/logo tokens and `bot: custom` in the thumbnail. In scenes, `main_mascot()` returns it, or build one
directly: `GlyphBot(r"\lambda", height=2, color=ACCENT, eyes_y=0.14, eye_gap=0.42, mouth_y=0.5)`.
It blinks, looks, reacts and poses exactly like MuBot.

Symbols with a bar between two openings (θ, Θ) can use that bar as the mouth: set
`mascots: {custom: {glyph: '\theta', bar_mouth: true}}`. The bar stays straight when neutral, bends into a
smile, tilts for "hmm" and opens into a small ring for "o".

For full control, subclass `MuBot` like `NablaBot` does (`intuimation_studio/bots.py`): set `self.body` to any glyph
(`MathTex(r"\pi")`, `MathTex(r"\lambda")`, `MathTex(r"\Sigma")`), call `_build_face(...)` with eye and
mouth positions as fractions of the glyph's box, then `_start_blink(...)`. You get blinking, looking,
expressions, reactions and poses for free.

## Your channel art

`brand:` in studio.yaml: channel name, handle, tagline, `wordmark` tokens (text, LaTeX starting with `\`,
or `@mubot`/`@nablabot` to put a mascot inside the name), `logo` tokens, faint banner equations.

## Music and sound

`audio.music.mood`: calm | curious | focus | uplift, and `seed` for a different tune. `audio.sfx.density`:
off | light | normal. Add your own sounds by adding functions to `intuimation_studio/audio/sfx.py` and
registering them in `SOUNDS`.

## Thumbnails

`thumbnail:` block: `title_graph` or `big_title`, title lines with colour roles, an optional equation, a
plot (`function` in x, `parametric` in t, or `points` from a `.npy` in assets/), a mascot pose and mark.
