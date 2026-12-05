#!/usr/bin/env python3
"""/widgets : glass cards pop in around the speaker and float.
Usage: widgets.py out.mp4 [background_clip.mp4]   (no clip = soft gradient placeholder)
Cards come from CARDS below; edit text/numbers, they are real data slots."""
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 7
B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
R = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
# (kind, x, y, w, h, start_s, label, value)
CARDS = [
    ("stat", 60, 330, 300, 300, 0.5, "followers", "12,4K"),
    ("bar", 660, 300, 360, 250, 1.0, "top reels", "85,9K"),
    ("ring", 710, 1150, 280, 280, 1.6, "render", 0.72),
    ("pill", 330, 1620, 420, 100, 2.2, "edited by", "agent"),
]

def ease(t):  # out-back spring
    if t <= 0: return 0
    if t >= 1: return 1
    c1, c3 = 1.9, 2.9
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def bg(i):
    y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(0, 1, W)[None, :, None]
    a = np.array([60, 52, 80]); b = np.array([200, 150, 120])
    return Image.fromarray((a * (1 - y) + b * y + 12 * np.sin(x * 6 + i / 40)).clip(0, 255).astype("uint8"))

def card(c, prog, t):
    kind, x, y, w, h, s, label, val = c
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 36, fill=(255, 255, 255, 70), outline=(255, 255, 255, 140), width=3)
    if kind == "stat":
        d.text((28, 24), label, font=F(R, 30), fill=(255, 255, 255, 230))
        d.text((28, 90), str(val), font=F(B, 96), fill="white")
    elif kind == "bar":
        d.text((28, 20), label, font=F(R, 28), fill=(255, 255, 255, 230))
        d.text((28, 60), str(val), font=F(B, 56), fill="white")
        for k in range(6):
            hh = int((40 + 18 * k) * min(1, prog * 1.3)); d.rounded_rectangle((30 + k * 54, h - 24 - hh, 70 + k * 54, h - 24), 8, fill=(255, 140, 90, 255))
    elif kind == "ring":
        d.arc((40, 40, w - 40, h - 40), -90, 270, fill=(255, 255, 255, 80), width=22)
        d.arc((40, 40, w - 40, h - 40), -90, -90 + 360 * val * prog, fill=(120, 255, 190, 255), width=22)
        d.text((w // 2, h // 2), f"{int(val * 100 * prog)}%", font=F(B, 64), fill="white", anchor="mm")
        d.text((w // 2, h - 26), label, font=F(R, 26), fill="white", anchor="mm")
    else:
        d.text((28, h // 2), label + " ", font=F(R, 34), fill=(255, 255, 255, 230), anchor="lm")
        d.text((28 + d.textlength(label + " ", font=F(R, 34)), h // 2), str(val), font=F(B, 40), fill=(255, 170, 110, 255), anchor="lm")
    return im

out = sys.argv[1]; clip = sys.argv[2] if len(sys.argv) > 2 else None
dec = None
if clip:
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", clip, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for i in range(FPS * DUR):
    t = i / FPS
    if dec:
        buf = dec.stdout.read(W * H * 3)
        base = Image.frombytes("RGB", (W, H), buf) if len(buf) == W * H * 3 else bg(i)
    else:
        base = bg(i)
    base = base.convert("RGBA")
    # placeholder speaker silhouette when no clip
    if not clip:
        d = ImageDraw.Draw(base); d.ellipse((390, 650, 690, 980), fill=(30, 28, 40, 255)); d.rounded_rectangle((260, 1000, 820, 1500), 160, fill=(30, 28, 40, 255))
        d.text((W // 2, 1560), "your clip goes here", font=F(R, 36), fill=(255, 255, 255, 180), anchor="mm")
    for k, c in enumerate(CARDS):
        p = (t - c[5]) / 0.6
        if p <= 0: continue
        sc = ease(p); ci = card(c, min(1, (t - c[5]) / 1.5), t)
        sw, sh = max(1, int(ci.width * sc)), max(1, int(ci.height * sc))
        ci = ci.resize((sw, sh), Image.LANCZOS)
        bob = int(10 * math.sin(t * 2 + k * 1.7)); cx = c[1] + c[3] // 2; cy = c[2] + c[4] // 2 + bob
        sh_ = Image.new("RGBA", (sw + 60, sh + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh_).rounded_rectangle((30, 40, sw + 30, sh + 40), 36, fill=(0, 0, 0, 70))
        sh_ = sh_.filter(ImageFilter.GaussianBlur(14))
        base.alpha_composite(sh_, (cx - sw // 2 - 30, cy - sh // 2 - 30)); base.alpha_composite(ci, (cx - sw // 2, cy - sh // 2))
    enc.stdin.write(base.convert("RGB").tobytes())
enc.stdin.close(); enc.wait()
