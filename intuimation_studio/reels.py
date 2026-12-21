"""Vertical reels / Shorts (1080x1920) cut from the finished video, with big word-by-word captions.

Layout: a two-line hook title at the top (second line in the accent colour), the 16:9 video in the
middle, captions under it (up to 3 words at a time, the word being spoken highlighted), handle at the bottom.

studio.yaml:
  reels:
    - {name: why_slope, part: 3, start: 12.0, end: 48.5, title1: "WHY GOING DOWNHILL", title2: "ALWAYS WORKS"}
start/end are seconds into that part's voice (see `istudio beats` or build/voice/words_partNN.json).
Before you record, captions come from the script at the planned pace (the same times the scenes use).
fix: {misheard: correct} in studio.yaml corrects transcription slips in captions.
"""
import json
import re
import subprocess
from pathlib import Path

from .theme import load_theme


def _ass_color(hex_):
    h = hex_.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}&".upper()


def _t(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def _planned_words(root, cfg, part):
    """[[start, end, word]] from the script at the planned pace: each sentence starts at its beat and its
    words share the time until the next beat (what the scenes are timed to before a voice exists)."""
    from .voice.align import beats
    p = next(q for q in cfg["parts"] if int(q["id"]) == part)
    bs, end = beats((root / p["script"]).read_text(encoding="utf-8"), cfg["wpm"])
    out = []
    for k, (t, sent) in enumerate(bs):
        t_next = bs[k + 1][0] if k + 1 < len(bs) else end
        ws = sent.split()
        step = (t_next - t) / max(1, len(ws))
        out += [[round(t + i * step, 3), round(t + (i + 1) * step, 3), w] for i, w in enumerate(ws)]
    return out


def _words(root, part, t0, t1, fix, cfg=None):
    f = root / "build" / "voice" / f"words_part{part:02d}.json"
    if f.exists():
        raw = json.load(open(f))
    elif cfg is not None:
        raw = _planned_words(root, cfg, part)
    else:
        return []
    out = []
    for s, e, w in raw:
        w = w.strip()
        if out and (w[:1] in ",.%" or w.startswith("-")):     # glue "1" ",229" / "10" "-year" back together
            out[-1] = (out[-1][0], e, out[-1][2] + w)
        else:
            out.append((s, e, w))
    res = []
    for s, e, w in out:
        if t0 - 0.05 <= s <= t1:
            low = w.lower().strip(".,!?")
            if low in fix:
                w = w.lower().replace(low, fix[low])
            res.append((s, e, w))
    return res


def _ass(words, t0, path, T):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{T.title_font},92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    hi = _ass_color(T.accent)
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or re.search(r"[.?!,]$", w[2]):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    lines = []
    for ci, ch in enumerate(chunks):
        nxt = chunks[ci + 1][0][0] if ci + 1 < len(chunks) else ch[-1][1] + 0.4
        for wi, (s, e, w) in enumerate(ch):
            end = ch[wi + 1][0] if wi + 1 < len(ch) else nxt
            txt = [("{\\c" + hi + "}" + ww.upper() + "{\\c&HFFFFFF&}") if j == wi else ww.upper()
                   for j, (_, _, ww) in enumerate(ch)]
            lines.append(f"Dialogue: 0,{_t(s - t0)},{_t(end - t0)},Cap,,0,0,0,,{{\\pos(540,1430)}}" + " ".join(txt))
    path.write_text(head + "\n".join(lines) + "\n")


def _fit(text, font, base=76, max_w=980):
    try:
        from PIL import ImageFont
        import subprocess as sp
        path = _fontfile(font, "Black")
        size = base
        while size > 40 and ImageFont.truetype(path, size).getlength(text) > max_w:
            size -= 2
        return size
    except Exception:
        return max(40, min(base, int(base * 18 / max(18, len(text)))))


def _fontfile(family, style=""):
    """Path of an installed font (fc-match), for ffmpeg drawtext."""
    try:
        q = f"{family}:style={style}" if style else family
        return subprocess.check_output(["fc-match", "-f", "%{file}", q]).decode().strip()
    except Exception:
        return ""


def _ffpath(p):
    """A file path as an ffmpeg filter option value (Windows drive colons and backslashes escaped)."""
    return "'" + str(p).replace("\\", "/").replace(":", "\\:") + "'"


def _esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%").replace(",", "\\,")


def make_reels(root: Path, cfg: dict, quality="high"):
    T = load_theme(cfg.get("theme"), root)
    final = root / "out" / f"{cfg['project']}_{quality}.mp4"
    offs = json.load(open(root / "build" / quality / "offsets.json"))
    out = root / "out" / "reels"
    out.mkdir(parents=True, exist_ok=True)
    fix = {k.lower(): v for k, v in (cfg.get("fix") or {}).items()}
    handle = cfg["brand"].get("handle", "")
    ft, fb = _fontfile(T.title_font, "Black"), _fontfile(T.body_font, "SemiBold")
    for i, r in enumerate(cfg["reels"], start=1):
        part = int(r["part"])
        words = _words(root, part, r["start"], r["end"], fix, cfg)
        s0 = (words[0][0] - 0.35) if words else r["start"]
        s1 = (words[-1][1] + 0.8) if words else r["end"]
        g0 = offs[f"{part:02d}"] + s0
        dur = s1 - s0
        ass = out / f"reel_{i}.ass"
        _ass(words, s0, ass, T)
        t1, t2 = r.get("title1", ""), r.get("title2", "")
        vf = (f"[0:v]scale=1080:-2,pad=1080:1920:0:620:color={T.bg},"
              f"drawtext=fontfile={_ffpath(ft)}:text='{_esc(t1)}':fontsize={_fit(t1, T.title_font)}:fontcolor={T.ink}:x=(w-text_w)/2:y=250,"
              f"drawtext=fontfile={_ffpath(ft)}:text='{_esc(t2)}':fontsize={_fit(t2, T.title_font)}:fontcolor={T.accent}:x=(w-text_w)/2:y=345,"
              f"drawtext=fontfile={_ffpath(fb)}:text='{_esc(handle)}':fontsize=44:fontcolor={T.primary}:x=(w-text_w)/2:y=1730,"
              f"ass={_ffpath(ass)},fade=t=in:st=0:d=0.3,fade=t=out:st={dur - 0.4:.2f}:d=0.4[v]")
        dst = out / f"reel_{i}_{r['name']}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{g0:.3f}", "-t", f"{dur:.3f}", "-i", str(final),
                        "-filter_complex", vf, "-map", "[v]", "-map", "0:a",
                        "-af", f"afade=t=in:st=0:d=0.3,afade=t=out:st={dur - 0.5:.2f}:d=0.5",
                        "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)], check=True)
        print(f"reel {i}: {dst.name}  {dur:.1f}s  ({len(words)} caption words)")
