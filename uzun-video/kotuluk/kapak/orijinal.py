# Kötülük kapağı: iblis minyatürü ASLINA DOKUNMADAN (Ömer, 18 Ara: "orijinalini kullanalım").
# Renk, parşömen, çizgi olduğu gibi; sadece kırpılır, yerleştirilir ve yanına yazı gelir.
# Kaynak: Seyyid Muhammed es-Suûdî, Matâliü's-Saâde (1582), kamu malı. Elimizdeki kopya 478x642 (filigran altta sağda, kadraj dışında).
# Çalıştırma: python3 orijinal.py <kaynak.png> <çıkış klasörü>
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/'
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts') + '/'
W, H = 1280, 720
src = Image.open(SRC).convert('RGB')
# sağ üst köşedeki komşu figür parçası (iblisin parçası değil): yanındaki boş parşömenle kapatılır
yama = src.crop((370, 0, 430, 60)); src.paste(yama, (430, 0)); src.paste(yama.crop((0, 0, 18, 60)), (460, 0))
src = src.crop((14, 0, 462, 585))   # sol çerçeve çizgisi ve filigran dışarıda

def zemin(c0=(10, 2, 3), c1=(110, 10, 14), cx=.30):
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W * cx) / (W * .55)) ** 2 + ((yy - H * .5) / (H * .75)) ** 2)
    t = np.clip(1 - d, 0, 1)[..., None] ** 1.4
    return Image.fromarray((np.array(c0) * (1 - t) + np.array(c1) * t).astype('uint8')).convert('RGBA')

def resim(im, box, x, yumusak=90):
    # kırpılan minyatürü yüksekliğe sığdır, sağa koy; sol kenarı karanlığa yumuşakça erisin
    r = src.crop(box); s = H / r.height; r = r.resize((int(r.width * s), H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5, 50, 2))
    a = Image.new('L', r.size, 255); d = ImageDraw.Draw(a)
    for i in range(yumusak): d.line((i, 0, i, H), fill=int(255 * (i / yumusak) ** 1.5))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(r, (x, 0)); al = Image.new('L', (W, H), 0); al.paste(a, (x, 0)); lay.putalpha(al)
    im.alpha_composite(lay)

def yazi(im, satirlar, x, y0, size, renk, aralik=1.0, track=6, genislik=None):
    f = ImageFont.truetype(FD + 'Cardo-Bold.ttf', size)
    if genislik:  # en uzun satır verilen genişliğe sığsın
        en = max(sum(f.getlength(c) for c in t) + track * (len(t) - 1) for t in satirlar)
        size = int(size * min(1, genislik / en)); f = ImageFont.truetype(FD + 'Cardo-Bold.ttf', size)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(satirlar):
        y = y0 + i * size * aralik; xx = x
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        for c in t: sd.text((xx + 4, y + 6), c, font=f, fill=(0, 0, 0, 220), anchor='ls'); xx += f.getlength(c) + track
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); xx = x
        for c in t: d.text((xx, y), c, font=f, fill=renk, anchor='ls'); xx += f.getlength(c) + track

def kaydet(im, ad): im.convert('RGB').save(OUT + ad + '.jpg', quality=93)

RED = (205, 28, 32)
def kapak(ad, box, satirlar, y0, aralik=1.0):
    im = zemin(); r = src.crop(box); w = int(r.width * H / r.height); x = W - w
    resim(im, box, x, yumusak=60)
    yazi(im, satirlar, 48, y0, 300, RED, aralik=aralik, genislik=x - 48 - 30)
    kaydet(im, ad)
kapak('O1', (0, 0, 448, 585), ['KÖTÜ'], 420)            # bütün figür
kapak('O2', (30, 0, 448, 440), ['KÖTÜ'], 420)           # baştan bele
kapak('O3', (30, 0, 448, 440), ['KÖTÜ', 'MÜ?'], 330, 1.25)
