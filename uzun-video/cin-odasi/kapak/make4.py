# Çin Odası kapakları, 4. tur (13 Ara): Ömer D/E/F'yi beğenmedi, "Portal kanalına bak" dedi.
# Portal kapaklarının ortak dili: tek büyük kelime (gümüş, kalın, harf aralıklı, siyah kontur),
# tek büyük ve duygulu yüz (çoğu zaman tablo), tırnaklı tek cümle + kamera çerçevesi (REC),
# ya da yan yana "FİLM / GERÇEK" karşılaştırması. Kırmızı-siyah tek renk sık kullanılıyor.
# Tablolar Commons (kamu malı): Rembrandt açık ağızlı otoportre 1630 (NGA), Gerrit Dou "Mum ışığında astronom",
# Georges de La Tour "Kandilli Magdalena". Kaynak klasörü argv[1], çıkış argv[2].
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'montaj'))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops
import ortak
from ortak import W, H, cover
SRC, OUT = sys.argv[1], sys.argv[2]
INTER = '/usr/share/fonts/opentype/inter/'
FA = lambda s: ImageFont.truetype(ortak.FON + 'Anton-Regular.ttf', s)
FI = lambda s, w='ExtraBold': ImageFont.truetype(INTER + f'Inter-{w}.otf', s)
RED = (226, 24, 32); YEL = (255, 196, 0)

def spaced(d, txt, f, track):
    ws = [f.getlength(c) for c in txt]; return sum(ws) + track * (len(txt) - 1), ws
def krom(base, txt, cy, size=150, track=10, maxw=1200):
    """Portal tarzı gümüş başlık: dikey gümüş geçiş, siyah kontur, koyu gölge."""
    f = FA(size); d0 = ImageDraw.Draw(base)
    while spaced(d0, txt, f, track)[0] > maxw: size -= 4; f = FA(size)
    tw, ws = spaced(d0, txt, f, track); x0 = (W - tw) / 2
    m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m); x = x0
    for c, w in zip(txt, ws): dm.text((x, cy), c, font=f, fill=255, anchor='lm'); x += w + track
    st = m.filter(ImageFilter.MaxFilter(9)); sh = st.filter(ImageFilter.GaussianBlur(12))
    base.paste(Image.new('RGB', (W, H), (0, 0, 0)), (0, 6), ImageChops.multiply(sh, Image.new('L', (W, H), 210)))
    base.paste(Image.new('RGB', (W, H), (8, 8, 10)), (0, 0), st)
    bb = m.getbbox(); g = Image.new('RGB', (W, H))
    for y in range(bb[1], bb[3]):
        u = (y - bb[1]) / max(1, bb[3] - bb[1])
        v = 255 - int(95 * min(1, abs(u - 0.58) * -2 + 1)) if 0.3 < u < 0.86 else (252 if u <= 0.3 else 220)
        g.paste((v, v, v + 4 if v < 251 else 255), (0, y, W, y + 1))
    base.paste(g, (0, 0), m)
def vignette(im, k=0.75):
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-W * .25, -H * .3, W * 1.25, H * 1.35), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(140)); dark = Image.new('RGB', (W, H), (0, 0, 0))
    return Image.composite(im, Image.blend(im, dark, k), v)

# G: kırmızı-siyah Rembrandt yüzü + "ANLIYOR MU?"
r = Image.open(SRC + '/rembrandt.jpg').convert('L')
r = r.crop((int(r.width * .02), int(r.height * .06), int(r.width * .96), int(r.height * .70)))
r = ImageOps.autocontrast(r, cutoff=1); k = W / r.width; r = r.resize((W, int(r.height * k)), Image.LANCZOS)
face = Image.new('L', (W, H), 255); face.paste(r, (0, 300 - int(0.24 * 3412 * k)))   # gözler ~y=300, ağız görünür
lut = [(int(c[0] * t), int(c[1] * t), int(c[2] * t)) for t in [min(1, (i / 255) ** 1.4 * 1.05) for i in range(256)] for c in [(196, 18, 24)]]
G = Image.merge('RGB', [face.point([l[0] for l in lut]), face.point([l[1] for l in lut]), face.point([l[2] for l in lut])])
G = vignette(G, .55); top = Image.new('L', (W, H), 0); ImageDraw.Draw(top).rectangle((0, 0, W, 210), fill=170)
G.paste((0, 0, 0), (0, 0), top.filter(ImageFilter.GaussianBlur(60)))
krom(G, 'ANLIYOR MU?', 112, 168, 12)
G.save(OUT + '/G.jpg', quality=92)

