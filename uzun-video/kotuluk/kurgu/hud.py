# "Sade ama süslü" arayüz dili (Ömer'in zevki, 19 Aralık 2026): ince geometrik yazı (Jost), geniş harf aralığı,
# ince çizgiler, bulanık zemin üstünde yarı saydam koyu panel, tek küçük kırmızı vurgu, yeri gelince küçük bir süs
# (kanalın kendi süsü: baldıran çiçeği şemsiyesi). Referans: oyun arayüzü modlarındaki minimal HUD dili.
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
W, H = 1920, 1080
WHITE = (236, 233, 226); SOFT = (196, 192, 184); DIM = (150, 146, 140); RED = (200, 30, 36); PANEL = (14, 16, 20)
SS = 2  # çizgiler pürüzsüz olsun diye 2 kat büyük çizip küçültüyoruz

_f = {}
def jost(size, weight='Light'):
    k = (size, weight)
    if k not in _f:
        f = ImageFont.truetype(os.path.join(FD, 'Jost-VF.ttf'), size); f.set_variation_by_name(weight); _f[k] = f
    return _f[k]

def spaced(d, xy, s, size, col, track=0.18, weight='Light', anchor='l'):
    """Harf aralıklı yazı. anchor: l / m / r (yatay), taban çizgisi y."""
    f = jost(size, weight); tr = size * track
    w = sum(f.getlength(c) for c in s) + tr * (len(s) - 1)
    x = xy[0] - (w / 2 if anchor == 'm' else w if anchor == 'r' else 0)
    for c in s:
        d.text((x, xy[1]), c, font=f, fill=col, anchor='ls'); x += f.getlength(c) + tr
    return w

def layer(): return Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
def down(lay): return lay.resize((W, H), Image.LANCZOS)

def umbel(d, cx, cy, s, col, red=RED, a=255):
    """Baldıran çiçeği: ince sap, yukarı açılan şemsiye ışınları, uçlarda küçük noktalar, ortada kırmızı nokta."""
    col = col + (a,)
    d.line([(cx, cy), (cx, cy + 34 * s)], fill=col, width=max(1, int(2 * s)))
    for k in range(7):
        ang = math.radians(-90 + (k - 3) * 17)
        ex, ey = cx + 30 * s * math.cos(ang), cy + 30 * s * math.sin(ang)
        d.line([(cx, cy), (ex, ey)], fill=col, width=max(1, int(1.6 * s)))
        r = 3.2 * s; d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    r = 3.6 * s; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=red + (a,))

def diamond(d, cx, cy, r, col, fill=None):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], outline=col, fill=fill, width=2)

def title_card(img, title, sub, y=540, a=1.0):
    """'BEFORE THE STORM' tarzı bölüm başlığı: uzun ince çizgi, elmas, başlık, süs; altında alt satır."""
    L = layer(); d = ImageDraw.Draw(L); S = SS; al = int(255 * a)
    f = jost(68 * S); tw = sum(f.getlength(c) for c in title) + 68 * S * 0.16 * (len(title) - 1)
    cx = W * S / 2; y0 = y * S
    x0 = cx - tw / 2 - 60 * S; x1 = cx + tw / 2 + 60 * S
    d.line([(x0 - 420 * S, y0 - 24 * S), (x0 - 24 * S, y0 - 24 * S)], fill=WHITE + (al,), width=2 * S)
    diamond(d, x0 - 12 * S, y0 - 24 * S, 9 * S, WHITE + (al,))
    spaced(d, (cx, y0), title, 68 * S, WHITE + (al,), 0.16, 'Light', 'm')
    umbel(d, x1 + 30 * S, y0 - 40 * S, 1.2 * S, WHITE, a=al)
    d.line([(x1 + 70 * S, y0 - 24 * S), (x1 + 300 * S, y0 - 24 * S)], fill=WHITE + (int(al * 0.7),), width=1 * S)
    if sub:
        diamond(d, x0 - 12 * S + 40 * S, y0 + 56 * S, 7 * S, SOFT + (al,))
        d.text((x0 + 52 * S, y0 + 70 * S), sub, font=jost(38 * S, 'Regular'), fill=SOFT + (al,), anchor='ls')
    img.alpha_composite(down(L))

def panel(img, box, a=0.72, blur=True):
    x0, y0, x1, y1 = box
    if blur:
        reg = img.crop(box).filter(ImageFilter.GaussianBlur(18)); img.paste(reg, (x0, y0))
    p = Image.new('RGBA', (x1 - x0, y1 - y0), PANEL + (int(255 * a),)); img.alpha_composite(p, (x0, y0))

