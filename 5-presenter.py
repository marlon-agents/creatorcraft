#!/usr/bin/env python3
"""Virtual presenter: one generated portrait, mouth follows the voice, effect cards on top.
Usage: presenter.py portrait.png voice.wav out.mp4 [mouth_x mouth_y]   (mouth coords in portrait pixels)"""
import sys, math, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"; R = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
png, wav, out = sys.argv[1:4]
src = Image.open(png).convert("RGB"); s = W / src.width
src = src.resize((W, int(src.height * s)), Image.LANCZOS)
src = src.crop((0, 0, W, H)) if src.height >= H else src.resize((W, H))
mx = int(float(sys.argv[4]) * s) if len(sys.argv) > 4 else int(483 * s)
my = int(float(sys.argv[5]) * s) if len(sys.argv) > 5 else int(728 * s)
ex = [(377 * s, 550 * s), (557 * s, 531 * s)]

w = wave.open(wav); sr = w.getframerate(); n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float)
if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
dur = n / sr + 0.4; frames = int(dur * FPS); hop = sr // FPS
env = np.array([np.abs(a[i:i + hop]).mean() if i < len(a) else 0 for i in range(0, int(dur * sr), hop)])
env = np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1)
env = np.convolve(env, [0.25, 0.5, 0.25], "same")

def ease(t):
    if t <= 0: return 0
    if t >= 1: return 1
    return 1 + 2.9 * (t - 1) ** 3 + 1.9 * (t - 1) ** 2

def card(kind, w_, h_, prog, label, val):
    im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w_ - 1, h_ - 1), 36, fill=(255, 255, 255, 215), outline=(20, 70, 70, 255), width=4)
    ink = (20, 60, 60, 255)
    if kind == "stat":
        d.text((28, 22), label, font=F(R, 30), fill=ink); d.text((28, 80), val, font=F(B, 88), fill=(220, 90, 50, 255))
    else:
        d.arc((40, 36, w_ - 40, h_ - 56), -90, 270, fill=(200, 215, 215, 255), width=20)
        d.arc((40, 36, w_ - 40, h_ - 56), -90, -90 + 360 * val * prog, fill=(30, 150, 120, 255), width=20)
        d.text((w_ // 2, (h_ - 20) // 2), f"{int(val * 100 * prog)}%", font=F(B, 58), fill=ink, anchor="mm")
        d.text((w_ // 2, h_ - 24), label, font=F(R, 26), fill=ink, anchor="mm")
    return im
CARDS = [("stat", 70, 1280, 400, 250, 2.0, "passos feitos", "5 de 5", 0), ("ring", 640, 1260, 340, 290, 4.0, "objetivo", None, 0.9)]

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "warning", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
for i in range(frames):
    t = i / FPS; m = env[min(i, len(env) - 1)]
    bob = int(5 * math.sin(t * 1.7)) + int(6 * m)
    base = Image.new("RGB", (W, H), src.getpixel((5, 5))); base.paste(src, (0, bob // 2 - 3))
    d = ImageDraw.Draw(base, "RGBA"); y0 = my + bob // 2 - 3
    # mouth opening over the closed lips
    oh = int(6 + 62 * m); ow = int(62 + 10 * m)
    d.ellipse((mx - ow, y0 - oh // 2, mx + ow, y0 + oh // 2), fill=(70, 22, 30, 255))
    if oh > 24: d.rounded_rectangle((mx - ow + 14, y0 - oh // 2 + 3, mx + ow - 14, y0 - oh // 2 + 3 + min(16, oh // 3)), 6, fill=(245, 240, 235, 255))
    d.arc((mx - ow, y0 - oh // 2, mx + ow, y0 + oh // 2), 0, 360, fill=(150, 80, 85, 255), width=6)
    if (i % 100) in (0, 1, 2, 3):  # blink
        for (x, y) in ex: d.ellipse((x - 42, y - 22, x + 42, y + 22), fill=(236, 200, 178, 255)); d.line((x - 36, y + 4, x + 36, y + 4), fill=(60, 35, 30, 255), width=5)
    base = base.convert("RGBA")
    for k, (kind, x, y, cw, ch, st, lab, val, v2) in enumerate(CARDS):
        p = (t - st) / 0.6
        if p <= 0: continue
        sc = ease(p); ci = card(kind, cw, ch, min(1, (t - st) / 1.2), lab, val if val else None) if kind == "stat" else card(kind, cw, ch, min(1, (t - st) / 1.2), lab, v2)
        sw, sh = max(1, int(cw * sc)), max(1, int(ch * sc)); ci = ci.resize((sw, sh), Image.LANCZOS)
        cx = x + cw // 2; cy = y + ch // 2 + int(8 * math.sin(t * 2 + k * 1.7))
        base.alpha_composite(ci, (cx - sw // 2, cy - sh // 2))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((300, 1750, 780, 1810), 30, fill=(20, 60, 60, 230)); d.text((540, 1780), "personagem de IA", font=F(R, 30), fill="white", anchor="mm")
    enc.stdin.write(base.convert("RGB").tobytes())
enc.stdin.close(); enc.wait()