# H: La Tour, gece mum ışığında yalnız kadın + kamera çerçevesi + tırnaklı cümle
L = cover(SRC + '/latour.jpg', W, H, .5, .12, 1.0)
L = vignette(L, .35); d = ImageDraw.Draw(L)
c, s, w = (255, 255, 255), 54, 5
for (x, y, dx, dy) in [(40, 40, 1, 1), (W - 40, 40, -1, 1), (40, H - 40, 1, -1), (W - 40, H - 40, -1, -1)]:
    d.line([(x, y + dy * s), (x, y), (x + dx * s, y)], fill=c, width=w)
d.rounded_rectangle((70, H - 100, 128, H - 72), 5, outline=c, width=4); d.rectangle((76, H - 94, 108, H - 78), fill=c); d.rectangle((129, H - 91, 134, H - 81), fill=c)
d.text((W - 150, H - 86), 'REC', font=FI(30, 'Bold'), fill=c, anchor='lm'); d.ellipse((W - 88, H - 98, W - 64, H - 74), fill=(235, 30, 36))
Li = L.convert('RGBA')
def satir(base, xy, txt, f, fill, stroke=0, sfill=None):
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 6), txt, font=f, fill=(0, 0, 0, 220), stroke_width=stroke)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(base).text(xy, txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
satir(Li, (92, 300), '“seni çok iyi', FI(74, 'Bold'), (255, 255, 255))
satir(Li, (92, 392), 'ANLIYORUM.”', FI(104, 'Black') if os.path.exists(INTER + 'Inter-Black.otf') else FI(104), RED, 4, (255, 255, 255))
Li.convert('RGB').save(OUT + '/H.jpg', quality=92)

# I: SANDIĞIN / GERÇEK karşılaştırması
I = Image.new('RGB', (W, H)); hw = W // 2
sol = cover(SRC + '/latour.jpg', hw, H, .7, .2, 1.4).filter(ImageFilter.GaussianBlur(22))
sol = Image.blend(sol, Image.new('RGB', sol.size, (8, 8, 12)), .55).convert('RGBA')
def balon(img, txt, y, sag_mi):
    f = FI(46, 'SemiBold'); dd = ImageDraw.Draw(img); lines = txt.split('\n')
    tw = max(dd.textlength(l, font=f) for l in lines); lh = 58; bw, bh = tw + 56, lh * len(lines) + 36
    x = hw - 40 - bw if sag_mi else 40; col = (10, 132, 255) if sag_mi else (58, 58, 62)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x, y + 8, x + bw, y + bh + 8), 34, fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    dd.rounded_rectangle((x, y, x + bw, y + bh), 34, fill=col)
    for i, l in enumerate(lines): dd.text((x + 28, y + 18 + i * lh), l, font=f, fill=(255, 255, 255))
balon(sol, 'Bu aralar kimse\nbeni anlamıyor.', 120, True)
balon(sol, 'Seni çok iyi\nanlıyorum.', 330, False)
sol = sol.convert('RGB')
sag = cover(SRC + '/dou.jpg', hw, H, .47, .58, 2.15)
I.paste(sol, (0, 0)); I.paste(sag, (hw, 0)); d = ImageDraw.Draw(I); d.rectangle((hw - 4, 0, hw + 4, H), fill=(255, 255, 255))
def etiket(cx, txt, col):
    f = FI(64, 'ExtraBold'); b = d.textbbox((0, 0), txt, font=f); tw, th = b[2] - b[0], b[3] - b[1]
    x0, y0 = cx - tw / 2 - 22, H - 150; d.rectangle((x0, y0, x0 + tw + 44, y0 + th + 34), fill=(0, 0, 0))
    d.text((x0 + 22 - b[0], y0 + 17 - b[1]), txt, font=f, fill=col)
etiket(hw / 2, 'SANDIĞIN', (255, 255, 255)); etiket(hw + hw / 2, 'GERÇEK', YEL)
I.save(OUT + '/I.jpg', quality=92)

# karşılaştırma sayfası (telefonda alt alta)
sh = Image.new('RGB', (640, 3 * 360 + 2 * 12), (255, 255, 255))
for i, n in enumerate('GHI'):
    im = Image.open(OUT + f'/{n}.jpg').resize((640, 360), Image.LANCZOS); sh.paste(im, (0, i * 372))
    dd = ImageDraw.Draw(sh); dd.rectangle((598, i * 372 + 8, 632, i * 372 + 46), fill=(255, 255, 255)); dd.text((615, i * 372 + 27), n, font=FI(28, 'Bold'), fill=(0, 0, 0), anchor='mm')
sh.save(OUT + '/sheet4.jpg', quality=88)
