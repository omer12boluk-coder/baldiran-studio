# Cioran kapak v5: kitaplar arasında elini çenesine dayamış portre (walter1991 kaynağındaki fotoğraf) + tek büyük serif söz.
#   python3 kapak5.py   -> out/kapak5_A.jpg (ANLAMSIZ), out/kapak5_B.jpg (HİÇ BİR ŞEY), out/kapak5_hepsi.jpg
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus'))
from r2 import F
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
KOK = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720
CARB = 'Cardo-Bold.ttf'
KREM = (244, 236, 222)

def golgeli(fr, xy, s, f, renk, golge=14):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 6), s, font=f, fill=(0, 0, 0, 240))
    sh = sh.filter(ImageFilter.GaussianBlur(golge)); fr.paste(sh, (0, 0), sh); ImageDraw.Draw(fr).text(xy, s, font=f, fill=renk)

def sigdir(metin, boy, genislik):
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    while d.textlength(metin, font=F(CARB, boy)) > genislik: boy -= 4
    return F(CARB, boy)

def zemin():
    im = Image.open(os.path.join(KOK, 'img', 'cioran-portre.png')).convert('L')
    im = ImageEnhance.Contrast(im).enhance(1.25)
    z = 1.32; im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
    # yüz (kaynakta x≈570, y≈230) kapakta x≈900'e gelsin
    x0 = round(570 * z - 950); y0 = round(230 * z - 250)
    fr = Image.new('L', (W, H), 0); fr.paste(im, (-x0, -y0))
    a = np.asarray(fr, np.float32) / 255
    xx = np.arange(W)[None, :]; yy = np.arange(H)[:, None]
    m = 1 - .97 * np.clip((700 - xx) / 500, 0, 1)                              # sol tarafı karart
    v = np.clip(1.15 - np.hypot((xx - 950) / W, (yy - 300) / H) * 1.1, .4, 1)  # yüzün çevresine ışık
    a = a * m * v + np.random.default_rng(3).normal(0, .02, a.shape)
    a = np.clip(a, 0, 1)
    rgb = np.stack([a * 1.0, a * .96, a * .9], -1)                            # hafif sıcak siyah-beyaz
    return Image.fromarray((rgb * 255).astype(np.uint8))

for k, satirlar in [('A', ['ANLAMSIZ']), ('B', ['HER ŞEY', 'BOŞUNA'])]:
    fr = zemin()
    if len(satirlar) == 1:
        f = sigdir(satirlar[0], 240, 640)
        bb = ImageDraw.Draw(fr).textbbox((0, 0), satirlar[0], font=f)
        golgeli(fr, (50, (H - (bb[3] - bb[1])) // 2 - bb[1]), satirlar[0], f, KREM)
    else:
        y = 200
        for s in satirlar:
            f = sigdir(s, 200, 540); golgeli(fr, (50, y), s, f, KREM); y += 170
    fr.save(os.path.join(KOK, 'out', f'kapak5_{k}.jpg'), quality=94)

ims = [Image.open(os.path.join(KOK, 'out', f'kapak5_{k}.jpg')) for k in 'AB']
s = Image.new('RGB', (W, H * 2 + 20), (255, 255, 255))
for i, im in enumerate(ims): s.paste(im, (0, i * (H + 20)))
s.save(os.path.join(KOK, 'out', 'kapak5_hepsi.jpg'), quality=88); print('tamam')
