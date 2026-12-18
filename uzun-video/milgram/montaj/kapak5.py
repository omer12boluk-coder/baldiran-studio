# Milgram kapak v5: gerçek film kareleri ("Experimenter", 2015), sade yazı. Çizim/üretim yok.
#   python3 kapak5.py <experimenter.mp4>   -> out/kapak5_{A,B,C}.jpg + out/kapak5_hepsi.jpg
import sys, subprocess, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC = sys.argv[1]
FON = '/home/user/baldiran-studio/uzun-video/theseus/fonts/'
def F(s): return ImageFont.truetype(FON + 'Anton-Regular.ttf', s)
W, H = 1280, 720

def kare(t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1',
                          '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(raw)).convert('RGB')

def buyut(im, box, size):
    """box: kaynakta kırpılacak alan; size: hedef boyut. Lanczos + hafif keskinleştirme."""
    im = im.crop(box).resize(size, Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))

def ton(im, kontrast=1.15, doy=.9, parlak=1.0):
    im = ImageEnhance.Contrast(im).enhance(kontrast)
    im = ImageEnhance.Color(im).enhance(doy)
    return ImageEnhance.Brightness(im).enhance(parlak)

def yazi(im, satirlar, x, y, boy, renk=(255, 255, 255), golge=True, hiza='sol'):
    d = ImageDraw.Draw(im); f = F(boy)
    for s in satirlar:
        bw = d.textbbox((0, 0), s, font=f)[2]
        xx = x if hiza == 'sol' else x - bw
        if golge:
            g = Image.new('L', im.size, 0); ImageDraw.Draw(g).text((xx + 4, y + 6), s, font=f, fill=200)
            g = g.filter(ImageFilter.GaussianBlur(8))
            im.paste((0, 0, 0), mask=g)
            d = ImageDraw.Draw(im)
        d.text((xx, y), s, font=f, fill=renk, stroke_width=3, stroke_fill=(0, 0, 0))
        y += int(boy * 1.02)
    return im

def kenar_karart(im, guc=.55):
    m = Image.radial_gradient('L').resize(im.size)       # ortası 0, kenarı 255
    m = m.point(lambda v: int(v * guc))
    return Image.composite(Image.new('RGB', im.size, (0, 0, 0)), im, m)

sw = kare(456.0)     # parmak düğmede, lamba yanıyor
ag = kare(822.0)     # öğretmen başını tutmuş, ağlıyor
du = kare(828.0)     # öğretmen elleri kenetli, yüzü görünüyor

# A) Bölünmüş: solda yüz (ağlayan öğretmen), sağda düğme + yanan lamba
A = Image.new('RGB', (W, H))
A.paste(ton(buyut(ag, (250, 20, 640, 360), (780, 720)), 1.2, .85), (0, 0))
A.paste(ton(buyut(sw, (0, 40, 230, 330), (500, 720)), 1.15, 1.0), (780, 0))
ImageDraw.Draw(A).rectangle((776, 0, 783, H), fill=(0, 0, 0))
A = kenar_karart(A, .45)
A = yazi(A, ['BASAR', 'MIYDIN?'], 40, 300, 150)

# B) Tam kare düğme: parmak ve yanan lamba yakın plan, yazı panelin üstünde
B = ton(buyut(sw, (0, 30, 480, 300), (W, H)), 1.2, 1.0, .9)
B = kenar_karart(B, .6)
B = yazi(B, ['BASAR MIYDIN?'], W - 40, 470, 170, hiza='sag')

# C) Tam kare yüz: elleri kenetli öğretmen, sol tarafta yazı
C = ton(buyut(du, (0, 0, 600, 338), (W, H)), 1.25, .85, 1.12)
C = kenar_karart(C, .5)
C = yazi(C, ['SADECE', 'EMİR', 'ALDI'], 40, 110, 145)

for k, im in zip('ABC', (A, B, C)):
    im.save(f'out/kapak5_{k}.jpg', quality=92)
s = Image.new('RGB', (W, H * 3 + 40), (255, 255, 255))
for i, im in enumerate((A, B, C)): s.paste(im, (0, i * (H + 20)))
s.save('out/kapak5_hepsi.jpg', quality=85)
print('ok')
