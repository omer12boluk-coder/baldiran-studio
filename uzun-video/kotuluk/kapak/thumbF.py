# Ferah tarz kapak denemeleri (kod, kredisiz). 1280x720. python3 thumbF.py -> taslak-F*.jpg
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kurgu'))
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import ferah as FR
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kurgu')
OUT = os.path.dirname(os.path.abspath(__file__))
TW, TH = 1280, 720
WHITE = (244, 242, 236); RED = (222, 58, 46)

def crop(im, cx, cy, w):
    h = w * 9 / 16; return im.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((TW, TH), Image.LANCZOS)
def dark_side(img, left=True, k=0.85, frac=0.6):
    g = Image.linear_gradient('L').rotate(-90 if left else 90, expand=True).resize((int(TW * frac), TH))
    lay = Image.new('RGBA', g.size, (8, 9, 12, 255)); lay.putalpha(g.point(lambda p: int(p * k)))
    img.alpha_composite(lay, (0 if left else TW - g.width, 0))
def T(img, xy, s, size, col=WHITE, w='Medium', anchor='lm', track=0, shadow=True):
    f = FR.J(size, w)
    if shadow:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 5), s, font=f, fill=(0, 0, 0, 200), anchor=anchor)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    if track:
        x, y = xy; tw = sum(f.getlength(c) + track for c in s) - track
        if anchor[0] == 'm': x -= tw / 2
        d = ImageDraw.Draw(img)
        for c in s: d.text((x, y), c, font=f, fill=col, anchor='l' + anchor[1]); x += f.getlength(c) + track
    else:
        ImageDraw.Draw(img).text(xy, s, font=f, fill=col, anchor=anchor)

cab = Image.open(os.path.join(K, 'cabanel.jpg')).convert('RGB')
EX, EY = 0.346 * cab.width, 0.332 * cab.height

# F1: Cabanel'in gözü sağda, solda büyük "KÖTÜ" + küçük soru
img = crop(cab, EX - 380, EY + 60, 1700).convert('RGBA')
img = Image.blend(img, Image.new('RGBA', img.size, (0, 0, 0, 255)), 0.15); dark_side(img, True, 0.9, 0.62)
T(img, (70, 300), 'KÖTÜ', 230, WHITE, 'Medium', 'lm', 6)
ImageDraw.Draw(img).line([(78, 430), (400, 430)], fill=RED, width=5)
T(img, (74, 500), 'yapan ne?', 70, (220, 216, 208), 'Light', 'lm')
img.convert('RGB').save(os.path.join(OUT, 'taslak-F1-ferah-goz.jpg'), quality=92)

# F2: göz çok yakın, ortada tek kelime, kırmızı ince çerçeve
img = crop(cab, EX + 40, EY + 20, 900).convert('RGBA')
img = Image.blend(img, Image.new('RGBA', img.size, (0, 0, 0, 255)), 0.35)
lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle([0, 470, TW, TH], fill=(0, 0, 0, 170)); img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))
T(img, (640, 590), 'NEDEN KÖTÜ?', 150, WHITE, 'Medium', 'mm', 10)
img.convert('RGB').save(os.path.join(OUT, 'taslak-F2-ferah-yakin.jpg'), quality=92)

# F3: Vlad portresi sağda keskin, solda bulanık + yazı
v = Image.open(os.path.join(K, 'gorsel', 'k2', 'vlad_ambras.jpg')).convert('RGB')
bgim = v.crop((0, 400, 3033, 400 + 1706)).resize((TW, TH)).filter(ImageFilter.GaussianBlur(30))
bgim = ImageEnhance.Color(bgim).enhance(0.5); img = Image.blend(bgim, Image.new('RGB', (TW, TH), (8, 9, 12)), 0.55).convert('RGBA')
p = v.crop((500, 250, 2700, 3000)); p = p.resize((int(p.width * TH / p.height), TH), Image.LANCZOS)
img.paste(p, (TW - p.width, 0)); dark_side(img, True, 0.95, 0.75)
T(img, (70, 280), 'KÖTÜ', 210, WHITE, 'Medium', 'lm', 6)
T(img, (74, 420), 'doğulur mu?', 64, (220, 216, 208), 'Light', 'lm')
ImageDraw.Draw(img).polygon([(84, 500), (94, 510), (84, 520), (74, 510)], fill=RED)
img.convert('RGB').save(os.path.join(OUT, 'taslak-F3-ferah-vlad.jpg'), quality=92)

ims = [Image.open(os.path.join(OUT, n)) for n in ['kapak-secilen.jpg', 'taslak-F1-ferah-goz.jpg', 'taslak-F2-ferah-yakin.jpg', 'taslak-F3-ferah-vlad.jpg']]
sh = Image.new('RGB', (1280 * 2 + 30, 720 * 2 + 30), (40, 40, 40))
for i, im in enumerate(ims): sh.paste(im.resize((1280, 720)), (10 + (i % 2) * 1290, 10 + (i // 2) * 730))
sh.save(os.path.join(OUT, 'karsilastirma-ferah.jpg'), quality=88)
