# Koyu tarz denemesi (v9 önerisi): kâğıt yerine gece / soruşturma raporu.
# Lacivert-siyah zemin, ince ve kesin çizgiler (titrek el çizimi yok), krem yazı, kırmızı tek vurgu.
# Gerçek uydu görselleri: NASA Black Marble (VIIRS, GIBS) + NASA Earth Observatory "Dark Nights in Antakya".
# Kullanım: python3 koyu.py  -> koyu-ornek/*.png (sadece kare, animasyon yok)
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import kinetic as KN
from kinetic import K

B = os.path.dirname(os.path.abspath(__file__))
GD = os.path.join(B, 'gorsel'); OUT = os.path.join(B, 'koyu-ornek'); os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
BG = (9, 12, 20); LINE = (214, 208, 192); STEEL = (96, 106, 126); RED = KN.RED; CREAM = KN.CREAM
T = 99.0  # kinetic yazılar son hâlinde

def F(style, s): return KN.font(style, s)

def base(col=BG):
    return Image.new('RGBA', (W, H), col + (255,))

def vig(img, k=0.75):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([-300, -250, W + 300, H + 250], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(260))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 255)); dark.putalpha(ImageChops.invert(m).point(lambda p: int(p * k)))
    img.alpha_composite(dark)

def grain(img, k=10):
    n = Image.effect_noise((W, H), 40).convert('L')
    img.alpha_composite(Image.merge('RGBA', (n, n, n, Image.new('L', (W, H), k))))

def label(d, xy, s, size=26, col=LINE, anchor='la', track=4):
    f = F('n', size); x, y = xy
    if anchor[0] == 'm':
        tw = sum(f.getlength(c) + track for c in s) - track; x -= tw / 2
    elif anchor[0] == 'r':
        tw = sum(f.getlength(c) + track for c in s) - track; x -= tw
    for c in s:
        d.text((x, y), c, font=f, fill=col, anchor='l' + anchor[1]); x += f.getlength(c) + track

def cover(im, box=None):
    if box: im = im.crop(box)
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H)).convert('RGBA')

def darken(im, k): return Image.blend(im, Image.new('RGBA', im.size, (0, 0, 0, 255)), k)

# ---------- 1. 6 Şubat: önce / sonra gece ışıkları ----------
def s1():
    a = Image.open(os.path.join(GD, 'antakya_gece.jpg'))
    img = cover(a, (0, 170, 2880, 1620))  # İngilizce başlık şeridi dışarıda
    img = darken(img, 0.25)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, W, 300], fill=(0, 0, 0, 255))
    m = Image.linear_gradient('L').resize((W, 300)).transpose(Image.FLIP_TOP_BOTTOM)
    band = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); band.putalpha(m.point(lambda p: int(p * 0.85)))
    img.alpha_composite(band, (0, 0))
    d = ImageDraw.Draw(img)
    label(d, (420, 70), '8 ŞUBAT · DEPREMDEN SONRA', 24, LINE, 'mm')
    label(d, (1440, 70), '4 ŞUBAT · DEPREMDEN ÖNCE', 24, LINE, 'mm')
    K(img, T, 0, [('6 Şubat', 'b'), ('2023', 'a')], (470, 560), 110, 'rise', 0.12)
    label(d, (40, H - 30), 'NASA EARTH OBSERVATORY · BLACK MARBLE', 16, (150, 150, 150), 'ls', 2)
    return img

# ---------- 2. Saat: 04:17 + sismogram ----------
def seis(d, y, x0, x1, amp, seed, col, w, peak=0.55, width=0.012):
    rng = random.Random(seed); pts = []
    for x in range(int(x0), int(x1), 3):
        u = (x - x0) / (x1 - x0)
        env = 0.04 + math.exp(-((u - peak) ** 2) / width) * (1 if u > peak - 0.02 else 0.6)
        pts.append((x, y + amp * env * (rng.random() * 2 - 1)))
    d.line(pts, fill=col, width=w, joint='curve')

