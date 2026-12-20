# Kapak M (20 Ara): yazı iki satır + hiyerarşi (küçük "ISSIZ ADADA", büyük "6 ÇOCUK"), boş gökyüzünde;
# M2: daha yakın kadraj, yüzler büyük. Renk: parşömen. Font: Oswald.
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720
K = '/tmp/claude-0/s/959654824241/scratchpad/kare/big_grup.png'
C = (236, 212, 160)
def osw(size, w=600):
    f = ImageFont.truetype(os.path.join(B, 'fonts', 'Oswald.ttf'), size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def sepia(im):
    g = ImageOps.grayscale(im); g = ImageOps.autocontrast(g, cutoff=1)
    return ImageOps.colorize(g, (22, 18, 14), (238, 226, 204), mid=(132, 112, 88))
def text(im, items):
    t = Image.new('L', (W, H), 0); d = ImageDraw.Draw(t)
    for xy, s, f, anc in items: d.text(xy, s, font=f, fill=255, anchor=anc)
    im.paste((0, 0, 0), (0, 0), t.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .6)))
    im.paste(C, (0, 0), t); return im
def vign(im, k=0.5):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((-200, -150, W + 200, H + 150), fill=255)
    v = m.filter(ImageFilter.GaussianBlur(140)).point(lambda p: int((255 - p) * k))
    im.paste((0, 0, 0), (0, 0), v); return im
src = Image.open(K).convert('RGB')
# M1: tüm kare, yazı sağ üstte iki satır
s = W / src.width; im = sepia(src.resize((W, round(src.height * s)), Image.LANCZOS).crop((0, 0, W, H)))
im = vign(im); im = text(im, [((1230, 92), 'ISSIZ ADADA', osw(70), 'rs'), ((1230, 270), '6 ÇOCUK', osw(178, 700), 'rs')])
im.save(os.path.join(B, 'M1.jpg'), quality=93)
# M2: yakın kadraj (sağdaki çocuklar), yüzler büyük, yazı sol üst gökyüzünde
cw = 1000; ch = round(cw * 9 / 16); x0 = src.width - cw - 20; y0 = 140
im = sepia(src.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS))
im = vign(im, 0.45); im = text(im, [((1235, 88), 'ISSIZ ADADA', osw(62), 'rs'), ((1235, 250), '6 ÇOCUK', osw(160, 700), 'rs')])
im.save(os.path.join(B, 'M2.jpg'), quality=93)
print('ok')
