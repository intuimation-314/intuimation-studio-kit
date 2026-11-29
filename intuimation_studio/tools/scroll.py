"""Web pages from screen recordings: a smooth scroll overlay you can place over a scene.

  istudio scroll stitch rec.mp4 page.png --crop X0 X1 Y0 Y1 [--maxshift PX]
      Rebuild the scrolled page as one tall image. Only the content box is used (leave out sticky
      headers). Each row is the median over every frame that showed it, which removes the cursor.
      Keep recordings short (they are loaded into memory) and scroll at a steady speed.

  istudio scroll pan page.png out.mov --size 1640x760 --duration 8 [--from 0 --to 1]
                     [--box Y0:Y1@T0  ...] [--fps 60]
      An RGBA .mov (transparent corners) that eases from --from to --to (0 = top, 1 = bottom of the
      page). --box draws a highlight around page rows Y0..Y1 (page pixels) from time T0 on.
      Composite with ffmpeg:  overlay=x:y  (see docs/pipeline.md, "Real pages").

Use recordings of pages you are allowed to show, and say on screen where they came from.
"""
import argparse
import subprocess

import numpy as np
from PIL import Image, ImageDraw


def best_shift(a, b, lo, hi, step=1):
    """dy such that b[r] == a[r + dy] (content moved up by dy when scrolling down)."""
    best, arg = 1e18, 0
    for dy in range(lo, hi + 1, step):
        if dy >= 0:
            A, B = a[dy:], b[:a.shape[0] - dy]
        else:
            A, B = a[:dy], b[-dy:]
        if A.shape[0] < a.shape[0] * 0.15:
            continue
        e = float(np.mean((A - B) ** 2))
        if e < best:
            best, arg = e, dy
    return arg, best



def stitch(src, out, x0, x1, y0, y1, maxshift=100000):
    W_, H_ = map(int, subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src]
    ).decode().strip().split(","))
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    frames = np.frombuffer(raw, np.uint8).reshape(-1, H_, W_, 3)[:, y0:y1, x0:x1]
    gray = frames.mean(axis=3).astype(np.float32)
    n, h, w = gray.shape
    print(f"{n} frames, content {w}x{h}")
    small = gray[:, ::4, ::4]
    pos = [0]
    for i in range(1, n):
        if np.mean(np.abs(gray[i] - gray[i - 1])) < 0.5:          # no scroll this frame
            pos.append(pos[-1]); continue
        lim = min(small.shape[1] - 4, maxshift // 4)
        d4, _ = best_shift(small[i - 1], small[i], -lim, lim)
        d, _ = best_shift(gray[i - 1], gray[i], 4 * d4 - 6, 4 * d4 + 6)
        pos.append(pos[-1] + d)
    pos = np.array(pos)
    top = pos.min()
    pos -= top
    H = int(pos.max() + h)
    print(f"page height {H}px, shifts range {pos.min()}..{pos.max()}")

    canvas = np.zeros((H, w, 3), np.uint8)
    CH = 160
    for r0 in range(0, H, CH):
        r1 = min(H, r0 + CH)
        stack = []
        for i in range(0, n, 2):
            a, b = max(r0, pos[i]), min(r1, pos[i] + h)
            if a >= b or a != r0 or b != r1:               # only frames that cover the whole chunk
                continue
            stack.append(frames[i, r0 - pos[i]:r1 - pos[i]])
        if not stack:                                      # edge chunk: fall back to any partial cover
            for i in range(n):
                a, b = max(r0, pos[i]), min(r1, pos[i] + h)
                if a < b:
                    canvas[a:b] = frames[i, a - pos[i]:b - pos[i]]
            continue
        canvas[r0:r1] = np.median(np.stack(stack), axis=0).astype(np.uint8)
    Image.fromarray(canvas).save(out)
    print("wrote", out, canvas.shape)


def pan(page, out, size, duration, a=0.0, b=1.0, boxes=(), fps=60, accent=(245, 196, 81)):
    W, H = size
    im = Image.open(page).convert("RGB")
    im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    scale = W / Image.open(page).width
    rng = max(0, im.height - H)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=18, fill=255)
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                             "-r", str(fps), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", out], stdin=subprocess.PIPE)
    N = int(duration * fps)
    for i in range(N):
        t = i / fps
        u = 0.5 - 0.5 * np.cos(np.pi * min(1.0, t / max(0.01, duration)))
        y = int(round((a + (b - a) * u) * rng))
        fr = im.crop((0, y, W, y + H)).convert("RGBA")
        d = ImageDraw.Draw(fr)
        for (py0, py1, t0) in boxes:
            if t >= t0:
                al = int(255 * min(1.0, (t - t0) / 0.3))
                y0s, y1s = py0 * scale - y, py1 * scale - y
                d.rounded_rectangle([8, y0s - 6, W - 9, y1s + 6], radius=10, outline=accent + (al,), width=5)
        fr.putalpha(mask)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    proc.wait()
    print("wrote", out, f"{W}x{H}", f"{duration}s")


def main(argv):
    p = argparse.ArgumentParser(prog="istudio scroll")
    sp = p.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("stitch"); s.add_argument("rec"); s.add_argument("out")
    s.add_argument("--crop", nargs=4, type=int, required=True, metavar=("X0", "X1", "Y0", "Y1"))
    s.add_argument("--maxshift", type=int, default=100000)
    s = sp.add_parser("pan"); s.add_argument("page"); s.add_argument("out")
    s.add_argument("--size", default="1640x760"); s.add_argument("--duration", type=float, default=8)
    s.add_argument("--from", dest="a", type=float, default=0.0); s.add_argument("--to", dest="b", type=float, default=1.0)
    s.add_argument("--box", action="append", default=[], help="Y0:Y1@T0 in page pixels / seconds")
    s.add_argument("--fps", type=int, default=60)
    a = p.parse_args(argv)
    if a.cmd == "stitch":
        stitch(a.rec, a.out, *a.crop, maxshift=a.maxshift)
    else:
        boxes = []
        for bx in a.box:
            ys, t0 = bx.split("@")
            y0, y1 = ys.split(":")
            boxes.append((float(y0), float(y1), float(t0)))
        w, h = map(int, a.size.lower().split("x"))
        pan(a.page, a.out, (w, h), a.duration, a.a, a.b, boxes, a.fps)
