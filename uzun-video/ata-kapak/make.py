# "Sineklerin Tanrısı" (Ata) videosu için yeni kapak+başlık setleri (20 Ara). Görseller Ata dalındaki kurgu/gorsel'den:
# tonga_1.jpg (Pasifik adası, havadan; videoda "temsili"), golding_1.jpg (William Golding, 1983, Commons).
# Kullanım: python3 make.py <görsel klasörü> <çıktı klasörü>
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
G, OUT = sys.argv[1], sys.argv[2]
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'theseus', 'fonts') + '/'
F = lambda n, s: ImageFont.truetype(FD + n, s)
W, H = 1280, 720; KREM = (246, 240, 228); KIRMIZI = (214, 40, 34)

def kirp(im, cx, cy, gen, w=W, h=H):
    sw = im.width * gen; sh = sw * h / w; x0 = im.width * cx - sw / 2; y0 = im.height * cy - sh / 2
    return im.crop((int(x0), int(y0), int(x0 + sw), int(y0 + sh))).resize((w, h), Image.LANCZOS)
def yazi(im, xy, txt, font, fill, anchor='la', golge=10, kalin=0):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((xy[0] + 5, xy[1] + 8), txt, font=font, fill=(0, 0, 0, 200), anchor=anchor, stroke_width=kalin, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(golge))); ImageDraw.Draw(im).text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=kalin, stroke_fill=(0, 0, 0))
def karart(im, kutu, a=150, blur=80):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle(kutu, fill=(0, 0, 0, a)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))

ada = Image.open(G + '/tonga_1.jpg').convert('RGB'); gold = Image.open(G + '/golding_1.jpg').convert('RGB')

def S1():  # renkli ada + "15 AY"
    im = ImageEnhance.Color(kirp(ada, .52, .55, .92)).enhance(1.15).convert('RGBA')
    karart(im, (-100, 380, 760, 820), 170, 90)
    yazi(im, (60, 400), '6 ÇOCUK · 0 YETİŞKİN', F('FiraSans-Bold.ttf', 50), KREM)
    yazi(im, (48, 660), '15 AY', F('Anton-Regular.ttf', 230), KREM, anchor='ls')
    return im

def S2():  # Golding (gri) | ada (renk): "O YAZDI. / ONLAR YAŞADI."
    im = Image.new('RGBA', (W, H)); sol = ImageOps.grayscale(kirp(gold, .5, .36, .78, 600, H)).convert('RGB')
    sag = ImageEnhance.Color(kirp(ada, .55, .52, .80, 700, H)).enhance(1.15)
    im.paste(sol, (0, 0)); im.paste(sag, (580, 0))
    ImageDraw.Draw(im).rectangle((576, 0, 584, H), fill=KREM)
    karart(im, (-50, 470, W + 50, 820), 190, 60)
    yazi(im, (290, 610), 'O YAZDI.', F('Anton-Regular.ttf', 88), KREM, anchor='ms')
    yazi(im, (905, 610), 'ONLAR YAŞADI.', F('Anton-Regular.ttf', 88), (255, 214, 120), anchor='ms')
    return im

def S3():  # Golding yüzü büyük + kırmızı "YANILDI"
    im = Image.new('RGBA', (W, H), (12, 12, 12, 255)); im.paste(ImageOps.grayscale(kirp(gold, .5, .34, .95, 720, H)).convert('RGBA'), (-40, 0))
    im = ImageEnhance.Contrast(im).enhance(1.15)
    karart(im, (640, -100, 1400, 820), 200, 70)
    yazi(im, (1240, 120), '1965 · TONGA', F('FiraSans-Bold.ttf', 46), KREM, anchor='ra')
    yazi(im, (1240, 400), 'YANILDI', F('Anton-Regular.ttf', 190), KIRMIZI, anchor='rs')
    yazi(im, (1240, 480), '6 çocuk ona tersini gösterdi', F('FiraSans-SemiBold.ttf', 40), KREM, anchor='ra')
    return im

def akis(setler):
    bw = 420; bh = int(bw * 9 / 16); pad = 20; satir = 120
    sh = Image.new('RGB', (bw * len(setler) + pad * (len(setler) + 1), bh + satir + pad * 2), (15, 15, 15))
    d = ImageDraw.Draw(sh); ft = F('FiraSans-SemiBold.ttf', 19); fk = F('FiraSans-Regular.ttf', 15)
    for i, (im, baslik) in enumerate(setler):
        x = pad + i * (bw + pad); k = im.convert('RGB').resize((bw, bh), Image.LANCZOS)
        m = Image.new('L', (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), 12, fill=255); sh.paste(k, (x, pad), m)
        d.rounded_rectangle((x + bw - 56, pad + bh - 30, x + bw - 8, pad + bh - 8), 4, fill=(0, 0, 0)); d.text((x + bw - 32, pad + bh - 19), '10:42', font=fk, fill=(255, 255, 255), anchor='mm')
        d.ellipse((x, pad + bh + 14, x + 34, pad + bh + 48), fill=(60, 60, 60)); y = pad + bh + 12
        for j, l in enumerate(baslik): d.text((x + 46, y + j * 24), l, font=ft, fill=(241, 241, 241))
        d.text((x + 46, y + len(baslik) * 24 + 4), 'Baldıran · 1 B görüntüleme · 1 gün önce', font=fk, fill=(170, 170, 170))
    return sh

s = [(S1(), ['6 Çocuk 15 Ay Issız Adada Kaldı.', 'Sonra Ne Oldu?']),
     (S2(), ['Sineklerin Tanrısı Yanılıyordu | Issız', 'Adadaki 6 Gerçek Çocuk']),
     (S3(), ["Sineklerin Tanrısı'nın Yazarı Yanıldı |", '6 Çocuk, 15 Ay, Issız Ada'])]
for i, (im, _) in enumerate(s, 1): im.convert('RGB').save(f'{OUT}/S{i}.jpg', quality=93)
akis(s).save(f'{OUT}/akis.jpg', quality=90)
