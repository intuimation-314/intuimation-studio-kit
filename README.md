# Intuimation Studio

**Make math and ML explainer videos end to end with Manim:** a first-principles script, scenes that stay
in sync with *your own voice*, two mascots, sound effects placed from the picture, original music, 4K,
vertical reels with captions, thumbnails and channel art. Use it as a Python kit (`istudio`) or as a
**Claude skill** that runs the whole process with you.

![example](preview/example.gif)

Built while making videos for [Intuimation](https://www.youtube.com/@intuimation.314) (black, blue and
yellow, MuBot and NablaBot). Everything here is the pipeline behind those videos, cleaned up so you can
use it with your own topic, voice and look.

## What's inside

| Component | What it does |
| --- | --- |
| **Voice-timed scenes** | Write scenes against planned times (`self.until(4.26)`). After you record, the aligner maps every sentence to your real voice, so animations wait when you talk slowly and catch up when you talk fast. Late beats are reported. |
| **Voice tools** | Light clean-up (rumble, steady noise, loudness), word timestamps with faster-whisper, script-to-voice alignment. Your voice stays your voice. |
| **Mascots** | MuBot (curious) and NablaBot (driven) blink on their own and react: `pause`, `ponder`, `think`, `move`, `say`, plus poses for thumbnails. Make your own from any glyph. |
| **Themes** | `intuimation` (black/blue/yellow), `paper`, `chalkboard`, or your own YAML. Scenes use colour roles, so one line switches the look. |
| **Widgets** | Equal-scale axes on a square grid, heavy titles, Colab-style code cells and notebooks, typewriter code, small networks, heat images. |
| **Sound** | 10 synthesised effects (pop, whoosh, ding, chime, stamp, ...) placed from the finished video, plus your own `self.cue("chime")`. Density: off / light / normal. |
| **Music** | Original background music synthesised on your machine (calm, curious, focus, uplift). No samples, nothing to license. |
| **Mix & 4K** | Holds the last frame if the voice runs long, mixes voice / effects / music with a limiter, prints YouTube chapters. 1080p60 or 2160p60. |
| **Reels** | 1080x1920 clips with a hook title and big word-by-word captions from your transcript (or from the script before you record). |
| **Brand** | Thumbnail templates (title + real plot + mascot pose) with A/B variants, YouTube banner (safe-area aware), profile logo. |
| **Publish** | `istudio publish` writes chapters (checked against YouTube's rules), a description with sources and credits, and your title options paired with thumbnails. |
| **Page scrolls** | Turn a screen recording of a web page into one clean tall image and a smooth scrolling overlay. |
| **Claude skill + prompts** | `SKILL.md` and `prompts/` take a topic to a finished video: script, scene plan, code, review, thumbnail, description, reels. |
| **Style guides** | `style/` captures the narration voice (with real hook examples), visual rules and sound levels. |

| Thumbnail template | Mascots and poses |
| --- | --- |
| ![thumbnail](preview/thumbnail.png) | ![mascots](preview/mascots.png) |

![banner](preview/banner.png)

## Quick start

```bash
git clone https://github.com/intuimation-314/intuimation-studio-kit && cd intuimation-studio-kit
pip install -e ".[voice]"          # needs ffmpeg and LaTeX (for Manim); Inter Display font optional

istudio new my-video               # asks: channel name, handle, look, mascot, music, sound effects
cd my-video
istudio beats                      # when each sentence starts
istudio render -q low              # fast preview of every part
istudio check -q low               # contact sheets: look before you continue
istudio mix -q low                 # sound effects + music -> out/my-video_low.mp4
istudio thumbnail && istudio brand # thumbnail(s), banner, logo, mascot sheet
istudio publish                    # chapters, description, titles -> out/publish/
istudio reels -q low               # vertical Shorts with captions -> out/reels/
```

Render only some parts with `--parts 1 3` (or `01 03`).

**On Windows:** install [MiKTeX](https://miktex.org/) (it fetches LaTeX packages on first use) and ffmpeg
(e.g. `choco install ffmpeg`). MiKTeX may print "no MiKTeX administrator has checked for updates" on every
render; it is harmless. Titles use Inter Display if it is installed; otherwise set `title_font` in your
theme to a heavy font you have (for example `Segoe UI`).

With your voice: record the narration, list the files under `voice: files:` in `studio.yaml`, then
`istudio voice && istudio render -q high && istudio mix -q high` (use `-q 4k` for the final).

Want to see a finished project first? `istudio new demo --example` copies the gradient descent short above.

## Make it your channel

`istudio new` sets everything up for you; change any of it later in `studio.yaml`.

| You want | Set |
| --- | --- |
| Your name, handle, tagline | `brand: {channel, handle, tagline}` |
| Your colours and fonts | `theme: paper` / `chalkboard`, or your own `my_theme.yaml` |
| Your own mascot | `mascots: {custom: {glyph: '\pi'}}` (any LaTeX symbol) or switch mascots off |
| Your voice and pace | `voice: files`, `wpm` |
| Your sound | `audio: music: mood` (calm, curious, focus, uplift), `sfx: density` (off, light, normal) |
| Your narration style | rewrite `style/narration.md`; the prompts and the Claude skill follow it |

![your channel](preview/custom_channel.png)
*The same kit set up for a made-up channel, "Prime Time": chalkboard theme, a π mascot, its own banner, logo and thumbnail.*

## A scene

```python
from intuimation_studio.kit import *

class Slope(TimedScene):
    def construct(self):
        ax, grid, labs = grid_axes((-3.5, 3.5, 1), (-0.5, 9.5, 1), unit=1.05, y_unit=0.64)
        curve = ax.plot(lambda x: x ** 2, x_range=[-3.05, 3.05], color=PRIMARY)
        self.until(0.0)                         # "Take the simplest valley: x squared."
        self.play(FadeIn(grid), Create(ax), Create(curve))
        self.until(4.65)                        # "The slope there is six, ..."
        self.play(Create(ax.plot(lambda x: 9 + 6 * (x - 3), x_range=[2.2, 3.4], color=WARN)))
        mu = MuBot(height=1.3).to_corner(DR)
        self.play(FadeIn(mu))
        mu.ponder(self)
        self.cue("ding")
```

## Use it with Claude

Add this repository as a skill (or point Claude at `SKILL.md`) and ask for a video:
*"Make a 10-minute video on eigenvectors from first principles, in my channel's style."*
Claude writes the script for your approval, plans and codes each part, renders and checks contact
sheets, aligns your recording, mixes, and makes the thumbnail, description and reels. The skill keeps
the rules that matter: beats follow your voice, sound effects only when needed, first principles,
honest claims, and only material you have the right to use.

## Project layout

```
studio.yaml        settings (parts, theme, voice, audio, brand, thumbnail, reels)
script/pNN_*.txt   narration, exactly as spoken
scenes/pNN_*.py    one TimedScene per part
voice/             your recordings
assets/            your images (photos you may use, screenshots)
warps/             written by `istudio voice`: planned -> voice time
build/  out/       generated
```

## Docs

[Usage guidelines](GUIDELINES.md) · [Pipeline](docs/pipeline.md) · [Customise](docs/customize.md) · [Manim pitfalls](docs/manim-pitfalls.md) ·
[Narration style](style/narration.md) · [Visual style](style/visual.md) · [Sound](style/sound.md) · [Prompts](prompts/README.md)

## Usage guidelines

Free to use, including in monetised videos. Use your own voice, only images you're allowed to show, and
compute every number on screen. Credit the mascots if you use them, and give your channel its own name and
look. Details in [GUIDELINES.md](GUIDELINES.md).

## Licence

Code: MIT. MuBot and NablaBot designs: CC BY-NC 4.0 (use them in your videos with credit; see
[LICENSE-MASCOTS.md](LICENSE-MASCOTS.md)). Music and sound effects are generated by the code, so what
you generate is yours.

Use your own voice (or text-to-speech you have the rights to), and only photos, pages and recordings you
are allowed to show.
