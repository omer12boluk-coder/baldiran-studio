# Çin Odası kapakları, 16. tur (13 Ara gece). Ömer T1'i seçti ama: "mesajlar çok blurlanmış gibi okunmuyor" ve
# "ortadaki sarı çizgide bir yanlışlık var". Düzeltme: altın çizgi yok; tablo sağa yumuşak karanlıkla karışıyor.
# Telefon gövdesi ve zemin dokulu/yumuşak, ama yazılar ve balonlar keskin, büyük, yüksek kontrastlı (doku yazının üstüne binmez).
# Ömer sonra "S1'e dönelim, oradaki kadın telefon tutuyor gibi" dedi: tablo Vermeer, Mektup Okuyan Mavili Kadın.
# Yanaktaki koyu leke tablonun kendi kurdelesi (Rijksmuseum taramasında da var); küçük kapakta leke gibi okunduğu için
# kaynak/vermeer_mavi_rotus.jpg'de OpenCV inpaint ile yumuşatıldı (orijinal dokunulmadı).
# U1 tablo yumuşakça kararıp telefona geçer; U2 tablo daha geniş, telefon tablonun karanlık kısmının üstüne biner.
# Aşağısı 15. turun notları:
# Çin Odası kapakları, 15. tur (13 Ara gece). Ömer S3'ü (La Tour) beğendi, "çizilen telefon tarafında bir olmamışlık var" dedi.
# Sol taraf, düzen, altın çizgi ve başlık aynı; sağ taraf tabloya uydurulur:
# T1 aynı telefon ama sıcak koyu zemin, tuval dokusu, mum gibi yumuşak ekran ışığı, krem/gri balonlar, hafif yumuşaklık.
# T2 telefon çerçevesi yok: üç mesaj karanlıkta mum ışığı gibi parlayan balonlar, üstte küçük "Yapay Zekâ".
# Aşağısı 14. turun notları:
# Çin Odası kapakları, 14. tur (13 Ara gece). Ömer R1-R3 için "mantık iyi ama renkler ve Sokrates büstü olmamış" dedi,
# Theseus kapağı (B: iki yarım, ortada ince altın çizgi, altta soru) düzenini denememizi onayladı ("Dene bakalım").
# Sol yarı: kamu malı yağlı boya bir yüz, kendi renkleriyle (renk filtresi yok). Sağ yarı: gece 02:00, "Yapay Zekâ" sohbeti.
# Altta aralıklı Cardo "ANLIYOR MU, ROL MÜ YAPIYOR?", üstünde küçük altın "YAPAY ZEKÂ".
# S1 Vermeer, Mektup Okuyan Mavili Kadın (~1663); S2 Vermeer, Dantel Ören Kız (~1670); S3 Georges de La Tour, Kandilli Magdalena (~1640).
# Tablolar kapak/kaynak/ içinde (Commons'ta "Public domain"); repoya konmaz.
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1]; K = OUT + '/kaynak/'
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts') + '/'
W, H = 1280, 720
GOLD = (222, 178, 92); CREAM = (239, 230, 212); BG = (8, 10, 18)
F = lambda s, n='Cardo-Regular.ttf': ImageFont.truetype(FD + n, s)

def aralikli(d, xy, txt, size, fill, track, anchor='l'):
    f = F(size); w = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
    x = xy[0] - (w / 2 if anchor == 'm' else 0)
    for c in txt: d.text((x, xy[1]), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c) + track
