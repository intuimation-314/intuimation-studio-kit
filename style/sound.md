# Sound

## Levels (defaults in studio.yaml)

| Track | Volume | Notes |
| --- | --- | --- |
| voice | 1.0 | cleaned up: high-pass, FFT denoise, loudness -16 LUFS |
| sound effects | 0.35 | placed from the finished picture |
| music | 0.09 | sits about 25-30 dB under the voice; fades out over the last 4 s |

A limiter on the final mix keeps peaks under -0.5 dB.

## Sound effects: only when needed

Most videos sound best with fewer effects than you first think. `density: light` is a good default
for talky videos; `normal` suits busy animation; `off` keeps only the cues you placed by hand.

- **Automatic:** a whoosh when the screen clears, a pop when something new appears (pops at least
  1.8 s apart, never within 1.2 s of another sound).
- **By hand, for meaning:** `self.cue("ding")` when a key number lands, `chime` for a big reveal,
  `stamp` for TRUE/FALSE stamps, `buzz` for something wrong, `boing` when a mascot hops,
  `womp` when an idea fails, `rise` for a zoom-out.
- Hear them all: `istudio sfx-preview sounds.wav`.

## Music

Original, synthesised by the kit (no samples, nothing to license). Moods: `calm` (default),
`curious`, `focus`, `uplift`. Change `seed` for a different tune in the same mood.