def info_card(img, xy, head, lines, w=560, a=1.0):
    """Eser / kişi künyesi: yarı saydam panel, harf aralıklı başlık, ince ayraç, kırmızı nokta."""
    x, y = xy; h = 110 + 46 * len(lines)
    panel(img, (x, y, x + w, y + h), 0.66 * a)
    L = layer(); d = ImageDraw.Draw(L); S = SS; al = int(255 * a)
    spaced(d, ((x + 36) * S, (y + 58) * S), head, 30 * S, WHITE + (al,), 0.2, 'Regular')
    d.line([((x + 36) * S, (y + 80) * S), ((x + w - 36) * S, (y + 80) * S)], fill=DIM + (al,), width=1 * S)
    r = 6 * S; d.ellipse([(x + w - 42) * S - r, (y + 48) * S - r, (x + w - 42) * S + r, (y + 48) * S + r], fill=RED + (al,))
    for i, s in enumerate(lines):
        d.text(((x + 36) * S, (y + 124 + 46 * i) * S), s, font=jost(28 * S), fill=SOFT + (al,), anchor='ls')
    img.alpha_composite(down(L))

def compass(img, marks, y=64, a=1.0):
    """Üstte pusula çubuğu: ince çizgi, ortada elmas; marks=[(x, etiket, kırmızı_mı)]."""
    L = layer(); d = ImageDraw.Draw(L); S = SS; al = int(255 * a)
    d.line([(560 * S, y * S), (1360 * S, y * S)], fill=WHITE + (int(al * 0.8),), width=2 * S)
    diamond(d, 960 * S, y * S, 7 * S, WHITE + (al,), fill=PANEL + (al,))
    for x, s, red in marks:
        if red:
            r = 11 * S; d.ellipse([x * S - r, (y - 32) * S - r, x * S + r, (y - 32) * S + r], fill=RED + (al,))
        if s: spaced(d, (x * S, (y - 20 if not red else y + 44) * S), s, 26 * S, WHITE + (al,), 0.14, 'Regular', 'm')
    img.alpha_composite(down(L))

def target_bar(img, name, u=1.0, y=118, a=1.0):
    """Hedef çubuğu: ince çerçeveli kırmızı bar, altında isim."""
    L = layer(); d = ImageDraw.Draw(L); S = SS; al = int(255 * a)
    x0, x1 = 700, 1220
    d.rectangle([x0 * S, y * S, x1 * S, (y + 16) * S], outline=WHITE + (int(al * 0.6),), width=1 * S)
    d.rectangle([(x0 + 3) * S, (y + 3) * S, (x0 + 3 + (x1 - x0 - 6) * u) * S, (y + 13) * S], fill=RED + (al,))
    spaced(d, (960 * S, (y + 62) * S), name, 34 * S, WHITE + (al,), 0.08, 'Regular', 'm')
    img.alpha_composite(down(L))

def item_tag(img, xy, name, meta, a=1.0):
    """Nesne etiketi (sahnedeki bir şeyin üstünde): küçük kırmızı simge, isim, ince çizgi, küçük bilgi."""
    x, y = xy
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([x - 360, y - 150, x + 360, y + 150], fill=int(190 * a))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(70))); img.alpha_composite(sh)
    L = layer(); d = ImageDraw.Draw(L); S = int(SS * 1.5); al = int(255 * a); x, y = x * 2 / S, y * 2 / S
    r = 9 * S; d.ellipse([(x - 30) * S - r, (y - 40) * S - r, (x - 30) * S + r, (y - 40) * S + r], outline=WHITE + (al,), width=2 * S)
    d.polygon([((x + 4) * S, (y - 52) * S), ((x + 14) * S, (y - 36) * S), ((x - 6) * S, (y - 36) * S)], fill=RED + (al,))
    d.text((x * S, (y + 6) * S), name, font=jost(30 * S, 'Regular'), fill=WHITE + (al,), anchor='ms')
    d.line([((x - 150) * S, (y + 22) * S), ((x + 150) * S, (y + 22) * S)], fill=DIM + (al,), width=1 * S)
    spaced(d, (x * S, (y + 56) * S), meta, 20 * S, SOFT + (al,), 0.2, 'Regular', 'm')
    img.alpha_composite(down(L))
