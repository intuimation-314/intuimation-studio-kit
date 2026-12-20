"""MuBot and NablaBot: two mascots that blink on their own, look around, talk, and react.

    mu = MuBot(height=2)          # curious one: blue mu, soft brows      ("but why?")
    nb = NablaBot(height=1.7)     # driven one: yellow nabla, firm brows  ("which way is down?")

Animations (pass to self.play; they never stop the blink):
    look(dir) look_at(mob) widen(f) glide(point) express(mouth=, brows=, look=) rock() hop_to(point)
One-call reactions (they play on the scene):
    pause(scene) ponder(scene) think(scene) move(scene, point) rest(scene) say(scene, text) unsay(scene)
Stills (thumbnails): pose(bot, "skeptical" | "amazed" | "happy" | "pondering" | "determined" | "worried")

Rule: never animate a bot's parts (bot.eyes.animate...) or use bot.animate.move_to(...);
Manim then detaches parts or suspends the blink. Use the methods above.
Colours come from the active theme (primary for MuBot, accent for NablaBot, face for mouth/brows).
"""
import math
import random

import numpy as np
from manim import *

from .active import T

MOUTHS = ("grin", "flat", "hmm", "o")
BROWS = ("soft", "determined", "flat", "one_up", "up")


class MuBot(VGroup):
    REST_BROWS = "soft"

    def __init__(self, height=2.0, color=None, brows=True, seed=7, auto_blink=True, **kwargs):
        super().__init__(**kwargs)
        self.body = MathTex(r"\mu", color=color or T.primary)
        self.body.set_height(height)
        self._build_face(height, eye_at=((0.312, 0.13), (0.758, 0.13)), eye_size=(0.235, 0.25),
                         pupil=0.075, mouth_at=(0.50, 0.455), brows=("soft" if brows is True else brows))
        self._start_blink(seed, auto_blink)

    # ---------- construction ----------
    def _build_face(self, height, eye_at, eye_size, pupil, mouth_at, brows):
        w, h = self.body.width, self.body.height
        ul = self.body.get_corner(UL)

        def at(rx, ry):
            return ul + RIGHT * rx * w + DOWN * ry * h

        def make_eye(center):
            white = Ellipse(width=eye_size[0] * w, height=eye_size[1] * h, color=T.eye_outline or WHITE,
                            fill_color=WHITE, fill_opacity=1,
                            stroke_width=max(1.5, 2.2 * height / 2) if T.eye_outline else 0)
            p = Circle(radius=pupil * w, color=T.pupil, fill_color=T.pupil, fill_opacity=1, stroke_width=0)
            shine = Circle(radius=pupil * w / 3.1, color="#CCCCCC", fill_color="#CCCCCC",
                           fill_opacity=1, stroke_width=0)
            return VGroup(white, p, shine).move_to(center)

        self.eyes = VGroup(*[make_eye(at(*e)) for e in eye_at])
        self._sw = max(2, 4 * height / 2)
        self._mrx, self._mry = mouth_at
        self.mouth = self._mouth_shape("grin")
        self.brows = self._brow_shapes(brows) if brows else VGroup()
        self.add(self.body, self.eyes, self.brows, self.mouth)
        self.bubble = None

    def _start_blink(self, seed, auto_blink):
        self._rng = random.Random(seed)
        self._clock = 0.0
        self._next_blink = self._rng.uniform(1.0, 2.5)
        self._lid = 1.0
        if auto_blink:
            self.add_updater(MuBot._blink_updater)

    # geometry is read from the body each call, so everything works after moving/scaling the bot
    @property
    def _w(self):
        return self.body.width

    @property
    def _mouth_c(self):
        return self.body.get_corner(UL) + RIGHT * self._mrx * self.body.width + DOWN * self._mry * self.body.height

    def _grin(self):
        return Arc(radius=0.16 * self._w, start_angle=PI + 0.95, angle=PI - 1.9, color=T.face, stroke_width=self._sw)

    def _mouth_shape(self, kind):
        g = self._grin().move_to(self._mouth_c)
        gw, sw = g.width, self._sw
        if kind == "grin":
            return g
        if kind == "flat":
            return Line(LEFT, RIGHT, color=T.face, stroke_width=sw).set_width(0.8 * gw).move_to(self._mouth_c)
        if kind == "hmm":
            return (Line(LEFT, RIGHT, color=T.face, stroke_width=sw * 1.1).set_width(0.6 * gw).rotate(0.25)
                    .move_to(self._mouth_c + RIGHT * 0.2 * gw))
        if kind == "o":
            return Circle(radius=0.16 * gw, color=T.face, stroke_width=sw).move_to(self._mouth_c)
        raise ValueError(f"mouth must be one of {MOUTHS}")

    def _brow_shapes(self, kind):
        out = VGroup()
        for k, eye in enumerate(self.eyes):
            ew, eh = eye[0].width, eye[0].height
            if kind == "soft":
                b = Arc(radius=0.68 * ew, start_angle=PI / 2 - 0.6, angle=1.2, color=T.face, stroke_width=self._sw * 1.3)
                b.rotate(0.14 if k == 0 else -0.14)
                lift = 0.2
            elif kind == "one_up" and k == 0:       # raised, arched brow
                b = ArcBetweenPoints(LEFT, RIGHT, angle=-0.9, color=T.face, stroke_width=self._sw * 1.3).set_width(0.95 * ew)
                b.rotate(0.12)
                lift = 0.5
            else:
                b = Line(LEFT, RIGHT, color=T.face, stroke_width=self._sw * 1.25).set_width(0.8 * ew)
                rot, lift = {"determined": (-0.22 if k == 0 else 0.22, 0.12), "flat": (0, 0.16),
                             "one_up": (-0.1, 0.1), "up": (0.12 if k == 0 else -0.12, 0.34)}[kind]
                b.rotate(rot)
            b.move_to(eye[0].get_top() + UP * lift * eh)
            out.add(b)
        return out

    # ---------- blinking ----------
    def _set_lid(self, s):
        s = max(0.08, s)
        if abs(s - self._lid) < 1e-4:
            return
        for eye in self.eyes:
            eye.stretch(s / self._lid, 1, about_point=eye[0].get_center())
        self._lid = s

    @staticmethod
    def _blink_updater(m, dt):
        m._clock += dt
        t = m._clock - m._next_blink
        dur = 0.22
        if t < 0:
            m._set_lid(1.0)
        elif t < dur:
            m._set_lid(1 - 0.92 * math.sin(math.pi * t / dur))
        else:
            m._set_lid(1.0)
            m._next_blink = m._clock + m._rng.uniform(2.5, 4.5)

    # ---------- motion (all through UpdateFromAlphaFunc, so the blink keeps running) ----------
    def _anim(self, update, run_time):
        return UpdateFromAlphaFunc(self, update, run_time=run_time, suspend_mobject_updating=False)

    def glide(self, point, scale=1.0, run_time=0.7):
        st = {}

        def update(bot, a):
            if not st:
                st["c0"] = bot.get_center().copy(); st["s"] = 1.0
            a = smooth(a)
            s = 1 + (scale - 1) * a
            bot.scale(s / st["s"]); st["s"] = s
            bot.move_to(interpolate(st["c0"], np.array(point, dtype=float), a))
        return self._anim(update, run_time)

    def look(self, direction=ORIGIN, amount=0.7, run_time=0.5):
        return self.express(look=direction, look_amount=amount, run_time=run_time)

    def look_at(self, mob_or_point, amount=0.7, run_time=0.5):
        p = mob_or_point.get_center() if isinstance(mob_or_point, Mobject) else np.array(mob_or_point)
        return self.look(p - self.body.get_center(), amount, run_time)

    def widen(self, factor=1.25, run_time=0.5):
        st = {"cur": 1.0}

        def update(bot, a):
            want = interpolate(1.0, factor, smooth(a))
            for eye in bot.eyes:
                eye.scale(want / st["cur"], about_point=eye[0].get_center())
            st["cur"] = want
        return self._anim(update, run_time)

    def express(self, mouth=None, brows=None, look=None, look_amount=0.7, run_time=0.4):
        """Morph the mouth (grin|flat|hmm|o) and/or brows (soft|determined|flat|one_up|up), move the pupils."""
        st = {}

        def update(bot, a):
            a = smooth(a)
            if not st:
                st["init"] = True
                if mouth:
                    st["m0"] = bot.mouth.copy(); st["m1"] = bot._mouth_shape(mouth)
                    st["m0"].align_data(st["m1"])
                if brows and len(bot.brows):
                    st["b"] = []
                    for b0, b1 in zip(bot.brows.copy(), bot._brow_shapes(brows)):
                        b0.align_data(b1); st["b"].append((b0, b1))
                if look is not None:
                    d = np.array(look, dtype=float); n = np.linalg.norm(d); d = d / n if n else d
                    st["p"] = [(e[1].get_center() - e[0].get_center(), d * (e[0].width - e[1].width) / 2 * look_amount)
                               for e in bot.eyes]
            if mouth:
                bot.mouth.become(st["m0"].copy().interpolate(st["m0"], st["m1"], a))
            for b, (b0, b1) in zip(bot.brows, st.get("b", [])):
                b.become(b0.copy().interpolate(b0, b1, a))
            for e, (p0, p1) in zip(bot.eyes, st.get("p", [])):
                delta = e[0].get_center() + interpolate(p0, p1, a) - e[1].get_center()
                for part in e[1:]:
                    part.shift(delta)
        return self._anim(update, run_time)

    def rock(self, angle=0.07, cycles=1.5, run_time=1.6):
        st = {"cur": 0.0}

        def update(bot, a):
            want = angle * math.sin(2 * PI * cycles * a) * (1 - a) ** 0.5
            bot.rotate(want - st["cur"], about_point=bot.body.get_bottom()); st["cur"] = want
        return self._anim(update, run_time)

    def hop_to(self, point, height=0.8, run_time=0.9):
        st = {}

        def update(bot, a):
            if not st:
                st["p0"] = bot.get_center().copy(); st["s"] = 1.0
            p0, p1 = st["p0"], np.array(point, dtype=float)
            if a < 0.15:
                pos, sq = p0, 1 - 0.15 * math.sin(PI * a / 0.15)
            elif a < 0.85:
                t = (a - 0.15) / 0.7
                pos = interpolate(p0, p1, smooth(t)) + UP * height * 4 * t * (1 - t)
                sq = 1 + 0.08 * math.sin(PI * t)
            else:
                pos, sq = p1, 1 - 0.12 * math.sin(PI * (a - 0.85) / 0.15)
            bot.stretch(sq / st["s"], 1); st["s"] = sq
            bot.move_to(pos + DOWN * (1 - sq) * bot.height * 0.5)
        return self._anim(update, run_time)

    def think_bubble(self, side=UR):
        anchor = self.body.get_corner(side)
        ups = VGroup(*[Circle(radius=r, color=T.ink, stroke_width=2.5) for r in (0.05, 0.08, 0.12)])
        for k, c in enumerate(ups):
            c.move_to(anchor + side * (0.15 + 0.25 * k) + UP * 0.12 * k)
        blobs = [Circle(radius=r).move_to(np.array([x, y, 0])) for x, y, r in
                 ((-0.5, -0.02, 0.3), (-0.17, 0.17, 0.36), (0.22, 0.15, 0.34), (0.52, -0.03, 0.28), (0.02, -0.14, 0.32))]
        cloud = blobs[0]
        for b in blobs[1:]:
            cloud = Union(cloud, b)
        cloud.set_stroke(T.ink, 3).set_fill(T.bg, 1).move_to(ups[-1].get_center() + side * 0.75 + UP * 0.45)
        dots = VGroup(*[Dot(radius=0.065, color=T.ink) for _ in range(3)]).arrange(RIGHT, buff=0.16).move_to(cloud)
        return ups, cloud, dots

    # ---------- one-call reactions ----------
    def pause(self, scene, hold=1.0):
        scene.play(self.express(mouth="flat", brows="flat", look=ORIGIN, run_time=0.35))
        scene.wait(hold)

    def ponder(self, scene, sway=1.8):
        scene.play(self.express(mouth="hmm", brows="one_up", look=UL, run_time=0.5))
        scene.play(self.rock(run_time=sway))

    def think(self, scene, side=UR, hold=0.6, keep=False):
        scene.play(self.express(mouth="o", brows="up", look=side, run_time=0.45))
        ups, cloud, dots = self.think_bubble(side)
        scene.play(LaggedStart(*[FadeIn(c, scale=0.5) for c in ups], lag_ratio=0.3), run_time=0.6)
        scene.play(FadeIn(cloud, scale=0.8), run_time=0.3)
        for d in dots:
            scene.play(FadeIn(d, scale=0.3), run_time=0.25)
        scene.wait(hold)
        bubble = VGroup(ups, cloud, dots)
        if keep:
            return bubble
        scene.play(FadeOut(bubble), run_time=0.3)

    def move(self, scene, point, hops=1):
        start = self.get_center().copy()
        d = np.array(point, dtype=float) - start
        scene.play(self.express(mouth="grin", brows="determined", look=d, run_time=0.35))
        for k in range(1, hops + 1):
            scene.play(self.hop_to(start + d * k / hops))

    def rest(self, scene, run_time=0.35):
        scene.play(self.express(mouth="grin", brows=self.REST_BROWS, look=ORIGIN, run_time=run_time))

    # ---------- speech bubble ----------
    def make_bubble(self, text, width=None, font_size=34, side=UR):
        label = Tex(text, font_size=font_size, color=T.ink) if isinstance(text, str) else text
        box = RoundedRectangle(corner_radius=0.18, width=(width or label.width + 0.9), height=label.height + 0.7,
                               fill_color=T.panel, fill_opacity=1, stroke_color=T.ink, stroke_width=2)
        label.move_to(box)
        body = VGroup(box, label).next_to(self.body.get_corner(side) + side * 0.15, side, buff=0.55)
        start = self.body.get_corner(side) + side * 0.12
        end = box.get_critical_point(-side)
        dots = VGroup(*[Dot(interpolate(start, end, a), radius=r, color=T.ink)
                        for a, r in [(0.15, 0.035), (0.45, 0.05), (0.78, 0.07)]])
        return VGroup(dots, body)

    def say(self, scene, text, run_time=1.0, **kwargs):
        if self.bubble is not None:
            self.unsay(scene, run_time=0.3)
        self.bubble = self.make_bubble(text, **kwargs)
        dots, body = self.bubble
        scene.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.3),
                   FadeIn(body[0], scale=0.9), run_time=run_time * 0.6)
        scene.play(Write(body[1]), run_time=run_time * 0.6)
        return self.bubble

    def unsay(self, scene, run_time=0.5):
        if self.bubble is not None:
            scene.play(FadeOut(self.bubble), run_time=run_time)
            self.bubble = None


