"""Project settings: read from studio.yaml in the project folder, with sensible defaults.

Every option is optional. See templates/project/studio.yaml for the full, commented list.
"""
from __future__ import annotations

import copy
import os
from pathlib import Path

import yaml

DEFAULTS = {
    "project": "my-video",
    "theme": "intuimation",          # a preset name, or a path to a theme .yaml
    "wpm": 155,                      # narration pace used to plan beat times
    "fps": 60,
    "parts": [],                     # [{id, scene, cls, script}]
    "voice": {
        "files": [],                 # your recordings, in order (mp3/wav/m4a)
        "denoise": True,             # light clean-up: high-pass, FFT denoise, loudness
        "model": "small.en",         # faster-whisper model for word timestamps
    },
    # custom: your own mascot from any LaTeX symbol, used as '@custom' and mascot: {bot: custom}
    "mascots": {"mubot": True, "nablabot": True, "custom": {"glyph": None, "color": "primary"}},
    "audio": {
        "voice_volume": 1.0,
        "music": {"enabled": True, "mood": "calm", "volume": 0.09, "seed": 314},
        "sfx": {"enabled": True, "density": "normal", "volume": 0.35},   # density: off | light | normal
    },
    "brand": {                       # or a preset name:  brand: intuimation
        "channel": "Your Channel",
        "handle": "@yourchannel",
        "tagline": r"ideas explained from \textit{first principles}",
        # tokens: plain text, LaTeX starting with '\', or '@mubot' / '@nablabot' / '@custom' for a mascot.
        # None = the channel name written out plainly.
        "wordmark": None,
        "logo": ["@mubot"],               # same token rules; the channel name is written under it
        "banner_equations": [r"\zeta(s)=\sum_{n\ge1}\frac{1}{n^s}", r"e^{i\pi}+1=0",
                             r"\nabla f", r"\int_0^\infty e^{-x^2}dx=\frac{\sqrt{\pi}}{2}",
                             r"\det(A-\lambda I)=0", r"\frac{\partial L}{\partial w}"],
    },
    "thumbnail": {
        "template": "title_graph",   # title_graph | big_title
        "lines": [{"text": "YOUR", "color": "ink"}, {"text": "TITLE HERE", "color": "accent"}],
        "equation": None,            # optional LaTeX under the title
        "plot": {"kind": "function", "expr": "x**2", "x": [-2, 2], "y": [-0.5, 4], "grid": 0.5,
                 "label": None},
        "mascot": {"bot": "mubot", "expression": "skeptical", "mark": "!"},
    },
    "thumbnails": [],                # A/B variants: [{name: a, lines: [...], mascot: {...}}, ...]; each overrides `thumbnail`
    "reels": [],                     # [{name, part, start, end, title1, title2}]
    "publish": {},                   # {summary, titles, sources, hashtags, credits}: see `istudio publish`
}


# Ready-made brand presets (pick with  brand: intuimation  or  brand: {preset: intuimation, handle: ...})
BRAND_PRESETS = {
    "intuimation": {
        "channel": "Intuimation",
        "handle": "@intuimation.314",
        "tagline": r"where \textit{intuition} meets \textit{animation}",
        "wordmark": ["\\int", "u", "i", "@mubot", "a", "t", "i", "o", "n", "\\dots"],
        "logo": ["\\int", "@mubot"],
    },
}


def _merge(base, extra):
    out = copy.deepcopy(base)
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def find_project(start: Path | None = None) -> Path:
    """The folder holding studio.yaml (searching upward), or the current folder."""
    env = os.environ.get("STUDIO_PROJECT")
    if env:
        return Path(env).resolve()
    p = (start or Path.cwd()).resolve()
    for q in [p, *p.parents]:
        if (q / "studio.yaml").exists():
            return q
    return p


def load(project: Path | None = None) -> dict:
    root = project or find_project()
    f = root / "studio.yaml"
    data = yaml.safe_load(f.read_text()) if f.exists() else {}
    data = data or {}
    b = data.get("brand")
    if isinstance(b, str) or (isinstance(b, dict) and "preset" in b):
        name = b if isinstance(b, str) else b["preset"]
        if name not in BRAND_PRESETS:
            raise ValueError(f"unknown brand preset {name!r}: {sorted(BRAND_PRESETS)}")
        over = {} if isinstance(b, str) else {k: v for k, v in b.items() if k != "preset"}
        data["brand"] = _merge(BRAND_PRESETS[name], over)
    cfg = _merge(DEFAULTS, data)
    cfg["_root"] = str(root)
    return cfg
