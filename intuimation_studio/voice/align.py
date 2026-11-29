"""Voice timing: clean up your recordings, get word timestamps, and line the script up with them.

  beats      planned start time of every sentence (script read at `wpm`): use these in self.until(...)
  cleanup    high-pass + FFT denoise + loudness normalisation (ffmpeg); your voice stays your voice
  transcribe word timestamps with faster-whisper (runs on CPU)
  align      script <-> transcript -> per part: warps/warp_NN.json ([planned, voice] anchors at every
             sentence start + an end anchor) and build/voice/voice_NN.wav (that part's audio, cut)

Recordings can be one file per part or a few long files in order; parts are found by their words.
"""
from __future__ import annotations

import difflib
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from num2words import num2words

LEAD = 0.25           # seconds of voice kept before a part's first word
TAIL = 0.6            # seconds after a part's last word before the end anchor


# ---------------- text ----------------
def norm_tokens(text):
    """Lower-case words with numbers spelled out, so '1847' matches 'eighteen forty-seven'."""
    text = text.lower().replace("-", " ").replace("—", " ").replace("–", " ")
    out = []
    for tok in re.findall(r"[a-z0-9.,%'’]+", text):
        tok = tok.strip(".,'’")
        if not tok:
            continue
        num = tok.replace(",", "")
        if re.fullmatch(r"\d+(\.\d+)?%?", num):
            pct = num.endswith("%")
            num = num.rstrip("%")
            try:
                words = num2words(float(num) if "." in num else int(num))
                if re.fullmatch(r"(1[0-9]|20)\d\d", num):
                    words = num2words(int(num), to="year")
            except Exception:
                words = num
            out += re.findall(r"[a-z]+", words.replace("-", " "))
            if pct:
                out.append("percent")
        else:
            out.append(re.sub(r"[^a-z]", "", tok))
    return [t for t in out if t]


def sentences(text):
    """Narration text -> sentences. Lines starting with '#' or '[' (notes, on-screen cues) are ignored."""
    lines = [ln for ln in text.splitlines() if not ln.strip().startswith(("#", "["))]
    text = "\n".join(lines)
    out = []
    for para in [p.strip() for p in text.split("\n\n") if p.strip()]:
        for s in re.split(r'(?<=[.!?:])\s+(?=[A-Z"“0-9])', " ".join(para.split())):
            if norm_tokens(s):
                out.append(s)
    return out


def beats(text, wpm=155):
    """[(planned_start_seconds, sentence)] and the planned end, for one part's narration."""
    res, n = [], 0
    for s in sentences(text):
        res.append((round(n / wpm * 60, 2), s))
        n += len(norm_tokens(s))
    return res, round(n / wpm * 60, 2)


# ---------------- audio ----------------
def cleanup(src, dst):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
                    "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1",
                    str(dst)], check=True)


def load_audio_16k(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1",
                                   "-ar", "16000", "-"])
    return np.frombuffer(raw, np.float32)


def transcribe(path, model_name="small.en"):
    """-> [[start, end, word], ...] (the audio is decoded by ffmpeg, so any format works)."""
    from faster_whisper import WhisperModel
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(load_audio_16k(path), word_timestamps=True, vad_filter=False)
    return [[round(w.start, 3), round(w.end, 3), w.word] for s in segs for w in s.words]


# ---------------- alignment ----------------
def align(part_texts, transcripts, audio_files, wpm=155):
    """part_texts: [narration text per part]; transcripts: [[ [s,e,w], ... ] per audio file].
    -> per part: {"warp": anchors, "file": i, "start": s, "end": e or None, "report": [(match, sentence)]}"""
    tr_tok, tr_meta = [], []
    for k, words in enumerate(transcripts):
        for s, e, w in words:
            for t in norm_tokens(w):
                tr_tok.append(t)
                tr_meta.append((k, s, e))
    sc_tok, sc_part, sents = [], [], []
    for pi, text in enumerate(part_texts):
        for s in sentences(text):
            toks = norm_tokens(s)
            sents.append((pi, s, len(sc_tok), len(toks)))
            sc_tok += toks
            sc_part += [pi] * len(toks)
    sm = difflib.SequenceMatcher(None, sc_tok, tr_tok, autojunk=False)
    match = {}
    for a, b, n in sm.get_matching_blocks():
        for i in range(n):
            match[a + i] = b + i

    def first_match(i0, i1):
        for i in range(i0, i1):
            if i in match:
                return i
        return None

    out = []
    for pi in range(len(part_texts)):
        idx = [i for i, p in enumerate(sc_part) if p == pi]
        i0, i1 = idx[0], idx[-1] + 1
        f = first_match(i0, i1)
        if f is None:
            raise RuntimeError(f"part {pi + 1}: none of its words were found in the recordings")
        k, s, _ = tr_meta[match[f]]
        last = max(i for i in range(i0, i1) if i in match)
        out.append({"file": k, "start": max(0.0, s - LEAD - 0.33 * (f - i0)), "last_word_end": tr_meta[match[last]][2],
                    "n_words": i1 - i0, "i0": i0})
    for pi, seg in enumerate(out):
        nxt = out[pi + 1] if pi + 1 < len(out) else None
        seg["end"] = nxt["start"] if nxt and nxt["file"] == seg["file"] else None
    for pi, seg in enumerate(out):
        anchors, report = [], []
        for (p, sent, t0, n) in [x for x in sents if x[0] == pi]:
            f = first_match(t0, t0 + n)
            hit = sum(1 for i in range(t0, t0 + n) if i in match)
            report.append((hit / max(1, n), sent))
            if f is None or tr_meta[match[f]][0] != seg["file"]:
                continue
            v = tr_meta[match[f]][1] - seg["start"] - 0.33 * (f - t0)
            anchors.append([round((t0 - seg["i0"]) / wpm * 60, 3), round(max(0.0, v), 3)])
        planned_end = round(seg["n_words"] / wpm * 60 + TAIL, 3)
        anchors.append([planned_end, round(seg["last_word_end"] - seg["start"] + TAIL, 3)])
        clean = []
        for a in sorted(anchors):
            if not clean or (a[0] > clean[-1][0] and a[1] > clean[-1][1]):
                clean.append(a)
        if clean[0][0] > 0:
            clean.insert(0, [0.0, min(clean[0][1], clean[0][0])])
        seg["warp"], seg["report"] = clean, report
    return out


def cut(src, start, end, dst):
    args = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-i", str(src)]
    if end is not None:
        args += ["-t", f"{end - start:.3f}"]
    subprocess.run(args + ["-ar", "48000", "-ac", "1", str(dst)], check=True)
