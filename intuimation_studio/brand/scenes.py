"""Channel art and thumbnails, driven by studio.yaml (brand: and thumbnail: sections).

Rendered by the CLI:  istudio thumbnail [--4k]   istudio brand
  Thumbnail  1280x720 (or 3840x2160): template title_graph (title left, plot on a square grid right,
             mascot with an expression) or big_title (one huge title + mascot)
  Banner     2560x1440 YouTube banner; the name and tagline stay inside the 1546x423 safe area
  Logo       800x800 profile picture (YouTube crops it to a circle)
"""
import os

import numpy as np
from manim import *

from intuimation_studio.kit import *  # noqa: F401,F403
from intuimation_studio.bots import pose, mascot

B = CFG["brand"]
TH = CFG["thumbnail"]
if os.environ.get("ISTUDIO_THUMB") and CFG.get("thumbnails"):      # an A/B variant: thumbnail + its overrides
    from intuimation_studio.config import _merge
    TH = _merge(TH, CFG["thumbnails"][int(os.environ["ISTUDIO_THUMB"])])


def _token(tok, size):
    if tok.startswith("@"):
        bot = mascot(tok[1:], height=size / 72, auto_blink=False)
        return bot
    if tok.startswith("\\"):
        return MathTex(tok, font_size=size * 0.95, color=INK)
    return Tex(tok, font_size=size, color=INK)


def wordmark(size=150, gap=0.6):
    toks = B.get("wordmark") or [B["channel"]]
    parts = [_token(t, size) for t in toks]
    g = VGroup(*parts).arrange(RIGHT, buff=gap if len(parts) > 1 else 0, aligned_edge=DOWN)
    letters = [p for p, t in zip(parts, toks) if not t.startswith(("@", "\\"))]
    if letters:
        base, lh = letters[0].get_bottom()[1], letters[0].height
        for p, t in zip(parts, toks):
            if t.startswith("\\"):
                p.move_to([p.get_center()[0], base + lh * 0.55, 0])
            elif t.startswith("@"):
                p.shift(DOWN * (p.get_bottom()[1] - (base - 0.42)))
    return g


def mascot_with_pose(spec, height):
    bot = mascot(spec.get("bot", "mubot"), height=height, auto_blink=False)
    pose(bot, spec.get("expression", "happy"))
    g = VGroup(bot)
    mark = spec.get("mark")
    if mark:
        m = title_text(mark, 78, color="accent").rotate(-12 * DEGREES)
        m.next_to(bot, RIGHT, buff=0.2).align_to(bot, UP)
        g.add(m)
    return g


SAFE_NAMES = {k: getattr(np, k) for k in ("sin", "cos", "tan", "exp", "log", "sqrt", "abs", "pi", "e",
                                          "sinh", "cosh", "tanh", "arctan", "floor", "ceil", "sign")}


def _eval(expr, **vars_):
    return eval(expr, {"__builtins__": {}}, {**SAFE_NAMES, **vars_})


def plot_panel(spec, unit=None):
    """The right-hand graph: equal-scale axes on a square grid, with a function, a parametric curve,
    or points from a .npy file (complex numbers or Nx2) in assets/. The unit is chosen from the ranges,
    so a plot over [0, 1] is as big as one over [-3, 3] and the labels keep their size."""
    xr = spec.get("x", [-2, 2]); yr = spec.get("y", [-2, 2])
    if unit is None:
        unit = max(1.17, 5.6 / max(xr[1] - xr[0], yr[1] - yr[0]))     # 1.17 = the old fixed size
    step = spec.get("step", 1 if max(xr[1] - xr[0], yr[1] - yr[0]) > 1.5 else 0.5)
    ax, grid, labs = grid_axes((xr[0], xr[1], step), (yr[0], yr[1], step), unit=unit, grid=spec.get("grid", 0.5),
                               labels=tuple(spec.get("axes", ["x", "y"])))
    kind = spec.get("kind", "function")
    if kind == "function":
        xs = np.linspace(xr[0], xr[1], 600)
        ys = np.array([_eval(spec["expr"], x=x) for x in xs], dtype=float)
        ok = (ys >= yr[0]) & (ys <= yr[1])
        pts = [ax.c2p(x, y) for x, y, k in zip(xs, ys, ok) if k]
    elif kind == "parametric":
        t0, t1 = spec.get("t", [0, 1])
        ts = np.linspace(t0, t1, 1200)
        pts = [ax.c2p(*map(float, _eval(spec["expr"], t=t))) for t in ts]
    else:                                   # "points": assets/<file>.npy
        z = np.load(ROOT / "assets" / spec["file"])
        z = z[:, 0] + 1j * z[:, 1] if np.ndim(z) == 2 else z
        pts = [ax.c2p(v.real, v.imag) for v in z]
    glow = VGroup(*[VMobject(stroke_color=PRIMARY, stroke_width=w, stroke_opacity=o).set_points_smoothly(pts)
                    for w, o in ((18, 0.07), (10, 0.14))])
    path = VMobject(stroke_color=PRIMARY, stroke_width=4).set_points_smoothly(pts)
    g = VGroup(grid, ax, labs, glow, path)
    for mark in spec.get("marks", []):     # [x, y] points circled in accent
        p = ax.c2p(*mark)
        g.add(Circle(radius=0.16, color=ACCENT, stroke_width=5).move_to(p), Dot(p, radius=0.07, color=ACCENT))
    if spec.get("label"):
        g.add(MathTex(spec["label"], font_size=50, color=PRIMARY).next_to(ax, DOWN, buff=0.2))
    if spec.get("note"):
        g.add(Tex(spec["note"], font_size=30, color=ACCENT).next_to(ax, UP, buff=0.1))
    return g


