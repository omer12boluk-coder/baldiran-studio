# Cioran kapağı v2 (başlıkla aynı çelişki): sıcak tonlu yakın plan + "HAYATTAN NEFRET ETTİ / 84 YIL YAŞADI".
#   python3 kapak2.py out/kapak2.jpg [kare_saniyesi]
import sys, os, subprocess, io
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus'))
from r2 import F, ANT, FIR
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import plan
W, H = 1280, 720
def kare(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', plan.SRC['li'], '-frames:v', '1', '-vf',
                        'scale=1416:1080:flags=lanczos,hqdn3d=2:2:3:3,unsharp=7:7:1.0', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGB')
t = float(sys.argv[2]) if len(sys.argv) > 2 else 2100
im = kare(t); im = im.crop((int(im.width*.04), int(im.height*.04), int(im.width*.97), int(im.height*.96)))
im = ImageEnhance.Contrast(im).enhance(1.25); im = ImageEnhance.Brightness(im).enhance(1.08)
a = np.asarray(im, np.float32) / 255; l = a.mean(2, keepdims=True)
sicak = np.concatenate([l * 1.18 + .04, l * .82, l * .62], 2)          # sıcak, kehribar-kırmızı ton
a = np.clip(a * .35 + sicak * .65, 0, 1); im = Image.fromarray((a * 255).astype(np.uint8))
fr = Image.new('RGB', (W, H), (40, 6, 8))
yuz = im.resize((int(im.width * H / im.height * 1.05), int(H * 1.05)))
fr.paste(yuz, (W - yuz.width + 90, -18))
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(W): gd.line((x, 0, x, H), fill=int(max(0, min(255, 255 * (1 - (x - 470) / 300)))))
zemin = Image.new('RGB', (W, H)); zd = ImageDraw.Draw(zemin)
for x in range(W): zd.line((x, 0, x, H), fill=(int(70 - x * .03), 8, 10))
fr = Image.composite(zemin, fr, g)
yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(1.15 - np.hypot((xx - W * .6) / W, (yy - H * .45) / H) * 1.1, .45, 1)[..., None]
fr = Image.fromarray(np.clip(np.asarray(fr, np.float32) * v, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(fr)
def yaz(xy, s, f, renk, golge=10):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 8), s, font=f, fill=(0, 0, 0, 220))
    sh = sh.filter(ImageFilter.GaussianBlur(golge)); fr.paste(sh, (0, 0), sh); ImageDraw.Draw(fr).text(xy, s, font=f, fill=renk)
# Kapakta hassas kelime yok (Ömer, 18 Ara): "İNTİHARI ÖVDÜ" -> "HAYATTAN NEFRET ETTİ". Satırlar KAPAK_SATIR ile değişir.
s1, s2 = os.environ.get('KAPAK_SATIR', 'HAYATTAN|NEFRET ETTİ').split('|')
boy = 150
while max(ImageDraw.Draw(fr).textlength(x, font=F(ANT, boy)) for x in (s1, s2)) > 600: boy -= 4
yaz((58, 120 + (150 - boy)), s1, F(ANT, boy), (244, 236, 222))
yaz((58, 285), s2, F(ANT, boy), (244, 236, 222))
d = ImageDraw.Draw(fr); d.rectangle((62, 470, 560, 478), fill=(222, 178, 92))
yaz((58, 500), '84 YIL YAŞADI', F(ANT, 96), (222, 178, 92), 6)
fr.save(sys.argv[1], quality=93); print(sys.argv[1])
