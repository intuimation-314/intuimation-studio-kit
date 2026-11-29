# The pipeline, stage by stage

```
script/*.txt ──istudio beats──▶ planned times ──▶ scenes/*.py (TimedScene.until)
                                                     │
                     istudio render -q low  ◀────────┘      istudio check  (contact sheets, LATE beats)
voice/*.mp3 ──istudio voice──▶ warps/warp_NN.json + build/voice/voice_NN.wav
                     istudio render -q high|4k   (now voice-timed)
                     istudio mix                 (hold frames, sfx from picture + cues, music, limiter)
                     istudio reels / thumbnail / brand
```

## Timing: planned time -> voice time

You write scenes against *planned* times: where each sentence starts if the script is read at an even
`wpm`. After recording, the aligner transcribes your voice (faster-whisper, word timestamps), matches
the script's words to the transcript (numbers are spelled out on both sides, so "1847" matches
"eighteen forty-seven"), and writes one anchor per sentence: `[planned_start, voice_start]`, plus an end
anchor. `TimedScene.until(t)` maps `t` through those anchors (piecewise linear), so the scene waits for
slow sentences and catches up on fast ones. A beat that cannot be reached in time is printed as
`LATE beat ...` in the render log.

## Voice clean-up

`highpass=f=80, afftdn=nf=-25, loudnorm=I=-16`: removes rumble and steady background noise and evens
the loudness. It does not change your voice or accent. For heavy noise, record closer to the mic in a
soft room; no filter fixes echo well.

## Sound effects

See `style/sound.md`. The scan streams a 320x180 grey copy of the finished video at 30 fps; an *onset*
is a frame whose change is well above the previous 0.4 s, a *clear* is when most of the screen fades to
the background within 0.8 s.

## Real pages (screen recordings)

```bash
istudio scroll stitch rec.mp4 page.png --crop 300 1620 180 1000     # the page's content box
istudio scroll pan page.png page.mov --size 1640x760 --duration 8 --box 1200:1320@3.5
ffmpeg -i build/high/v02.mp4 -i page.mov -filter_complex \
  "[1:v]setpts=PTS+12.0/TB[o];[0:v][o]overlay=140:160:eof_action=pass" -c:a copy v02_with_page.mp4
```
Use pages you may show and say where they came from on screen.

## 4K

`istudio render -q 4k && istudio mix -q 4k`. The warps are the same, so timing matches the 1080p cut.
4K renders take several times longer; render 1080p first to check everything.
