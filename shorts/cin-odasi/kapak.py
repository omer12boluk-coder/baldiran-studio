# Çin Odası Short kapağı (1280x720, Buridan ve uzun videonun kapak düzeni):
# solda Hammershøi'nin açık kapıları (kamu malı), sağda tek modern öğe olarak 1966'nın yeşil ELİZA ekranı,
# altta aralıklı Cardo üst satır + büyük Cardo başlık. Cevap kapakta yok.
#   python3 kapak.py out.jpg
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = '/mnt/project-files/baldiran/galileo/kod/fonts/'
IMG = '/mnt/project-files/baldiran/cin-odasi-short/img/'
W, H = 1280, 720
KREM, ALTIN = (239, 230, 212), (222, 178, 92)
def F(n, s): return ImageFont.truetype(FD + n, s)
def mono(s): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', s)

kapi = Image.open(IMG + 'kapi.jpg').convert('RGB')
s = 900 / kapi.width; kapi = kapi.resize((900, int(kapi.height * s)), Image.LANCZOS)
oy = int((kapi.height - H) * .45)
im = Image.new('RGB', (W, H), (18, 16, 13)); im.paste(kapi.crop((0, oy, 900, oy + H)), (0, 0))
# tablo sağa doğru karanlığa karışır
a = np.array(im).astype(np.float32); X = np.arange(W)[None, :, None]
a *= np.clip(1 - (X - 560) / 340, .08, 1); im = Image.fromarray(a.astype(np.uint8))

# ELİZA terminali (1966): sağda, ışıyan yeşil metin
GR = (70, 255, 122)
lay = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(lay)
x0, y0 = 760, 120; f = mono(30)
d.rounded_rectangle([x0 - 34, y0 - 40, x0 + 470, y0 + 300], radius=18, fill=(3, 14, 6), outline=(30, 90, 50), width=2)
for k, t in enumerate(['ELIZA - MIT - 1966', '', '> ANNEMLE KAVGA ETTIM', '', 'ELIZA: BANA BIRAZ', 'AILENDEN BAHSEDER', 'MISIN?']):
    d.text((x0, y0 + k * 38), t, font=f, fill=GR)
d.rectangle([x0 + 118, y0 + 6 * 38 + 4, x0 + 136, y0 + 6 * 38 + 32], fill=GR)
glow = lay.filter(ImageFilter.GaussianBlur(9))
lay = Image.blend(lay, Image.eval(glow, lambda v: min(255, v * 2)), .35)
m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([x0 - 34, y0 - 40, x0 + 470, y0 + 300], radius=18, fill=255)
yay = Image.new('L', (W, H), 0); ImageDraw.Draw(yay).rounded_rectangle([x0 - 60, y0 - 70, x0 + 500, y0 + 330], radius=40, fill=90)
im.paste(Image.new('RGB', (W, H), (40, 160, 80)), (0, 0), yay.filter(ImageFilter.GaussianBlur(40)))
im.paste(lay, (0, 0), m)

# alt karartma + yazılar
a = np.array(im).astype(np.float32); Y = np.arange(H)[:, None, None]
a *= 1 - .78 * np.clip((Y - 430) / 220, 0, 1) ** 1.2; im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
def yazi(txt, y, font, renk, aralik=0):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); dl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dl)
    gen = sum(dd.textlength(c, font=font) + aralik for c in txt) - aralik; x = (W - gen) / 2
    for c in txt:
        ds.text((x + 3, y + 4), c, font=font, fill=(0, 0, 0, 230), anchor='ls'); dd.text((x, y), c, font=font, fill=renk + (255,), anchor='ls')
        x += dd.textlength(c, font=font) + aralik
    global im
    im = Image.alpha_composite(Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6))), dl)
yazi('ELİZA · 1966', 560, F('Cardo-Regular.ttf', 38), ALTIN, 12)
yazi('ODADAN ÇIKAR MISIN?', 668, F('Cardo-Regular.ttf', 92), KREM, 3)
im.convert('RGB').save(sys.argv[1], quality=92)
