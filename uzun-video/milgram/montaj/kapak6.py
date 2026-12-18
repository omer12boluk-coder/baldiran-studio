# Milgram kapak v6 (Ömer'in beğendiği "Ikiru" tarzı): siyah-beyaz film karesi, yüz sağda,
# sol karanlık, serif yazı: beyaz düz satır + kırmızı italik satır.
#   python3 kapak6.py <experimenter.mp4>   -> out/kapak6_{A,B,C}.jpg + out/kapak6_hepsi.jpg
import sys, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

SRC = sys.argv[1]
FON = '/home/user/baldiran-studio/uzun-video/theseus/fonts/'
W, H = 1280, 720
KREM, KIR = (238, 232, 220), (196, 58, 46)

def kare(t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1',
                          '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(raw)).convert('RGB')

def sb(im, box, x0, gen):
    """Kırp, siyah-beyaza çevir, büyüt, sağa yerleştir; solu karart; ince film greni."""
    im = im.crop(box)
    g = ImageOps.grayscale(im)
    g = ImageOps.autocontrast(g, cutoff=1)
    g = ImageEnhance.Contrast(g).enhance(1.25)
    g = ImageEnhance.Brightness(g).enhance(1.12)
    h = H; w = int(gen)
    g = g.resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
    tuval = Image.new('L', (W, H), 0); tuval.paste(g, (x0, 0))
    a = np.asarray(tuval).astype(np.float32)
    # soldan sağa karartma: x0 civarında yumuşak geçiş, solda neredeyse siyah
    xs = np.arange(W, dtype=np.float32)
    m = np.clip((xs - x0) / 380.0, 0, 1) ** 1.3          # görüntünün sol kenarında tam siyah: çizgi kalmaz
    a *= m[None, :]
    # alt-üst hafif vinyet
    ys = np.arange(H, dtype=np.float32)
    a *= (1 - 0.35 * (np.abs(ys - H / 2) / (H / 2)) ** 2)[:, None]
    a += np.random.default_rng(3).normal(0, 6, a.shape)          # gren
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')

def yaz(im, ust, alt, x=70, y=250, b1=118, b2=124):
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(FON + 'Cardo-Bold.ttf', b1)
    f2 = ImageFont.truetype(FON + 'Cardo-Italic.ttf', b2)
    d.text((x, y), ust, font=f1, fill=KREM)
    d.text((x + 10, y + int(b1 * 1.05)), alt, font=f2, fill=KIR, stroke_width=2, stroke_fill=KIR)
    return im

ag = kare(822.0)     # başını tutmuş, ağlıyor
du = kare(828.0)     # elleri kenetli, yüzü görünür

A = yaz(sb(du, (120, 0, 640, 360), 460, 720 * 520 / 360), 'Basar', 'mıydın?')
B = yaz(sb(ag, (170, 0, 640, 360), 480, 720 * 470 / 360), 'Basar', 'mıydın?')
C = yaz(sb(du, (120, 0, 640, 360), 460, 720 * 520 / 360), 'Sadece', 'emir aldı.', y=240, b1=112, b2=112)

for k, im in zip('ABC', (A, B, C)):
    im.save(f'out/kapak6_{k}.jpg', quality=92)
s = Image.new('RGB', (W, H * 3 + 40), (255, 255, 255))
for i, im in enumerate((A, B, C)): s.paste(im, (0, i * (H + 20)))
s.save('out/kapak6_hepsi.jpg', quality=85)
print('ok')