def s2():
    bg = cover(Image.open(os.path.join(GD, 'bm_zoom.jpg')))
    img = darken(bg.filter(ImageFilter.GaussianBlur(6)), 0.72)
    d = ImageDraw.Draw(img)
    label(d, (960, 250), 'PAZARTESİ · YEREL SAAT', 26, (170, 168, 160), 'mm', 8)
    f = F('b', 300); d.text((960, 470), '04:17', font=f, fill=CREAM, anchor='mm')
    d.line([(160, 760), (1760, 760)], fill=STEEL, width=1)
    for k in range(0, 33):
        x = 160 + k * 50; d.line([(x, 752), (x, 768 if k % 4 == 0 else 760)], fill=STEEL, width=1)
    seis(d, 760, 160, 1760, 170, 4, RED + (255,), 3)
    label(d, (160, 820), '04:16', 20, STEEL, 'la', 4); label(d, (1760, 820), '04:18', 20, STEEL, 'ra', 4)
    vig(img, 0.6)
    return img

# ---------- 3. Harita: Türkiye geceleri, merkez üssü ----------
LON0, LON1, LAT0, LAT1 = 24.5, 46.5, 34.5, 43.5
def s3():
    bm = Image.open(os.path.join(GD, 'bm_turkiye.jpg')).convert('RGBA')
    sc = 1920 / bm.width; mh = round(bm.height * sc)
    m = bm.resize((W, mh), Image.LANCZOS)
    img = base((4, 5, 12)); oy = (H - mh) // 2 + 40
    img.alpha_composite(darken(m, 0.15), (0, oy))
    for y0, y1, up in [(oy, oy + 160, True), (oy + mh - 160, oy + mh, False)]:
        g = Image.linear_gradient('L').resize((W, y1 - y0))
        if up: g = g.transpose(Image.FLIP_TOP_BOTTOM)
        layer = Image.new('RGBA', (W, y1 - y0), (4, 5, 12, 255)); layer.putalpha(g)
        img.alpha_composite(layer, (0, y0))
    def P(lon, lat): return ((lon - LON0) / (LON1 - LON0) * W, oy + (LAT1 - lat) / (LAT1 - LAT0) * mh)
    ex, ey = P(37.04, 37.17)
    rl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(rl)
    for r, a in [(40, 230), (95, 150), (170, 90), (260, 45)]:
        dl.ellipse([ex - r, ey - r, ex + r, ey + r], outline=RED + (a,), width=2)
    img.alpha_composite(rl)
    d = ImageDraw.Draw(img)
    d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=RED)
    d.line([(ex + 12, ey - 12), (ex + 150, ey - 150), (ex + 420, ey - 150)], fill=LINE, width=2)
    d.text((ex + 160, ey - 162), 'Pazarcık, Kahramanmaraş', font=F('n', 34), fill=CREAM, anchor='ls')
    label(d, (ex + 160, ey - 110), 'MERKEZ ÜSSÜ', 20, (190, 185, 175), 'ls', 5)
    K(img, T, 0, [('6 Şubat 2023', 'b'), ('·', 'b', KN.DIM), ('04:17', 'b', RED)], (960, 120), 58, 'drop', shadow=True)
    label(d, (W - 40, H - 40), 'NASA BLACK MARBLE · VIIRS', 16, (130, 130, 130), 'rs', 2)
    return img

# ---------- 4. Bina: teknik çizim (kesit), ince kolon, çatlak ----------
def building(d, cx=820, base_y=930, fw=620, fh=100, floors=6, col=LINE):
    x0 = cx - fw // 2
    for i in range(floors):
        y = base_y - (i + 1) * fh
        d.rectangle([x0 - 20, y, x0 + fw + 20, y + 14], outline=col, width=2)
        for k, xx in enumerate([x0, cx - 10, x0 + fw - 20]):
            thin = (i < 2 and k == 1)
            wdt = 8 if thin else 20
            xx2 = xx + (20 - wdt) // 2
            d.rectangle([xx2, y + 14, xx2 + wdt, y + fh], outline=RED if thin else col, width=2)
        for wx in (x0 + 70, x0 + 190, cx + 70, cx + 190):
            d.rectangle([wx, y + 34, wx + 70, y + 78], outline=STEEL, width=1)
    d.line([(x0 - 120, base_y), (x0 + fw + 120, base_y)], fill=col, width=3)
    for k in range(0, 40):
        x = x0 - 120 + k * 22; d.line([(x, base_y + 4), (x - 16, base_y + 22)], fill=STEEL, width=1)
    return x0