class NablaBot(MuBot):
    REST_BROWS = "determined"

    def __init__(self, height=1.7, color=None, brows="determined", seed=5, auto_blink=True, **kwargs):
        VGroup.__init__(self, **kwargs)
        self.body = MathTex(r"\boldsymbol{\nabla}", color=color or T.accent)
        self.body.set_height(height)
        self._build_face(height, eye_at=((0.36, 0.06), (0.64, 0.06)), eye_size=(0.19, 0.23),
                         pupil=0.058, mouth_at=(0.5, 0.36), brows=(brows if brows else None))
        self._start_blink(seed, auto_blink)

    def _grin(self):
        return Arc(radius=0.13 * self._w, start_angle=PI + 0.7, angle=PI - 1.4, color=T.face, stroke_width=self._sw)


class GlyphBot(MuBot):
    """Your own mascot from any LaTeX symbol:  GlyphBot(r"\\pi"),  GlyphBot(r"\\lambda", color=ACCENT).
    Eyes sit across the top of the symbol and the mouth in its middle; tune with eyes_y / mouth_y
    (fractions of the symbol's height) and eye_gap (fraction of its width)."""
    REST_BROWS = "soft"

    def __init__(self, glyph=r"\pi", height=2.0, color=None, brows="soft", seed=9, auto_blink=True,
                 eyes_y=0.14, eye_gap=0.42, mouth_y=0.5, bold=True, bar_mouth=False, **kwargs):
        VGroup.__init__(self, **kwargs)
        tex = r"\boldsymbol{" + glyph + "}" if bold else glyph
        self.body = MathTex(tex, color=T.color(color or "primary"))
        self.body.set_height(height)
        w, h = self.body.width, self.body.height
        m = min(w, h)
        x0 = 0.5 - eye_gap / 2
        self._build_face(height, eye_at=((x0, eyes_y), (1 - x0, eyes_y)), eye_size=(0.3 * m / w, 0.3 * m / h),
                         pupil=0.09 * m / w, mouth_at=(0.5, mouth_y), brows=brows)
        self._start_blink(seed, auto_blink)

        self._bar = None
        if bar_mouth:
            self._make_bar_mouth()
            if self._bar is not None:
                self.remove(self.mouth)
                self.mouth = self._mouth_shape("flat")
                self.add(self.mouth)

    def _grin(self):
        m = min(self.body.width, self.body.height)
        return Arc(radius=0.2 * m, start_angle=PI + 0.8, angle=PI - 1.6, color=T.face, stroke_width=self._sw)

    # ---------- bar mouth: the glyph's own crossbar is the mouth (theta, Theta, ...) ----------
    def _make_bar_mouth(self):
        """Glyphs drawn as an outline with two holes stacked one above the other (the bar between them):
        merge the two holes into one opening and keep the bar as a separate shape that can bend."""
        glyph = self.body[0][0] if len(self.body) and len(self.body[0]) else None
        if glyph is None:
            return
        subs = [np.array(s) for s in glyph.get_subpaths()]
        if len(subs) != 3:
            return

        def sample(sp, n=120):
            v = VMobject().set_points(sp)
            return np.array([v.point_from_proportion(a) for a in np.linspace(0, 1, n, endpoint=False)])

        outer, top, bot = subs[0], *sorted(subs[1:], key=lambda s: -s[:, 1].mean())
        if top[:, 1].min() < bot[:, 1].max():
            return                                            # holes not stacked: no bar
        pts = np.vstack([sample(top), sample(bot)])[:, :2]
        hull = _convex_hull(pts)
        y_lo, y_hi = bot[:, 1].max(), top[:, 1].min()
        cy, th = (y_lo + y_hi) / 2, y_hi - y_lo
        xl, xr = _hull_span(hull, cy)
        # body = outer outline + one merged opening (opposite winding, so it is a hole)
        hole = np.array([[x, y, 0.0] for x, y in hull])
        if _signed_area(outer[::4, :2]) * _signed_area(hull) > 0:
            hole = hole[::-1]
        body = VMobject(fill_color=glyph.get_fill_color(), fill_opacity=1, stroke_width=0)
        body.set_points(outer)
        h = VMobject().set_points_as_corners([*hole, hole[0]])
        body.append_points(h.points)
        self.remove(self.body)
        self.body = body
        self.add_to_back(self.body)
        ul, w, hh = body.get_corner(UL), body.width, body.height
        # bar geometry as fractions of the body box, so it follows moves and scales
        self._bar = dict(l=(xl - ul[0]) / w, r=(xr - ul[0]) / w, y=(ul[1] - cy) / hh, th=th / hh,
                         color=glyph.get_fill_color())

    def _bar_points(self, kind):
        b, ul, w, h = self._bar, self.body.get_corner(UL), self.body.width, self.body.height
        xl, xr = ul[0] + b["l"] * w, ul[0] + b["r"] * w
        cy, th = ul[1] - b["y"] * h, b["th"] * h
        ov = 0.06 * (xr - xl)                                 # tuck the ends into the walls
        xs = np.linspace(xl - ov, xr + ov, 40)
        u = (xs - xl) / (xr - xl)                             # 0..1 across the opening
        if kind == "flat":
            mid = np.full_like(xs, cy)
        elif kind == "grin":                                  # bar bends into a gentle smile
            mid = cy - 1.25 * th * np.sin(np.pi * np.clip(u, 0, 1))
        elif kind == "hmm":                                   # bar tilts
            mid = cy + 1.1 * th * (u - 0.5)
        elif kind == "o":                                     # bar opens into a small ring
            c = np.array([(xl + xr) / 2, cy - 0.3 * th, 0])
            a = np.linspace(0, TAU, 60, endpoint=False)
            rx, ry = 0.24 * (xr - xl), 1.7 * th
            outer = [c + [rx * np.cos(t), ry * np.sin(t), 0] for t in a]
            inner = [c + [(rx - 0.75 * th) * np.cos(t), (ry - 0.8 * th) * np.sin(t), 0] for t in a[::-1]]
            return outer, inner
        else:
            raise ValueError(f"mouth must be one of {MOUTHS}")
        # constant thickness: offset the centre line along its normal
        c = np.stack([xs, mid], axis=1)
        d = np.gradient(c, axis=0)
        nrm = np.stack([-d[:, 1], d[:, 0]], axis=1)
        nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
        top = [np.array([*(q + th / 2 * n), 0]) for q, n in zip(c, nrm)]
        bot = [np.array([*(q - th / 2 * n), 0]) for q, n in zip(c[::-1], nrm[::-1])]
        return top + bot, None

    def _mouth_shape(self, kind):
        if getattr(self, "_bar", None) is None:
            return super()._mouth_shape(kind)
        outline, hole = self._bar_points(kind)
        m = VMobject(fill_color=self._bar["color"], fill_opacity=1, stroke_width=0)
        m.set_points_as_corners([*outline, outline[0]])
        if hole is not None:
            m.append_points(VMobject().set_points_as_corners([*hole, hole[0]]).points)
        return m


