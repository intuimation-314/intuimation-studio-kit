"""Part 2 - the slope rule on f(x) = x^2. Every number on screen is computed below, not typed."""
from intuimation_studio.kit import *

ETA = 0.1
XS = [3.0]
for _ in range(3):
    XS.append(XS[-1] - ETA * 2 * XS[-1])       # 3, 2.4, 1.92, 1.536


class Slope(TimedScene):
    def construct(self):
        ax, grid, labs = grid_axes((-3.5, 3.5, 1), (-0.5, 9.5, 1), unit=1.05, y_unit=0.64, grid=1, labels=("x", "f(x)"))
        VGroup(grid, ax, labs).to_edge(LEFT, buff=0.6).shift(DOWN * 0.1)
        curve = ax.plot(lambda x: x ** 2, x_range=[-3.05, 3.05], color=PRIMARY, stroke_width=5)
        ball = Dot(ax.c2p(3, 9), radius=0.13, color=ACCENT)

        # 0.00 "Take the simplest valley: x squared."
        self.until(0.0)
        self.play(FadeIn(grid), Create(ax), FadeIn(labs), run_time=0.8)
        self.play(Create(curve), run_time=1.2)
        # 2.32 "We stand at x equals three."
        self.until(2.32)
        self.play(FadeIn(ball, scale=0.5), run_time=0.4)
        # 4.65 "The slope there is six, so downhill is to the left."
        self.until(4.65)
        tangent = ax.plot(lambda x: 9 + 6 * (x - 3), x_range=[2.2, 3.4], color=WARN, stroke_width=4)
        slope = MathTex(r"\text{slope} = 2x = 6", font_size=40, color=WARN).next_to(ax.c2p(3, 9), RIGHT, buff=0.35)
        self.play(Create(tangent), Write(slope), run_time=0.8)
        arrow = Arrow(ax.c2p(3, 8.0), ax.c2p(1.9, 8.0), color=GOOD, buff=0, stroke_width=6)
        self.play(GrowArrow(arrow), run_time=0.5)
        # 8.90 "The rule: new x equals old x, minus a small number times the slope."
        self.until(8.90)
        rule = MathTex(r"x_{\text{new}} = x - ", r"\eta", r"\cdot 2x", font_size=48, color=INK)
        rule[1].set_color(ACCENT)
        rule.move_to([4.5, 2.0, 0])
        self.play(Write(rule), FadeOut(arrow), run_time=1.0)
        # 14.32 "With a step of zero point one, three becomes two point four, ..."
        self.until(14.32)
        eta = MathTex(r"\eta = 0.1", font_size=44, color=ACCENT).next_to(rule, DOWN, buff=0.35)
        self.play(FadeIn(eta), FadeOut(tangent), FadeOut(slope), run_time=0.5)
        table = VGroup(MathTex(f"x_0 = {XS[0]:g}", font_size=42, color=INK)).next_to(eta, DOWN, buff=0.5)
        self.add(table)
        trail = VGroup()
        for k in range(1, 4):
            self.until(14.32 + 2.2 * k)
            row = MathTex(f"x_{k} = {XS[k]:g}", font_size=42, color=INK).next_to(table, DOWN, buff=0.25, aligned_edge=LEFT)
            table.add(row)
            trail.add(Dot(ball.get_center(), radius=0.06, color=ACCENT, fill_opacity=0.5))
            self.add(trail)
            self.play(ball.animate.move_to(ax.c2p(XS[k], XS[k] ** 2)), FadeIn(row, shift=LEFT * 0.2), run_time=0.7)
        # 23.23 "The steps shrink on their own, because the ground gets flatter near the bottom."
        self.until(23.23)
        mu = MuBot(height=1.3, seed=4).to_corner(DR, buff=0.5)
        self.play(FadeIn(mu, shift=UP * 0.3), run_time=0.4)
        mu.ponder(self, sway=1.6)
        self.until(28.6)
