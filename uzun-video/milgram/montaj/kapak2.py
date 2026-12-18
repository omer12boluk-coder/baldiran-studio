# Milgram kapak v2: Cioran'da kabul edilen sıcak tonlu yüz düzeni. python3 kapak2.py out.jpg [saniye] [x0 y0 x1 y1]
import sys, os, subprocess, io
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus'))
from r2 import F, ANT
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import plan
W, H = 1280, 720
t = float(sys.argv[2]) if len(sys.argv) > 2 else 35 * 60 + 18
kutu = [float(x) for x in sys.argv[3:7]] if len(sys.argv) > 6 else [.30, 0, .80, .62]
b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', plan.SRC['ob'], '-frames:v', '1', '-vf', 'hqdn3d=2:2:3:3',
                    '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
im = Image.open(io.BytesIO(b)).convert('RGB'); w, h = im.size
im = im.crop((int(kutu[0] * w), int(kutu[1] * h), int(kutu[2] * w), int(kutu[3] * h)))
im = im.resize((int(im.width * H / im.height * 1.05), int(H * 1.05)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 110, 2))
im = ImageEnhance.Contrast(im).enhance(1.3); im = ImageEnhance.Brightness(im).enhance(1.06)
a = np.asarray(im, np.float32) / 255; l = a.mean(2, keepdims=True)
a = np.clip(a * .35 + np.concatenate([l * 1.18 + .04, l * .82, l * .62], 2) * .65, 0, 1)
a = np.clip(a + np.random.default_rng(1).normal(0, .025, a.shape[:2] + (1,)), 0, 1)
yuz = Image.fromarray((a * 255).astype(np.uint8))
fr = Image.new('RGB', (W, H), (40, 6, 8)); fr.paste(yuz, (W - yuz.width + 60, -18))
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(W): gd.line((x, 0, x, H), fill=int(max(0, min(255, 255 * (1 - (x - 480) / 280)))))
zemin = Image.new('RGB', (W, H)); zd = ImageDraw.Draw(zemin)
for x in range(W): zd.line((x, 0, x, H), fill=(int(70 - x * .03), 8, 10))
fr = Image.composite(zemin, fr, g)
yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(1.15 - np.hypot((xx - W * .6) / W, (yy - H * .45) / H) * 1.1, .45, 1)[..., None]
fr = Image.fromarray(np.clip(np.asarray(fr, np.float32) * v, 0, 255).astype(np.uint8))
def yaz(xy, s, f, renk, golge=10):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 8), s, font=f, fill=(0, 0, 0, 220))
    sh = sh.filter(ImageFilter.GaussianBlur(golge)); fr.paste(sh, (0, 0), sh); ImageDraw.Draw(fr).text(xy, s, font=f, fill=renk)
yaz((58, 70), 'SADECE', F(ANT, 120), (244, 236, 222))
yaz((58, 205), 'EMİR ALDI', F(ANT, 120), (244, 236, 222))
ImageDraw.Draw(fr).rectangle((62, 400, 560, 408), fill=(222, 178, 92))
yaz((58, 430), '450 VOLT', F(ANT, 150), (236, 70, 52), 6)
fr.save(sys.argv[1], quality=93); print(sys.argv[1])