def s4():
    img = base(); d = ImageDraw.Draw(img)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(16, 21, 34), width=1)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(16, 21, 34), width=1)
    cx, base_y, fh = 820, 930, 100
    x0 = building(d, cx, base_y, 620, fh)
    # ölçü çizgisi: tasarım / yapılan
    yy = base_y - fh + 60
    rng = random.Random(3); pts = [(cx - 2, base_y - 2 * fh + 14)]
    for s in range(12): pts.append((pts[-1][0] + rng.randint(-12, 12), pts[-1][1] + (2 * fh - 14) / 12))
    d.line(pts, fill=RED, width=4, joint='curve')
    tip = (cx, base_y - fh - 20)
    d.ellipse([tip[0] - 26, tip[1] - 26, tip[0] + 26, tip[1] + 26], outline=RED, width=2)
    d.line([(tip[0] + 26, tip[1]), (1240, tip[1]), (1270, tip[1] - 60)], fill=LINE, width=2)
    label(d, (1280, tip[1] - 120), 'TAŞIYICI KOLON', 22, (190, 185, 175), 'la', 5)
    K(img, T, 0, [('kurallara', 'n'), ('uyulmadan', 'b', RED)], (1280, tip[1] - 62), 50, 'rise', anchor='l')
    label(d, (80, 60), 'KESİT A-A · ÖRNEK ÇİZİM', 20, STEEL, 'la', 5)
    K(img, T, 0, [('DEPREM', 'b')], (240, 190), 76, 'drop', anchor='l')
    K(img, T, 0, [('kötü değil', 'n', KN.DIM)], (240, 270), 46, 'rise', anchor='l')
    vig(img, 0.5)
    return img

# ---------- 5. Bile bile ----------
def s5():
    img = s4(); img = Image.blend(img, base(), 0.94)
    K(img, T, 0, [('bile', 'b', RED), ('bile', 'b', RED)], (960, 540), 180, 'letters')
    return img

# ---------- 6. Silüet: doğadan insana ----------
def bust(d, cx, cy, s, fill):
    d.ellipse([cx - 95 * s, cy - 330 * s, cx + 95 * s, cy - 100 * s], fill=fill)
    d.polygon([(cx - 55 * s, cy - 130 * s), (cx + 55 * s, cy - 130 * s), (cx + 70 * s, cy - 40 * s), (cx + 330 * s, cy + 60 * s),
               (cx + 380 * s, cy + 400 * s), (cx - 380 * s, cy + 400 * s), (cx - 330 * s, cy + 60 * s), (cx - 70 * s, cy - 40 * s)], fill=fill)

