"""Original background music, synthesised from scratch (no samples, nothing to license):
soft piano, a warm pad, a quiet bass and reverb. Seeded, so the same settings give the same track.

Moods (all built on the same engine; pick with --mood or audio.music.mood in studio.yaml):
  calm      D major, 66 bpm   contemplative, sits well under a voice (the Intuimation default)
  curious   G major, 80 bpm   a little brighter and busier, good for hooks and puzzles
  focus     A minor-ish, 60 bpm, sparse   for dense derivations, almost no melody
  uplift    E major, 88 bpm   for endings and "it works!" moments

    python -m intuimation_studio.audio.music 120 music.wav --mood calm --seed 314
"""
import sys
import numpy as np
from scipy.signal import fftconvolve
from scipy.io import wavfile

SR = 44100
BPM = 66
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(314)
MOODS = {"calm": (0, 66, 1.0), "curious": (5, 80, 1.15), "focus": (-5, 60, 0.45), "uplift": (2, 88, 1.25)}
TRANSPOSE, MELODY = 0, 1.0

CH = {  # voicings as MIDI notes (bass first)
    "Dmaj7": [50, 57, 61, 66], "Bm7": [47, 54, 57, 62], "Gmaj7": [43, 50, 54, 59],
    "Asus": [45, 52, 57, 62], "A": [45, 52, 57, 61], "Em7": [40, 47, 55, 62], "F#m7": [42, 49, 57, 64],
    "D/F#": [42, 50, 57, 62],
}
PROG_A = ["Dmaj7", "Bm7", "Gmaj7", ("Asus", "A")]
PROG_B = ["Gmaj7", "F#m7", "Em7", ("Asus", "A")]
PROG_C = ["Bm7", "Gmaj7", "D/F#", ("Asus", "A")]
PENT = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83]   # D major pentatonic, melody range


def hz(m):
    return 440.0 * 2 ** ((m + TRANSPOSE - 69) / 12)


