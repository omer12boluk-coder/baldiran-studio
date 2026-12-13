# Çin Odası kapakları, 5. tur (13 Ara): Ömer G'nin tarzını beğendi, kırmızıyı beğenmedi.
# G'nin aynısı, üç renkte: G1 koyu mavi-turkuaz, G2 siyah-altın (kanal rozetiyle uyumlu), G3 açık (krem kâğıt üstüne gravür).
# make4.py'deki krom/vignette kullanılır. Kaynak klasörü argv[1], çıkış argv[2].
import sys, os
sys.argv = [sys.argv[0], sys.argv[1], '/tmp/_m4']; os.makedirs('/tmp/_m4', exist_ok=True)
OUT5 = os.environ.get('OUT5')
import importlib.util
spec = importlib.util.spec_from_file_location('m4', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make4.py'))
m4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m4)
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, face = m4.W, m4.H, m4.face

def iki_renk(koyu, acik, gamma=1.25):
    ch = []
    for k in range(3):
        ch.append(face.point([int(koyu[k] + (acik[k] - koyu[k]) * min(1, (i / 255) ** gamma)) for i in range(256)]))
    return Image.merge('RGB', ch)

def bitir(im, ad, ust=170, vig=.55):
    im = m4.vignette(im, vig); top = Image.new('L', (W, H), 0); ImageDraw.Draw(top).rectangle((0, 0, W, 210), fill=ust)
    im.paste((0, 0, 0), (0, 0), top.filter(ImageFilter.GaussianBlur(60)))
    m4.krom(im, 'ANLIYOR MU?', 112, 168, 12); im.save(OUT5 + f'/{ad}.jpg', quality=92); return im

g1 = bitir(iki_renk((1, 6, 14), (70, 150, 178), 1.5), 'G1')
g2 = bitir(iki_renk((5, 4, 2), (222, 166, 64), 1.45), 'G2')
g3 = bitir(iki_renk((34, 26, 20), (244, 234, 212), 1.0), 'G3', ust=200, vig=.25)

sw = 640; sh = int(H * sw / W); f = ImageFont.truetype(m4.INTER + 'Inter-ExtraBold.otf', 40)
sheet = Image.new('RGB', (sw, sh * 3 + 8 * 2), (255, 255, 255))
for i, (im, ad) in enumerate([(g1, 'G1'), (g2, 'G2'), (g3, 'G3')]):
    y = i * (sh + 8); sheet.paste(im.resize((sw, sh), Image.LANCZOS), (0, y))
    d = ImageDraw.Draw(sheet); d.rectangle((0, y + sh - 56, 74, y + sh), fill=(0, 0, 0)); d.text((10, y + sh - 52), ad, font=f, fill=(255, 255, 255))
sheet.save(OUT5 + '/sheet5.jpg', quality=90)
