#!/usr/bin/env python3
"""creatorcraft batch 1: six effects over the virtual presenter, one video, side panel "NESTE VIDEO".
Usage: batch1.py portrait.png voice.wav out.mp4
Effects (equal time each): orbit ring, post wall, comment drop, voice note, impact frame, press front."""
import sys, math, wave, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"; R = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
png, wav, out = sys.argv[1:4]
SHIFT = 150
src0 = Image.open(png).convert("RGB"); s = W / src0.width
src0 = src0.resize((W, int(src0.height * s)), Image.LANCZOS)
src0 = src0.crop((0, 0, W, H)) if src0.height >= H else src0.resize((W, H))
bgc = src0.getpixel((5, 5))
src = Image.new("RGB", (W, H), bgc); src.paste(src0, (SHIFT, 0))
arr = np.asarray(src).astype(int)
mask = Image.fromarray(np.clip((np.abs(arr - np.array(bgc)).sum(2) - 18) * 12, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
mx, my = int(483 * s) + SHIFT, int(728 * s)
ex = [(int(377 * s) + SHIFT, int(550 * s)), (int(557 * s) + SHIFT, int(531 * s))]
CX = W // 2 + SHIFT // 2 + 20

w = wave.open(wav); sr = w.getframerate(); n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float)
if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
dur = n / sr + 0.4; frames = int(dur * FPS); hop = sr // FPS
env = np.array([np.abs(a[i:i + hop]).mean() if i < len(a) else 0 for i in range(0, int(dur * sr), hop)])
env = np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1); env = np.convolve(env, [0.25, 0.5, 0.25], "same")

TEAL, ORG, CREAM = (20, 70, 70, 255), (220, 90, 50, 255), (250, 244, 232, 255)
NAMES = ["Anel de órbita", "Parede de posts", "Comentários caindo", "Nota de voz", "Quadro de impacto", "Texto na frente"]
SEG = dur / len(NAMES)

def back_out(t):  # out-back spring
    t = min(max(t, 0), 1)
    return 1 + 2.9 * (t - 1) ** 3 + 1.9 * (t - 1) ** 2

def paste_c(canvas, im, x, y, sc=1.0, alpha=1.0, shadow=True):
    sw, sh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
    r = im.resize((sw, sh), Image.LANCZOS)
    if alpha < 1: r.putalpha(r.getchannel("A").point(lambda v: int(v * alpha)))
    if shadow:
        sh_ = Image.new("RGBA", (sw + 60, sh + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh_).rounded_rectangle((30, 40, sw + 30, sh + 40), 26, fill=(0, 0, 0, int(55 * alpha)))
        canvas.alpha_composite(sh_.filter(ImageFilter.GaussianBlur(12)), (int(x - sw / 2 - 30), int(y - sh / 2 - 30)))
    canvas.alpha_composite(r, (int(x - sw / 2), int(y - sh / 2)))

def card(wd, ht, fill=(255, 255, 255, 240)):
    im = Image.new("RGBA", (wd, ht), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, wd - 1, ht - 1), 28, fill=fill, outline=TEAL, width=4)
    return im

def mini(kind):
    if kind == "phone":
        im = Image.new("RGBA", (190, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 189, 329), 30, fill=(25, 30, 35, 255), outline="white", width=5); d.rounded_rectangle((14, 20, 175, 310), 20, fill=CREAM)
        d.text((95, 60), "IA", font=F(B, 56), fill=ORG, anchor="mm")
        for k in range(4): d.rounded_rectangle((28, 110 + k * 44, 160 - k * 18, 130 + k * 44), 8, fill=(20, 70, 70, 200))
        return im
    im = card(260, 200); d = ImageDraw.Draw(im)
    if kind == "stat": d.text((24, 22), "agentes", font=F(R, 28), fill=TEAL); d.text((24, 70), "36x", font=F(B, 84), fill=ORG)
    elif kind == "bar":
        for k in range(6): hh = 30 + 18 * k; d.rounded_rectangle((26 + k * 36, 175 - hh, 54 + k * 36, 175), 6, fill=ORG)
        d.text((24, 16), "alcance", font=F(R, 26), fill=TEAL)
    else: d.arc((60, 24, 200, 164), -90, 200, fill=(30, 150, 120, 255), width=18); d.text((130, 94), "4K", font=F(B, 48), fill=TEAL, anchor="mm")
    return im

