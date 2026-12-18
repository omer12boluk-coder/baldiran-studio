# Kötülük videosu kapağı: Osmanlı iblis minyatürü, kırmızı-siyah (18 Aralık 2026, Ömer'in seçtiği görsel).
# Kaynak: Seyyid Muhammed b. Emir Hasan es-Suûdî, Matâliü's-Saâde ve Menbaü's-Siyâde (1582), iblis minyatürü.
#   16. yüzyıl, kamu malı. Elimizdeki kopya Ömer'in gönderdiği ekran görüntüsü (478x642, köşede @AntikTarih filigranı;
#   kadraj filigranı dışarıda bırakır). Yüksek çözünürlüklü tarama Gallica (BnF Suppl. turc 242) / Morgan M.788'de.
# Çalıştırma: python3 iblis.py <kaynak.png> <çıkış klasörü>
import sys, os
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops

SRC, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/'
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts') + '/'
W, H = 1280, 720
INK = (16, 4, 5)

# ---- figürü parşömenden ayır ----
src = Image.open(SRC).convert('RGB')
a = np.array(src).astype(int); R, G, B = a[..., 0], a[..., 1], a[..., 2]
m = (R - G > 55) | (B - R > 8) | ((G - B > 55) & (R < 205)) | ((R + G + B) < 330)
m[:, :18] = False; m[590:, 340:] = False           # sol çerçeve çizgisi, filigran
m = nd.binary_closing(m, iterations=3); m = nd.binary_fill_holes(m); m = nd.binary_opening(m, iterations=2)
lab, n = nd.label(m); k = np.argmax(nd.sum(m, lab, range(1, n + 1))) + 1
m = nd.binary_erosion(nd.binary_fill_holes(lab == k), iterations=2)   # parşömen saçağı kalmasın
MASK = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))

def renk(im, kirmizi=18, pantolon=.45):
    # pembe teni kırmızıya çevir, kontrastı artır, mavi şalvarı karart
    hsv = np.array(im.convert('HSV')).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    pembe = (h > 200) & (h < 252) & (s > 70)
    h = np.where(pembe, (h + kirmizi) % 256, h)
    s = np.where(pembe, np.minimum(255, s * 1.25), s)
    mavi = (h > 120) & (h < 185)
    v = np.where(mavi, v * pantolon, v); s = np.where(mavi, s * .6, s)
    out = Image.fromarray(np.dstack([h, s, v]).clip(0, 255).astype('uint8'), 'HSV').convert('RGB')
    out = ImageEnhance.Contrast(out).enhance(1.18)
    return ImageEnhance.Sharpness(out).enhance(1.4)

FIG = renk(src).convert('RGBA'); FIG.putalpha(MASK)