def s6():
    img = base()
    glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse([1000, 150, 1750, 900], fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    lit = Image.new('RGBA', (W, H), (40, 48, 70, 255)); lit.putalpha(glow); img.alpha_composite(lit)
    m = Image.new('L', (W, H), 0); bust(ImageDraw.Draw(m), 1350, 640, 1.0, 255)
    rim = m.filter(ImageFilter.MaxFilter(7)); rim = ImageChops.subtract(rim, m).filter(ImageFilter.GaussianBlur(2))
    sil = Image.new('RGBA', (W, H), (3, 4, 8, 255)); sil.putalpha(m); img.alpha_composite(sil)
    rl = Image.new('RGBA', (W, H), LINE + (0,)); rl.putalpha(rim.point(lambda p: int(p * 0.55))); img.alpha_composite(rl)
    d = ImageDraw.Draw(img)
    seis(d, 560, 0, 980, 150, 9, LINE + (255,), 2, peak=0.5, width=0.03)
    d.line([(980, 560), (1180, 620), (1350, 760)], fill=RED, width=3, joint='curve')
    hm = Image.new('L', (W, H), 0); ImageDraw.Draw(hm).ellipse([1350 - 70, 760 - 70, 1350 + 70, 760 + 70], fill=255)
    hl = Image.new('RGBA', (W, H), RED + (0,)); hl.putalpha(hm.filter(ImageFilter.GaussianBlur(40)).point(lambda p: int(p * 0.8))); img.alpha_composite(hl)
    d.ellipse([1342, 752, 1358, 768], fill=RED)
    K(img, T, 0, [('Kötülük', 'n'), ('tam da', 'n'), ('burada.', 'b', RED)], (520, 300), 62, 'rise')
    K(img, T, 0, [('doğadan', 'n', KN.DIM), ('çıkıp', 'n', KN.DIM)], (520, 820), 50, 'rise')
    K(img, T, 0, [('insanın', 'b', RED), ('içine', 'b', RED)], (520, 895), 50, 'rise')
    vig(img, 0.6)
    return img

# ---------- 7. Soruşturma dosyası: koyu masa, soğuk ışık ----------
def s7():
    img = base((12, 13, 16))
    lm = Image.new('L', (W, H), 0); ImageDraw.Draw(lm).ellipse([300, -200, 1620, 1150], fill=255)
    lit = Image.new('RGBA', (W, H), (38, 40, 46, 255)); lit.putalpha(lm.filter(ImageFilter.GaussianBlur(220))); img.alpha_composite(lit)
    p = Image.new('RGBA', (1100, 1300), (226, 224, 218, 255)); dp = ImageDraw.Draw(p)
    dp.rectangle([60, 60, 1040, 70], fill=(30, 30, 34))
    dp.text((60, 110), 'SORUŞTURMA', font=F('b', 96), fill=(24, 24, 28), anchor='la')
    label(dp, (62, 250), 'DOSYA NO · KAHRAMANMARAŞ MERKEZLİ DEPREMLER', 22, (90, 90, 96), 'la', 4)
    dp.line([(60, 300), (1040, 300)], fill=(160, 160, 165), width=2)
    for k in range(5):
        y = 360 + k * 46; dp.rectangle([60, y, 1040 - (k % 3) * 160, y + 14], fill=(200, 199, 194))
    dp.rectangle([60, 640, 1040, 900], outline=(30, 30, 34), width=2)
    label(dp, (90, 670), 'MÜTEAHHİT İFADESİ', 18, (110, 110, 116), 'la', 4)
    f = F('si', 60)
    dp.text((90, 760), '“Ben projeye uygun yaptım.', font=f, fill=(24, 24, 28), anchor='ls')
    dp.text((90, 850), 'Denetim de onayladı.”', font=f, fill=(24, 24, 28), anchor='ls')
    dp.line([(90, 868), (640, 868)], fill=RED, width=5)
    for k in range(4):
        y = 960 + k * 46; dp.rectangle([60, y, 1040 - (k % 2) * 260, y + 14], fill=(200, 199, 194))
    ps = p.resize((690, 815), Image.LANCZOS).rotate(-2, expand=True, resample=Image.BICUBIC)
    shd = Image.new('RGBA', ps.size, (0, 0, 0, 0)); shd.putalpha(ps.getchannel('A').point(lambda v: int(v * 0.7)))
    img.alpha_composite(shd.filter(ImageFilter.GaussianBlur(25)), (960 - ps.width // 2 + 20, 50 + 30))
    img.alpha_composite(ps, (960 - ps.width // 2, 50))
    vig(img, 0.75)
    K(img, T, 0, [('yüzlerce müteahhit hakkında', 'n'), ('soruşturma', 'b', KN.GOLD)], (960, 1010), 44, 'rise')
    return img

# ---------- 8. Karanlık salon: cam kabin ----------
def s8(txt=True):
    img = base((5, 6, 10)); d = ImageDraw.Draw(img)
    cone = Image.new('L', (W, H), 0); ImageDraw.Draw(cone).polygon([(900, 0), (1020, 0), (1260, 1080), (660, 1080)], fill=110)
    lit = Image.new('RGBA', (W, H), (150, 160, 180, 255)); lit.putalpha(cone.filter(ImageFilter.GaussianBlur(50))); img.alpha_composite(lit)
    bust(d, 960, 780, 0.55, (4, 5, 8))
    glass = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glass)
    dg.rectangle([690, 380, 1230, 1000], fill=(120, 140, 170, 22), outline=LINE + (170,), width=2)
    dg.line([(760, 400), (840, 980)], fill=(255, 255, 255, 40), width=10); dg.line([(800, 400), (860, 700)], fill=(255, 255, 255, 30), width=4)
    img.alpha_composite(glass)
    d.rectangle([600, 970, 1320, 1080], fill=(10, 11, 15)); d.line([(600, 970), (1320, 970)], fill=STEEL, width=2)
    for x in (300, 1620):
        d.rectangle([x - 40, 300, x + 40, 1080], fill=(8, 9, 13))
    vig(img, 0.7)
    if txt: K(img, T, 0, [('çok daha', 'n'), ('karanlık', 'n', KN.GOLD), ('bir salonda', 'n')], (960, 130), 62, 'rise')
    return img

if __name__ == '__main__':
    import sys
    want = sys.argv[1:] or ['s1', 's2', 's3', 's4', 's5', 's6', 's7', 's8']
    for n in want:
        im = globals()[n](); grain(im, 8)
        im.convert('RGB').save(os.path.join(OUT, n + '.png')); print(n)