ORB = [mini(k) for k in ["phone", "stat", "bar", "ring", "phone", "stat"]]
POST_COLORS = [(220, 90, 50), (30, 150, 120), (60, 90, 170), (230, 170, 50), (150, 70, 140), (20, 70, 70)]
def post(k):
    im = card(210, 260, CREAM); d = ImageDraw.Draw(im); c = POST_COLORS[k % 6] + (255,)
    d.ellipse((16, 16, 52, 52), fill=c); d.rounded_rectangle((64, 22, 160, 34), 6, fill=(20, 70, 70, 150)); d.rounded_rectangle((64, 40, 120, 48), 4, fill=(20, 70, 70, 90))
    d.rounded_rectangle((16, 70, 194, 190), 14, fill=c)
    d.rounded_rectangle((16, 205, 150, 217), 6, fill=(20, 70, 70, 140)); d.rounded_rectangle((16, 227, 100, 235), 4, fill=(20, 70, 70, 90)); return im
POSTS = [post(k) for k in range(9)]
COMMENTS = [("Marina", "Isso é demais!"), ("Rafa", "Como faz isso?"), ("Dani", "Salvei pra depois"), ("Léo", "Quero a skill")]
def comment(k):
    nm, tx = COMMENTS[k]; im = card(500, 110); d = ImageDraw.Draw(im)
    d.ellipse((18, 24, 74, 80), fill=POST_COLORS[k] + (255,)); d.text((46, 52), nm[0], font=F(B, 30), fill="white", anchor="mm")
    d.text((92, 30), nm, font=F(B, 28), fill=TEAL); d.text((92, 66), tx, font=F(R, 30), fill=(40, 40, 40, 255)); return im
