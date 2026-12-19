# Kinetik yazı: kelimeler tek tek gelir (yüksel / düş / harf harf), vurgulu kelime italik ve renkli.
# Kanal renkleri: krem yazı, kırmızı / altın vurgu.
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
CREAM = (239, 230, 212); RED = (226, 62, 50); GOLD = (222, 178, 92); INK = (28, 22, 18); INKRED = (170, 30, 26)
DIM = (175, 168, 152)

FERAH = os.environ.get('TARZ', 'ferah') == 'ferah'
_f = {}
def font(style, size):
    k = (style, size)
    if k in _f: return _f[k]
    if FERAH and style != 'pm':  # ferah tarz: hepsi Jost (ince geometrik)
        if size >= 80:  # karma: büyük başlıklar Jost
            f = ImageFont.truetype(os.path.join(FD, 'Jost-VF.ttf'), size)
            f.set_variation_by_name({'b': 'Regular', 'ant': 'ExtraLight'}.get(style, 'Light')); _f[k] = f; return f
        sz = round(size * 1.3) if size < 30 else (round(size * 1.12) if size < 56 else size)
        f = ImageFont.truetype(os.path.join(FD, 'Lexend-VF.ttf'), sz)
        f.set_variation_by_name({'b': 'Medium', 'ant': 'Light'}.get(style, 'Regular')); _f[k] = f; return f
    if style in ('n',): f = ImageFont.truetype(os.path.join(FD, 'Poppins-SemiBold.ttf'), size)
    elif style == 'b': f = ImageFont.truetype(os.path.join(FD, 'Poppins-Bold.ttf'), size)
    elif style == 'ant': f = ImageFont.truetype(os.path.join(FD, 'Anton-Regular.ttf'), size)
    elif style == 'pm': f = ImageFont.truetype(os.path.join(B, 'pm.ttf'), size)
    elif style == 's':
        f = ImageFont.truetype(os.path.join(FD, 'PlayfairDisplay-VF.ttf'), size); f.set_variation_by_name('Regular')
    elif style in ('si', 'a', 'g'):
        f = ImageFont.truetype(os.path.join(FD, 'PlayfairDisplay-Italic-VF.ttf'), size)
        f.set_variation_by_name('Italic' if style == 'si' else 'Bold Italic')
    _f[k] = f
    return f

DEF = {'n': CREAM, 'b': CREAM, 's': CREAM, 'si': CREAM, 'a': RED, 'g': GOLD, 'ant': CREAM, 'pm': RED}

_w = {}
def word_img(s, style, size, col, shadow):
    k = (s, style, size, col, shadow)
    if k in _w: return _w[k]
    f = font(style, size); pad = int(size * 0.5)
    bb = f.getbbox(s); w = bb[2] - bb[0] + 2 * pad; h = int(size * 1.6) + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    org = (pad - bb[0], pad + int(size * 1.1))  # taban çizgisi
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((org[0] + 3, org[1] + 5), s, font=f, fill=(0, 0, 0, 190), anchor='ls')
        im = sh.filter(ImageFilter.GaussianBlur(max(4, size // 14)))
        d = ImageDraw.Draw(im)
    d.text(org, s, font=f, fill=col + (255,), anchor='ls')
    _w[k] = (im, org)
    return _w[k]

def ease_back(x, s=1.7):
    x = max(0.0, min(1.0, x)) - 1; return 1 + x * x * ((s + 1) * x + s)
def eout(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def _paste(img, im, org, x, y, a, sc=1.0):
    if a <= 0.01: return
    if sc != 1.0:
        w, h = im.size; nw, nh = max(1, int(w * sc)), max(1, int(h * sc))
        im = im.resize((nw, nh), Image.BILINEAR); org = (org[0] * sc, org[1] * sc)
    if a < 0.999:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda p: int(p * a)))
    px, py = int(x - org[0]), int(y - org[1])
    W, H = img.size
    if px >= W or py >= H or px + im.width <= 0 or py + im.height <= 0: return
    cx0, cy0 = max(0, -px), max(0, -py)
    im = im.crop((cx0, cy0, min(im.width, W - px), min(im.height, H - py)))
    img.alpha_composite(im, (px + cx0, py + cy0))

def K(img, t, t0, parts, xy, size, mode='rise', stagger=0.09, t_out=None, anchor='m', shadow=True, dur=0.45):
    """parts: [(metin, stil) veya (metin, stil, renk)]. Kelimeler tek tek gelir.
    mode: rise (aşağıdan süzülür), drop (yukarıdan düşer, sekerek), pop (büyükten oturur), letters (harf harf)."""
    if t < t0: return
    out = 1.0; oy = 0
    if t_out is not None and t > t_out:
        u = eout((t - t_out) / 0.35); out = 1 - u; oy = -24 * u
        if out <= 0: return
    words = []
    for p in parts:
        s, st = p[0], p[1]; col = p[2] if len(p) > 2 else DEF[st]
        sz = int(size * (1.12 if st in ('a', 'g', 'si', 's') and not FERAH else 1.0))
        for wd in s.split(' '): words.append((wd, st, col, sz))
    sp = [font(st, sz).getlength(' ') for _, st, _, sz in words]
    ws = [font(st, sz).getlength(wd) for wd, st, _, sz in words]
    total = sum(ws) + sum(sp[:-1])
    x = xy[0] - total / 2 if anchor == 'm' else xy[0]
    base = xy[1] + size * 0.36
    k = 0
    for i, ((wd, st, col, sz), w) in enumerate(zip(words, ws)):
        if mode == 'letters':
            f = font(st, sz)
            for j, ch in enumerate(wd):
                s0 = t0 + k * 0.045; k += 1
                u = (t - s0) / 0.3
                if u <= 0: continue
                im, org = word_img(ch, st, sz, col, shadow)
                sc = 1 + 0.6 * (1 - ease_back(u, 2.2)) if u < 1 else 1.0
                lw = f.getlength(ch)
                _paste(img, im, (org[0] + lw / 2 * (sc - 1) / sc, org[1] + sz * 0.35 * (sc - 1) / sc), x + f.getlength(wd[:j]), base + oy, min(1, u * 2.5) * out, sc)
            k += 1
        else:
            s0 = t0 + i * stagger; u = (t - s0) / dur
            if u > 0:
                im, org = word_img(wd, st, sz, col, shadow)
                if mode == 'rise': dy = (1 - eout(u)) * 38; a = eout(u * 1.4); sc = 1.0
                elif mode == 'drop': dy = -(1 - ease_back(u, 1.6)) * 110; a = min(1, u * 3); sc = 1.0
                else:  # pop
                    dy = 0; a = min(1, u * 3); sc = 1 + 0.5 * (1 - ease_back(u, 2.0)) if u < 1 else 1.0
                    org = (org[0] + w / 2 * (sc - 1) / sc, org[1] + sz * 0.35 * (sc - 1) / sc)
                _paste(img, im, org, x, base + dy + oy, a * out, sc)
        x += w + (sp[i] if i < len(sp) else 0)

def blurbg(im, k=1.0, dark=0.45):
    """Arka planı bulanıklaştırır (k: 0 keskin, 1 tam bulanık) ve karartır."""
    if k > 0.01:
        W, H = im.size; small = im.convert('RGB').resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6 * k))
        bl = small.resize((W, H), Image.BILINEAR).convert('RGBA')
        im = Image.blend(im.convert('RGBA'), bl, min(1, k * 1.5))
    if dark > 0: im = Image.blend(im, Image.new('RGBA', im.size, (6, 7, 12, 255)), dark * k)
    return im
