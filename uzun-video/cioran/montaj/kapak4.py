# Cioran kapak v4: tek tablo/yüz + tek güçlü söz (hassas kelime yok, Ömer 18 Ara).
#   python3 kapak4.py            -> out/kapak4_A.jpg, out/kapak4_B.jpg, out/kapak4_C.jpg, out/kapak4_hepsi.jpg
#   A: Munch "Melankoli" + "MUTSUZLUĞUNU SEV."   B: Friedrich "Deniz Kıyısındaki Keşiş" + "ANLAMSIZ"
#   C: Cioran'ın yüzü (siyah-beyaz, sert) + "DOĞMAK / BİR HATAYDI"
import sys, os, subprocess, io
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus'))
from r2 import F, ANT, FIR
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import plan
KOK = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720
CARB = 'Cardo-Bold.ttf'
KREM, ALTIN, KIRMIZI = (244, 236, 222), (222, 178, 92), (214, 48, 40)

def kirp(im, ax=.5, ay=.5):
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - W) * ax); y = round((im.height - H) * ay)
    return im.crop((x, y, x + W, y + H))

def golgeli(fr, xy, s, f, renk, golge=12, merkez=False):
    d = ImageDraw.Draw(fr)
    if merkez: xy = (round(xy[0] - d.textlength(s, font=f) / 2), xy[1])
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 6), s, font=f, fill=(0, 0, 0, 230))
    sh = sh.filter(ImageFilter.GaussianBlur(golge)); fr.paste(sh, (0, 0), sh); ImageDraw.Draw(fr).text(xy, s, font=f, fill=renk)

def karart(fr, x0, x1, guc=.85):
    """x0'dan x1'e doğru soldan sağa açılan karartma."""
    a = np.asarray(fr, np.float32); xx = np.arange(W)[None, :, None]
    m = 1 - guc * np.clip((x1 - xx) / max(1, x1 - x0), 0, 1)
    return Image.fromarray(np.clip(a * m, 0, 255).astype(np.uint8))

def vinyet(fr, g=.5):
    yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(1.12 - np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * g * 2, .35, 1)[..., None]
    return Image.fromarray(np.clip(np.asarray(fr, np.float32) * v, 0, 255).astype(np.uint8))

def sigdir(metin, font_adi, boy, genislik):
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    while d.textlength(metin, font=F(font_adi, boy)) > genislik: boy -= 4
    return F(font_adi, boy), boy

# A — Munch, Melankoli: adam sağda, sol yarı karanlık, söz solda
im = Image.open(os.path.join(KOK, 'img', 'melankoli.jpg')).convert('RGB')
fr = kirp(im, .62, 1.0); fr = ImageEnhance.Contrast(fr).enhance(1.08)
fr = karart(fr, 120, 720, .82); fr = vinyet(fr, .45)
f1, b1 = sigdir('MUTSUZLUĞUNU', CARB, 150, 640)
golgeli(fr, (60, 200), 'MUTSUZLUĞUNU', f1, KREM)
f2, _ = sigdir('SEV.', CARB, 230, 640)
golgeli(fr, (56, 200 + b1 + 6), 'SEV.', F(CARB, 230), KIRMIZI)
fr.save(os.path.join(KOK, 'out', 'kapak4_A.jpg'), quality=93)

# B — Friedrich, Deniz Kıyısındaki Keşiş: uçsuz gök, minicik insan, gökte tek kelime
im = Image.open(os.path.join(KOK, 'img', 'monch.jpg')).convert('RGB')
fr = kirp(im, .45, 1.0); fr = ImageEnhance.Contrast(fr).enhance(1.15); fr = ImageEnhance.Brightness(fr).enhance(.92)
fr = vinyet(fr, .35)
f, b = sigdir('ANLAMSIZ', CARB, 260, 1100)
golgeli(fr, (W / 2, 150), 'ANLAMSIZ', f, KREM, 16, merkez=True)
fr.save(os.path.join(KOK, 'out', 'kapak4_B.jpg'), quality=93)

# C — Cioran'ın yüzü: siyah-beyaz, sert ışık, sağda; solda söz
def kare(t):
    bb = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', plan.SRC['li'], '-frames:v', '1', '-vf',
                         'scale=1416:1080:flags=bicubic,gblur=sigma=1.2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(bb)).convert('RGB')
t = float(os.environ.get('YUZ_T', 2285))
yuz = kare(t).convert('L'); yuz = ImageEnhance.Contrast(yuz).enhance(1.2)
a = np.asarray(yuz, np.float32) / 255; a = np.clip((a - .06) / .9, 0, 1) ** 1.1
a = a + np.random.default_rng(7).normal(0, .035, a.shape)   # film greni: düşük çözünürlüğü saklar
yuz = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGB')
fr = Image.new('RGB', (W, H), (8, 8, 10))
y2 = yuz.resize((round(yuz.width * H * 1.08 / yuz.height), round(H * 1.08)), Image.LANCZOS)
fr.paste(y2, (W - y2.width + 160, -30))
fr = karart(fr, 330, 760, .97); fr = vinyet(fr, .4)
golgeli(fr, (60, 170), 'DOĞMAK', F(ANT, 190), KREM)
f2, _ = sigdir('BİR HATAYDI', ANT, 150, 600)
golgeli(fr, (60, 400), 'BİR HATAYDI', f2, KIRMIZI)
fr.save(os.path.join(KOK, 'out', 'kapak4_C.jpg'), quality=93)

ims = [Image.open(os.path.join(KOK, 'out', f'kapak4_{k}.jpg')) for k in 'ABC']
s = Image.new('RGB', (W, H * 3 + 40), (255, 255, 255))
for i, im in enumerate(ims): s.paste(im, (0, i * (H + 20)))
s.save(os.path.join(KOK, 'out', 'kapak4_hepsi.jpg'), quality=88); print('tamam')
