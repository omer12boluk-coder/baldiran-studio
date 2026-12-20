# Kapak E serisi (20 Ara): metin çocukların üstüne gelmez; D serisinden (üstte sarı başlık) farklı düzen.
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
B = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
K = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/959654824241/scratchpad/kare'
W, H = 1280, 720
A = lambda s: ImageFont.truetype(os.path.join(FD, 'Anton-Regular.ttf'), s)
LX = lambda s: ImageFont.truetype(os.path.join(FD, 'Lexend-VF.ttf'), s)
CREAM, RED = (239, 230, 212), (226, 72, 48)
def cover(im, w, h, fx=0.5, fy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
def shadow_text(im, xy, txt, f, fill, anchor='la', r=8):
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).text(xy, txt, font=f, fill=255, anchor=anchor)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * .75)))
    ImageDraw.Draw(im).text(xy, txt, font=f, fill=fill, anchor=anchor)
def grad(im, x0, x1, a0=235, a1=0):
    m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    for x in range(im.width):
        t = 0 if x <= x0 else 1 if x >= x1 else (x - x0) / (x1 - x0); d.line((x, 0, x, im.height), fill=int(a0 + (a1 - a0) * t))
    im.paste((8, 8, 10), (0, 0), m)

# E1: Ralph'in yüzü sağda, solda sayılar
im = cover(ImageOps.grayscale(Image.open(f'{K}/big_ralph.png')).convert('RGB'), W, H, 0.5, 0.35)
im = Image.new('RGB', (W, H), 0); r = ImageOps.grayscale(Image.open(f'{K}/big_ralph.png')).convert('RGB')
r = cover(r, 820, H, 0.5, 0.3); r = ImageEnhance.Contrast(r).enhance(1.15); im.paste(r, (W - 820, 0)); grad(im, 460, 760)
y = 70
for big, small, col in (('6', 'ÇOCUK', CREAM), ('15', 'AY', CREAM), ('0', 'ÖLÜ', RED)):
    shadow_text(im, (70, y), big, A(170), col); w = ImageDraw.Draw(im).textlength(big, font=A(170))
    shadow_text(im, (70 + w + 22, y + 118), small, A(62), col); y += 200
im.save(os.path.join(B, 'E1.jpg'), quality=92)

# E2: solda romanın domuz başı (soğuk, gri), sağda gerçek ateş (renkli); çapraz ayrım
L = Image.new('RGB', (W, H)); L.paste(ImageOps.grayscale(cover(Image.open(f'{K}/big_domuzbasi.png').convert('RGB'), 720, H, 0.62, 0.25)).convert('RGB'), (0, 0))
L = ImageEnhance.Brightness(L).enhance(0.8)
R = Image.new('RGB', (W, H)); R.paste(cover(Image.open(f'{K}/big_atesk.png').convert('RGB'), 680, H, 0.5, 0.5), (600, 0)); R = ImageEnhance.Color(R).enhance(1.2)
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(700, 0), (W, 0), (W, H), (560, H)], fill=255)
im = L.copy(); im.paste(R, (0, 0), m); d = ImageDraw.Draw(im); d.line((700, 0, 560, H), fill=CREAM, width=6)
shadow_text(im, (40, 655), 'ROMAN', A(84), CREAM, 'ls')
shadow_text(im, (1240, 655), 'GERÇEK', A(84), (255, 196, 120), 'rs')
im.save(os.path.join(B, 'E2.jpg'), quality=92)

# E3: tam ekran gerçek ateş, solda tek cümle
im = Image.new('RGB', (W, H)); im.paste(cover(Image.open(f'{K}/big_atesk.png').convert('RGB'), 760, H, 0.5, 0.55), (520, 0)); grad(im, 500, 700, 255, 0); im = ImageEnhance.Color(im).enhance(1.2)
shadow_text(im, (70, 250), 'ATEŞ', A(150), CREAM); shadow_text(im, (70, 420), '15 AY', A(150), (255, 196, 120))
shadow_text(im, (76, 600), 'HİÇ SÖNMEDİ', A(70), CREAM)
im.save(os.path.join(B, 'E3.jpg'), quality=92)
print('ok')
