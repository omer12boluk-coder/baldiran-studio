# Kötülük videosu kapakları (18 Aralık 2026). Ömer: "kırmızı siyah tonlarda, tek ve güçlü bir şeytan tasviri".
# Çalıştırma: python3 make.py <klasör>  (klasörde: goat_cut.png, baph_big.jpg, Cardo-Bold.ttf)
# Tablolar (hepsi kamu malı, Wikimedia Commons):
#   Goya, El Aquelarre / Cadılar Şabatı (1797-98), Museo Lázaro Galdiano
#     "File:GOYA - El aquelarre (Museo Lázaro Galdiano, Madrid, 1797-98).jpg" (2354x3312) -> kırp 1250x1150+430+650, rembg isnet-general-use ile arka planı silinir -> goat_cut.png
#   Éliphas Lévi, Baphomet (1856, Dogme et Rituel de la Haute Magie) "File:Baphomet by Éliphas Lévi.jpg" (1274x1890)
#   Codex Gigas, fol. 290r şeytan (13. yy) "File:Codex-Gigas-Devil-enhanced.jpg" (1924x3012, CC0)
import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops
D = sys.argv[1].rstrip('/') + '/'
W, H = 1280, 720
INK = (18, 5, 6)

def zemin(base=(150, 18, 22), seed=3):
    # boyalı duvar gibi kırmızı: büyük lekeler + ince doku + kenar kararması
    random.seed(seed)
    n1 = Image.effect_noise((W // 16, H // 16), 60).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
    n2 = Image.effect_noise((W, H), 30).filter(ImageFilter.GaussianBlur(.8))
    L = ImageChops.add(ImageChops.multiply(n1, Image.new('L', (W, H), 200)), n2, scale=1.6)
    im = Image.new('RGB', (W, H), base)
    koyu = Image.new('RGB', (W, H), (base[0] // 2, base[1] // 3, base[2] // 3))
    acik = Image.new('RGB', (W, H), (min(255, base[0] + 40), base[1] + 10, base[2] + 8))
    im = Image.composite(acik, Image.composite(im, koyu, ImageOps.autocontrast(L).point(lambda v: min(255, v * 2))), ImageOps.autocontrast(L).point(lambda v: max(0, v * 2 - 255)))
    # kenar kararması
    v = Image.new('L', (W, H), 0); d = ImageDraw.Draw(v)
    for i in range(60):
        d.rounded_rectangle((-W * .1 + i * 9, -H * .1 + i * 6, W * 1.1 - i * 9, H * 1.1 - i * 6), radius=300, outline=int(255 * (1 - i / 60) ** 1.6), width=12)
    v = v.filter(ImageFilter.GaussianBlur(40))
    return Image.composite(Image.new('RGB', (W, H), (25, 3, 4)), im, v.point(lambda x: int(x * .85)))

def kaba(mask, seed=5):
    # fırça kenarı: harf maskesinin kenarlarını pürüzlendir
    n = Image.effect_noise(mask.size, 90).filter(ImageFilter.GaussianBlur(1.2))
    m = mask.filter(ImageFilter.GaussianBlur(2.2))
    m = ImageChops.add(m, n, scale=1.0, offset=-128)
    return m.point(lambda x: 255 if x > 120 else 0).filter(ImageFilter.GaussianBlur(.7))

def yazi(txt, size, xy, anchor='lm', track=0):
    f = ImageFont.truetype(D + 'Cardo-Bold.ttf', size)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    if track:
        w = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
        x = xy[0] - (w / 2 if anchor[0] == 'm' else 0)
        for c in txt: d.text((x, xy[1]), c, font=f, fill=255, anchor='l' + anchor[1]); x += f.getlength(c) + track
    else:
        d.text(xy, txt, font=f, fill=255, anchor=anchor)
    return kaba(m)

def renk_uyum(fig, golge=(60, 6, 8), guc=.35):
    # figürün gölgelerini zeminin koyu kırmızısına çek, kontrast biraz artsın
    rgb = fig.convert('RGB'); a = fig.split()[3]
    rgb = ImageEnhance.Contrast(rgb).enhance(1.12)
    L = ImageOps.grayscale(rgb).point(lambda v: int(255 * (1 - v / 255) ** 1.5))
    rgb = Image.composite(Image.blend(rgb, Image.new('RGB', rgb.size, golge), guc), rgb, L)
    out = rgb.convert('RGBA'); out.putalpha(a); return out

def parilti(im, xy, r, renk=(255, 90, 20), guc=200):
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), fill=guc)
    g = g.filter(ImageFilter.GaussianBlur(r * .6))
    lay = Image.new('RGBA', (W, H), renk + (0,)); lay.putalpha(g)
    im.alpha_composite(lay)

def alt_kararma(fig, bas=.72):
    a = fig.split()[3]; g = Image.new('L', fig.size, 255); d = ImageDraw.Draw(g)
    for y in range(int(fig.height * bas), fig.height):
        d.line((0, y, fig.width, y), fill=int(255 * (1 - (y - fig.height * bas) / (fig.height * (1 - bas)))))
    fig.putalpha(ImageChops.multiply(a, g)); return fig

def temizle(fig, esik=40):
    # küçük kopuk parçaları (yarasa, gölge) at: en büyük bileşen dışında kalan opaklığı sil
    a = fig.split()[3].point(lambda v: 255 if v > esik else 0)
    import numpy as np
    from collections import deque
    A = np.array(a) > 0; h, w = A.shape; lab = np.zeros((h, w), np.int32); best = (0, 0); k = 0
    small = np.array(a.resize((w // 4, h // 4))) > 0; sh, sw = small.shape; lab = np.zeros((sh, sw), np.int32)
    for y in range(sh):
        for x in range(sw):
            if small[y, x] and not lab[y, x]:
                k += 1; q = deque([(y, x)]); lab[y, x] = k; n = 0
                while q:
                    cy, cx = q.popleft(); n += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and not lab[ny, nx]: lab[ny, nx] = k; q.append((ny, nx))
                if n > best[1]: best = (k, n)
    keep = Image.fromarray(((lab == best[0]) * 255).astype('uint8')).resize((w, h)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
    fig.putalpha(ImageChops.multiply(fig.split()[3], keep)); return fig

def koy(im, fig, s, xy):
    f = fig.resize((int(fig.width * s), int(fig.height * s)), Image.LANCZOS)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(f, (int(xy[0]), int(xy[1])), f)
    # gölge
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sa = lay.split()[3].filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .7))
    sh.putalpha(sa); im.alpha_composite(ImageChops.offset(sh, 14, 18)); im.alpha_composite(lay)

def murekkep(im, mask, renk=INK):
    lay = Image.new('RGBA', (W, H), renk + (0,)); lay.putalpha(mask); im.alpha_composite(lay)

# ---------- K1: Goya'nın keçisi sağda, solda büyük KÖTÜ ----------
goat = temizle(Image.open(D + 'goat_cut.png').convert('RGBA'))
goat = alt_kararma(renk_uyum(goat))
def k1(out, s=.80, gx=560, gy=-95, yazi_x=36, size=270):
    im = zemin().convert('RGBA')
    murekkep(im, yazi('KÖTÜ', size, (yazi_x, H // 2 + 20)))
    koy(im, goat, s, (gx, gy))
    ex, ey = gx + 668 * s, gy + 752 * s  # göz
    parilti(im, (ex, ey), 26, (255, 70, 10), 150); parilti(im, (ex, ey), 9, (255, 190, 80), 230)
    im.convert('RGB').save(out, quality=92)
k1(D + 'K1.jpg')

# ---------- K2: reference düzeni, keçi ortada, harfler arkasında ----------
def k2(out):
    im = zemin(seed=8).convert('RGBA')
    murekkep(im, yazi('KÖTÜ', 380, (W // 2, H // 2 + 30), 'mm', track=40))
    s = .80; gx, gy = W / 2 - 700 * s, -95
    koy(im, goat, s, (gx, gy))
    ex, ey = gx + 668 * s, gy + 752 * s
    parilti(im, (ex, ey), 26, (255, 70, 10), 150); parilti(im, (ex, ey), 9, (255, 190, 80), 230)
    im.convert('RGB').save(out, quality=92)
k2(D + 'K2.jpg')

# ---------- K3: Lévi'nin Baphomet'i, kırmızı-siyah gravür ----------
def k3(out):
    b = Image.open(D + 'baph_big.jpg').convert('L')
    b = b.crop((0, 237, 1274, 954)).resize((W, H), Image.LANCZOS)
    b = ImageOps.autocontrast(b, cutoff=1)
    # kağıt -> kırmızı, mürekkep -> siyah
    red = zemin(seed=11)
    im = Image.composite(red, Image.new('RGB', (W, H), INK), b.point(lambda v: int(255 * min(1, max(0, (v - 60) / 150)))))
    # yanlar ve alt kararır: ay hilali (kırmızı zeminde bayrağı çağrıştırmasın) ve göğüs kadraj dışında kalsın
    v = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(v)
    for x in range(W):
        t = abs(x - W * .52) / (W * .5); vd.line((x, 0, x, H), fill=int(255 * min(1, max(0, (t - .42) / .4)) ** 1.1))
    alt = Image.new('L', (W, H), 0); ad = ImageDraw.Draw(alt)
    for y in range(int(H * .62), H): ad.line((0, y, W, y), fill=int(250 * max(0, (y - H * .62) / (H * .38)) ** 1.3))
    v = ImageChops.lighter(v, alt).filter(ImageFilter.GaussianBlur(25))
    im = Image.composite(Image.new('RGB', (W, H), (12, 2, 3)), im, v)
    im = im.convert('RGBA')
    # gözler
    for ex, ey in ((615, 382), (731, 382)):
        parilti(im, (ex, ey), 20, (255, 60, 10), 170); parilti(im, (ex, ey), 6, (255, 200, 90), 240)
    im.convert('RGB').save(out, quality=92)
k3(D + 'K3.jpg')
