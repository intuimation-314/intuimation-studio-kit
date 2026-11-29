"""Themes: one palette + fonts used by scenes, mascots, thumbnails, banners and reels.

Colour roles (use roles in scenes, not raw hex, so a project can switch themes):
    bg       background                      ink      main text
    primary  the main colour (mascot, curves) dim      secondary text, axes
    accent   highlights, the one thing to look at
    warn     errors, divergence, "no"        good     results, minima, "yes"
    panel    speech-bubble / card fill       face     eyes-and-mouth lines on mascots
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path

import yaml


@dataclass
class Theme:
    name: str = "intuimation"
    bg: str = "#000000"
    ink: str = "#FFFFFF"
    dim: str = "#8A9AA6"
    primary: str = "#58C4DD"       # Manim blue; MuBot's body
    primary_dark: str = "#236B8E"
    accent: str = "#F5C451"        # yellow; NablaBot's body
    warn: str = "#FC6255"
    good: str = "#83C167"
    panel: str = "#333333"
    face: str = "#FFFFFF"          # mascot mouth/brows (white on dark, ink on light)
    pupil: str = "#000000"
    eye_outline: str = ""          # outline the eye whites on light backgrounds
    title_font: str = "Inter Display"      # heavy sans for thumbnails/reels (falls back if missing)
    title_weight: str = "HEAVY"          # Manim weight name: BOLD | HEAVY | ULTRAHEAVY ...
    body_font: str = "Inter Display"
    code_font: str = "DejaVu Sans Mono"
    extra: dict = field(default_factory=dict)

    def color(self, role_or_hex: str) -> str:
        """'accent' -> its hex; a hex string passes through."""
        if role_or_hex and not role_or_hex.startswith("#") and hasattr(self, role_or_hex):
            return getattr(self, role_or_hex)
        return role_or_hex


PRESETS = {
    # black + blue + yellow: the Intuimation look
    "intuimation": Theme(),
    # light paper, dark ink, same blue/yellow identity
    "paper": Theme(name="paper", bg="#FBF8F1", ink="#1D232A", dim="#6B7580", primary="#2A8DB3",
                   primary_dark="#1C5E78", accent="#E0A100", warn="#D64545", good="#3E9B4F",
                   panel="#ECE6DA", face="#1D232A", pupil="#1D232A", eye_outline="#1D232A"),
    # dark green chalkboard
    "chalkboard": Theme(name="chalkboard", bg="#1F2B24", ink="#F2F2EC", dim="#9FB2A6", primary="#7FD3E6",
                        primary_dark="#3C7F8F", accent="#F6D776", warn="#F28B82", good="#A8E6A1",
                        panel="#2F3E35", face="#F2F2EC", pupil="#1F2B24"),
}


def load_theme(spec: str | dict | None, root: Path | None = None) -> Theme:
    """A preset name, a path to a .yaml with any Theme fields, or a dict of overrides on the default."""
    if spec is None:
        return Theme()
    if isinstance(spec, dict):
        base = PRESETS.get(spec.get("base", "intuimation"), Theme())
        d = asdict(base)
        d.update({k: v for k, v in spec.items() if k != "base"})
        return Theme(**d)
    if spec in PRESETS:
        return PRESETS[spec]
    p = Path(spec)
    if root and not p.is_absolute():
        p = root / p
    if p.exists():
        return load_theme(yaml.safe_load(p.read_text()) or {}, root)
    raise ValueError(f"unknown theme {spec!r}: use one of {sorted(PRESETS)} or a path to a .yaml file")
