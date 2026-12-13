# Çin Odası kapakları, 6. tur (13 Ara): Ömer "kırmızı iyiydi; ama yüz mala benziyor, yapay zekâya dair bir şey yok" dedi.
# G'nin düzeni (kırmızı-siyah + gümüş "ANLIYOR MU?") kalır; yüz Dürer'in 1500 otoportresi (ciddi, karşıdan, kamu malı).
# J: yüzün sağ yarısı makine (devre çizgileri, parlayan göz). K: yüz + yapay zekâ sohbet balonu "Seni çok iyi anlıyorum."
# L: yüzün sağ yarısı Çince karakterlerden oluşuyor (Çin Odası). Kaynak argv[1], çıkış argv[2].
import sys, os, random, math
SRC, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], SRC, '/tmp/_m4']; os.makedirs('/tmp/_m4', exist_ok=True)
import importlib.util
spec = importlib.util.spec_from_file_location('m4', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make4.py'))
m4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m4)
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops
W, H = m4.W, m4.H
KIRMIZI = (196, 18, 24)

def yuz(burun_x, goz_y=330, k=0.95):
    """Dürer yüzünü gri tonda, burun burun_x'te, gözler goz_y'de olacak şekilde 1280x720'ye yerleştirir."""
    d = Image.open(SRC + '/durer.jpg').convert('L'); d = ImageOps.autocontrast(d, cutoff=1)
    sil = Image.new('L', d.size, 0); ds = ImageDraw.Draw(sil); ds.rectangle((1330, 250, 1920, 950), fill=255); ds.rectangle((0, 250, 340, 820), fill=255)
    d.paste(0, (0, 0), sil.filter(ImageFilter.GaussianBlur(45)))   # tarih/imza yazılarını yumuşak kenarla sil
    d = d.resize((int(d.width * k), int(d.height * k)), Image.LANCZOS)
    c = Image.new('L', (W, H), 0); c.paste(d, (int(burun_x - 960 * k), int(goz_y - 650 * k))); return c
def duo(g, col=KIRMIZI, gamma=1.3):
    lut = [min(1, (i / 255) ** gamma * 1.1) for i in range(256)]
    return Image.merge('RGB', [g.point([int(col[j] * t) for t in lut]) for j in range(3)])
def bitir(im, ad):
    im = m4.vignette(im, .5); top = Image.new('L', (W, H), 0); ImageDraw.Draw(top).rectangle((0, 0, W, 205), fill=175)
    im.paste((0, 0, 0), (0, 0), top.filter(ImageFilter.GaussianBlur(60)))
    m4.krom(im, 'ANLIYOR MU?', 110, 168, 12); im.save(OUT + f'/{ad}.jpg', quality=92); return im
