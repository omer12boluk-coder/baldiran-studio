# "Ferah" tarz (19 Aralık, Ömer'in beğendiği oyun arayüzü mantığı):
# bulanık gerçek görsel zemin, ince geometrik yazı (Jost), ince çizgiler, buzlu cam panel, bol boşluk.
# Kırmızı yalnızca küçük bir vurgu.
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

B = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
W, H = 1920, 1080
WHITE = (240, 238, 232); SOFT = (200, 198, 192); FAINT = (140, 140, 138); RED = (214, 64, 52)

def TR(s): return s.replace('i', 'İ').replace('ı', 'I').upper()

_f = {}
FONT = 'Lexend-VF.ttf'  # 19 Ara, Ömer: karma. Büyük başlık Jost, küçük yazı Lexend (büyütülmüş)
def J(size, w='Light'):
    k = (size, w)
    if k not in _f:
        if size >= 60:  # karma: büyük başlıklar Jost (ince, zarif)
            f = ImageFont.truetype(os.path.join(FD, 'Jost-VF.ttf'), size); f.set_variation_by_name(w)
        else:  # küçük yazılar Lexend (okunur), bir kademe kalın ve büyük
            sz = round(size * 1.25) if size < 40 else size
            ww = {'ExtraLight': 'Light', 'Light': 'Regular', 'Regular': 'Medium'}.get(w, w)
            f = ImageFont.truetype(os.path.join(FD, FONT), sz); f.set_variation_by_name(ww)
        _f[k] = f
    return _f[k]

def bg(im, blur=34, dark=0.45, sat=0.55, focus=None):
    """Görseli ekranı dolduracak şekilde kırp, bulanıklaştır, soldur, karart."""
    im = im.convert('RGB')
    if focus: im = im.crop(focus)
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = ImageEnhance.Color(im).enhance(sat)
    im = Image.blend(im, Image.new('RGB', (W, H), (8, 10, 14)), dark)
    return im.convert('RGBA')

def vig(img, k=0.55):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([-200, -200, W + 200, H + 200], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(220)).point(lambda p: int((255 - p) * k))
    d = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d.putalpha(m); img.alpha_composite(d)

def text(img, xy, s, size, col=WHITE, w='Light', anchor='mm', track=0, alpha=255, caps=False, shadow=True):
    """İsteğe bağlı harf aralıklı yazı. alpha ile saydamlık."""
    if caps: s = TR(s)
    f = J(size, w); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x, y = xy
    if shadow:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); text(sh, (x + 2, y + 4), s, size, (0, 0, 0), w, anchor, track, int(alpha * 0.75), False, shadow=False)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(4, size // 10))))
    if track:
        tw = sum(f.getlength(c) + track for c in s) - track
        if anchor[0] == 'm': x -= tw / 2
        elif anchor[0] == 'r': x -= tw
        for c in s:
            d.text((x, y), c, font=f, fill=col + (alpha,), anchor='l' + anchor[1]); x += f.getlength(c) + track
    else:
        d.text((x, y), s, font=f, fill=col + (alpha,), anchor=anchor)
    img.alpha_composite(lay)

def tw(s, size, w='Light', track=0):
    f = J(size, w); return sum(f.getlength(c) + track for c in s) - (track if track else 0)

def hair(img, x0, y, x1, alpha=110, col=WHITE, width=1):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line([(x0, y), (x1, y)], fill=col + (alpha,), width=width)
    img.alpha_composite(lay)

def vhair(img, x, y0, y1, alpha=90):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line([(x, y0), (x, y1)], fill=WHITE + (alpha,), width=1)
    img.alpha_composite(lay)

def diamond(img, cx, cy, r=6, col=WHITE, fill=False, alpha=220):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    d.polygon(pts, fill=col + (alpha,) if fill else None, outline=col + (alpha,))
    img.alpha_composite(lay)

def divider(img, cx, y, half=330, label=None, size=26):
    """Ortada başlıklı ince ayraç:  ———— BAŞLIK ————"""
    if label:
        g = tw(label, size, 'Regular', 3) / 2 + 28
        text(img, (cx, y), label, size, WHITE, 'Regular', 'mm', 3)
        hair(img, cx - half, y, cx - g); hair(img, cx + g, y, cx + half)
    else:
        hair(img, cx - half, y, cx - 14); hair(img, cx + 14, y, cx + half); diamond(img, cx, y, 5)

def panel(img, box, alpha=120, blur=14):
    """Buzlu cam: arkayı biraz daha bulanıklaştırıp koyulaştırır."""
    x0, y0, x1, y1 = box
    reg = img.crop(box).filter(ImageFilter.GaussianBlur(blur))
    reg.alpha_composite(Image.new('RGBA', reg.size, (14, 16, 20, alpha)))
    img.paste(reg, (x0, y0))

def inset(img, im, box, sat=0.9, dark=0.08):
    """Keskin görseli bir çerçeveye yerleştirir (cover), ince kenar."""
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    im = im.convert('RGB'); s = max(bw / im.width, bh / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - bw) // 2, (im.height - bh) // 2; im = im.crop((x, y, x + bw, y + bh))
    im = ImageEnhance.Color(im).enhance(sat); im = Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), dark)
    img.paste(im, (x0, y0))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle(box, outline=WHITE + (70,), width=1)
    img.alpha_composite(lay)

def credit(img, s):
    text(img, (W - 48, H - 36), s, 15, FAINT, 'Regular', 'rs', 2, 200)
