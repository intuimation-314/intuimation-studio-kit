"""TimedScene: keep every beat in step with the narration.

Write each scene against *planned* times (where a word falls if the script is read at an even pace;
`istudio beats` prints them). After you record your voice, `istudio align` writes a warp file that
maps planned time -> real voice time, and `istudio render` passes it in. So the same scene code
waits longer where you spoke slowly and catches up where you spoke fast.

    class Hook(TimedScene):
        def construct(self):
            self.until(0.0);  self.play(Write(title))
            self.until(4.8);  self.play(Create(curve))     # "...and this curve..." starts at 4.8 s
            self.cue("chime")                              # a sound effect at this exact moment

If an animation runs past the next beat, the render log prints a LATE line: shorten that animation.
"""
import json
import os
import sys

import numpy as np
from manim import *

from .active import T, ROOT


class TimedScene(MovingCameraScene):
    def warp(self, t):
        """Planned time -> voice time. TWARP = JSON list of [planned, voice] anchors (piecewise linear,
        slope 1 after the last one). TSCALE = plain stretch. Neither: unchanged."""
        if not hasattr(self, "_warp"):
            path = os.environ.get("TWARP")
            self._warp = json.load(open(path)) if path and os.path.exists(path) else None
        if self._warp:
            s = [a[0] for a in self._warp]
            v = [a[1] for a in self._warp]
            if t >= s[-1]:
                return v[-1] + (t - s[-1])
            return float(np.interp(t, s, v))
        return t * float(os.environ.get("TSCALE", "1"))

    def until(self, t):
        """Wait until planned time t (seconds into this part's narration)."""
        planned, t = t, self.warp(t)
        dt = t - self.renderer.time
        if dt > 1 / config.frame_rate:
            self.wait(dt)
        elif dt < -0.25:
            print(f"LATE beat planned={planned:.2f} target={t:.2f} actual={self.renderer.time:.2f} "
                  f"late_by={-dt:.2f}", file=sys.stderr, flush=True)

    def cue(self, sound):
        """Ask for a sound effect right now (pop, ding, chime, whoosh, stamp, rise, buzz, boing, womp, tick).
        Most pops and whooshes are placed automatically from the picture; use cue() for meaningful moments."""
        path = os.environ.get("STUDIO_CUES")
        if path:
            with open(path, "a") as f:
                f.write(json.dumps([round(self.renderer.time, 3), sound]) + "\n")


def section_title(number, title, color=None):
    num = Tex(str(number), font_size=40, color=color or T.primary)
    t = Tex(title, font_size=40, color=T.ink)
    g = VGroup(num, t).arrange(RIGHT, buff=0.3).to_corner(UL, buff=0.5)
    g.set_z_index(7)
    return g


def picture(name, width=3.0, label=None):
    """An image from the project's assets/ folder, or a clearly marked placeholder of the same size
    (so the edit lines up before you have the file). Use only images you have the right to use."""
    path = ROOT / "assets" / name
    if path.exists():
        img = ImageMobject(str(path))
        img.set(width=width)
        frame = SurroundingRectangle(img, buff=0, color=T.ink, stroke_width=2)
        return Group(img, frame)
    h = width * 0.66
    box = Rectangle(width=width, height=h, fill_color=T.panel, fill_opacity=0.6, stroke_width=0)
    dashed = DashedVMobject(Rectangle(width=width, height=h, color=T.primary, stroke_width=2), num_dashes=40)
    txt = VGroup(Tex("PLACEHOLDER", font_size=26, color=T.primary),
                 Tex(label or name.replace("_", r"\_"), font_size=22, color=T.ink),
                 Tex(r"assets/" + name.replace("_", r"\_"), font_size=18, color=T.dim)).arrange(DOWN, buff=0.12)
    txt.move_to(box)
    return VGroup(box, dashed, txt)
