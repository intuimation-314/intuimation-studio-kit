"""Part 1 - hook. Beat times come from `istudio beats` (script/p01_hook.txt)."""
from intuimation_studio.kit import *


class Hook(TimedScene):
    def construct(self):
        title = title_text("Gradient Descent", 96, color="primary").to_edge(UP, buff=0.8)
        mu = MuBot(height=1.9, seed=2).move_to(LEFT * 2.2 + DOWN * 1.2)
        nb = NablaBot(height=1.6, seed=5).move_to(RIGHT * 9 + DOWN * 1.35)

        # 0.00 "If you're into machine learning, you've probably heard of gradient descent."
        self.until(0.0)
        self.play(FadeIn(mu, shift=UP * 0.3), run_time=0.6)
        self.play(Write(title), mu.look(UP), run_time=1.4)

        # 4.26 "It's my favourite algorithm ..."
        self.until(4.26)
        self.add(nb)
        self.play(nb.hop_to(RIGHT * 2.2 + DOWN * 1.35, run_time=1.0))
        self.cue("boing")
        self.play(mu.look_at(nb), nb.look_at(mu), run_time=0.4)
        self.wait(0.6)
        self.play(mu.express(mouth="o", brows="up"), run_time=0.4)

        # 10.84 "The idea fits in one line."
        self.until(10.84)
        rule = MathTex(r"x_{\text{new}}", "=", "x", "-", r"\eta", r"\, f'(x)", font_size=64, color=INK)
        rule[4].set_color(ACCENT)
        rule.move_to(UP * 0.9)
        self.play(FadeOut(title, shift=UP * 0.3), mu.glide(LEFT * 4.8 + DOWN * 2.4, scale=0.8),
                  nb.glide(RIGHT * 4.8 + DOWN * 2.45, scale=0.8), run_time=0.8)
        self.play(Write(rule), mu.express(mouth="grin", brows="soft", look=UR), run_time=1.2)
        self.cue("ding")

        # 13.16 "Measure how wrong you are, find which way is downhill, and take a small step."
        self.until(13.16)
        steps = VGroup(*[Tex(t, font_size=46, color=c) for t, c in
                         ((r"1. measure the error", INK), (r"2. find downhill", PRIMARY), (r"3. small step", ACCENT))])
        steps.arrange(RIGHT, buff=0.7).next_to(rule, DOWN, buff=0.6)
        for k, s in enumerate(steps):
            self.until(13.16 + 1.5 * k)
            self.play(FadeIn(s, shift=UP * 0.2), run_time=0.4)
        self.play(nb.express(mouth="grin", brows="determined", look=LEFT), run_time=0.3)
        self.until(19.0)