def golgeli(im, xy, txt, size, fill, track):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); aralikli(ImageDraw.Draw(sh), (xy[0] + 3, xy[1] + 5), txt, size, (0, 0, 0, 230), track, 'm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7))); aralikli(ImageDraw.Draw(im), xy, txt, size, fill, track, 'm')
def kes(path, cx, cy, gen, w=W // 2, h=H):  # kaynakta merkez (oran) ve genişlik (oran) ile kırp
    im = Image.open(path).convert('RGB'); sw = im.width * gen; sh = sw * h / w
    x0 = im.width * cx - sw / 2; y0 = im.height * cy - sh / 2
    return im.crop((int(x0), int(y0), int(x0 + sw), int(y0 + sh))).resize((w, h), Image.LANCZOS)
def dikey(a0, a1, bas, son):
    g = Image.new('L', (W, H), a0); d = ImageDraw.Draw(g)
    for y in range(bas, H): d.line((0, y, W, y), fill=int(a0 + (a1 - a0) * min(1, (y - bas) / (son - bas))))
    return g

def telefon(lay, px, py, s):
    t = ImageDraw.Draw(lay); pw, ph = int(380 * s), int(780 * s)
    t.rounded_rectangle((px, py, px + pw, py + ph), radius=int(54 * s), fill=(24, 24, 28, 255), outline=(70, 70, 78, 255), width=3)
    t.rounded_rectangle((px + 12 * s, py + 12 * s, px + pw - 12 * s, py + ph), radius=int(44 * s), fill=(12, 12, 15, 255))
    fs = F(int(22 * s), 'FiraSans-SemiBold.ttf'); fb = F(int(29 * s), 'FiraSans-Regular.ttf'); fn = F(int(24 * s), 'FiraSans-SemiBold.ttf')
    t.text((px + 46 * s, py + 52 * s), '02:00', font=fs, fill=(235, 235, 240), anchor='ls')
    t.rounded_rectangle((px + pw / 2 - 50 * s, py + 26 * s, px + pw / 2 + 50 * s, py + 54 * s), radius=int(14 * s), fill=(0, 0, 0))
    cy = py + 108 * s
    t.ellipse((px + pw / 2 - 24 * s, cy - 24 * s, px + pw / 2 + 24 * s, cy + 24 * s), fill=(150, 150, 160))
    t.text((px + pw / 2, cy + 50 * s), 'Yapay Zekâ', font=fn, fill=(235, 235, 240), anchor='mm')
    t.line((px + 24 * s, cy + 78 * s, px + pw - 24 * s, cy + 78 * s), fill=(40, 40, 46), width=1)
    y = cy + 104 * s
    for txt, sag in [('Uyuyamıyorum.', True), ('Kimse beni\nanlamıyor.', True), (None, None), ('Seni çok iyi\nanlıyorum.', False)]:
        if txt is None: y += 22 * s; continue
        lines = txt.split('\n'); lw = max(fb.getlength(l) for l in lines); bw, bh = lw + 40 * s, 38 * s * len(lines) + 24 * s
        x0 = px + pw - 28 * s - bw if sag else px + 28 * s
        t.rounded_rectangle((x0, y, x0 + bw, y + bh), radius=int(22 * s), fill=(10, 132, 255) if sag else (48, 48, 54))
        for i, l in enumerate(lines): t.text((x0 + 20 * s, y + 13 * s + 38 * s * i), l, font=fb, fill=(255, 255, 255))
        y += bh + 14 * s


import random
SICAK_BG = (20, 14, 9)
def tuval(w, h, seed=7):  # tuval dokusu + ince çatlaklar, tablonun gölgelerine uygun
    random.seed(seed)
    n = Image.effect_noise((w, h), 40).convert('L')
    yat = n.resize((w, h // 3)).resize((w, h)); dik = n.resize((w // 3, h)).resize((w, h))
    doku = Image.blend(yat, dik, .5).filter(ImageFilter.GaussianBlur(.6))
    c = Image.new('L', (w, h), 0); d = ImageDraw.Draw(c)
    for _ in range(260):
        x, y = random.randint(0, w), random.randint(0, h); 
        for _ in range(random.randint(3, 8)):
            nx, ny = x + random.randint(-40, 40), y + random.randint(-40, 40); d.line((x, y, nx, ny), fill=random.randint(30, 70), width=1); x, y = nx, ny
    return doku, c.filter(ImageFilter.GaussianBlur(.5))
def dokula(im, x0):  # sağ yarıya tuval dokusu
    w = W - x0; doku, cat = tuval(w, H)
    parca = im.crop((x0, 0, W, H)).convert('RGB')
    a = Image.blend(parca, Image.merge('RGB', (doku, doku, doku)), .10)
    a = Image.composite(Image.new('RGB', (w, H), (0, 0, 0)), a, cat.point(lambda v: v // 2))
    im.paste(a.convert('RGBA'), (x0, 0))

def telefon2(govde, yazi, px, py, s):  # gövde ayrı katman (yumuşatılır), balon ve yazılar ayrı katman (keskin)
    t = ImageDraw.Draw(govde); y2 = ImageDraw.Draw(yazi); pw, ph = int(380 * s), int(780 * s)
    t.rounded_rectangle((px, py, px + pw, py + ph), radius=int(54 * s), fill=(30, 22, 15, 255), outline=(92, 72, 48, 255), width=3)
    t.rounded_rectangle((px + 12 * s, py + 12 * s, px + pw - 12 * s, py + ph), radius=int(44 * s), fill=(38, 29, 20, 255))
    t.rounded_rectangle((px + pw / 2 - 50 * s, py + 26 * s, px + pw / 2 + 50 * s, py + 54 * s), radius=int(14 * s), fill=(14, 10, 7))
    fs = F(int(24 * s), 'FiraSans-SemiBold.ttf'); fb = F(int(36 * s), 'FiraSans-Medium.ttf') if os.path.exists(FD + 'FiraSans-Medium.ttf') else F(int(36 * s), 'FiraSans-SemiBold.ttf')
    fn = F(int(27 * s), 'FiraSans-SemiBold.ttf')
    y2.text((px + 46 * s, py + 54 * s), '02:00', font=fs, fill=(236, 222, 196), anchor='ls')
    cy = py + 112 * s
    y2.ellipse((px + pw / 2 - 25 * s, cy - 25 * s, px + pw / 2 + 25 * s, cy + 25 * s), fill=(168, 144, 106))
    y2.text((px + pw / 2, cy + 52 * s), 'Yapay Zekâ', font=fn, fill=(242, 230, 206), anchor='mm')
    t.line((px + 24 * s, cy + 82 * s, px + pw - 24 * s, cy + 82 * s), fill=(70, 56, 38), width=1)
    y = cy + 106 * s
    for txt, sag in MESAJ:
        if txt is None: y += 20 * s; continue
        lines = txt.split('\n'); lw = max(fb.getlength(l) for l in lines); lh = 44 * s; bw, bh = lw + 44 * s, lh * len(lines) + 26 * s
        x0 = px + pw - 24 * s - bw if sag else px + 24 * s
        y2.rounded_rectangle((x0, y, x0 + bw, y + bh), radius=int(24 * s), fill=(232, 214, 178) if sag else (96, 80, 60))
        for i, l in enumerate(lines): y2.text((x0 + 22 * s, y + 13 * s + lh * i), l, font=fb, fill=(34, 22, 12) if sag else (252, 244, 228))
        y += bh + 14 * s
MESAJ = [('Uyuyamıyorum.', True), ('Kimse beni\nanlamıyor.', True), (None, None), ('Seni çok iyi\nanlıyorum.', False)]

def isik(im, kutu, renk, a, blur):
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse(kutu, fill=renk + (a,)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(blur)))
def yatay_maske(x0, x1):  # x0'a kadar tam görünür, x1'de kaybolur
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for x in range(W): d.line((x, 0, x, H), fill=255 if x <= x0 else (0 if x >= x1 else int(255 * ((x1 - x) / (x1 - x0)) ** 1.4)))
    return m

def kapak(tip):
    im = Image.new('RGBA', (W, H), SICAK_BG + (255,))
    if tip == 'U1':
        tablo = kes(K + 'vermeer_mavi_rotus.jpg', .50, .34, .55, 760, H); maske = yatay_maske(540, 760); tx = 0; px, s = 860, .84
    else:
        tablo = kes(K + 'vermeer_mavi_rotus.jpg', .53, .36, .64, 900, H); maske = yatay_maske(640, 900); tx = 0; px, s = 790, .88
    tb = Image.new('RGBA', (W, H), (0, 0, 0, 0)); tb.paste(ImageEnhance.Contrast(tablo).enhance(1.06).convert('RGBA'), (tx, 0))
    tb.putalpha(Image.composite(maske, Image.new('L', (W, H), 0), Image.new('L', (W, H), 255)))
    dokula(im, 0)  # tüm zemine tuval dokusu
    im.alpha_composite(tb)
    isik(im, (px - 60, 40, px + 380 * s + 60, 560), (255, 170, 80), 55, 100)
    govde = Image.new('RGBA', (W, H), (0, 0, 0, 0)); yazi = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    py = 26; telefon2(govde, yazi, px, py, s)
    gol = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gol).rounded_rectangle((px - 6, py + 10, px + 380 * s + 18, py + 780 * s + 20), radius=50, fill=(0, 0, 0, 170))
    im.alpha_composite(gol.filter(ImageFilter.GaussianBlur(18)))
    im.alpha_composite(govde.filter(ImageFilter.GaussianBlur(.7)))
    isik(im, (px + 40, 140, px + 380 * s - 40, 420), (255, 200, 130), 28, 60)
    im.alpha_composite(yazi)
    im = Image.composite(Image.new('RGBA', (W, H), SICAK_BG + (255,)), im, dikey(0, 245, 480, 620))
    d = ImageDraw.Draw(im)
    aralikli(d, (W // 2, 594), 'YAPAY ZEKÂ', 28, GOLD + (255,), 9, 'm')
    golgeli(im, (W // 2, 672), 'ANLIYOR MU, ROL MÜ YAPIYOR?', 60, CREAM + (255,), 5)
    return im

def dokula(im, x0):  # tuval dokusu, sadece zemine (yazıdan önce)
    w = W - x0; doku, cat = tuval(w, H)
    parca = im.crop((x0, 0, W, H)).convert('RGB')
    a = Image.blend(parca, Image.merge('RGB', (doku, doku, doku)), .08)
    a = Image.composite(Image.new('RGB', (w, H), (0, 0, 0)), a, cat.point(lambda v: v // 2))
    im.paste(a.convert('RGBA'), (x0, 0))

out = [(a, kapak(a)) for a in ('U1', 'U2')]
for ad, x in out: x.convert('RGB').save(f'{OUT}/{ad}.jpg', quality=93)
sw = 640; sh = int(H * sw / W); fl = F(34, 'FiraSans-Bold.ttf')
sheet = Image.new('RGB', (sw, sh * 2 + 8), (255, 255, 255))
for i, (ad, x) in enumerate(out):
    yy = i * (sh + 8); sheet.paste(x.convert('RGB').resize((sw, sh), Image.LANCZOS), (0, yy))
    dd = ImageDraw.Draw(sheet); dd.rectangle((0, yy, 70, yy + 50), fill=(0, 0, 0)); dd.text((10, yy + 4), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet16.jpg', quality=90)
