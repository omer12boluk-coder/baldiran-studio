# Yılbaşı kapakları (17 Ara): "12 Ocak'ta Bırakacaksın". K1 yalnız takvim yaprağı, K2 Bruegel'in Bolluk Ülkesi'nde
# yere serilmiş adam + takvim yaprağı. Çıktılar ve akış önizlemesi argv[1] klasörüne (repoya girmez).
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
FD = os.path.join(HERE, '..', '..', 'theseus', 'fonts') + '/'
F = lambda n, s: ImageFont.truetype(FD + n, s)
W, H = 1280, 720
KAGIT = (242, 236, 224); KIRMIZI = (196, 38, 30); SIYAH = (28, 24, 22)

def takvim(w=430, h=560, seed=3):
    random.seed(seed)
    im = Image.new('RGBA', (w, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # kâğıt, üstte koparılmış yaprak kalıntısı (tırtıklı kenar)
    d.rectangle((0, 40, w, h + 40), fill=KAGIT + (255,))
    pts = [(0, 40)]
    for x in range(0, w + 1, 9): pts.append((x, 40 - random.randint(4, 26)))
    pts += [(w, 40)]; d.polygon(pts, fill=(232, 225, 210, 255))
    # cilt bandı
    d.rectangle((0, 40, w, 92), fill=(46, 38, 34, 255))
    for cx in (w * .3, w * .7): d.ellipse((cx - 11, 55, cx + 11, 77), fill=(150, 140, 128, 255))
    d.text((w / 2, 140), 'OCAK', font=F('Anton-Regular.ttf', 64), fill=SIYAH, anchor='mm')
    d.text((w / 2, 330), '12', font=F('Anton-Regular.ttf', 290), fill=KIRMIZI, anchor='mm')
    d.text((w / 2, 505), 'SALI', font=F('FiraSans-Bold.ttf', 50), fill=SIYAH, anchor='mm')
    d.text((w / 2, 560), '2027', font=F('FiraSans-Regular.ttf', 26), fill=(110, 100, 92), anchor='mm')
    # hafif kâğıt dokusu
    n = Image.effect_noise((w, h + 40), 18).convert('L').filter(ImageFilter.GaussianBlur(.8))
    a = im.split()[3]; rgb = Image.blend(im.convert('RGB'), Image.merge('RGB', (n, n, n)), .06); im = rgb.convert('RGBA'); im.putalpha(a)
    return im

def halka(size, seed=5, renk=(214, 34, 26)):  # elle çizilmiş kırmızı keçeli kalem halkası
    random.seed(seed); w, h = size; lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy, rx, ry = w / 2, h / 2, w * .42, h * .40
    t0 = random.uniform(0, 1); pts = []
    for i in range(140):
        t = t0 + i / 120 * 2 * math.pi  # 1.17 tur: uçlar üst üste biner
        r = 1 + .05 * math.sin(3 * t + 1) + random.uniform(-.008, .008)
        pts.append((cx + rx * r * math.cos(t), cy + ry * r * math.sin(t)))
    for i in range(len(pts) - 1):
        wd = int(14 + 5 * math.sin(i / 9)); d.line((pts[i], pts[i + 1]), fill=renk + (235,), width=wd)
        d.ellipse((pts[i][0] - wd / 2, pts[i][1] - wd / 2, pts[i][0] + wd / 2, pts[i][1] + wd / 2), fill=renk + (235,))
    return lay.rotate(-8, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(.6))

def golge_yapistir(zemin, parca, xy, aci, blur=18, opak=170):
    p = parca.rotate(aci, expand=True, resample=Image.BICUBIC)
    g = Image.new('RGBA', p.size, (0, 0, 0, 0)); g.putalpha(p.split()[3].point(lambda v: opak if v > 0 else 0))
    zemin.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)), (xy[0] + 14, xy[1] + 20))
    zemin.alpha_composite(p, xy)

def vinyet(im, guc=.75):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((-W * .25, -H * .35, W * 1.25, H * 1.35), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(160)); kara = Image.new('RGBA', (W, H), (10, 7, 5, 255))
    return Image.composite(im, Image.blend(kara, im, 1 - guc), m)

def K1():
    zemin = Image.new('RGBA', (W, H), (34, 24, 17, 255))
    n = Image.effect_noise((W, H), 30).convert('L').filter(ImageFilter.GaussianBlur(2))
    zemin = Image.blend(zemin, Image.merge('RGBA', (n, n, n, Image.new('L', (W, H), 255))), .05)
    ImageDraw.Draw(zemin)
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((280, 40, 1000, 700), fill=(255, 190, 120, 70))
    zemin.alpha_composite(gl.filter(ImageFilter.GaussianBlur(140)))
    t = takvim(); hl = halka((360, 330))
    t.alpha_composite(hl, (35, 160))
    golge_yapistir(zemin, t, (410, 60), -4)
    return vinyet(zemin, .6)

def K2():
    src = Image.open(os.path.join(HERE, '..', 'img', 'cockaigne.jpg')).convert('RGB')
    kes = src.crop((590, 360, 1280, 748)).resize((W, int(W * 405 / 720)), Image.LANCZOS)  # 720x405 -> 1280x720
    kes = kes.filter(ImageFilter.UnsharpMask(2, 60, 3)); kes = ImageEnhance.Color(kes).enhance(.95); kes = ImageEnhance.Contrast(kes).enhance(1.08)
    zemin = kes.convert('RGBA')
    t = takvim().resize((330, 461), Image.LANCZOS); hl = halka((280, 255))
    t.alpha_composite(hl, (25, 118))
    golge_yapistir(zemin, t, (870, 95), -5, blur=22, opak=200)
    return vinyet(zemin, .5)

def akis(kapaklar):  # YouTube mobil akışı gibi: tam genişlik kapak + başlık satırı
    bw = 420; bh = int(bw * 9 / 16); pad = 20; satir = 110
    sh = Image.new('RGB', (bw * len(kapaklar) + pad * (len(kapaklar) + 1), bh + satir + pad * 2), (15, 15, 15))
    d = ImageDraw.Draw(sh); ft = F('FiraSans-SemiBold.ttf', 19); fk = F('FiraSans-Regular.ttf', 15)
    for i, (ad, im, baslik) in enumerate(kapaklar):
        x = pad + i * (bw + pad); k = im.convert('RGB').resize((bw, bh), Image.LANCZOS)
        m = Image.new('L', (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), 12, fill=255); sh.paste(k, (x, pad), m)
        d.rounded_rectangle((x + bw - 52, pad + bh - 30, x + bw - 8, pad + bh - 8), 4, fill=(0, 0, 0)); d.text((x + bw - 30, pad + bh - 19), '7:02', font=fk, fill=(255, 255, 255), anchor='mm')
        d.ellipse((x, pad + bh + 14, x + 34, pad + bh + 48), fill=(60, 60, 60))
        y = pad + bh + 12
        for j, l in enumerate(baslik): d.text((x + 46, y + j * 24), l, font=ft, fill=(241, 241, 241))
        d.text((x + 46, y + len(baslik) * 24 + 4), 'Baldıran · 0 görüntüleme · 1 saat önce', font=fk, fill=(170, 170, 170))
    return sh

k1, k2 = K1(), K2()
k1.convert('RGB').save(f'{OUT}/K1.jpg', quality=93); k2.convert('RGB').save(f'{OUT}/K2.jpg', quality=93)
b = ["12 Ocak'ta Bırakacaksın | Yılbaşı", "Kararları Neden Tutmuyor?"]
akis([('K1', k1, b), ('K2', k2, b)]).save(f'{OUT}/akis.jpg', quality=90)