def zemin(base=(150, 18, 22), seed=3, kenar=(25, 3, 4)):
    np.random.seed(seed)
    n1 = Image.fromarray((np.random.rand(H // 16, W // 16) * 255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
    n2 = Image.fromarray((np.random.rand(H, W) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))
    L = np.array(n1).astype(float) / 255 * .8 + np.array(n2).astype(float) / 255 * .2
    L = (L - L.mean()) / (L.std() + 1e-6)
    b = np.array(base, float)[None, None, :] * (1 + .10 * L[..., None])
    im = Image.fromarray(b.clip(0, 255).astype('uint8'))
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
    v = Image.fromarray((np.clip((d - .55) / .6, 0, 1) ** 1.3 * 235).astype('uint8')).filter(ImageFilter.GaussianBlur(30))
    return Image.composite(Image.new('RGB', (W, H), kenar), im, v)

def kaba(mask):
    n = Image.fromarray((np.random.rand(mask.size[1], mask.size[0]) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    mm = ImageChops.add(mask.filter(ImageFilter.GaussianBlur(2.2)), n, scale=1.0, offset=-128)
    return mm.point(lambda x: 255 if x > 120 else 0).filter(ImageFilter.GaussianBlur(.7))

def yazi(txt, size, xy, anchor='lm', track=0, bold=True):
    f = ImageFont.truetype(FD + ('Cardo-Bold.ttf' if bold else 'Cardo-Regular.ttf'), size)
    mm = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mm)
    wd = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
    x = xy[0] - (wd / 2 if anchor[0] == 'm' else wd if anchor[0] == 'r' else 0)
    for c in txt: d.text((x, xy[1]), c, font=f, fill=255, anchor='l' + anchor[1]); x += f.getlength(c) + track
    return mm

def boya(im, mask, renk_):
    lay = Image.new('RGBA', (W, H), renk_ + (0,)); lay.putalpha(mask); im.alpha_composite(lay)

def koy(im, s, xy, golge=True, alt=None):
    f = FIG.resize((int(FIG.width * s), int(FIG.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(f, (int(xy[0]), int(xy[1])), f)
    if alt:  # alttan karanlığa eriyerek bitsin
        g = Image.new('L', (W, H), 255); d = ImageDraw.Draw(g)
        for y in range(alt[0], H): d.line((0, y, W, y), fill=int(255 * max(0, 1 - (y - alt[0]) / (alt[1] - alt[0]))))
        lay.putalpha(ImageChops.multiply(lay.split()[3], g))
    if golge:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .75)))
        im.alpha_composite(ImageChops.offset(sh, 16, 20))
    im.alpha_composite(lay)
    return lambda px, py: (xy[0] + px * s, xy[1] + py * s)

def parilti(im, xy, r, renk_, guc):
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), fill=guc)
    lay = Image.new('RGBA', (W, H), renk_ + (0,)); lay.putalpha(g.filter(ImageFilter.GaussianBlur(r * .6))); im.alpha_composite(lay)

def gozler(im, P, guc=1.0):
    for ex, ey in ((147, 98), (190, 67)):   # kaynak görüntüde iki göz
        x, y = P(ex, ey); parilti(im, (x, y), 30, (255, 150, 20), int(110 * guc)); parilti(im, (x, y), 10, (255, 225, 120), int(170 * guc))

def kaydet(im, ad):
    im.convert('RGB').save(OUT + ad + '.jpg', quality=93)

# I1: kırmızı duvar, solda büyük siyah KÖTÜ, iblis sağda (baştan bele)
def i1():
    im = zemin().convert('RGBA')
    boya(im, kaba(yazi('KÖTÜ', 255, (48, H // 2 + 10))), INK)
    P = koy(im, 1.62, (610, -14), alt=(560, 720))
    gozler(im, P, .8); kaydet(im, 'I1')

# I2: simsiyah zemin, iblisin arkasında kırmızı hale, solda kırmızı KÖTÜ
def i2():
    im = Image.new('RGBA', (W, H), (8, 2, 3, 255))
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((560, -120, 1300, 760), fill=255)
    lay = Image.new('RGBA', (W, H), (190, 20, 24, 0)); lay.putalpha(g.filter(ImageFilter.GaussianBlur(120)).point(lambda v: int(v * .85))); im.alpha_composite(lay)
    P = koy(im, 1.62, (620, -14), golge=False, alt=(540, 720))
    boya(im, kaba(yazi('KÖTÜ', 240, (50, H // 2 + 10))), (200, 24, 28))
    gozler(im, P); kaydet(im, 'I2')

# I3: yakın plan yüz, kırmızıdan siyaha zemin, yazısız
def i3():
    im = zemin(base=(120, 12, 16), seed=9, kenar=(6, 1, 2)).convert('RGBA')
    P = koy(im, 2.55, (250, -40), alt=(560, 720))
    gozler(im, P, 1.1); kaydet(im, 'I3')

# I4: senin örneğindeki düzen: iblis ortada, KÖTÜ arkasında boydan boya
def i4():
    im = zemin(seed=5).convert('RGBA')
    boya(im, kaba(yazi('KÖTÜ', 360, (W // 2, H // 2 + 20), 'mm', track=60)), INK)
    P = koy(im, 1.55, (W / 2 - 150 * 1.55, -10), alt=(560, 720))
    gozler(im, P, .8); kaydet(im, 'I4')

for f in (i1, i2, i3, i4): f()