COMS = [comment(k) for k in range(4)]
random.seed(4); WAVE = [0.25 + 0.75 * random.random() for _ in range(34)]
def voicecard(prog):
    im = card(700, 150, (255, 255, 255, 245)); d = ImageDraw.Draw(im)
    d.ellipse((24, 35, 104, 115), fill=ORG); d.polygon([(52, 50), (52, 100), (86, 75)], fill="white")
    for j, v in enumerate(WAVE):
        hh = int(14 + 70 * v); on = j / len(WAVE) <= prog
        d.rounded_rectangle((130 + j * 15, 75 - hh // 2, 140 + j * 15, 75 + hh // 2), 4, fill=ORG if on else (200, 210, 210, 255))
    d.text((640, 135), f"0:{int(prog * 14):02d}", font=F(R, 22), fill=TEAL, anchor="mm"); return im

def panel(cur, tl):
    im = Image.new("RGBA", (330, 80 + 62 * len(NAMES)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 329, im.height - 1), 24, fill=(20, 60, 60, 235))
    d.text((24, 22), "NESTE VÍDEO", font=F(B, 28), fill=(255, 190, 150, 255))
    for k, nm in enumerate(NAMES):
        y = 84 + 62 * k; on = k == cur
        if on: d.rounded_rectangle((10, y - 8, 320, y + 44), 14, fill=(70, 120, 120, 255))
        d.text((24, y + 18), f"{k + 1:02d}", font=F(B, 22), fill=ORG if on else (160, 190, 190, 255), anchor="lm")
        d.text((70, y + 18), nm, font=F(B if on else R, 25), fill="white" if on else (190, 210, 210, 255), anchor="lm")
    return im

def impact(canvas, tl):
    pass

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "warning", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
for i in range(frames):
    t = i / FPS; m = env[min(i, len(env) - 1)]
    seg = min(int(t / SEG), len(NAMES) - 1); tl = t - seg * SEG; rel = tl / SEG
    person = src.copy(); d = ImageDraw.Draw(person, "RGBA"); y0 = my
    oh = int(6 + 62 * m); ow = int(62 + 10 * m)
    d.ellipse((mx - ow, y0 - oh // 2, mx + ow, y0 + oh // 2), fill=(70, 22, 30, 255))
    if oh > 24: d.rounded_rectangle((mx - ow + 14, y0 - oh // 2 + 3, mx + ow - 14, y0 - oh // 2 + 3 + min(16, oh // 3)), 6, fill=(245, 240, 235, 255))
    if (i % 100) in (0, 1, 2, 3):
        for (x, y) in ex: d.ellipse((x - 42, y - 22, x + 42, y + 22), fill=(236, 200, 178, 255)); d.line((x - 36, y + 4, x + 36, y + 4), fill=(60, 35, 30, 255), width=5)
    person = person.convert("RGBA"); person.putalpha(mask)
    canvas = Image.new("RGBA", (W, H), bgc + (255,)); front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    flash = 0
    if seg == 0:  # orbit ring
        items = []
        for k, im in enumerate(ORB):
            ent = back_out((tl - 0.1 - k * 0.2) / 0.6)
            if ent <= 0: continue
            ang = tl * 0.9 + k * 2 * math.pi / len(ORB); z = math.sin(ang)
            items.append((z, im, (0.78 + 0.32 * (z + 1) / 2) * ent, CX + 400 * math.cos(ang), 1000 + 150 * z))
        for z, im, sc, x, y in sorted(items, key=lambda r: r[0]):
            paste_c(canvas if z < 0 else front, im, x, y, sc, 0.85 if z < 0 else 1)
    elif seg == 1:  # post wall (behind)
        for k, im in enumerate(POSTS):
            r_, c_ = divmod(k, 3); ent = back_out((tl - 0.1 - k * 0.12) / 0.55)
            if ent <= 0: continue
            paste_c(canvas, im, CX - 270 + c_ * 270, 520 + r_ * 330 + 8 * math.sin(tl * 2 + k), 1.0 * ent * 1.15, 0.95)
    elif seg == 2:  # comment drop (front, bounce)
        rest = [1250, 1370, 1490, 1610]
        for k, im in enumerate(COMS):
            t0 = 0.2 + k * 0.7; u = tl - t0
            if u < 0: continue
            y = rest[k] - max(0, (1 - min(u / 0.55, 1)) ** 2) * 900 + (-abs(math.sin(max(u - 0.55, 0) * 9)) * 28 * math.exp(-max(u - 0.55, 0) * 4) if u > 0.55 else 0)
            paste_c(front, im, CX + (-20 if k % 2 else 20), y, 1.0)
    elif seg == 3:  # voice note
        ent = back_out(tl / 0.6)
        paste_c(front, voicecard(min(1, max(0, (tl - 0.5) / (SEG - 0.8)))), CX, 1400, ent)
    elif seg == 4:  # impact frame
        hit = 0.9
        if abs(tl - hit) < 0.13: flash = 1
        if tl > hit:
            q = tl - hit; shake = int(14 * math.exp(-q * 5) * math.sin(q * 60))
            txt = Image.new("RGBA", (900, 260), (0, 0, 0, 0)); ImageDraw.Draw(txt).text((450, 130), "IMPACTO", font=F(B, 170), fill=ORG, anchor="mm", stroke_width=8, stroke_fill=TEAL)
            paste_c(front, txt, CX + shake, 1420, 1 + 0.5 * math.exp(-q * 7), shadow=False)
    else:  # press front: huge text pressed in
        q = back_out(tl / 0.5); sc = 1 + (1 - min(tl / 0.35, 1)) * 1.6
        txt = Image.new("RGBA", (1000, 300), (0, 0, 0, 0)); ImageDraw.Draw(txt).text((500, 150), "AGENTE", font=F(B, 210), fill=ORG, anchor="mm", stroke_width=10, stroke_fill=TEAL)
        paste_c(front, txt, CX, 1380, sc, min(1, tl / 0.2), shadow=False)
    canvas.alpha_composite(person); canvas.alpha_composite(front)
    if flash:
        inv = ImageOps.invert(canvas.convert("RGB")).convert("RGBA"); canvas = inv
        dd = ImageDraw.Draw(canvas)
        for a_ in range(0, 360, 12): dd.line((CX, 780, CX + 1400 * math.cos(math.radians(a_)), 780 + 1400 * math.sin(math.radians(a_))), fill=(255, 255, 255, 255), width=4)
    d = ImageDraw.Draw(canvas)
    canvas.alpha_composite(panel(seg, tl), (24, 90))
    d.rounded_rectangle((300, 1800, 780, 1860), 30, fill=(20, 60, 60, 230)); d.text((540, 1830), "personagem de IA", font=F(R, 30), fill="white", anchor="mm")
    enc.stdin.write(canvas.convert("RGB").tobytes())
enc.stdin.close(); enc.wait()
