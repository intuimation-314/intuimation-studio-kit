"""The active project settings and theme, loaded once (from studio.yaml in the project folder)."""
from .config import load
from .theme import load_theme
from pathlib import Path

CFG = load()
ROOT = Path(CFG["_root"])
T = load_theme(CFG.get("theme"), ROOT)
