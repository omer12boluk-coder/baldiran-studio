# Çin Odası · kodla çizilen oda (örnek kare). Yağlıboya hissi: sıcak toprak renkleri,
# tek kaynaklı lamba ışığı, fırça dokusu, tuval tanesi. Kullanım: python3 oda.py cikti.jpg
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter

W, H = 1920, 1080
rng = np.random.default_rng(7)
CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
LX, LY = 760, 560          # lamba alevi

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def isik(cx, cy, r):       # lamba ışığının düşüşü
    d = np.hypot(xx - cx, (yy - cy) * 1.15)
    return np.clip(1 - d / r, 0, 1) ** 1.8

# --- duvar ve zemin
duvar = np.array([62, 44, 30], np.float32); zemin = np.array([40, 27, 18], np.float32)
img = np.where((yy < 760)[..., None], duvar, zemin) * np.ones((H, W, 3), np.float32)
img += (rng.normal(0, 1, (H // 8, W // 8, 1)).repeat(8, 0).repeat(8, 1) * 7)  # sıva lekesi
img = gaussian_filter(img, (6, 6, 0))
for y in (800, 860, 940, 1040): img[y:y+3] *= .7

def layer():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def comp(base, lay, blur=0):
    if blur: lay = lay.filter(ImageFilter.GaussianBlur(blur))
    b = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    return np.asarray(Image.alpha_composite(b, lay).convert('RGB')).astype(np.float32)

# --- kapı (sağda) ve kâğıt yarığı
L = layer(); d = ImageDraw.Draw(L)
d.rectangle((1330, 170, 1660, 790), fill=(48, 31, 20, 255))                 # kasa
d.rectangle((1352, 192, 1638, 790), fill=(78, 52, 33, 255))                 # kanat
for y0, y1 in ((222, 470), (520, 760)):
    d.rectangle((1382, y0, 1608, y1), outline=(52, 34, 22, 255), width=10)  # paneller
d.rectangle((1420, 488, 1570, 504), fill=(18, 11, 7, 255))                  # yarık
d.polygon([(1440, 494), (1555, 494), (1570, 560), (1452, 566)], fill=(214, 198, 168, 255))  # içeri giren kâğıt
img = comp(img, L, 1.2)

# --- kitap rafı (solda, karanlıkta)
L = layer(); d = ImageDraw.Draw(L)
d.rectangle((150, 230, 470, 720), fill=(36, 24, 16, 255))
for r, y in enumerate((300, 420, 540, 660)):
    d.rectangle((150, y, 470, y + 12), fill=(28, 18, 12, 255))
    x = 168
    while x < 450:
        w = int(rng.integers(16, 30)); h = int(rng.integers(70, 108))
        c = [(70, 38, 28), (58, 52, 36), (80, 62, 38), (48, 38, 30)][int(rng.integers(4))]
        d.rectangle((x, y - h, x + w, y), fill=c + (255,)); x += w + 3
img = comp(img, L, 1.5)

# --- adam: masanın arkasında, profilden, kitaba eğilmiş (alt gövdeyi masa örter)
L = layer(); d = ImageDraw.Draw(L)
d.polygon([(905, 660), (900, 560), (925, 485), (975, 450), (1040, 448), (1090, 480),
           (1118, 560), (1125, 660)], fill=(34, 23, 16, 255))                      # gövde, kaftan
d.polygon([(925, 470), (968, 452), (985, 470), (950, 490)], fill=(34, 23, 16, 255)) # boyun
d.ellipse((880, 372, 968, 470), fill=(66, 44, 31, 255))                           # yüz (gölgede)
d.polygon([(884, 418), (868, 438), (884, 446)], fill=(92, 60, 40, 255))           # burun
d.pieslice((884, 360, 980, 466), 250, 90, fill=(24, 16, 11, 255))                 # saç, başın arkası
d.pieslice((880, 362, 972, 420), 180, 360, fill=(24, 16, 11, 255))               # saç, tepe
d.polygon([(960, 380), (980, 420), (972, 470), (952, 470)], fill=(26, 18, 13, 255))  # ense saçı
d.polygon([(935, 500), (900, 560), (872, 630), (910, 642), (940, 575), (965, 520)], fill=(40, 27, 18, 255))  # kol
d.ellipse((852, 622, 902, 652), fill=(160, 112, 76, 255))                         # el
img = comp(img, L, 1.6)
L = layer(); d = ImageDraw.Draw(L)                                                # lambadan gelen kenar ışığı
d.arc((880, 372, 968, 470), 130, 230, fill=(226, 156, 96, 230), width=9)
d.ellipse((872, 424, 892, 446), fill=(214, 146, 90, 180))
d.line([(930, 488), (902, 560), (876, 628)], fill=(170, 108, 60, 170), width=7)
d.line([(905, 655), (902, 560), (925, 488)], fill=(120, 74, 40, 140), width=5)
img = comp(img, L, 3)

# --- masa
L = layer(); d = ImageDraw.Draw(L)
d.polygon([(470, 650), (1250, 650), (1300, 700), (420, 700)], fill=(86, 54, 32, 255))   # tabla üstü
d.rectangle((420, 700, 1300, 728), fill=(52, 32, 19, 255))                               # ön kenar
for x in (450, 1250): d.rectangle((x, 728, x + 26, 900), fill=(38, 24, 15, 255))
img = comp(img, L, 1)

# --- kâğıt yığınları ve açık kitap
L = layer(); d = ImageDraw.Draw(L)
for k in range(9):
    d.rectangle((1080 - k, 640 - k * 5, 1210 + k, 648 - k * 5), fill=(196 - k * 4, 180 - k * 4, 150 - k * 4, 255))
for k in range(6):
    d.rectangle((520 + k, 640 - k * 5, 640 - k, 648 - k * 5), fill=(186, 170, 140, 255))
d.polygon([(840, 640), (990, 628), (1000, 662), (838, 668)], fill=(226, 212, 182, 255))  # sağ sayfa
d.polygon([(690, 632), (840, 640), (838, 668), (676, 660)], fill=(214, 198, 166, 255))   # sol sayfa
img = comp(img, L, 1)

# --- lamba
L = layer(); d = ImageDraw.Draw(L)
d.polygon([(728, 640), (792, 640), (780, 612), (740, 612)], fill=(70, 50, 30, 255))   # kaide
d.rectangle((752, 580, 768, 612), fill=(96, 70, 40, 255))
d.ellipse((748, 532, 772, 584), fill=(255, 226, 150, 255))                            # alev
img = comp(img, L, 1.5)

# --- ışık: sıcak çarpma, ortam karanlığı, ışığa göre ton
k = isik(LX, LY, 1050)[..., None]
img = img * (0.32 + 1.35 * k) + np.array([60, 34, 10]) * k ** 2.2
hale = isik(LX, LY, 240)[..., None] ** 1.4
img += np.array([255, 190, 110]) * hale * .55

# --- yağlıboya hissi: Kuwahara süzgeci (renk lekeleri, keskin kenar), hafif fırça yönü
from scipy.ndimage import uniform_filter
def kuwahara(a, r):
    lum = a.mean(2); k = r + 1; out = np.zeros_like(a); best = np.full(lum.shape, np.inf)
    m = uniform_filter(lum, k); m2 = uniform_filter(lum * lum, k); var = m2 - m * m
    mc = np.stack([uniform_filter(a[..., c], k) for c in range(3)], -1)
    for dy, dx in ((-r, -r), (-r, 0), (0, -r), (0, 0)):
        sh = (dy + r // 2, dx + r // 2)
        v = np.roll(var, (-sh[0], -sh[1]), (0, 1)); mm = np.roll(mc, (-sh[0], -sh[1]), (0, 1))
        sel = v < best; best = np.where(sel, v, best); out = np.where(sel[..., None], mm, out)
    return out
img = kuwahara(img, 6)
iz = gaussian_filter(rng.normal(0, 1, (H, W)), (1.2, 7))[..., None] * 9   # yatay fırça izi
img += iz * (0.3 + k)
# yazılar süzgeçten sonra (okunur kalsın), ışığa göre koyulaşır
L = layer(); d = ImageDraw.Draw(L); f = ImageFont.truetype(CJK, 24)
for i, ch in enumerate('你懂吗'):
    d.text((1484, 500 + i * 22), ch, font=ImageFont.truetype(CJK, 19), fill=(40, 30, 24, 210))
img = comp(img, L, .6)
L = layer(); d = ImageDraw.Draw(L); f = ImageFont.truetype(CJK, 11)
for c in range(7):
    for r in range(2):
        d.text((704 + c * 19 + r * 2, 638 + r * 12 + c * .6), '天地玄黄宇宙洪荒'[(c + r) % 8], font=f, fill=(60, 42, 30, 170))
        d.text((852 + c * 19, 636 + r * 12 - c * .8), '日月盈昃辰宿列张'[(c + r) % 8], font=f, fill=(60, 42, 30, 170))
img = comp(img, L, .4)

# --- tuval tanesi ve kenar karartması
tane = gaussian_filter(rng.normal(0, 1, (H, W)), .8)[..., None] * 6
img += tane
v = np.clip(1 - (np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.25) ** 2.2, .25, 1)[..., None]
img *= v
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(sys.argv[1] if len(sys.argv) > 1 else 'oda.jpg', quality=90)
