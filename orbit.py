#!/usr/bin/env python3
"""/orbita : cards and mini screens orbit the presenter, passing behind and in front.
Needs a portrait on a flat background (the person mask is the difference from the corner color).
Usage: orbit.py portrait.png voice.wav out.mp4"""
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
bgc = src.getpixel((5, 5))
arr = np.asarray(src).astype(int)
diff = np.abs(arr - np.array(bgc)).sum(2)
mask = Image.fromarray((np.clip((diff - 18) * 12, 0, 255)).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
mx, my = int(483 * s), int(728 * s)
ex = [(377 * s, 550 * s), (557 * s, 531 * s)]

w = wave.open(wav); sr = w.getframerate(); n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float)
if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
dur = n / sr + 0.4; frames = int(dur * FPS); hop = sr // FPS
env = np.array([np.abs(a[i:i + hop]).mean() if i < len(a) else 0 for i in range(0, int(dur * sr), hop)])
env = np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1); env = np.convolve(env, [0.25, 0.5, 0.25], "same")

TEAL, ORG = (20, 70, 70, 255), (220, 90, 50, 255)
def mk(kind):
    if kind == "phone":
        im = Image.new("RGBA", (190, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 189, 329), 30, fill=(25, 30, 35, 255), outline=(255, 255, 255, 255), width=5)
        d.rounded_rectangle((14, 20, 175, 310), 20, fill=(250, 244, 232, 255))
        d.text((95, 60), "IA", font=F(B, 56), fill=ORG, anchor="mm")
        for k in range(4): d.rounded_rectangle((28, 110 + k * 44, 160 - k * 18, 130 + k * 44), 8, fill=(20, 70, 70, 200))
        return im
    im = Image.new("RGBA", (260, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 259, 199), 34, fill=(255, 255, 255, 235), outline=TEAL, width=4)
    if kind == "stat": d.text((24, 22), "agentes", font=F(R, 28), fill=TEAL); d.text((24, 70), "36x", font=F(B, 84), fill=ORG)
    elif kind == "bar":
        for k in range(6): hh = 30 + 18 * k; d.rounded_rectangle((26 + k * 36, 175 - hh, 54 + k * 36, 175), 6, fill=ORG)
        d.text((24, 16), "alcance", font=F(R, 26), fill=TEAL)
    else:
        d.arc((60, 24, 200, 164), -90, 200, fill=(30, 150, 120, 255), width=18); d.text((130, 94), "4K", font=F(B, 48), fill=TEAL, anchor="mm")
    return im
KINDS = ["phone", "stat", "bar", "ring", "phone", "stat"]
base_imgs = [mk(k) for k in KINDS]
CX, CY, RX, RY = 540, 1000, 440, 150

def shadow(im, sc):
    sh = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 40, im.width + 30, im.height + 40), 30, fill=(0, 0, 0, 55))
    return sh.filter(ImageFilter.GaussianBlur(12))

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "warning", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
for i in range(frames):
    t = i / FPS; m = env[min(i, len(env) - 1)]
    person = src.copy(); d = ImageDraw.Draw(person, "RGBA"); y0 = my
    oh = int(6 + 62 * m); ow = int(62 + 10 * m)
    d.ellipse((mx - ow, y0 - oh // 2, mx + ow, y0 + oh // 2), fill=(70, 22, 30, 255))
    if oh > 24: d.rounded_rectangle((mx - ow + 14, y0 - oh // 2 + 3, mx + ow - 14, y0 - oh // 2 + 3 + min(16, oh // 3)), 6, fill=(245, 240, 235, 255))
    if (i % 100) in (0, 1, 2, 3):
        for (x, y) in ex: d.ellipse((x - 42, y - 22, x + 42, y + 22), fill=(236, 200, 178, 255)); d.line((x - 36, y + 4, x + 36, y + 4), fill=(60, 35, 30, 255), width=5)
    person = person.convert("RGBA"); person.putalpha(mask)
    items = []
    for k, im in enumerate(base_imgs):
        ent = (t - 0.3 - k * 0.25) / 0.7
        if ent <= 0: continue
        ang = t * 0.8 + k * 2 * math.pi / len(base_imgs)
        z = math.sin(ang)  # >0 = in front
        e = 1 + 2.9 * (min(ent, 1) - 1) ** 3 + 1.9 * (min(ent, 1) - 1) ** 2
        sc = (0.78 + 0.32 * (z + 1) / 2) * e
        x = CX + RX * math.cos(ang); y = CY + RY * z + 20 * math.sin(t * 2 + k)
        items.append((z, k, im, sc, x, y))
    canvas = Image.new("RGBA", (W, H), bgc + (255,))
    def draw(sel):
        for z, k, im, sc, x, y in sorted(sel, key=lambda r: r[0]):
            sw, sh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
            r = im.resize((sw, sh), Image.LANCZOS)
            if z < 0: r = Image.blend(Image.new("RGBA", r.size, bgc + (0,)), r, 1) ; r.putalpha(r.getchannel("A").point(lambda v: int(v * 0.85)))
            canvas.alpha_composite(shadow(r, sc), (int(x - sw / 2 - 30), int(y - sh / 2 - 30)))
            canvas.alpha_composite(r, (int(x - sw / 2), int(y - sh / 2)))
    draw([r for r in items if r[0] < 0]); canvas.alpha_composite(person); draw([r for r in items if r[0] >= 0])
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((300, 1790, 780, 1850), 30, fill=(20, 60, 60, 230)); d.text((540, 1820), "personagem de IA", font=F(R, 30), fill="white", anchor="mm")
    enc.stdin.write(canvas.convert("RGB").tobytes())
enc.stdin.close(); enc.wait()
