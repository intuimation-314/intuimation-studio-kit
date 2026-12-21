"""Reusable drawings: equal-scale axes with a square grid, heavy titles, code cells (Colab style),
notebook pages that scroll, typewriter code, small networks, heat images, brackets."""
import numpy as np
from manim import *
from pygments.style import Style as _PygStyle
from pygments.token import (Keyword, Name, Comment, String, Number, Operator,
                            Punctuation, Text as _PText, Generic)

from .active import T


def title_text(text, size=96, color=None, weight=None):
    """Heavy title text in the theme's title font (Inter Display Black by default; falls back if missing)."""
    return Text(text, font=T.title_font, weight=weight or T.title_weight, font_size=size, color=T.color(color or "ink"))


def grid_axes(x_range=(-2, 2, 1), y_range=(-2, 2, 1), unit=1.0, grid=0.5, labels=("x", "y"), numbers=True, y_unit=None):
    """Axes where one unit has the same length on both axes (unless you pass y_unit), with a faint grid behind.
    Returns (axes, grid, labels); add them in that order, then plot with axes.plot / axes.c2p."""
    xr, yr = list(x_range), list(y_range)
    ax = Axes(x_range=xr, y_range=yr, x_length=(xr[1] - xr[0]) * unit, y_length=(yr[1] - yr[0]) * (y_unit or unit),
              axis_config={"color": T.dim, "stroke_width": 3, "include_tip": True, "tip_length": 0.18,
                           "tick_size": 0.06})
    g = VGroup()
    if grid:
        k0, k1 = int(np.ceil(xr[0] / grid)), int(np.floor(xr[1] / grid))
        for k in range(k0, k1 + 1):
            major = abs(k * grid - round(k * grid)) < 1e-9
            g.add(Line(ax.c2p(k * grid, yr[0]), ax.c2p(k * grid, yr[1]), color=T.primary,
                       stroke_width=2.2 if major else 1.2, stroke_opacity=0.28 if major else 0.15))
        k0, k1 = int(np.ceil(yr[0] / grid)), int(np.floor(yr[1] / grid))
        for k in range(k0, k1 + 1):
            major = abs(k * grid - round(k * grid)) < 1e-9
            g.add(Line(ax.c2p(xr[0], k * grid), ax.c2p(xr[1], k * grid), color=T.primary,
                       stroke_width=2.2 if major else 1.2, stroke_opacity=0.28 if major else 0.15))
    labs = VGroup()
    if labels:
        labs.add(MathTex(labels[0], font_size=34, color=T.dim).next_to(ax.x_axis.get_end(), DOWN + LEFT * 0.4, buff=0.12))
        labs.add(MathTex(labels[1], font_size=34, color=T.dim).next_to(ax.y_axis.get_end(), RIGHT, buff=0.12))
    if numbers:
        for v in range(int(np.ceil(xr[0])), int(np.floor(xr[1])) + 1):
            if v != 0 and not (labels and abs(v - xr[1]) < 1e-9):    # the axis label sits at the end
                labs.add(MathTex(str(v), font_size=24, color=T.dim).next_to(ax.c2p(v, 0), DOWN, buff=0.12))
    return ax, g, labs


def square_brackets(mob, buff=0.2, color=T.ink, stroke_width=4, lip=0.18):
    h = mob.height + 2 * buff
    l = mob.get_left() + LEFT * buff
    r = mob.get_right() + RIGHT * buff
    c = mob.get_center()
    left = VMobject(color=color, stroke_width=stroke_width).set_points_as_corners([
        [l[0] + lip, c[1] + h / 2, 0], [l[0], c[1] + h / 2, 0], [l[0], c[1] - h / 2, 0], [l[0] + lip, c[1] - h / 2, 0]])
    right = VMobject(color=color, stroke_width=stroke_width).set_points_as_corners([
        [r[0] - lip, c[1] + h / 2, 0], [r[0], c[1] + h / 2, 0], [r[0], c[1] - h / 2, 0], [r[0] - lip, c[1] - h / 2, 0]])
    return VGroup(left, right)


def mini_network(layers=(3, 4, 2), height=1.4, width=1.8, color=T.primary):
    cols = []
    for i, n in enumerate(layers):
        col = VGroup(*[Dot(radius=0.07, color=T.ink) for _ in range(n)]).arrange(DOWN, buff=height / max(layers))
        col.move_to(RIGHT * (i - (len(layers) - 1) / 2) * width / (len(layers) - 1))
        cols.append(col)
    edges = VGroup()
    for a, b in zip(cols, cols[1:]):
        for p in a:
            for q in b:
                edges.add(Line(p.get_center(), q.get_center(), stroke_width=1.5, color=color, stroke_opacity=0.7))
    return VGroup(edges, *cols)