def _convex_hull(pts):
    p = sorted(map(tuple, pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 0:
            hi.pop()
        hi.append(q)
    return np.array(lo[:-1] + hi[:-1])


def _signed_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def _hull_span(hull, y):
    xs = []
    for a, b in zip(hull, np.roll(hull, -1, axis=0)):
        if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
            xs.append(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
    return min(xs), max(xs)


POSES = {
    # name: (mouth, brows, look direction, eye scale)
    "happy": ("grin", None, ORIGIN, 1.0),
    "amazed": ("o", "up", UP * 0.3, 1.3),
    "skeptical": ("hmm", "one_up", RIGHT + UP * 0.15, 1.1),
    "pondering": ("hmm", "one_up", UL, 1.0),
    "determined": ("grin", "determined", RIGHT, 1.0),
    "worried": ("flat", "up", DOWN * 0.4, 1.05),
    "neutral": ("flat", "flat", ORIGIN, 1.0),
}


def pose(bot, name="happy", look=None):
    """Set a facial expression instantly (for thumbnails and still frames)."""
    mouth, brows, direction, eyes = POSES[name]
    anim = bot.express(mouth=mouth, brows=brows, look=direction if look is None else look, run_time=0.01)
    anim.update_function(bot, 1.0)
    if eyes != 1.0:
        for eye in bot.eyes:
            eye.scale(eyes, about_point=eye[0].get_center())
    return bot


def main_mascot(**kw):
    """The project's main mascot (custom symbol, else MuBot, else NablaBot), or None if mascots are off."""
    from .active import CFG
    m = CFG["mascots"]
    if (m.get("custom") or {}).get("glyph"):
        return mascot("custom", **kw)
    if m.get("mubot", True):
        return MuBot(**kw)
    if m.get("nablabot", True):
        return NablaBot(**kw)
    return None


def mascot(name, **kw):
    """'mubot' | 'nablabot' | 'custom' (mascots.custom in studio.yaml) -> a new bot."""
    name = name.lower()
    if name == "custom":
        from .active import CFG
        spec = dict(CFG["mascots"].get("custom") or {})
        if not spec.get("glyph"):
            raise ValueError("set mascots: custom: glyph: in studio.yaml (e.g. '\\pi')")
        spec.pop("enabled", None)
        return GlyphBot(**{**spec, **kw})
    return {"mubot": MuBot, "nablabot": NablaBot}[name](**kw)
