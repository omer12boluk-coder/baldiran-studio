# Çin Odası kapakları, 7. tur (13 Ara): Ömer ilk G'yi (kırmızı Rembrandt + "ANLIYOR MU?") geri seçti, "biraz oyna" dedi.
# Fikir aynı kalır; küçük oynamalar: GA bir göz yapay zekâ ışığı gibi parlıyor + ince devre çizgisi,
# GB gözlere daha yakın kadraj + daha sert kontrast/doku + parlayan göz, GC özgün G + küçük yapay zekâ mesaj balonu.
import sys, os, random
SRC, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], SRC, '/tmp/_m4']; os.makedirs('/tmp/_m4', exist_ok=True)
import importlib.util
spec = importlib.util.spec_from_file_location('m4', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make4.py'))
m4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m4)
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
W, H, face = m4.W, m4.H, m4.face
GOZ_SOL, GOZ_SAG = (520, 328), (778, 288)   # G'de göz bebekleri

def duo(f, gamma=1.4, kaz=1.05):
    lut = [min(1, (i / 255) ** gamma * kaz) for i in range(256)]
    return Image.merge('RGB', [f.point([int(c * t) for t in lut]) for c in (196, 18, 24)])
def bitir(im, ad):
    im = m4.vignette(im, .55); top = Image.new('L', (W, H), 0); ImageDraw.Draw(top).rectangle((0, 0, W, 210), fill=170)
    im.paste((0, 0, 0), (0, 0), top.filter(ImageFilter.GaussianBlur(60)))
    m4.krom(im, 'ANLIYOR MU?', 112, 168, 12); im.save(OUT + f'/{ad}.jpg', quality=92); return im
def led_goz(im, c, r=20, cizgi=True):
    x, y = c; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    hale = m.filter(ImageFilter.GaussianBlur(r * 1.6)).point(lambda v: min(255, v * 3))
    im.paste((255, 40, 30), (0, 0), hale)
    ic = Image.new('L', (W, H), 0); ImageDraw.Draw(ic).ellipse((x - r * .55, y - r * .55, x + r * .55, y + r * .55), fill=255)
    im.paste((255, 235, 225), (0, 0), ic.filter(ImageFilter.GaussianBlur(2)))
    hal = Image.new('L', (W, H), 0); ImageDraw.Draw(hal).ellipse((x - r * 1.25, y - r * 1.25, x + r * 1.25, y + r * 1.25), outline=255, width=2)
    im.paste((255, 120, 100), (0, 0), hal)
    if cizgi:   # gözden sağa doğru ince devre çizgisi
        cz = Image.new('L', (W, H), 0); dc = ImageDraw.Draw(cz)
        p = [(x + r * 1.3, y), (x + 90, y), (x + 120, y + 30), (x + 230, y + 30), (x + 255, y + 55), (W, y + 55)]
        dc.line(p, fill=255, width=2); dc.ellipse((x + 116, y + 26, x + 124, y + 34), fill=255)
        p2 = [(x + 90, y), (x + 115, y - 25), (x + 200, y - 25)]; dc.line(p2, fill=255, width=2); dc.ellipse((p2[-1][0] - 5, p2[-1][1] - 5, p2[-1][0] + 5, p2[-1][1] + 5), outline=255, width=2)
        im.paste((255, 60, 50), (0, 0), cz.filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, v * 3)))
        im.paste((255, 225, 215), (0, 0), cz)
    return im

GA = bitir(led_goz(duo(face), GOZ_SAG), 'GA')

# GB: gözlere yakın, sert kontrast, kâğıt dokusu
z = 1.3; cx, cy = 650, 310
fz = face.resize((int(W * z), int(H * z)), Image.LANCZOS).crop((int(cx * z - cx), int(cy * z - cy) - 20, int(cx * z - cx) + W, int(cy * z - cy) - 20 + H))
fz = ImageOps.autocontrast(fz, cutoff=2)
rnd = random.Random(5); doku = Image.effect_noise((W, H), 28).filter(ImageFilter.GaussianBlur(.6))
fz = ImageChops.multiply(fz, doku.point(lambda v: 200 + v // 5))
gz = lambda p: (int(cx + (p[0] - cx) * z), int(cy + (p[1] - cy) * z) + 20)
GB = bitir(led_goz(duo(fz, 1.6, 1.1), gz(GOZ_SAG), 25), 'GB')

# GC: özgün G + küçük yapay zekâ balonu
GC = duo(face); GC = m4.vignette(GC, .55)
b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(b); f1 = m4.FI(40, 'Bold'); f0 = m4.FI(22, 'SemiBold')
bx, by, bw, bh = 870, 520, 360, 128
db.rounded_rectangle((bx + 6, by + 8, bx + bw + 6, by + bh + 8), 30, fill=(0, 0, 0, 150))
db.rounded_rectangle((bx, by, bx + bw, by + bh), 30, fill=(242, 242, 245, 255))
db.polygon([(bx + 24, by + bh - 6), (bx - 6, by + bh + 26), (bx + 70, by + bh - 6)], fill=(242, 242, 245, 255))
db.text((bx + 28, by + 22), 'Seni çok iyi', font=f1, fill=(20, 20, 24)); db.text((bx + 28, by + 68), 'anlıyorum.', font=f1, fill=(20, 20, 24))
db.text((bx + 8, by - 32), 'Yapay zekâ', font=f0, fill=(255, 255, 255))
GC = GC.convert('RGBA'); GC.alpha_composite(b); GC = GC.convert('RGB')
top = Image.new('L', (W, H), 0); ImageDraw.Draw(top).rectangle((0, 0, W, 210), fill=170)
GC.paste((0, 0, 0), (0, 0), top.filter(ImageFilter.GaussianBlur(60))); m4.krom(GC, 'ANLIYOR MU?', 112, 168, 12); GC.save(OUT + '/GC.jpg', quality=92)

sw = 640; sh = int(H * sw / W); fl = m4.FI(36)
sheet = Image.new('RGB', (sw, sh * 3 + 16), (255, 255, 255))
for i, (im, ad) in enumerate([(GA, 'GA'), (GB, 'GB'), (GC, 'GC')]):
    y = i * (sh + 8); sheet.paste(im.resize((sw, sh), Image.LANCZOS), (0, y))
    d = ImageDraw.Draw(sheet); d.rectangle((0, y + sh - 52, 76, y + sh), fill=(0, 0, 0)); d.text((10, y + sh - 48), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet7.jpg', quality=90)
