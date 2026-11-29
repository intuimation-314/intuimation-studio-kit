"""Sound effects, synthesised from scratch (no samples, nothing to license).

Vocabulary - what fits which moment:
  pop     something appears (a card, a dot, a label)              short pitched blip
  whoosh  scene change / everything clears                         filtered noise swell
  tick    counting, typing, stepping (use sparingly)               tiny click
  ding    a key value lands (a result, a check mark)               soft bell
  chime   a big reveal                                             two-note bell
  stamp   TRUE / FALSE / NOT YET stamps                            low thud + slap
  rise    zoom-outs, things growing                                upward sweep
  buzz    something is wrong (divergence, a mismatch)              low detuned buzz
  boing   a mascot hops                                            springy bend
  womp    a mascot is sad / an idea fails                          falling tone

    python -m intuimation_studio.audio.sfx preview out.wav     # every sound once, 1 s apart
"""
import sys

import numpy as np
import soundfile as sf

SR = 48000
rng = np.random.default_rng(7)


def env(n, a=0.003, d=0.1):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e


def tone(freq_fn, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq_fn(t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph)


def lowpass(x, k=8):
    return np.convolve(x, np.ones(k) / k, mode="same")


def pop(pitch=1.0):
    d = 0.09
    s = tone(lambda t: (900 - 5000 * t) * pitch, d) * env(int(d * SR), 0.002, 0.025)
    return 0.6 * s


def tick():
    d = 0.025
    n = int(d * SR)
    s = rng.standard_normal(n) * env(n, 0.0005, 0.004) + 0.5 * tone(lambda t: 2500 + 0 * t, d) * env(n, 0.0005, 0.006)
    return 0.25 * s


def whoosh(d=0.55):
    n = int(d * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    # sweep a simple resonant low-pass by varying the moving-average width
    for i, k in enumerate(np.linspace(40, 6, 8)):
        seg = slice(i * n // 8, (i + 1) * n // 8)
        out[seg] = lowpass(x, int(k))[seg]
    t = np.arange(n) / SR
    e = np.sin(np.pi * t / d) ** 2
    return 0.5 * out * e / (np.abs(out).max() + 1e-9)


def bell(f, d=1.2):
    n = int(d * SR)
    s = sum(a * tone(lambda t, ff=f * m: ff + 0 * t, d) for m, a in [(1, 1), (2.01, 0.4), (3.0, 0.2), (4.2, 0.1)])
    return s * env(n, 0.002, 0.35)


def ding():
    return 0.28 * bell(1320)


def chime():
    a, b = bell(988, 1.6), bell(1319, 1.6)
    out = np.zeros(len(a) + int(0.12 * SR))
    out[:len(a)] += a
    out[int(0.12 * SR):] += b
    return 0.22 * out


def stamp():
    d = 0.35
    n = int(d * SR)
    thud = tone(lambda t: 90 - 60 * t, d) * env(n, 0.001, 0.09)
    slap = lowpass(rng.standard_normal(n), 3) * env(n, 0.0005, 0.02)
    return 0.8 * thud + 0.35 * slap


def rise(d=1.4):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = tone(lambda t: 200 + 700 * (t / d) ** 2, d) * 0.4 + 0.3 * lowpass(rng.standard_normal(n), 12)
    e = (t / d) ** 1.5 * np.exp(-((t - d) / 0.15) ** 2 * 0.2)
    return 0.25 * s * e / e.max()


def buzz():
    d = 0.45
    n = int(d * SR)
    s = np.sign(tone(lambda t: 110 + 0 * t, d)) * 0.5 + np.sign(tone(lambda t: 116 + 0 * t, d)) * 0.5
    return 0.12 * lowpass(s, 20) * env(n, 0.01, 0.25)


def boing():
    d = 0.35
    n = int(d * SR)
    s = tone(lambda t: 300 + 250 * np.sin(2 * np.pi * 9 * t) * np.exp(-8 * t) + 300 * t, d) * env(n, 0.003, 0.12)
    return 0.4 * s


def womp():
    d = 0.7
    n = int(d * SR)
    return 0.3 * tone(lambda t: 330 - 200 * t, d) * env(n, 0.01, 0.35)


SOUNDS = {"pop": pop, "tick": tick, "whoosh": whoosh, "ding": ding, "chime": chime, "stamp": stamp,
          "rise": rise, "buzz": buzz, "boing": boing, "womp": womp}




def render(events, length, gains=None, seed=3):
    """events: [(seconds, name)] -> stereo float array at SR, normalised to peak 0.7."""
    gains = gains or GAIN
    track = np.zeros(int((length + 3) * SR))
    r = np.random.default_rng(seed)
    for t, name in events:
        s = pop(r.uniform(0.85, 1.15)) if name == "pop" else SOUNDS[name]()
        k = int(t * SR)
        if k >= len(track):
            continue
        seg = s[: len(track) - k]
        track[k:k + len(seg)] += gains.get(name, 0.5) * seg
    track = track[: int(length * SR)]
    peak = np.abs(track).max()
    if peak > 0:
        track = track / peak * 0.7
    return np.stack([track, track], 1)


GAIN = {"pop": 0.45, "tick": 0.5, "whoosh": 0.35, "ding": 0.6, "chime": 0.55, "stamp": 0.8, "rise": 0.45,
        "buzz": 0.5, "boing": 0.5, "womp": 0.55}

if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "preview":
    names = list(SOUNDS)
    sf.write(sys.argv[2], render([(0.3 + i, n) for i, n in enumerate(names)], len(names) + 1.5), SR)
    print("wrote", sys.argv[2], ", ".join(names))
