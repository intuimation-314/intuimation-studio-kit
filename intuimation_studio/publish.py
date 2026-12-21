"""`istudio publish`: everything you paste into YouTube, written to out/publish/.

  chapters.txt     YouTube chapters from the real part lengths (checked against YouTube's rules)
  description.md   summary, chapters, sources, credits, hashtags (from `publish:` in studio.yaml)
  titles.md        your title options with their length, each paired with a thumbnail variant

studio.yaml:
  publish:
    summary: "Two sentences: what the viewer will understand by the end."
    titles:                         # 3-5 options; pair each with a thumbnail variant name (optional)
      - {title: "Why a 90% Accurate Test Is Usually Wrong", thumbnail: a}
      - "Bayes' Theorem, From Counting to Formula"
    sources:                        # every factual claim in the video
      - {text: "Bayes' essay (1763)", url: "https://..."}
    hashtags: [BayesTheorem, Probability, Math]
    credits: null                   # null = the default tools / music / mascot credit lines
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

TITLE_SOFT, TITLE_HARD = 60, 100          # YouTube cuts titles in search around 60; the hard limit is 100
DESC_HARD = 5000


def _dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)]).decode().strip())


def _pid(p):
    return str(p["id"]).zfill(2)


def part_starts(root: Path, cfg: dict, quality: str):
    """[(start_seconds, title)] per part, and where the times came from.
    Best source first: the final mix (offsets.json), else rendered part lengths, else planned lengths."""
    titles = [p.get("title", p["cls"]) for p in cfg["parts"]]
    offs = root / "build" / quality / "offsets.json"
    if offs.exists():
        o = json.load(open(offs))
        return [(o[_pid(p)], t) for p, t in zip(cfg["parts"], titles)], f"final mix ({quality})"
    vids = [root / "build" / quality / f"v{_pid(p)}.mp4" for p in cfg["parts"]]
    if all(v.exists() for v in vids):
        starts, t = [], 0.0
        for v in vids:
            starts.append(t)
            t += _dur(v)
        return list(zip(starts, titles)), f"rendered parts ({quality}); run `istudio mix` for final times"
    from .voice.align import beats
    starts, t = [], 0.0
    for p in cfg["parts"]:
        starts.append(t)
        t += beats((root / p["script"]).read_text(encoding="utf-8"), cfg["wpm"])[1]
    return list(zip(starts, titles)), "planned narration pace (nothing rendered yet)"


def stamp(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def chapter_problems(starts):
    """YouTube shows chapters only if the first is at 0:00, there are at least 3, and each lasts 10 s or more."""
    out = []
    if not starts or starts[0][0] > 0.5:
        out.append("the first chapter must start at 0:00")
    if len(starts) < 3:
        out.append("YouTube needs at least 3 chapters")
    for (a, ta), (b, _) in zip(starts, starts[1:]):
        if b - a < 10:
            out.append(f"chapter '{ta}' is {b - a:.1f}s long (YouTube needs 10 s or more): merge it with a neighbour")
    return out


def default_credits(cfg):
    lines = ["Animated with Manim Community (https://www.manim.community) and Intuimation Studio.",
             "Music and sound effects: original, synthesised for this video."]
    m = cfg.get("mascots", {})
    if m.get("mubot") or m.get("nablabot"):
        lines.append("Mascots MuBot/NablaBot by Intuimation (CC BY-NC 4.0).")
    return lines


def write(root: Path, cfg: dict, quality="high"):
    pub = cfg.get("publish") or {}
    out = root / "out" / "publish"
    out.mkdir(parents=True, exist_ok=True)

    starts, source = part_starts(root, cfg, quality)
    chapters = [f"{stamp(t)} {title}" for t, title in starts]
    (out / "chapters.txt").write_text("\n".join(chapters) + "\n", encoding="utf-8")
    problems = chapter_problems(starts)

    desc = []
    if pub.get("summary"):
        desc += [pub["summary"].strip(), ""]
    desc += ["Chapters", *chapters, ""]
    if pub.get("sources"):
        desc.append("Sources")
        for s in pub["sources"]:
            desc.append(f"- {s['text']}: {s['url']}" if isinstance(s, dict) and s.get("url")
                        else f"- {s['text'] if isinstance(s, dict) else s}")
        desc.append("")
    desc += ["Credits", *(pub.get("credits") or default_credits(cfg)), ""]
    tags = pub.get("hashtags") or []
    if tags:
        desc.append(" ".join("#" + str(t).lstrip("#").replace(" ", "") for t in tags[:5]))
    text = "\n".join(desc).rstrip() + "\n"
    (out / "description.md").write_text(text, encoding="utf-8")

    rows = ["| # | Title | Characters | Thumbnail |", "| --- | --- | --- | --- |"]
    warn = []
    for i, t in enumerate(pub.get("titles") or [], start=1):
        title, thumb = (t.get("title", ""), t.get("thumbnail", "")) if isinstance(t, dict) else (str(t), "")
        n = len(title)
        flag = " (too long: YouTube allows 100)" if n > TITLE_HARD else (" (may be cut in search)" if n > TITLE_SOFT else "")
        if flag:
            warn.append(f"title {i} is {n} characters{flag}")
        rows.append(f"| {i} | {title} | {n}{flag} | {thumb and f'thumbnail_{thumb}.png'} |")
    if len(rows) > 2:
        rows += ["", "Try 2-3 of these with YouTube's thumbnail test (Test & Compare) and keep the winner."]
    (out / "titles.md").write_text("\n".join(rows) + "\n", encoding="utf-8")

    print(f"wrote {out}  (chapter times from {source})")
    print("chapters:\n  " + "\n  ".join(chapters))
    for p in problems + warn + ([f"description is {len(text)} characters (YouTube allows {DESC_HARD})"]
                                if len(text) > DESC_HARD else []):
        print("  WARNING:", p)
    if not pub:
        print("  tip: add a `publish:` block to studio.yaml (summary, titles, sources, hashtags)")
