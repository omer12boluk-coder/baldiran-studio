# Milgram — üç kapak (YouTube "Test & Compare" için). 1280x720 JPG, out/kapak_*.jpg
#   python3 kapak.py
# Kareler Obedience (1962) arşivinden; yazılar kanal fontları. Kapak 1: yüz + 450 VOLT, 2: cihaz + BASAR MIYDIN?, 3: %65 + başını tutan adam.
import os, subprocess, io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import plan

KOK = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(KOK, '..', '..', 'theseus', 'fonts')
W, H = 1280, 720
NAVY = (14, 18, 32); GOLD = (222, 178, 92); CREAM = (239, 230, 212); RED = (214, 40, 34)
def F(ad, s): return ImageFont.truetype(os.path.join(FD, ad), s)

def kare(src, t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', plan.SRC[src], '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                       capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGB')

def buyut(im, kutu, hedef):
    """kutu=(x0,y0,x1,y1) kaynak oranında (0-1); hedef (w,h). Lanczos + keskinleştirme + kontrast + ince gren."""
    w, h = im.size; c = im.crop((int(kutu[0] * w), int(kutu[1] * h), int(kutu[2] * w), int(kutu[3] * h)))
    c = c.resize(hedef, Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 120, 2))
    c = ImageEnhance.Contrast(c).enhance(1.35); c = ImageEnhance.Brightness(c).enhance(1.05)
    g = np.asarray(c).astype(np.float32) + np.random.default_rng(1).normal(0, 7, (hedef[1], hedef[0], 1))
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))

def golge_yazi(d, xy, s, font, fill, anchor='lm', golge=10, kontur=0):
    x, y = xy
    for r in range(golge, 0, -2): d.text((x + r * .5, y + r * .6), s, font=font, fill=(0, 0, 0), anchor=anchor)
    d.text((x, y), s, font=font, fill=fill, anchor=anchor, stroke_width=kontur, stroke_fill=(0, 0, 0))

def yapistir_yumusak(bg, foto, fade=320):
    """Fotoğrafı sağa yasla, sol kenarını lacivert zemine yumuşakça erit (sert çizgi kalmasın)."""
    a = np.ones((foto.height, foto.width), np.float32); a[:, :fade] = np.linspace(0, 1, fade) ** 1.6
    bg.paste(foto, (W - foto.width, 0), Image.fromarray((a * 255).astype(np.uint8))); return bg

def gradyan_sol(im, gen=.55, guc=1.0):
    a = np.linspace(guc, 0, int(W * gen)); m = np.zeros((H, W), np.float32); m[:, :len(a)] = a
    ust = Image.new('RGB', (W, H), NAVY); return Image.composite(ust, im, Image.fromarray((m * 255).astype(np.uint8)))

def vinyet(im, k=.55):
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    m = np.clip(1 - k * (r - .45), .25, 1)[..., None]; return Image.fromarray((np.asarray(im) * m).astype(np.uint8))

def k1():   # yüz + 450 VOLT
    im = kare('ob', 35 * 60 + 18)
    foto = buyut(im, (.30, 0.0, .80, .62), (int(W * .62), H))
    bg = yapistir_yumusak(Image.new('RGB', (W, H), NAVY), foto)
    bg = vinyet(bg); d = ImageDraw.Draw(bg)
    golge_yazi(d, (70, 270), '450', F('Anton-Regular.ttf', 250), RED)
    golge_yazi(d, (78, 455), 'VOLT', F('Anton-Regular.ttf', 150), RED)
    d.text((82, 585), 'Sıradan bir adam. 1961.', font=F('Cardo-Italic.ttf', 46), fill=CREAM, anchor='lm')
    return bg

def k2():   # şok cihazı + BASAR MIYDIN?
    im = kare('ob', 39 * 60 + 32)
    foto = vinyet(buyut(im, (0.06, 0.03, 1.0, .95), (W, H)), .7)
    foto = Image.blend(foto, Image.new('RGB', (W, H), (60, 10, 8)), .18)          # hafif kızıl
    d = ImageDraw.Draw(foto, 'RGBA')
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)          # sağdaki son düğmede kırmızı ışık
    gd.ellipse((1040, 330, 1180, 470), fill=(255, 60, 40, 200)); gl = gl.filter(ImageFilter.GaussianBlur(30))
    foto = Image.alpha_composite(foto.convert('RGBA'), gl).convert('RGB'); d = ImageDraw.Draw(foto)
    golge_yazi(d, (W / 2, 560), 'BASAR MIYDIN?', F('Anton-Regular.ttf', 150), CREAM, anchor='mm', golge=14, kontur=4)
    return foto

def k3():   # %65 + başını tutan adam
    im = kare('ob', 22 * 60)
    foto = buyut(im, (.05, .08, .80, .95), (int(W * .64), H))
    bg = yapistir_yumusak(Image.new('RGB', (W, H), NAVY), foto)
    bg = vinyet(bg); d = ImageDraw.Draw(bg)
    golge_yazi(d, (60, 290), '%', F('FiraSans-Bold.ttf', 170), RED)               # Anton'un % işareti 0/o gibi okunuyor
    golge_yazi(d, (215, 320), '65', F('Anton-Regular.ttf', 290), RED)
    d.text((70, 530), 'SONUNA KADAR', font=F('Anton-Regular.ttf', 70), fill=CREAM, anchor='lm')
    d.text((70, 610), 'BASTI', font=F('Anton-Regular.ttf', 70), fill=CREAM, anchor='lm')
    return bg

if __name__ == '__main__':
    os.makedirs(os.path.join(KOK, 'out'), exist_ok=True)
    kk = [k1(), k2(), k3()]
    for i, k in enumerate(kk, 1): k.save(os.path.join(KOK, 'out', f'kapak_{i}.jpg'), quality=92)
    # karşılaştırma: tam boy üstte, telefondaki küçük boy (168x94) altta
    pano = Image.new('RGB', (3 * 640 + 80, 360 + 200), (24, 24, 24)); d = ImageDraw.Draw(pano)
    for i, k in enumerate(kk):
        pano.paste(k.resize((640, 360), Image.LANCZOS), (20 + i * 660, 20))
        kucuk = k.resize((168, 94), Image.LANCZOS); pano.paste(kucuk, (20 + i * 660, 400))
        d.text((20 + i * 660 + 190, 445), f'Kapak {i + 1} · telefonda bu boyda', font=F('FiraSans-Regular.ttf', 22), fill=(200, 200, 200), anchor='lm')
    pano.save(os.path.join(KOK, 'out', 'kapaklar.jpg'), quality=90)
    print('kapaklar hazır')