def parilti(maske, renk, yaricap=(3, 10)):
    """İnce çizgi maskesinden parlayan katman: çekirdek + yumuşak hale."""
    hale = Image.new('L', (W, H), 0)
    for r, g in zip(yaricap, (200, 140)):
        hale = ImageChops.lighter(hale, maske.filter(ImageFilter.GaussianBlur(r)).point(lambda v, g=g: min(255, v * g // 60)))
    return hale

# --- J: yarı insan yarı makine ---
NX = 640; g = yuz(NX)
J = duo(g)
sag = Image.new('L', (W, H), 0); ImageDraw.Draw(sag).rectangle((NX, 0, W, H), fill=255)
# makine tarafı: daha koyu, sert kontrast, ince yatay tarama çizgileri
mk = ImageOps.posterize(g, 4).filter(ImageFilter.SMOOTH)
tar = Image.new('L', (W, H), 255); dt = ImageDraw.Draw(tar)
for y in range(0, H, 4): dt.line((0, y, W, y), fill=185)
mk = ImageChops.multiply(mk, tar)
J.paste(duo(mk, (205, 205, 215), 1.2), (0, 0), sag)
# devre çizgileri: dikiş hattından sağa doğru dik açılı yollar
rnd = random.Random(11); dev = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(dev)
for i in range(15):
    x, y = NX + rnd.randint(0, 14), rnd.randint(230, 700); pts = [(x, y)]
    for s in range(rnd.randint(3, 6)):
        if s % 2 == 0: x += rnd.randint(30, 140)
        else: y += rnd.choice([-1, 1]) * rnd.randint(15, 70)
        x = min(x, W - 20); pts.append((x, y))
    dd.line(pts, fill=255, width=2); ex, ey = pts[-1]; dd.ellipse((ex - 5, ey - 5, ex + 5, ey + 5), outline=255, width=2)
# dikiş: burun boyunca ince parlak çizgi
dd.line((NX, 215, NX, H), fill=255, width=3)
mask_dev = ImageChops.multiply(dev, g.point(lambda v: 255 if v > 18 else 60))
hale = parilti(mask_dev, None)
J.paste((255, 70, 60), (0, 0), hale); J.paste((255, 235, 225), (0, 0), mask_dev)
# makine gözü
gx, gy = int(NX + (1080 - 960) * .95), 330
goz = Image.new('L', (W, H), 0); ImageDraw.Draw(goz).ellipse((gx - 13, gy - 9, gx + 13, gy + 9), fill=255)
J.paste((255, 40, 30), (0, 0), goz.filter(ImageFilter.GaussianBlur(22)).point(lambda v: min(255, v * 4)))
J.paste((255, 240, 230), (0, 0), goz.filter(ImageFilter.GaussianBlur(2)))
J = bitir(J, 'J')

# --- K: yüz + yapay zekâ balonu ---
g = yuz(905, 340); K = duo(g)
K = m4.vignette(K, .3)
b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(b)
FI = m4.FI; f1 = FI(60, 'Bold'); f0 = FI(26, 'SemiBold')
bx, by, bw, bh = 60, 300, 560, 230
db.rounded_rectangle((bx + 8, by + 12, bx + bw + 8, by + bh + 12), 40, fill=(0, 0, 0, 150))
db.rounded_rectangle((bx, by, bx + bw, by + bh), 40, fill=(242, 242, 245, 255))
db.polygon([(bx + 40, by + bh - 6), (bx + 8, by + bh + 34), (bx + 95, by + bh - 6)], fill=(242, 242, 245, 255))
db.text((bx + 44, by + 42), 'Seni çok iyi', font=f1, fill=(20, 20, 24)); db.text((bx + 44, by + 120), 'anlıyorum.', font=f1, fill=(20, 20, 24))
# üstte küçük "Yapay zekâ" etiketi ve yanıp sönen imleç noktası
ax, ay = bx + 18, by - 58
db.ellipse((ax, ay, ax + 40, ay + 40), fill=(226, 24, 32)); 
for dx, dy in [(-9, -5), (9, -5), (0, 8)]: db.ellipse((ax + 20 + dx - 4, ay + 20 + dy - 4, ax + 20 + dx + 4, ay + 20 + dy + 4), fill=(255, 255, 255))
db.line((ax + 11, ay + 15, ax + 29, ay + 15), fill=(255, 255, 255), width=2); db.line((ax + 11, ay + 15, ax + 20, ay + 28), fill=(255, 255, 255), width=2); db.line((ax + 29, ay + 15, ax + 20, ay + 28), fill=(255, 255, 255), width=2)
db.text((ax + 54, ay + 20), 'Yapay zekâ', font=f0, fill=(255, 255, 255), anchor='lm')
b.alpha_composite(b.filter(ImageFilter.GaussianBlur(0)))
K = K.convert('RGBA'); K.alpha_composite(b); K = K.convert('RGB'); K = bitir(K, 'K')

# --- L: Çince karakterlerden yüz ---
NX = 640; g = yuz(NX); L = duo(g)
sag = Image.new('L', (W, H), 0); ImageDraw.Draw(sag).rectangle((NX, 0, W, H), fill=255)
L.paste(duo(g.point(lambda v: int(v * .35))), (0, 0), sag)
CJ = ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 17)
kar = '我理解你不懂中文房间规则符号机器思考意义语言回答问题人工智能心灵电脑程序翻译感觉知道明白真的吗'
rnd = random.Random(3); cl = Image.new('L', (W, H), 0); dc = ImageDraw.Draw(cl)
gk = g.filter(ImageFilter.GaussianBlur(1))
for y in range(206, H, 18):
    for x in range(NX + 2, W, 18):
        v = gk.getpixel((min(W - 1, x + 8), min(H - 1, y + 8)))
        if v > 30: dc.text((x, y), rnd.choice(kar), font=CJ, fill=min(255, int(255 * (v / 255) ** 0.8 * 1.15)))
L.paste((255, 70, 60), (0, 0), cl.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v // 2))
L.paste((255, 200, 190), (0, 0), cl)
dl = ImageDraw.Draw(L); dl.line((NX, 215, NX, H), fill=(255, 230, 220), width=2)
L = bitir(L, 'L')

sw = 640; sh = int(H * sw / W); fl = m4.FI(40)
sheet = Image.new('RGB', (sw, sh * 3 + 16), (255, 255, 255))
for i, (im, ad) in enumerate([(J, 'J'), (K, 'K'), (L, 'L')]):
    y = i * (sh + 8); sheet.paste(im.resize((sw, sh), Image.LANCZOS), (0, y))
    d = ImageDraw.Draw(sheet); d.rectangle((0, y + sh - 56, 56, y + sh), fill=(0, 0, 0)); d.text((12, y + sh - 52), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet6.jpg', quality=90)
