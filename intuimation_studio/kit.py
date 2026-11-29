"""Everything a scene needs in one import:

    from intuimation_studio.kit import *

gives you Manim, the active theme's colours (BG INK DIM PRIMARY PRIMARY_DARK ACCENT WARN GOOD PANEL),
the mascots (MuBot, NablaBot, pose), TimedScene (until / cue), and the widgets (grid_axes, title_text,
colab_cell, Notebook, code_block, mini_network, heat_image, square_brackets, picture, section_title).
"""
from manim import *  # noqa: F401,F403

from .active import T, CFG, ROOT  # noqa: F401

config.background_color = T.bg

BG, INK, DIM = T.bg, T.ink, T.dim
PRIMARY, PRIMARY_DARK, ACCENT = T.primary, T.primary_dark, T.accent
WARN, GOOD, PANEL = T.warn, T.good, T.panel

from .bots import MuBot, NablaBot, GlyphBot, pose, mascot, main_mascot, POSES  # noqa: E402,F401
from .scene import TimedScene, section_title, picture  # noqa: E402,F401
from .widgets import *  # noqa: E402,F401,F403
