"""istudio: the pipeline, one stage per command. Run inside a project folder (the one with studio.yaml).

  istudio new <folder> [--example]   start a project (or copy the worked example)
  istudio beats                      planned start time of every sentence -> use in self.until(...)
  istudio render [-q low|high|4k]    render the scenes (voice-timed once warps/ exist; --silent ignores them)
  istudio check  [-q ...]            contact sheet per part + list of LATE beats, to look at before mixing
  istudio voice                      clean up + transcribe your recordings, align them to the script
  istudio mix    [-q ...]            join parts, hold frames where the voice runs long, add sfx + music
  istudio reels                      vertical 1080x1920 clips with big word-by-word captions
  istudio publish                    chapters, description and titles for YouTube -> out/publish/
  istudio thumbnail [--4k]           thumbnail(s) from studio.yaml (title, plot, mascot pose; A/B variants)
  istudio brand                      YouTube banner, profile logo, mascot sheet
  istudio music <seconds> <out>      background music only     istudio sfx-preview <out>   hear every sound
  istudio scroll stitch|pan ...      turn a screen recording of a web page into a smooth scroll overlay
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .config import load, find_project

PKG = Path(__file__).resolve().parent
REPO = PKG.parent
Q = {"low": ("-ql", "480p15"), "high": ("-qh", "1080p60"), "4k": ("-qk", "2160p60")}


def sh(args, **kw):
    return subprocess.run([str(a) for a in args], check=True, **kw)


def probe_dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)]).decode().strip())


def ctx():
    root = find_project()
    cfg = load(root)
    if not cfg["parts"]:
        sys.exit("no parts in studio.yaml (run inside a project folder, or `istudio new <folder>`)")
    os.environ["STUDIO_PROJECT"] = str(root)
    return root, cfg


def pid(p):
    return str(p["id"]).zfill(2)


# ---------------------------------------------------------------- new
def cmd_new(a):
    dst = Path(a.folder)
    src = REPO / ("examples/gradient-descent-short" if a.example else "templates/project")
    if dst.exists() and any(dst.iterdir()):
        sys.exit(f"{dst} exists and is not empty")
    shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("build", "out", "warps", "__pycache__"))
    if not a.example:
        from . import wizard
        r = wizard.answers(a)
        wizard.write(dst, r)
        who = r.get("brand_preset") or r.get("channel")
        print(f"\ncreated {dst} for {who}: theme {r['theme']}, mascot {r['mascot']}, music {r['mood']}, sfx {r['density']}")
    else:
        print(f"created {dst} (the worked example)")
    print(f"next: cd {dst} && istudio beats && istudio render -q low && istudio check -q low")
    print("      edit studio.yaml any time; see docs/customize.md")


# ---------------------------------------------------------------- beats
def cmd_beats(a):
    from .voice.align import beats
    root, cfg = ctx()
    allb = {}
    for p in cfg["parts"]:
        text = (root / p["script"]).read_text()
        bs, end = beats(text, cfg["wpm"])
        allb[pid(p)] = {"beats": bs, "end": end}
        print(f"\npart {pid(p)}  ({p['cls']})  planned length {end:.1f}s")
        for t, s in bs:
            print(f"  {t:6.2f}  {s[:96]}")
    (root / "build").mkdir(exist_ok=True)
    json.dump(allb, open(root / "build/beats.json", "w"), indent=1)


# ---------------------------------------------------------------- render
def cmd_render(a):
    root, cfg = ctx()
    flag, sub = Q[a.quality]
    outdir = root / "build" / a.quality
    (outdir / "cues").mkdir(parents=True, exist_ok=True)
    (outdir / "logs").mkdir(exist_ok=True)
    parts = [p for p in cfg["parts"] if not a.parts or pid(p) in [x.zfill(2) for x in a.parts]]
    for p in parts:
        n = pid(p)
        env = dict(os.environ)
        warp = root / "warps" / f"warp_{n}.json"
        if warp.exists() and not a.silent:
            env["TWARP"] = str(warp)
        else:
            env.pop("TWARP", None)
        cues = outdir / "cues" / f"{n}.jsonl"
        cues.write_text("")
        env["STUDIO_CUES"] = str(cues)
        log = outdir / "logs" / f"{n}.log"
        scene = root / p["scene"]
        cmd = ["manim", flag, "--fps", str(cfg["fps"]) if a.quality != "low" else "15",
               "--media_dir", root / "build" / f"media_{a.quality}", "-o", f"v{n}", scene, p["cls"]]
        print(f"part {n}: rendering {p['cls']} ({a.quality}{', voice-timed' if 'TWARP' in env else ''}) ...", flush=True)
        with open(log, "w") as lf:
            r = subprocess.run([str(c) for c in cmd], env=env, cwd=root, stdout=lf, stderr=subprocess.STDOUT)
        if r.returncode:
            print(open(log).read()[-2000:])
            sys.exit(f"part {n} failed (log: {log})")
        found = list((root / "build" / f"media_{a.quality}" / "videos" / scene.stem).glob(f"*/v{n}.mp4"))
        shutil.copy(found[0], outdir / f"v{n}.mp4")
        late = [ln.strip() for ln in open(log) if ln.startswith("LATE")]
        print(f"part {n}: {probe_dur(outdir / f'v{n}.mp4'):.1f}s, late beats: {len(late)}")
        for ln in late:
            print("   ", ln)


# ---------------------------------------------------------------- check
def cmd_check(a):
    root, cfg = ctx()
    d = root / "build" / a.quality
    out = root / "build" / "check"
    out.mkdir(parents=True, exist_ok=True)
    for p in cfg["parts"]:
        n = pid(p)
        v = d / f"v{n}.mp4"
        if not v.exists():
            continue
        T = probe_dur(v)
        k = 8
        times = [T * (i + 0.5) / k for i in range(k)]
        tiles = []
        for i, t in enumerate(times):
            f = out / f"_{n}_{i}.png"
            sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf",
                f"scale=480:-1,drawtext=text='{t:.1f}s':x=8:y=8:fontcolor=white:box=1:boxcolor=black@0.6", f])
            tiles.append(f)
        inputs = sum([["-i", t] for t in tiles], [])
        sh(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex",
            "".join(f"[{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=0,tile=4x2", "-frames:v", "1",
            out / f"part{n}.png"])
        for t in tiles:
            t.unlink()
        log = d / "logs" / f"{n}.log"
        late = sum(1 for ln in open(log) if ln.startswith("LATE")) if log.exists() else 0
        print(f"part {n}: {out / f'part{n}.png'}  ({T:.1f}s, {late} late beats)")


# ---------------------------------------------------------------- voice
def cmd_voice(a):
    from .voice import align as V
    root, cfg = ctx()
    vd = root / "build" / "voice"
    vd.mkdir(parents=True, exist_ok=True)
    files = [root / f for f in cfg["voice"]["files"]]
    if not files:
        sys.exit("add your recordings to studio.yaml -> voice: files: [...]")
    transcripts, clean = [], []
    for k, f in enumerate(files):
        c = vd / f"clean_{k}.wav"
        if cfg["voice"].get("denoise", True):
            if not c.exists() or a.redo:
                V.cleanup(f, c)
        else:
            sh(["ffmpeg", "-y", "-v", "error", "-i", f, "-ar", "48000", "-ac", "1", c])
        clean.append(c)
        wj = vd / f"words_{k}.json"
        if not wj.exists() or a.redo:
            print(f"transcribing {f.name} ...", flush=True)
            json.dump(V.transcribe(c, cfg["voice"].get("model", "small.en")), open(wj, "w"))
        transcripts.append(json.load(open(wj)))
    texts = [(root / p["script"]).read_text() for p in cfg["parts"]]
    res = V.align(texts, transcripts, clean, cfg["wpm"])
    (root / "warps").mkdir(exist_ok=True)
    for p, r in zip(cfg["parts"], res):
        n = pid(p)
        json.dump(r["warp"], open(root / "warps" / f"warp_{n}.json", "w"))
        V.cut(clean[r["file"]], r["start"], r["end"], vd / f"voice_{n}.wav")
        words = [[s - r["start"], e - r["start"], w] for s, e, w in transcripts[r["file"]]
                 if s >= r["start"] and (r["end"] is None or s < r["end"])]
        json.dump(words, open(vd / f"words_part{n}.json", "w"))
        weak = [x for x in r["report"] if x[0] < 0.6]
        print(f"part {n}: voice {r['warp'][-1][1]:.1f}s vs planned {r['warp'][-1][0]:.1f}s, "
              f"{len(r['warp'])} anchors, {len(weak)} weak sentences")
        for m, s in weak:
            print(f"     {m:.0%}  {s[:90]}")
    print("next: istudio render -q high   (now voice-timed)")


# ---------------------------------------------------------------- mix
def cmd_mix(a):
    from .audio import place as P, sfx as S, music as M
    import numpy as np
    import soundfile as sf
    root, cfg = ctx()
    d = root / "build" / a.quality
    vd = root / "build" / "voice"
    lst, vlst, offsets, off = [], [], {}, 0.0
    for p in cfg["parts"]:
        n = pid(p)
        v, voice = d / f"v{n}.mp4", vd / f"voice_{n}.wav"
        if not v.exists():
            sys.exit(f"missing {v}: run istudio render -q {a.quality}")
        held = d / f"held_{n}.mp4"
        vdur = probe_dur(v)
        need = max(0.0, probe_dur(voice) + 0.4 - vdur) if voice.exists() else 0.0
        if need > 0.01:     # voice runs past the picture: hold the last frame (no re-render)
            sh(["ffmpeg", "-y", "-v", "error", "-i", v, "-vf", f"tpad=stop_mode=clone:stop_duration={need:.3f}",
                "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", held])
            print(f"part {n}: held last frame +{need:.2f}s")
        else:
            shutil.copy(v, held)
        dur = probe_dur(held)
        fit = d / f"fit_{n}.wav"
        if voice.exists():
            sh(["ffmpeg", "-y", "-v", "error", "-i", voice, "-af", f"aresample=48000,apad,atrim=0:{dur:.3f}", "-ac", "1", fit])
        else:
            sh(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{dur:.3f}", fit])
        offsets[n] = off
        off += dur
        lst.append(f"file '{held.name}'")
        vlst.append(f"file '{fit.name}'")
    (d / "list.txt").write_text("\n".join(lst) + "\n")
    (d / "vlist.txt").write_text("\n".join(vlst) + "\n")
    json.dump(offsets, open(d / "offsets.json", "w"))
    sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", d / "list.txt", "-c", "copy", d / "full_video.mp4"])
    sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", d / "vlist.txt", "-c", "pcm_s16le", d / "full_voice.wav"])
    T = probe_dur(d / "full_video.mp4")
    au = cfg["audio"]
    inputs, chains, labels = [d / "full_voice.wav"], [f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={au['voice_volume']}[v]"], ["[v]"]
    if au["sfx"]["enabled"]:
        cues = P.load_cues([(d / "cues" / f"{n}.jsonl", o) for n, o in offsets.items()])
        events, _ = P.place(d / "full_video.mp4", cues, au["sfx"].get("density", "normal"))
        sf.write(d / "sfx.wav", S.render(events, T), S.SR)
        json.dump(events, open(d / "sfx_cues.json", "w"))
        from collections import Counter
        print("sound effects:", dict(Counter(nm for _, nm in events)))
        inputs.append(d / "sfx.wav")
        chains.append(f"[{len(inputs)}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={au['sfx']['volume']}[s]")
        labels.append("[s]")
    if au["music"]["enabled"]:
        M.make(math.ceil(T) + 2, str(d / "music.wav"), au["music"].get("mood", "calm"), au["music"].get("seed", 314))
        inputs.append(d / "music.wav")
        chains.append(f"[{len(inputs)}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={au['music']['volume']},"
                      f"afade=t=out:st={max(0, T - 4):.2f}:d=3.5[m]")
        labels.append("[m]")
    fc = ";".join(chains) + ";" + "".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[a]"
    (root / "out").mkdir(exist_ok=True)
    final = root / "out" / f"{cfg['project']}_{a.quality}.mp4"
    args = ["ffmpeg", "-y", "-v", "error", "-i", d / "full_video.mp4"]
    for i in inputs:
        args += ["-i", i]
    sh(args + ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
               "-shortest", "-movflags", "+faststart", final])
    print(f"final: {final}  ({probe_dur(final):.1f}s)")
    from . import publish
    publish.write(root, cfg, a.quality)       # chapters.txt, description.md, titles.md from the real lengths


# ---------------------------------------------------------------- reels
def cmd_reels(a):
    from .reels import make_reels
    root, cfg = ctx()
    make_reels(root, cfg, a.quality)


# ---------------------------------------------------------------- brand / thumbnail
def _brand(root, cls, res, name):
    out = root / "out" / "brand"
    out.mkdir(parents=True, exist_ok=True)
    sh(["manim", "-s", "-r", res, "--format", "png", "--media_dir", root / "build" / "media_brand", "-o", name,
        PKG / "brand" / "scenes.py", cls], cwd=root, stdout=subprocess.DEVNULL)
    f = sorted((root / "build" / "media_brand" / "images" / "scenes").glob(f"{name}*.png"))[-1]
    shutil.copy(f, out / f"{name}.png")
    print("wrote", out / f"{name}.png")


def cmd_thumbnail(a):
    """One thumbnail from `thumbnail:`, or one per entry of `thumbnails:` (A/B variants: thumbnail_a.png ...)."""
    root, cfg = ctx()
    res, sfx = ("3840,2160", "_4k") if a.k4 else ("1280,720", "")
    variants = cfg.get("thumbnails") or []
    names = [str(v.get("name") or chr(ord("a") + i)) for i, v in enumerate(variants)] or [None]
    for i, name in enumerate(names):
        if name is None:
            os.environ.pop("ISTUDIO_THUMB", None)
        else:
            os.environ["ISTUDIO_THUMB"] = str(i)
        out = f"thumbnail_{name}{sfx}" if name else f"thumbnail{sfx}"
        _brand(root, "Thumbnail", res, out)
        f = root / "out" / "brand" / f"{out}.png"
        mb = f.stat().st_size / 1e6
        if mb > 2.0:                            # YouTube's limit for custom thumbnails
            from PIL import Image
            jpg = f.with_suffix(".jpg")
            Image.open(f).convert("RGB").save(jpg, quality=90)
            print(f"   {f.name} is {mb:.1f} MB (YouTube allows 2 MB): also wrote {jpg.name}")


def cmd_publish(a):
    from . import publish
    root, cfg = ctx()
    publish.write(root, cfg, a.quality)


def cmd_brand(a):
    root, cfg = ctx()
    _brand(root, "Banner", "2560,1440", "banner")
    _brand(root, "Logo", "800,800", "logo")
    _brand(root, "Mascots", "1920,1080", "mascots")


def cmd_music(a):
    from .audio import music as M
    print("wrote", a.out, M.make(a.seconds, a.out, a.mood, a.seed))


def cmd_sfx_preview(a):
    from .audio import sfx as S
    import soundfile as sf
    names = list(S.SOUNDS)
    sf.write(a.out, S.render([(0.3 + i, n) for i, n in enumerate(names)], len(names) + 1.5), S.SR)
    print("wrote", a.out, ":", ", ".join(names))


def cmd_scroll(a):
    from .tools import scroll
    scroll.main(a.rest)


def main(argv=None):
    p = argparse.ArgumentParser(prog="istudio", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("new", help="start a project (asks a few questions about your channel)")
    s.add_argument("folder"); s.add_argument("--example", action="store_true", help="copy the worked example instead")
    s.add_argument("--yes", action="store_true", help="no questions: use the flags and defaults")
    for opt in ("channel", "handle", "tagline", "theme", "bg", "primary", "accent", "font", "mascot", "glyph", "mood", "density", "brand"):
        s.add_argument(f"--{opt}")
    s.add_argument("--wpm", type=int)
    s.set_defaults(f=cmd_new)
    s = sp.add_parser("beats"); s.set_defaults(f=cmd_beats)
    for name, fn in (("render", cmd_render), ("check", cmd_check), ("mix", cmd_mix), ("reels", cmd_reels)):
        s = sp.add_parser(name)
        s.add_argument("-q", "--quality", default="high", choices=list(Q))
        if name == "render":
            s.add_argument("--parts", nargs="*")
            s.add_argument("--silent", action="store_true", help="ignore warps (plan timing)")
        s.set_defaults(f=fn)
    s = sp.add_parser("voice"); s.add_argument("--redo", action="store_true"); s.set_defaults(f=cmd_voice)
    s = sp.add_parser("thumbnail"); s.add_argument("--4k", dest="k4", action="store_true"); s.set_defaults(f=cmd_thumbnail)
    s = sp.add_parser("brand"); s.set_defaults(f=cmd_brand)
    s = sp.add_parser("publish"); s.add_argument("-q", "--quality", default="high", choices=list(Q))
    s.set_defaults(f=cmd_publish)
    s = sp.add_parser("music"); s.add_argument("seconds", type=float); s.add_argument("out")
    s.add_argument("--mood", default="calm"); s.add_argument("--seed", type=int, default=314); s.set_defaults(f=cmd_music)
    s = sp.add_parser("sfx-preview"); s.add_argument("out"); s.set_defaults(f=cmd_sfx_preview)
    s = sp.add_parser("scroll"); s.add_argument("rest", nargs=argparse.REMAINDER); s.set_defaults(f=cmd_scroll)
    a = p.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
