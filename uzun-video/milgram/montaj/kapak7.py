# Milgram kapak v7 (başlık: "Kötülük Yapmak İçin Kötü Olmana Gerek Yok"):
# sıradan adamın endişeli yüzü önde, beyaz önlüklü deneyci arkada izliyor; tek satır sorun: "KÖTÜ DEĞİLDİ."
#   python3 kapak7.py <experimenter.mp4>   -> out/kapak7_{A,B}.jpg + out/kapak7_hepsi.jpg
import sys, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC = sys.argv[1]
FON = '/home/user/baldiran-studio/uzun-video/theseus/fonts/'
W, H = 1280, 720
KIR = (214, 48, 40)

def kare(t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1',
                          '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(raw)).convert('RGB')

def hazirla(im):
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(.8)
    a = np.asarray(im).astype(np.float32)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    # sol-alt köşeyi yazı için karart, kenarlara hafif vinyet
    sol_alt = np.clip((1 - xs / (W * .62)), 0, 1) * np.clip((ys - H * .35) / (H * .65), 0, 1)
    vin = 1 - .35 * (((xs - W * .6) / (W * .7)) ** 2 + ((ys - H * .45) / (H * .8)) ** 2)
    a *= np.clip(vin, .45, 1)[..., None] * (1 - .78 * sol_alt ** 1.2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def yaz(im, satirlar, renkler, x=56, y_alt=H - 60, boy=150):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FON + 'Anton-Regular.ttf', boy)
    y = y_alt - len(satirlar) * int(boy * 1.08)
    for s, r in zip(satirlar, renkler):
        g = Image.new('L', im.size, 0); ImageDraw.Draw(g).text((x + 3, y + 5), s, font=f, fill=170)
        im.paste((0, 0, 0), mask=g.filter(ImageFilter.GaussianBlur(7)))
        d = ImageDraw.Draw(im); d.text((x, y), s, font=f, fill=r)
        y += int(boy * 1.08)
    return im

yuz = hazirla(kare(688.0))      # başını kaldırmış, endişeli; arkada deneyci izliyor
A = yaz(yuz.copy(), ['KÖTÜ', 'DEĞİLDİ.'], [(245, 242, 236), KIR])
B = yaz(yuz.copy(), ['KÖTÜ DEĞİLDİ.'], [(245, 242, 236)], boy=128)

for k, im in zip('AB', (A, B)):
    im.save(f'out/kapak7_{k}.jpg', quality=92)
s = Image.new('RGB', (W, H * 2 + 20), (255, 255, 255))
for i, im in enumerate((A, B)): s.paste(im, (0, i * (H + 20)))
s.save('out/kapak7_hepsi.jpg', quality=85)
print('ok')
