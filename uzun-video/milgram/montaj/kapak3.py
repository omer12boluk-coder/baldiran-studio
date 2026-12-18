# Milgram kapakları — Çin Odası'nda tutan "G" dili (make4.py): kırmızı-siyah gravür yüz + üstte gümüş tek soru.
# Yüzler Obedience (1962) arşiv karelerinden; gravür çizgisi kodla (parlaklığa göre kalınlaşan yatay çizgiler).
#   python3 kapak3.py  -> out/kapak3_{A,B,C}.jpg + out/kapak3_hepsi.jpg
import os, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops, ImageEnhance
import plan
KOK = os.path.dirname(os.path.abspath(__file__)); FON = os.path.join(KOK, '..', '..', 'theseus', 'fonts') + '/'
W, H = 1280, 720
FA = lambda s: ImageFont.truetype(FON + 'Anton-Regular.ttf', s)
KIRMIZI = (196, 18, 24)

def kare(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', plan.SRC['ob'], '-frames:v', '1', '-vf', 'hqdn3d=3:3:4:4',
                        '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('L')

def gravur(g, aralik=7.0, egim=0.0):
    """Gri görüntüyü gravür gibi yatay çizgilere çevirir: koyu yerde çizgi kalın, açık yerde ince. 0=mürekkep, 255=kâğıt."""
    a = np.asarray(g, np.float32) / 255
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    dalga = 0.5 + 0.5 * np.cos(2 * np.pi * (yy + egim * xx + 2.0 * np.sin(xx / 90)) / aralik)
    # mürekkep: karanlık arttıkça çizgi kalınlaşır; çok karanlıkta tam dolu
    murekkep = (1 - a) ** 1.1 * 1.15 > dalga
    return Image.fromarray(np.where(murekkep, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))

def yuz(t, kutu, ust=0):
    g = kare(t); w, h = g.size
    g = g.crop((int(kutu[0] * w), int(kutu[1] * h), int(kutu[2] * w), int(kutu[3] * h)))
    g = ImageOps.autocontrast(g, cutoff=1.5); g = ImageEnhance.Contrast(g).enhance(1.35)
    k = W / g.width; g = g.resize((W, int(g.height * k)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(4, 140, 2))
    zem = Image.new('L', (W, H), 255); zem.paste(g, (0, ust)); return zem

def boya(gri):
    lut = [tuple(int(c * min(1, (i / 255) ** 1.2 * 1.05)) for c in KIRMIZI) for i in range(256)]
    return Image.merge('RGB', [gri.point([l[q] for l in lut]) for q in range(3)])

def vinyet(im, k=.55):
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-W * .25, -H * .3, W * 1.25, H * 1.35), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(140)); return Image.composite(im, Image.blend(im, Image.new('RGB', (W, H)), k), v)

def krom(base, txt, cy, size=168, track=12, maxw=1200):
    """make4.py'deki gümüş başlık: dikey gümüş geçiş, siyah kontur, koyu gölge."""
    f = FA(size)
    def olc(f): ws = [f.getlength(c) for c in txt]; return sum(ws) + track * (len(txt) - 1), ws
    while olc(f)[0] > maxw: size -= 4; f = FA(size)
    tw, ws = olc(f); x = (W - tw) / 2
    m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
    for c, w in zip(txt, ws): dm.text((x, cy), c, font=f, fill=255, anchor='lm'); x += w + track
    st = m.filter(ImageFilter.MaxFilter(9)); sh = st.filter(ImageFilter.GaussianBlur(12))
    base.paste(Image.new('RGB', (W, H), (0, 0, 0)), (0, 6), ImageChops.multiply(sh, Image.new('L', (W, H), 210)))
    base.paste(Image.new('RGB', (W, H), (8, 8, 10)), (0, 0), st)
    bb = m.getbbox(); g = Image.new('RGB', (W, H))
    for y in range(bb[1], bb[3]):
        u = (y - bb[1]) / max(1, bb[3] - bb[1])
        v = 255 - int(95 * min(1, abs(u - 0.58) * -2 + 1)) if 0.3 < u < 0.86 else (252 if u <= 0.3 else 220)
        g.paste((v, v, min(255, v + 4)), (0, y, W, y + 1))
    base.paste(g, (0, 0), m)

def kapak(t, kutu, ust, yazi, cizgi=True):
    gri = yuz(t, kutu, ust)
    if cizgi: gri = gravur(gri)
    im = vinyet(boya(gri))
    top = Image.new('L', (W, H), 0); ImageDraw.Draw(top).rectangle((0, 0, W, 210), fill=170)
    im.paste((0, 0, 0), (0, 0), top.filter(ImageFilter.GaussianBlur(60)))
    krom(im, yazi, 112); return im

if __name__ == '__main__':
    os.makedirs(os.path.join(KOK, 'out'), exist_ok=True)
    secim = {
        'A': (35 * 60 + 18, (.30, .0, .80, .66), -40, 'BASAR MIYDIN?'),     # terleyen yüz
        'B': (22 * 60, (.12, .02, .78, .78), -60, 'BASAR MIYDIN?'),         # başını tutan adam
        'C': (35 * 60 + 18, (.30, .0, .80, .66), -40, '450 VOLT'),
    }
    ims = []
    for n, (t, kutu, ust, yazi) in secim.items():
        im = kapak(t, kutu, ust, yazi); im.save(os.path.join(KOK, 'out', f'kapak3_{n}.jpg'), quality=92); ims.append(im)
    s = Image.new('RGB', (W, H * len(ims) + 20 * (len(ims) - 1)), (255, 255, 255))
    for i, im in enumerate(ims): s.paste(im, (0, i * (H + 20)))
    s.resize((W // 2, s.height // 2)).save(os.path.join(KOK, 'out', 'kapak3_hepsi.jpg'), quality=88)
    print('ok')

def dosyadan(yol, kutu, ust, yazi, cizgi=False, aralik=5.0):
    g = Image.open(yol).convert('L'); w, h = g.size
    g = g.crop((int(kutu[0] * w), int(kutu[1] * h), int(kutu[2] * w), int(kutu[3] * h)))
    g = ImageOps.autocontrast(g, cutoff=1); k = W / g.width; g = g.resize((W, int(g.height * k)), Image.LANCZOS)
    zem = Image.new('L', (W, H), 255); zem.paste(g, (0, ust))
    if cizgi: zem = gravur(zem, aralik)
    im = vinyet(boya(zem))
    top = Image.new('L', (W, H), 0); ImageDraw.Draw(top).rectangle((0, 0, W, 210), fill=170)
    im.paste((0, 0, 0), (0, 0), top.filter(ImageFilter.GaussianBlur(60)))
    krom(im, yazi, 112); return im