def code_block(src, font_size=20, width=None):
    """Syntax-highlighted code in a dark window (Pygments one-dark)."""
    c = Code(code_string=src, language="python", formatter_style="one-dark", add_line_numbers=False,
             background="window",
             background_config={"fill_color": "#14181d", "stroke_color": T.primary, "stroke_width": 2,
                                "corner_radius": 0.15, "buff": 0.3},
             paragraph_config={"font_size": font_size, "font": "DejaVu Sans Mono", "line_spacing": 0.75})
    if width:
        c.set(width=width)
    return c


def type_line(line, run_time=None, per_char=0.035):
    """Typewriter animation for one line of code. It animates the line itself (characters switch
    on one by one), so the characters stay inside their cell and scroll with it."""
    chars = [m for m in line.family_members_with_points() if m.get_num_points() > 0]
    if not chars:
        return Wait(0.1)
    rt = run_time or max(0.3, per_char * len(chars))
    n = len(chars)

    def update(m, a):
        k = int(round(a * n))
        for i, ch in enumerate(chars):
            ch.set_fill(opacity=1 if i < k else 0)
            ch.set_stroke(opacity=1 if i < k else 0)

    return UpdateFromAlphaFunc(line, update, run_time=rt, rate_func=linear)


# ---------- Colab-style notebook cells ----------
from pygments.style import Style as _PygStyle
from pygments.token import (Keyword, Name, Comment, String, Number, Operator,
                            Punctuation, Text as _PText, Generic)

NB_BG = "#1e1e1e"        # notebook page
NB_CELL = "#2a2a2a"      # code cell
NB_BORDER = "#3d3d3d"
NB_TEXT = "#e8eaed"
NB_DIM = "#9aa0a6"
NB_SPIN = "#8ab4f8"


class ColabDark(_PygStyle):
    """Approximation of Colab's dark editor colours (VS Code Dark+ palette)."""
    background_color = NB_CELL
    styles = {
        _PText: "#d4d4d4", Keyword: "#c586c0", Keyword.Namespace: "#c586c0", Keyword.Constant: "#569cd6",
        Name: "#9cdcfe", Name.Builtin: "#dcdcaa", Name.Function: "#dcdcaa", Name.Namespace: "#4ec9b0",
        Number: "#b5cea8", String: "#ce9178", Comment: "#6a9955", Operator: "#d4d4d4",
        Operator.Word: "#c586c0", Punctuation: "#d4d4d4", Generic: "#d4d4d4",
    }


def colab_cell(src, width=6.4, font_size=20, output=None, output_color=None):
    """One notebook cell: run button, dark code box, optional output lines underneath.

    Attributes: .box .para .lines .btn .out (VGroup of output lines or None) .count_pos
    The code lines and outputs start invisible; reveal with type_cell_line / run_cell.
    """
    code = Code(code_string=src, language="python", formatter_style=ColabDark, add_line_numbers=False,
                background="rectangle", background_config={"fill_opacity": 0, "stroke_width": 0, "buff": 0},
                paragraph_config={"font_size": font_size, "font": "DejaVu Sans Mono", "line_spacing": 0.75})
    para = code[1]
    box = RoundedRectangle(corner_radius=0.08, width=width, height=para.height + 0.42,
                           fill_color=NB_CELL, fill_opacity=1, stroke_color=NB_BORDER, stroke_width=1.5)
    if para.width > width - 0.5:          # never let code spill out of the cell
        para.scale_to_fit_width(width - 0.5)
        box.stretch_to_fit_height(para.height + 0.42)
    para.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.25)
    ring = Circle(radius=0.15, stroke_color=NB_TEXT, stroke_width=2, fill_color=NB_CELL, fill_opacity=1)
    tri = Triangle(fill_color=NB_TEXT, fill_opacity=1, stroke_width=0).scale(0.065).rotate(-PI / 2)
    tri.move_to(ring).shift(RIGHT * 0.015)
    btn = VGroup(ring, tri).next_to(box, LEFT, buff=0.14).align_to(box, UP).shift(DOWN * 0.06)
    g = VGroup(box, para, btn)
    g.box, g.para, g.lines, g.btn = box, para, list(para.submobjects), btn
    g.count_pos = btn.get_center()
    g.out = None
    if output:
        out = VGroup(*[Text(l, font="DejaVu Sans Mono", font_size=font_size, color=output_color or NB_TEXT) for l in output])
        out.arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        out.next_to(box, DOWN, buff=0.2).align_to(para, LEFT)
        g.add(out)
        g.out = out
    for ln in g.lines:
        ln.set_opacity(0)
    if g.out is not None:
        g.out.set_opacity(0)
    box.set_fill(opacity=0).set_stroke(opacity=0)   # cells start hidden: reveal_cell(c) shows them
    btn.set_opacity(0)
    return g


def reveal_cell(cell, show_code=False, run_time=0.4):
    """Show a cell's box and run button in place (never FadeIn parts as a new group:
    that would draw the box on top of its own code)."""
    anims = [cell.box.animate.set_fill(NB_CELL, opacity=1).set_stroke(NB_BORDER, opacity=1),
             cell.btn.animate.set_opacity(1)]
    if show_code:
        anims += [ln.animate.set_opacity(1) for ln in cell.lines]
    for a in anims:
        a.run_time = run_time
    return anims   # a list: use  self.play(*reveal_cell(c))  -- wrapping parts in AnimationGroup
                   # or LaggedStart makes Manim detach them from the notebook


