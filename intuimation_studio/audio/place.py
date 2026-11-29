"""Place sound effects from the FINISHED picture, so they land exactly when things happen on screen.

1. Scan the video (30 fps, small grey copy, streamed frame by frame).
   onset = motion starts after a calm moment;  clear = most of the screen fades to the background.
2. whoosh on every clear, pop on onsets where something new appears (thinned by `density`).
3. Your cue() calls from the scenes (ding, chime, stamp, ...) are added at their exact times,
   snapped to the nearest onset within 0.6 s.
4. Never two sounds within 0.5 s; pops never within 1.2 s of another sound.

density: off (only your cues) | light (pops >= 3.5 s apart) | normal (pops >= 1.8 s apart)
"""
from __future__ import annotations

import json
import subprocess

import numpy as np

from . import sfx as S

FPS = 30
W, H = 320, 180


def scan(video):
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={FPS},scale={W}:{H}",
                             "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    fr = W * H
    diffs, contents, prev = [], [], None
    bg_level = None
    while True:
        buf = proc.stdout.read(fr)
        if len(buf) < fr:
            break
        f = np.frombuffer(buf, np.uint8).astype(np.float32)
        if bg_level is None:                       # works for dark and light themes
            bg_level = float(np.median(f))
        diffs.append(0.0 if prev is None else float(np.abs(f - prev).mean()))
        contents.append(float((np.abs(f - bg_level) > 35).mean()))
        prev = f
    proc.wait()
    return np.array(diffs), np.array(contents)


def detect(diff, content):
    n = len(diff)
    onsets = []
    for i in range(12, n):
        base = diff[i - 12:i - 1].mean()
        if diff[i] >= 0.1 and diff[i] > 3 * base + 0.03 and (not onsets or i - onsets[-1] > 9):
            onsets.append(i)
    clears = []
    for i in range(3, n - 24):
        before, after = content[i - 3], content[i + 24]
        if before > 0.03 and after < 0.35 * before and diff[i] > 0.15 and (not clears or i - clears[-1] > 45):
            clears.append(i)
    return np.array(onsets) / FPS, np.array(clears) / FPS


def place(video, cues=(), density="normal"):
    """-> (events [(t, name)], length seconds)."""
    diff, content = scan(video)
    n = len(diff)
    T = n / FPS
    on_t, cl_t = detect(diff, content)
    events = []
    for t, name in sorted(cues):
        if len(on_t):
            j = int(np.argmin(np.abs(on_t - t)))
            if abs(on_t[j] - t) <= 0.6:
                t = float(on_t[j])
        events.append((float(t), name))
    if density != "off":
        events += [(float(t), "whoosh") for t in cl_t]
        gap = 3.5 if density == "light" else 1.8
        taken = [t for t, _ in events]
        last = -9
        for t in on_t:
            if any(abs(t - u) < 1.2 for u in taken) or t - last < gap:
                continue
            i = int(t * FPS)
            if content[min(n - 1, i + 12)] < 0.6 * content[max(0, i - 1)]:   # a clear, not an appearance
                continue
            events.append((float(t), "pop"))
            last = t
    events.sort()
    clean = []
    for t, nm in events:
        if clean and t - clean[-1][0] < 0.5:
            if nm != "pop" and clean[-1][1] == "pop":
                clean[-1] = (t, nm)
            continue
        clean.append((t, nm))
    return clean, T


def load_cues(paths_offsets):
    """[(cues.jsonl path, part offset seconds)] -> [(t, name)] on the full-video clock."""
    out = []
    for path, off in paths_offsets:
        try:
            for line in open(path):
                t, name = json.loads(line)
                out.append((off + float(t), name))
        except FileNotFoundError:
            pass
    return out
