"""Part 3 - a step size that is too big. Iterates computed: x <- x - 1.1 * 2x = -1.2 x."""
from intuimation_studio.kit import *

ETA = 1.1
XS = [3.0]
for _ in range(2):
    XS.append(XS[-1] - ETA * 2 * XS[-1])       # 3, -3.6, 4.32


class Step(TimedScene):
    def construct(self):
        ax, grid, labs = grid_axes((-5, 5, 1), (-1, 21, 2), unit=0.31, grid=1, labels=("x", "f(x)"), numbers=False)
        ax.stretch(1.6, 0)
        grid.stretch(1.6, 0)
        g = VGroup(grid, ax, labs).move_to(LEFT * 2.2 + DOWN * 0.2)
        curve = ax.plot(lambda x: x ** 2, x_range=[-4.5, 4.5], color=PRIMARY, stroke_width=5)
        eta = MathTex(r"\eta = 1.1", font_size=56, color=WARN).to_corner(UR, buff=0.8)
        ball = Dot(ax.c2p(XS[0], XS[0] ** 2), radius=0.13, color=ACCENT)

        # 0.00 "But make the step too big, say one point one, ..."
        self.until(0.0)
        self.play(FadeIn(g), Create(curve), run_time=1.0)
        self.play(Write(eta), FadeIn(ball, scale=0.5), run_time=0.8)
        # 6.58 "Three, minus three point six, four point three two."
        nums = VGroup()
        for k in range(1, 3):
            self.until(6.58 + 1.6 * (k - 1))
            path = ArcBetweenPoints(ball.get_center(), ax.c2p(XS[k], XS[k] ** 2), angle=-0.9 if k % 2 else 0.9,
                                    color=WARN, stroke_width=3)
            lab = MathTex(f"{XS[k]:g}", font_size=40, color=WARN).next_to(ax.c2p(XS[k], XS[k] ** 2), UP, buff=0.2)
            self.play(Create(path), MoveAlongPath(ball, path), FadeIn(lab), run_time=0.8)
            nums.add(path, lab)
        # 10.06 "That's divergence."
        self.until(10.06)
        stamp = Text("DIVERGES", font=T.title_font, weight=T.title_weight, font_size=54, color=WARN)
        box = SurroundingRectangle(stamp, color=WARN, buff=0.2, corner_radius=0.08, stroke_width=6)
        st = VGroup(box, stamp).rotate(8 * DEGREES).move_to([4.0, 1.35, 0])
        self.play(FadeIn(st, scale=1.4), run_time=0.3)
        self.cue("stamp")
        # 10.84 "So that one small number decides everything."
        self.until(10.84)
        self.play(Indicate(eta, color=ACCENT, scale_factor=1.3), run_time=1.0)
        # 13.55 "Next time, we'll see exactly where the safe range comes from."
        self.until(13.55)
        nb = NablaBot(height=1.4, seed=6).to_corner(DR, buff=0.6)
        self.play(FadeIn(nb, shift=UP * 0.3), run_time=0.4)
        nb.think(self, side=UL, hold=0.5)
        self.until(17.8)
