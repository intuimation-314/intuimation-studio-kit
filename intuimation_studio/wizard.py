"""`istudio new`: a few questions, then a project set up for YOUR channel (name, look, mascot, sound).

Non-interactive:  istudio new my-video --yes --channel "Prime Time" --handle @primetime \
                      --theme chalkboard --mascot custom --glyph "\\pi"
"""
from __future__ import annotations

import sys
from pathlib import Path

THEMES = ["intuimation", "paper", "chalkboard", "custom"]
MASCOTS = ["mubot", "nablabot", "both", "custom", "none"]


def _ask(prompt, default, interactive, choices=None):
    if not interactive:
        return default
    hint = f" [{default}]" if default not in (None, "") else ""
    while True:
        try:
            v = input(f"{prompt}{hint}: ").strip()
        except EOFError:
            return default
        v = v or default
        if not choices or v in choices:
            return v
        print(f"  choose one of: {', '.join(choices)}")


def answers(a):
    inter = sys.stdin.isatty() and not a.yes
    if inter:
        print("Set up your channel (press Enter to keep the default in brackets).\n")
    r = {}
    r["project"] = Path(a.folder).name
    r["brand_preset"] = a.brand
    if not r["brand_preset"]:
        r["channel"] = _ask("Channel name", a.channel or "Your Channel", inter)
        r["handle"] = _ask("Handle (shown on reels)", a.handle or "@yourchannel", inter)
        r["tagline"] = _ask("Tagline under the name on the banner", a.tagline or "ideas explained from first principles", inter)
    print() if inter else None
    r["theme"] = _ask("Look: intuimation (black/blue/yellow) | paper (light) | chalkboard | custom",
                      a.theme or "intuimation", inter, THEMES)
    if r["theme"] == "custom":
        r["bg"] = _ask("  background colour", a.bg or "#0B1020", inter)
        r["primary"] = _ask("  main colour", a.primary or "#7AA2F7", inter)
        r["accent"] = _ask("  highlight colour", a.accent or "#E0AF68", inter)
        r["title_font"] = _ask("  title font (installed on your computer)", a.font or "Inter Display", inter)
    r["mascot"] = _ask("Mascot: mubot | nablabot | both | custom (your own symbol) | none",
                       a.mascot or "both", inter, MASCOTS)
    if r["mascot"] == "custom":
        r["glyph"] = _ask("  LaTeX symbol for your mascot, e.g. \\pi  \\lambda  \\Sigma  x", a.glyph or "\\pi", inter)
    r["wpm"] = int(_ask("Your reading pace in words per minute", str(a.wpm or 155), inter))
    r["mood"] = _ask("Music mood: calm | curious | focus | uplift", a.mood or "calm", inter,
                     ["calm", "curious", "focus", "uplift"])
    r["density"] = _ask("Sound effects: off | light | normal", a.density or "light", inter, ["off", "light", "normal"])
    return r


def _q(s):
    return "'" + str(s).replace("'", "''") + "'"