def piano(m, vel=0.5, dur=4.5):
    """Soft felt-piano-like tone: a few slightly inharmonic partials, fast attack, partial-dependent decay."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    out = np.zeros(n)
    for h, amp in enumerate([1.0, 0.42, 0.18, 0.08, 0.035], start=1):
        fh = f * h * (1 + 0.0004 * h * h)
        if fh > 9000:
            break
        decay = 0.9 + 0.55 * h + f / 1400
        out += amp * np.sin(2 * np.pi * fh * t + rng.uniform(0, 6.28)) * np.exp(-t * decay)
    attack = np.minimum(1, t / 0.006)
    out *= attack * vel * (1.0 if m > 52 else 0.8)
    return out


def pad(notes, dur, amp=0.05):
    n = int((dur + 2.5) * SR)
    t = np.arange(n) / SR
    env = np.minimum(1, t / 1.6) * np.where(t > dur, np.exp(-(t - dur) / 0.9), 1.0)
    out = np.zeros(n)
    for m in notes:
        for det in (-0.004, 0.004):
            f = hz(m) * (1 + det)
            out += np.sin(2 * np.pi * f * t) + 0.18 * np.sin(4 * np.pi * f * t)
    # gentle slow tremolo for movement
    out *= env * (1 + 0.08 * np.sin(2 * np.pi * 0.21 * t)) * amp / len(notes)
    return out


def add(buf, sig, start, pan=0.0):
    i = int(start * SR)
    if i >= buf.shape[0]:
        return
    j = min(buf.shape[0], i + len(sig))
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:j, 0] += sig[: j - i] * l
    buf[i:j, 1] += sig[: j - i] * r


def build(length):
    buf = np.zeros((int((length + 6) * SR), 2))
    t = 0.0
    bar_i = 0
    mel = 5                      # index into PENT for the melody random walk
    while t < length:
        section = int(t // 60) % 4           # changes texture about every minute
        prog = [PROG_A, PROG_A, PROG_B, PROG_C][section] if t > 16 else PROG_A
        chord = prog[bar_i % 4]
        names = chord if isinstance(chord, tuple) else (chord, chord)
        v = CH[names[0]]
        # pad + bass
        add(buf, pad(v[1:] + [v[1] + 12], BAR, amp=0.06 if t > 8 else 0.04), t)
        add(buf, piano(v[0] - 12, 0.32, 5.0) * 0.55 + piano(v[0], 0.16, 5.0), t, pan=-0.15)
        intro = t < 16
        # arpeggio (eighth notes) - sparse in the intro and in section 3
        tones = v[1:] + [v[1] + 12, v[2] + 12]
        pattern = [0, 1, 2, 3, 4, 3, 2, 1]
        for k, idx in enumerate(pattern):
            if intro and k % 2:
                continue
            if section == 3 and k in (1, 5) and rng.random() < 0.6:
                continue
            vv = CH[names[1]] if k >= 4 else v      # Asus resolves to A halfway through the bar
            tones_k = vv[1:] + [vv[1] + 12, vv[2] + 12]
            m = tones_k[idx]
            vel = 0.20 + 0.06 * (k == 0) + rng.uniform(-0.03, 0.03)
            add(buf, piano(m, vel, 3.5), t + k * BEAT / 2 + rng.uniform(0, 0.012), pan=np.clip((m - 60) / 30, -0.6, 0.6))
        # melody: slow pentatonic random walk, more active in sections 1 and 2
        if not intro and section in (1, 2, 3):
            for beat in (0, 2) if section != 2 else (0, 1.5, 2, 3):
                if rng.random() < (0.75 if section != 3 else 0.45) * MELODY:
                    mel = int(np.clip(mel + rng.choice([-2, -1, -1, 0, 1, 1, 2]), 2, len(PENT) - 1))
                    m = PENT[mel]
                    # stay consonant: nudge to a chord tone on the downbeat
                    if beat == 0:
                        pcs = {x % 12 for x in v}
                        while m % 12 not in pcs and mel > 2:
                            mel -= 1
                            m = PENT[mel]
                    add(buf, piano(m, 0.30 + rng.uniform(-0.04, 0.04), 5.0), t + beat * BEAT + rng.uniform(0, 0.015), pan=0.25)
        t += BAR
        bar_i += 1
    return buf


def reverb(x, seconds=3.2, wet=0.32):
    n = int(seconds * SR)
    tt = np.arange(n) / SR
    out = np.zeros_like(x)
    for c in range(2):
        ir = rng.standard_normal(n) * np.exp(-tt / 0.85)
        ir[: int(0.012 * SR)] = 0          # small pre-delay
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = fftconvolve(x[:, c], ir)[: len(x)]
    return (1 - wet) * x + wet * out


def make(length, path, mood="calm", seed=314):
    global rng, BPM, BEAT, BAR, TRANSPOSE, MELODY
    TRANSPOSE, BPM, MELODY = MOODS[mood]
    BEAT = 60 / BPM
    BAR = 4 * BEAT
    rng = np.random.default_rng(seed)
    dry = build(length)
    y = reverb(dry)[: int(length * SR)]
    a = np.exp(-2 * np.pi * 5500 / SR)           # gentle high cut for warmth
    from scipy.signal import lfilter
    lp = lfilter([1 - a], [1, -a], y, axis=0)
    y = 0.6 * lp + 0.4 * y
    n = len(y)
    fade_in, fade_out = min(int(3 * SR), n // 3), min(int(7 * SR), n // 3)
    y[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    y[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None] ** 1.5
    y /= np.max(np.abs(y)) / 0.6
    wavfile.write(path, SR, (y * 32767).astype(np.int16))
    return n / SR


def main():
    import argparse
    p = argparse.ArgumentParser(description="synthesise background music")
    p.add_argument("seconds", type=float)
    p.add_argument("out")
    p.add_argument("--mood", default="calm", choices=sorted(MOODS))
    p.add_argument("--seed", type=int, default=314)
    a = p.parse_args()
    print("wrote", a.out, f"{make(a.seconds, a.out, a.mood, a.seed):.1f}s", a.mood)


if __name__ == "__main__":
    main()