class Notebook(Group):
    """A Colab-like notebook page with a header bar. Cells live in a column that can scroll:
    anything that scrolls above the header is hidden behind it (header + top mask are drawn on top).

        nb = Notebook([c1, c2, c3], left=-7.0, width=7.4, top=3.05, bottom=-3.9)
        self.add(nb.background(), nb.column, nb.chrome())   # or FadeIn them
        self.play(nb.scroll_to_show(c3))
    """

    def __init__(self, cells, left=-7.0, width=7.4, top=3.05, bottom=-3.9, title="notebook.ipynb", gap=0.3):
        super().__init__()
        self.cells = cells
        self.top, self.bottom = top, bottom
        self.page = RoundedRectangle(corner_radius=0.12, width=width, height=top - bottom,
                                     fill_color=NB_BG, fill_opacity=1, stroke_color=NB_BORDER, stroke_width=1.5)
        self.page.move_to([left + width / 2, (top + bottom) / 2, 0])
        self.bar_y = top - 0.5
        head_fill = Rectangle(width=width - 0.04, height=0.48, fill_color=NB_BG, fill_opacity=1, stroke_width=0)
        head_fill.move_to([left + width / 2, top - 0.26, 0])
        bar = Line([left, self.bar_y, 0], [left + width, self.bar_y, 0], color=NB_BORDER, stroke_width=1.5)
        head_txt = Text(title, font="DejaVu Sans", font_size=20, color=NB_TEXT)
        head_txt.move_to([left + 0.3 + head_txt.width / 2, top - 0.25, 0])
        tools = Text("+ Code   + Text", font="DejaVu Sans", font_size=16, color=NB_DIM)
        tools.move_to([left + width - 0.3 - tools.width / 2, top - 0.25, 0])
        mask = Rectangle(width=width + 0.6, height=4.5 - top, fill_color=T.bg, fill_opacity=1, stroke_width=0)
        mask.move_to([left + width / 2, (4.5 + top) / 2, 0])
        self._chrome = VGroup(mask, head_fill, bar, head_txt, tools)
        self._chrome.set_z_index(5)
        self.column = Group(*cells).arrange(DOWN, buff=gap, aligned_edge=RIGHT)
        self.column.move_to([left + width / 2 + 0.2, 0, 0])
        self.column.align_to(self.page, RIGHT).shift(LEFT * 0.25)
        self.column.set_y(self.bar_y - 0.3 - self.column.height / 2)
        self.add(self.page, self.column, self._chrome)

    def background(self):
        return self.page

    def chrome(self):
        return self._chrome

    def scroll_to_show(self, cell, margin=0.25, run_time=0.8):
        """Animation that scrolls the column up so `cell` (with its output) sits above the page bottom."""
        low = cell.get_bottom()[1]
        need = (self.bottom + margin) - low
        if need <= 0:
            return Wait(0.01)
        return self.column.animate(run_time=run_time).shift(UP * need)


def type_cell_line(cell, i, run_time=None):
    return type_line(cell.lines[i], run_time=run_time)


def run_cell(scene, cell, n, spin_time=0.6, show_output=True):
    """Spinner around the run button, then [n] replaces the button, then output appears."""
    spinner = Arc(radius=0.2, start_angle=PI / 2, angle=1.4 * PI, color=NB_SPIN, stroke_width=3)
    spinner.move_to(cell.btn)
    scene.play(cell.btn.animate.set_fill(NB_TEXT).set_stroke(NB_TEXT), FadeIn(spinner), run_time=0.15)
    scene.play(Rotate(spinner, angle=-2 * PI, about_point=cell.btn.get_center()), run_time=spin_time, rate_func=linear)
    count = Text(f"[{n}]", font="DejaVu Sans Mono", font_size=18, color=NB_DIM)
    count.scale_to_fit_height(cell.btn.height * 0.5).move_to(cell.btn)
    anims = [FadeOut(spinner), cell.btn.animate.set_opacity(0), FadeIn(count)]
    if show_output and cell.out is not None:
        anims += [o.animate.set_opacity(1) for o in cell.out]
    scene.play(*anims, run_time=0.5)
    cell.add(count)          # keeps the counter attached to the cell when the notebook scrolls
    cell.count = count
    return count


def heat_image(arr, pos=(88, 196, 221), neg=(240, 160, 75), zero=(18, 26, 32)):
    """Signed array -> crisp RGB image: positive blue, negative orange."""
    a = np.asarray(arr, dtype=float)
    m = np.abs(a).max() or 1
    t = np.clip(a / m, -1, 1)[..., None]
    pos, neg, zero = [np.array(c, dtype=float) for c in (pos, neg, zero)]
    rgb = np.where(t >= 0, zero + t * (pos - zero), zero + (-t) * (neg - zero)).astype(np.uint8)
    im = ImageMobject(rgb)
    im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
    return im
