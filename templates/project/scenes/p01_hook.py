"""Part 1. Copy this file for each part; beat times come from `istudio beats`."""
from intuimation_studio.kit import *


class Hook(TimedScene):
    def construct(self):
        title = title_text(CFG["brand"]["channel"], 96, color="primary").to_edge(UP, buff=0.8)
        bot = main_mascot(height=1.9)            # your mascot from studio.yaml (None if mascots are off)

        self.until(0.0)                          # "If you've ever wondered why this works, ..."
        self.play(Write(title), run_time=1.2)
        if bot:
            bot.move_to(DOWN * 1.2)
            self.play(FadeIn(bot, shift=UP * 0.3), run_time=0.5)

        self.until(3.5)                          # "Today we'll build it from first principles, ..."
        if bot:
            self.play(bot.express(mouth="o", brows="up", look=UP), run_time=0.4)
        self.cue("chime")
        self.until(8.0)