class Thumbnail(Scene):
    def construct(self):
        lines = VGroup(*[title_text(l["text"], l.get("size", 110), color=l.get("color", "ink")) for l in TH["lines"]])
        lines.arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        if TH.get("template", "title_graph") == "big_title":
            lines.arrange(DOWN, buff=0.12).scale_to_fit_width(9.0).move_to(LEFT * 1.6)
            bot = mascot_with_pose(TH.get("mascot", {}), 2.6).next_to(lines, RIGHT, buff=0.6)
            self.add(lines, bot)
            return
        lines.scale_to_fit_width(6.3).to_corner(UL, buff=0.45)
        self.add(lines)
        below = lines
        if TH.get("equation"):
            eq = MathTex(TH["equation"], font_size=50, color=INK)
            eq.scale_to_fit_width(min(eq.width, 6.3)).next_to(lines, DOWN, buff=0.35, aligned_edge=LEFT)
            self.add(eq)
            below = eq
        panel = plot_panel(TH.get("plot", {}))
        panel.scale_to_fit_height(min(panel.height, 6.9)).move_to([3.85, -0.2, 0])   # shrink only: unit sets the size
        if panel.width > 6.6:
            panel.scale_to_fit_width(6.6).move_to([3.85, -0.2, 0])
        self.add(panel)
        if TH.get("mascot"):
            bot = mascot_with_pose(TH["mascot"], 1.6)
            room_top = below.get_bottom()[1] - 0.2
            bot.move_to([-2.9, min(-2.45, room_top - bot.height / 2), 0])
            self.add(bot)


class Banner(Scene):
    def construct(self):
        safe_w, safe_h = 1546 / 180, 423 / 180
        faint = interpolate_color(ManimColor(BG), ManimColor(PRIMARY), 0.16)
        spots = [(-5.6, 3.0), (5.3, 3.05), (-5.9, -3.0), (5.5, -2.95), (-2.4, 3.35), (2.3, -3.35),
                 (0.2, 3.4), (-2.6, -3.35), (2.9, 3.3)]
        for tex, (x, y) in zip(B.get("banner_equations", []), spots):
            self.add(MathTex(tex, font_size=40, color=faint).move_to([x, y, 0]))
        wm = wordmark()
        wm.scale_to_fit_width(safe_w * 0.92).move_to(UP * 0.28)
        tag = Tex(B.get("tagline", ""), font_size=42, color=PRIMARY).next_to(wm, DOWN, buff=0.22)
        grp = VGroup(wm, tag)
        if grp.height > safe_h * 0.92:
            grp.scale_to_fit_height(safe_h * 0.92)
        grp.move_to(ORIGIN)
        self.add(grp)


class Logo(Scene):
    def construct(self):
        self.camera.frame_width = 8
        self.camera.frame_height = 8
        self.add(Circle(radius=3.95, stroke_width=0, fill_color=BG, fill_opacity=1))
        self.add(RegularPolygon(6, color=PRIMARY, stroke_width=5).scale(3.3).rotate(14 * DEGREES),
                 RegularPolygon(6, color=INK, stroke_width=5).scale(3.3))
        toks = B.get("logo") or ["@mubot"]
        mark = VGroup(*[_token(t, 150) if not t.startswith("@") else mascot(t[1:], height=2.05, auto_blink=False)
                        for t in toks]).arrange(RIGHT, buff=0.18, aligned_edge=DOWN)
        for p, t in zip(mark, toks):
            if t.startswith("\\"):
                p.shift(UP * 0.15)
        mark.move_to(UP * 0.35)
        name = Tex(B["channel"], font_size=40, color=INK).move_to(DOWN * 1.75)
        if name.width > 4.4:
            name.scale_to_fit_width(4.4)
        self.add(mark, name)


class Mascots(Scene):
    """Reference sheet: the project's mascots (studio.yaml `mascots:`) and every pose of the main one."""
    def construct(self):
        m = CFG["mascots"]
        cast = []                                   # (name, label, height, pose, look, label colour)
        if (m.get("custom") or {}).get("glyph"):
            cast.append(("custom", "$" + m["custom"]["glyph"] + "$", 2.2, "happy", RIGHT * 0.6, PRIMARY))
        if m.get("mubot"):
            cast.append(("mubot", "MuBot", 2.2, "happy", RIGHT * 0.6, PRIMARY))
        if m.get("nablabot"):
            cast.append(("nablabot", "NablaBot", 1.85, "determined", LEFT, ACCENT))
        if not cast:
            return
        bots = [mascot(n, height=h, auto_blink=False) for n, _, h, _, _, _ in cast]
        VGroup(*bots).arrange(RIGHT, buff=2.2, aligned_edge=DOWN).move_to(UP * 1.5)
        for b, (_, label, _, p, look, col) in zip(bots, cast):
            pose(b, p, look=look)
            self.add(b, Tex(label, font_size=34, color=col).next_to(b, DOWN, buff=0.2))
        main = cast[0][0]
        row = VGroup()
        for name in POSES:
            b = mascot(main, height=0.95, auto_blink=False)
            pose(b, name)
            row.add(VGroup(b, Tex(name, font_size=22, color=DIM).next_to(b, DOWN, buff=0.12)))
        row.arrange(RIGHT, buff=0.45).move_to(DOWN * 2.6)
        self.add(row)
