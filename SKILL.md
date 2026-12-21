---
name: intuimation-studio
description: Make a math/ML explainer video end to end with Manim - script from first principles, voice-timed scenes, MuBot/NablaBot mascots, sound effects, original music, 4K render, reels, thumbnail and channel art - using the Intuimation Studio kit.
---

# Intuimation Studio: explainer videos end to end

Use this skill when someone wants a Manim explainer video (math, ML, CS), or any stage of one: a script,
scenes, voice timing, sound, a thumbnail, reels, channel art. The kit lives in this repository
(`intuimation_studio/`, the `istudio` command). Read `style/narration.md`, `style/visual.md` and
`style/sound.md` before writing anything; the prompts in `prompts/` are the detailed instructions for each stage.

## Setup (once per machine)

```bash
pip install -e <this repo>[voice]        # or: pip install "intuimation-studio[voice] @ git+https://github.com/intuimation-314/intuimation-studio-kit"
# needs: ffmpeg, a LaTeX install with dvisvgm (for Manim), and the Inter Display font for titles (optional)
istudio new my-video                      # asks channel name, handle, look, mascot, music, sfx -> studio.yaml
istudio new demo --example                # the worked example (uses the Intuimation brand preset)
```

Set the project up for the person's own channel (name, colours, mascot); use `brand: intuimation` only for
the Intuimation channel itself. If they have a narration style of their own, rewrite `style/narration.md`
with their hooks first. Follow GUIDELINES.md (voice, images, accuracy, credit).

## Stages (stop for approval where marked)

1. **Script** (prompt 01). Write the narration in parts with on-screen notes, first principles, the hook
   patterns from `style/narration.md`. Check every fact about the world with a search before stating it.
   Put it somewhere the person can edit, and **wait for approval** before animating.
   Save each part's narration to `script/pNN_name.txt` and list the parts in `studio.yaml`.
2. **Beats.** `istudio beats` prints the planned start of every sentence (at `wpm`). Scenes are written
   against these times.
3. **Scenes** (prompts 02 then 03). One file and one `TimedScene` class per part; `self.until(t)` at
   every sentence; `self.cue(...)` only for meaningful sounds. Every number is computed in code.
4. **Look before you go on.** `istudio render -q low --parts NN` then `istudio check -q low`; open the
   contact sheet and fix clipping, overlaps, LATE beats (prompt 04). Deliver each part as soon as it
   looks right; keep going unless asked to wait.
5. **Voice.** The person records the narration in their own voice (or uses TTS they have rights to).
   Add the files to `voice: files:` and run `istudio voice`: clean-up, word timestamps, alignment.
   This writes `warps/warp_NN.json`, so the next render waits where they spoke slowly and catches up
   where they spoke fast. Re-render; LATE beats after voice timing mean an animation must be shortened.
6. **Mix.** `istudio mix -q high` (or `-q 4k` for the final): holds the last frame if the voice runs
   long, places sound effects from the finished picture plus the cues, adds original music, prints chapters.
   Check sync by grabbing frames at keyword times.
7. **Package** (for every video, not only when asked):
   - **Thumbnails + titles** (prompt 05): put 2-3 variants under `thumbnails:` and 3-5 titles under
     `publish: titles:` (each paired with a variant), then `istudio thumbnail` -> `out/brand/thumbnail_a.png`...
     Look at every PNG. Titles under 60 characters, answered honestly by the video.
   - **Description + timestamps** (prompt 06): fill `publish: summary, sources, hashtags`; `istudio mix`
     (or `istudio publish`) writes `out/publish/chapters.txt`, `description.md`, `titles.md` from the real
     part lengths and warns if YouTube would reject the chapters (first at 0:00, 3+ chapters, 10 s each).
   - **Shorts** (prompt 07): 2-4 entries under `reels:` (25-50 s, start and end on sentence boundaries),
     then `istudio reels`. Before a voice exists, captions follow the script at the planned pace; re-run
     after `istudio voice` + `istudio mix` so captions match the recording.
   - `istudio brand` for banner/logo when asked.

Keep the person updated as parts finish; they often step away during long renders.

## Must-follow rules

- **Sync to the voice.** Beats follow the words. If an animation runs ahead, wait (`until`); if it
  runs behind, shorten it. Never let a visual appear before its sentence.
- **Sound effects only when needed.** Start with `density: light`; add cues only where they carry meaning.
- **First principles, no confusing analogies,** honest about what is and isn't proven.
- **Only material the person has the right to use.** Photos of real people, page screenshots and screen
  recordings come from the person (ask for them; use `picture()` placeholders until then). Do not
  download photos of public figures, draw company logos, or clone a voice that is not the person's own.
- **Mascots:** MuBot (curious) and NablaBot (driven), simple look, brief appearances, animated only through
  their methods. The mascot designs are CC BY-NC 4.0: fine for the person's videos, not for resale.
- **Manim pitfalls** (see docs/manim-pitfalls.md): never animate a grouped object's parts in
  `AnimationGroup`/`LaggedStart`; never `bot.animate.move_to`; `MathTex` parts are glyph lists.

## Outputs

`out/<project>_<quality>.mp4` (final), `out/reels/*.mp4`, `out/brand/thumbnail*.png`, `banner.png`,
`logo.png`, `mascots.png`, `out/publish/` (chapters.txt, description.md, titles.md); intermediate files under `build/`.