def studio_yaml(r):
    m = r["mascot"]
    mascots = {"mubot": m in ("mubot", "both"), "nablabot": m in ("nablabot", "both")}
    main_bot = {"mubot": "mubot", "both": "mubot", "nablabot": "nablabot", "custom": "custom"}.get(m)
    if r.get("brand_preset"):
        brand = f"brand: {r['brand_preset']}             # ready-made preset; override fields with  brand: {{preset: {r['brand_preset']}, handle: ...}}"
    else:
        logo = f"['@{main_bot}']" if main_bot else f"[{_q(r['channel'][:1].upper())}]"
        brand = f"""brand:
  channel: {_q(r['channel'])}
  handle: {_q(r['handle'])}
  tagline: {_q(r['tagline'])}       # LaTeX allowed, e.g. 'where \\textit{{this}} meets \\textit{{that}}'
  wordmark: null                  # null = the name written out; or tokens: [text, '\\int', '@mubot', ...]
  logo: {logo}                    # tokens drawn above the name in the profile picture"""
    theme = "my_theme.yaml" if r["theme"] == "custom" else r["theme"]
    custom = f"{{glyph: {_q(r['glyph'])}, color: primary}}" if m == "custom" else "{glyph: null, color: primary}"
    thumb_bot = f"\n  mascot: {{bot: {main_bot}, expression: skeptical, mark: \"!\"}}" if main_bot else "\n  mascot: null"
    return f"""# ---------------------------------------------------------------------------------------------
# Project settings. Every option is optional. Docs: docs/customize.md
# ---------------------------------------------------------------------------------------------
project: {r['project']}
theme: {theme}                    # intuimation | paper | chalkboard | path/to/my_theme.yaml
wpm: {r['wpm']}                          # your reading pace; plans beat times before you record
fps: 60

# One entry per part of the video: the scene file, its class, and its narration text.
parts:
  - {{id: 1, title: Hook, scene: scenes/p01_hook.py, cls: Hook, script: script/p01_hook.txt}}

voice:
  files: []                       # your recordings in order, e.g. [voice/take1.mp3, voice/take2.mp3]
  denoise: true                   # high-pass + FFT denoise + loudness normalisation
  model: small.en                 # faster-whisper model (tiny.en is faster, medium.en more accurate)

mascots:
  mubot: {str(mascots['mubot']).lower()}
  nablabot: {str(mascots['nablabot']).lower()}
  custom: {custom}   # your own mascot from any LaTeX symbol

audio:
  voice_volume: 1.0
  music: {{enabled: true, mood: {r['mood']}, volume: 0.09, seed: 314}}     # calm | curious | focus | uplift
  sfx:   {{enabled: {str(r['density'] != 'off').lower()}, density: {r['density']}, volume: 0.35}}   # off | light | normal

{brand}

thumbnail:
  template: title_graph           # title_graph (title left, graph right) | big_title
  lines:                          # colours: ink | primary | accent | warn | good | dim | #hex
    - {{text: "YOUR BIG", color: ink}}
    - {{text: "QUESTION", color: accent}}
    - {{text: "HERE?", color: primary, size: 140}}
  equation: null                  # optional LaTeX under the title
  plot: {{kind: function, expr: "sin(3*x)*exp(-x**2/4)", x: [-3, 3], y: [-1.5, 1.5], grid: 0.5, axes: [x, y]}}
  # kind: function (expr in x) | parametric (expr in t returning (x, y), t: [t0, t1]) | points (file: my.npy){thumb_bot}
  # expressions: happy | amazed | skeptical | pondering | determined | worried | neutral

thumbnails: []                    # A/B variants, each overriding `thumbnail` -> thumbnail_a.png, thumbnail_b.png
                                  # - {{name: a}}
                                  # - {{name: b, template: big_title, lines: [{{text: "OTHER HOOK", color: accent}}]}}

reels: []                         # - {{name: the_hook, part: 1, start: 0, end: 30, title1: "WHY DOES", title2: "THIS WORK?"}}
                                  # works before you record: captions then follow the script at the planned pace
publish:                          # `istudio publish` -> out/publish/ (chapters.txt, description.md, titles.md)
  summary: null                   # two sentences: what the viewer will understand by the end
  titles: []                      # - {{title: "Under 60 characters, plain English", thumbnail: a}}
  sources: []                     # - {{text: "Who/what/when", url: "https://..."}}  (every factual claim)
  hashtags: []                    # 3-5, without the #
  credits: null                   # null = default lines (Manim, Intuimation Studio, original music, mascot credit)
fix: {{}}                           # caption fixes for misheard words, e.g. {{anthropik: Anthropic}}
"""


def theme_yaml(r):
    return f"""# Your theme. Start from a preset and change only what you need. Colour roles: docs/customize.md
base: intuimation
bg: {_q(r['bg'])}
primary: {_q(r['primary'])}
accent: {_q(r['accent'])}
title_font: {_q(r['title_font'])}
# ink: '#FFFFFF'   dim: '#8A9AA6'   warn: '#FC6255'   good: '#83C167'   panel: '#333333'
# face: '#FFFFFF'  (mascot mouth/brows; use your ink colour on light backgrounds)  eye_outline: ''  (set on light backgrounds)
"""


def write(dst: Path, r):
    (dst / "studio.yaml").write_text(studio_yaml(r))
    if r["theme"] == "custom":
        (dst / "my_theme.yaml").write_text(theme_yaml(r))
