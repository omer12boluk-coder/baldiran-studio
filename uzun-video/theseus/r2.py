# Theseus v2: kamu malı tablolar + üstte kod katmanı (etiket, ip, damga, sayaç). PIL + ffmpeg.
import math, random, json, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1920, 1080, 24
BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, 'img')
FD = os.path.join(BASE, 'fonts')
NAVY = (14, 18, 32); GOLD = (222, 178, 92); CREAM = (239, 230, 212); RED = (178, 34, 34); INK = (40, 30, 24)

_fc = {}
def F(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FD, name), size)
    return _fc[k]
ANT = 'Anton-Regular.ttf'; CAR = 'Cardo-Regular.ttf'; CARI = 'Cardo-Italic.ttf'; FIR = 'FiraSans-SemiBold.ttf'; FIRR = 'FiraSans-Regular.ttf'

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def eout(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

# ---------- görseller ----------
_ic = {}
def img(key):
    if key not in _ic:
        p = os.path.join(IMG, key + '.jpg')
        im = Image.open(p).convert('RGB')
        m = max(im.size)
        if m > 2700:
            s = 2700 / m; im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        _ic[key] = im
    return _ic[key]

_bg = {}
def fitbg(key):
    if key not in _bg:
        im = img(key)
        s = max(W / im.width, H / im.height) * 1.1
        b = im.resize((round(im.width * s), round(im.height * s)), Image.BILINEAR)
        b = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H))
        b = b.filter(ImageFilter.GaussianBlur(28))
        b = Image.blend(b, Image.new('RGB', (W, H), NAVY), 0.55)
        _bg[key] = b
    return _bg[key]

def view(key, fx, fy, z):
    """Kapak kırpması: z=1 çerçeveyi doldurur; (fx,fy) görüntüdeki odak (0-1)."""
    im = img(key)
    s0 = max(W / im.width, H / im.height)
    cw = W / (s0 * z); ch = H / (s0 * z)
    cx = min(max(fx * im.width, cw / 2), im.width - cw / 2)
    cy = min(max(fy * im.height, ch / 2), im.height - ch / 2)
    return (cx - cw / 2, cy - ch / 2, cw, ch)

def to_screen(box, px, py, key):
    im = img(key); x0, y0, cw, ch = box
    return ((px * im.width - x0) / cw * W, (py * im.height - y0) / ch * H)

def render_image(sh, t):
    key = sh['img']; d = sh['dur']; u = t / d
    z = sh.get('z0', 1.0) + (sh.get('z1', 1.08) - sh.get('z0', 1.0)) * ease(u) if sh.get('easez', True) else sh.get('z0', 1.0) + (sh.get('z1', 1.08) - sh.get('z0', 1.0)) * u
    fx = sh.get('fx', .5) + (sh.get('fx1', sh.get('fx', .5)) - sh.get('fx', .5)) * ease(u)
    fy = sh.get('fy', .5) + (sh.get('fy1', sh.get('fy', .5)) - sh.get('fy', .5)) * ease(u)
    if sh.get('fit'):
        # tablo bütünüyle: bulanık zemin + gölgeli tablo
        im = img(key); fr = fitbg(key).copy()
        s = min(W * 0.86 / im.width, H * 0.86 / im.height) * z
        w2, h2 = round(im.width * s), round(im.height * s)
        x = round((W - w2) / 2 + (fx - .5) * 0); y = round((H - h2) / 2)
        pic = im.resize((w2, h2), Image.BICUBIC)
        sh_ = Image.new('L', (w2 + 60, h2 + 60), 0); ImageDraw.Draw(sh_).rectangle((30, 30, w2 + 30, h2 + 30), fill=170)
        sh_ = sh_.filter(ImageFilter.GaussianBlur(18))
        fr.paste(Image.new('RGB', sh_.size, (0, 0, 0)), (x - 30 + 10, y - 30 + 14), sh_)
        fr.paste(pic, (x, y))
        box = None
        geo = (x, y, w2, h2)
    else:
        box = view(key, fx, fy, z)
        x0, y0, cw, ch = box
        fr = img(key).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        geo = None
    dk = sh.get('dark', 0)
    if dk:
        fr = Image.blend(fr, Image.new('RGB', (W, H), (8, 10, 18)), dk)
    return fr, box, geo

# ---------- kod katmanı ----------
def paper_tag(text, size=54, font=ANT, fg=INK, bg=CREAM, pad=(26, 14)):
    f = F(font, size); bb = f.getbbox(text)
    w = bb[2] - bb[0] + pad[0] * 2; h = bb[3] - bb[1] + pad[1] * 2
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rectangle((15, 19, w + 15, h + 19), fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    im.paste(Image.new('RGBA', im.size, (0, 0, 0, 255)), (0, 0), sh)
    d = ImageDraw.Draw(im)
    d.rectangle((15, 15, w + 15, h + 15), fill=bg + (255,))
    d.text((15 + pad[0] - bb[0], 15 + pad[1] - bb[1]), text, font=f, fill=fg)
    return im

def lines_card(lines, width=760, size=44, font=CARI, who=None):
    f = F(font, size)
    wrapped = []
    for ln in lines:
        words = ln.split(); cur = ''
        for w_ in words:
            tt = (cur + ' ' + w_).strip()
            if f.getlength(tt) > width - 80 and cur:
                wrapped.append(cur); cur = w_
            else:
                cur = tt
        wrapped.append(cur)
    lh = int(size * 1.32)
    h = 60 + lh * len(wrapped) + (52 if who else 0)
    im = Image.new('RGBA', (width + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rectangle((20, 26, width + 20, h + 26), fill=160)
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    im.paste(Image.new('RGBA', im.size, (0, 0, 0, 255)), (0, 0), sh)
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, width + 20, h + 20), fill=CREAM + (255,))
    d.rectangle((20, 20, 30, h + 20), fill=GOLD + (255,))
    y = 50
    for ln in wrapped:
        d.text((64, y), ln, font=f, fill=INK); y += lh
    if who:
        d.text((64, y + 8), who, font=F(FIR, 28), fill=(120, 80, 40))
    return im

def stamp_img(text, size=96, color=RED):
    f = F(ANT, size); bb = f.getbbox(text)
    w = bb[2] - bb[0] + 60; h = bb[3] - bb[1] + 44
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((4, 4, w - 5, h - 5), outline=color + (235,), width=8)
    d.text((30 - bb[0], 22 - bb[1]), text, font=f, fill=color + (235,))
    rnd = random.Random(text)
    noise = Image.new('L', im.size, 255); nd = ImageDraw.Draw(noise)
    for _ in range(int(w * h / 90)):
        x = rnd.randrange(w); y = rnd.randrange(h); nd.ellipse((x, y, x + rnd.randint(2, 6), y + rnd.randint(2, 5)), fill=rnd.randint(0, 120))
    a = ImageChops.multiply(im.split()[3], noise)
    im.putalpha(a)
    return im

def name_plate(name, sub):
    f1 = F(ANT, 64); f2 = F(CARI, 34)
    w = max(f1.getlength(name), f2.getlength(sub)) + 70
    im = Image.new('RGBA', (int(w) + 20, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, int(w), 150), fill=(14, 18, 32, 215))
    d.rectangle((0, 0, 9, 150), fill=GOLD + (255,))
    d.text((34, 14), name, font=f1, fill=GOLD)
    d.text((36, 98), sub, font=f2, fill=CREAM)
    return im

def credit_img(text):
    f = F(FIRR, 22); w = int(f.getlength(text)) + 28
    im = Image.new('RGBA', (w, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 40), fill=(0, 0, 0, 110))
    d.text((14, 8), text, font=f, fill=(235, 228, 214, 220))
    return im

_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def paste_pop(fr, im, cx, cy, t, t0, rot=0, kind='pop', out=None):
    """t0'da beliren öğe. kind: pop (hafif büyüyerek), slam (damga), slide."""
    dt = t - t0
    if dt < 0: return
    a = 1.0
    if kind == 'slam':
        k = eout(dt / 0.14); s = 1.7 - 0.7 * k; a = min(1, dt / 0.08)
    elif kind == 'pop':
        k = eout(dt / 0.22); s = 1.12 - 0.12 * k; a = min(1, dt / 0.12)
    else:
        s = 1.0; a = min(1, dt / 0.15)
    if out is not None and t > out:
        a *= max(0, 1 - (t - out) / 0.15)
        if a <= 0: return
    im2 = im
    if rot: im2 = im2.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(s - 1) > 0.005:
        im2 = im2.resize((max(1, round(im2.width * s)), max(1, round(im2.height * s))), Image.BICUBIC)
    if a < 1:
        al = im2.split()[3].point(lambda v: int(v * a)); im2 = im2.copy(); im2.putalpha(al)
    fr.paste(im2, (round(cx - im2.width / 2), round(cy - im2.height / 2)), im2)

def draw_string(fr, p1, p2, t, t0, dur=0.45, sag=0.06):
    dt = t - t0
    if dt < 0: return
    k = eout(dt / dur)
    d = ImageDraw.Draw(fr)
    n = 30; pts = []
    for i in range(n + 1):
        u = i / n * k
        x = p1[0] + (p2[0] - p1[0]) * u
        y = p1[1] + (p2[1] - p1[1]) * u + math.sin(u * math.pi) * sag * math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        pts.append((x, y))
    d.line([(x + 3, y + 5) for x, y in pts], fill=(20, 10, 8), width=5)
    d.line(pts, fill=RED, width=5)
    for (x, y), show in ((p1, True), (pts[-1], k > .98)):
        if show:
            d.ellipse((x - 11, y - 9, x + 13, y + 15), fill=(20, 10, 8))
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(196, 40, 36)); d.ellipse((x - 5, y - 7, x + 1, y - 1), fill=(240, 150, 140))

def draw_circle(fr, cx, cy, rx, ry, t, t0, dur=0.5):
    dt = t - t0
    if dt < 0: return
    k = eout(dt / dur); d = ImageDraw.Draw(fr)
    pts = []
    for i in range(int(60 * k) + 2):
        a = -1.2 + i / 60 * 2 * math.pi * 1.08
        pts.append((cx + rx * math.cos(a) * (1 + .03 * math.sin(a * 3)), cy + ry * math.sin(a)))
    if len(pts) > 1: d.line(pts, fill=RED, width=7, joint='curve')

def draw_route(fr, pts, t, t0, dur=1.2, dash=True):
    dt = t - t0
    if dt < 0: return
    k = eout(dt / dur); d = ImageDraw.Draw(fr)
    # Catmull-Rom yaklaşık eğri
    P = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(len(pts) - 1, i + 2)]
        for j in range(20):
            s = j / 20
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * s + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * s * s + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * s ** 3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * s + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * s * s + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * s ** 3)
            P.append((x, y))
    P.append(pts[-1]); m = max(2, int(len(P) * k))
    seg = P[:m]
    for i in range(0, len(seg) - 1):
        if dash and (i // 3) % 2: continue
        d.line((seg[i], seg[i + 1]), fill=RED, width=8)
    x, y = seg[-1]; d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=RED)
    x, y = pts[0]; d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=GOLD, outline=INK, width=3)

def plank_bar(k, total=30, hi=None):
    w = 1180; h = 120
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), fill=(14, 18, 32, 220)); d.rectangle((0, 0, w, 6), fill=GOLD + (255,))
    d.text((24, 20), 'DEĞİŞEN TAHTA', font=F(ANT, 34), fill=GOLD)
    d.text((24, 62), f'{int(k)} / {total}', font=F(ANT, 40), fill=CREAM)
    x0 = 300; cw = (w - x0 - 24) / total
    for i in range(total):
        x = x0 + i * cw
        col = GOLD if i < k else (95, 70, 48)
        if hi is not None and i == hi: col = (230, 70, 60)
        d.rectangle((x + 2, 34, x + cw - 3, 92), fill=col + (255,))
    return im

# ---------- kare ----------
_grain = None
_vig = None
def finish(fr, t):
    global _grain, _vig
    if _vig is None:
        v = Image.new('L', (W // 4, H // 4), 0); d = ImageDraw.Draw(v)
        for i in range(60):
            k = i / 60; d.ellipse((-W // 8 * (1 - k) - 40 + k * 40, -H // 8 * (1 - k) - 30 + k * 30, W // 4 + W // 8 * (1 - k) + 40 - k * 40, H // 4 + H // 8 * (1 - k) + 30 - k * 30), fill=int(255 * k))
        _vig = v.filter(ImageFilter.GaussianBlur(30)).resize((W, H), Image.BILINEAR).point(lambda x: 255 - int((255 - x) * 0.55))
        rnd = random.Random(3)
        _grain = []
        for s in range(4):
            g = Image.effect_noise((W // 2, H // 2), 22).resize((W, H), Image.NEAREST)
            _grain.append(g)
    fr = Image.composite(fr, Image.new('RGB', (W, H), (0, 0, 0)), _vig)
    g = _grain[int(round(t * FPS)) % 4]
    fr = Image.blend(fr, Image.merge('RGB', (g, g, g)), 0.045)
    return fr

# ---------- ek parçalar ----------
from PIL import ImageEnhance
BRIGHT = {'aristotle': 2.3, 'remb_old': 1.3, 'hobbes': 1.25, 'remb_young': 1.45, 'heraclitus': 1.05}
_orig_img = img
def img(key):
    if key not in _ic:
        im = _orig_img(key)
        if key in BRIGHT:
            im = ImageEnhance.Brightness(im).enhance(BRIGHT[key])
            _ic[key] = im
    return _ic[key]

def cover(key, fx, fy, z, w, h):
    im = img(key)
    s0 = max(w / im.width, h / im.height)
    cw = w / (s0 * z); ch = h / (s0 * z)
    cx = min(max(fx * im.width, cw / 2), im.width - cw / 2)
    cy = min(max(fy * im.height, ch / 2), im.height - ch / 2)
    box = (max(0, cx - cw / 2), max(0, cy - ch / 2), min(im.width, cx + cw / 2), min(im.height, cy + ch / 2))  # z=1'de kayan nokta taşmasın
    return im.resize((w, h), Image.BICUBIC, box=box)

def title_img(big, sub=None, size=140):
    f1 = F(ANT, size); f2 = F(CARI, 58)
    lines = []; cur = ''
    for w_ in big.split():
        tt = (cur + ' ' + w_).strip()
        if f1.getlength(tt) > 1600 and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur)
    lh = int(size * 1.12)
    h = lh * len(lines) + (100 if sub else 0) + 40
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 10
    for ln in lines:
        x = (W - f1.getlength(ln)) / 2
        d.text((x + 4, y + 6), ln, font=f1, fill=(0, 0, 0, 160)); d.text((x, y), ln, font=f1, fill=GOLD); y += lh
    if sub:
        x = (W - f2.getlength(sub)) / 2; d.text((x, y + 18), sub, font=f2, fill=CREAM)
    return im

def count_img(label, val):
    f1 = F(ANT, 30); f2 = F(ANT, 110)
    w = max(260, int(f2.getlength(val)) + 70, int(f1.getlength(label)) + 60); h = 190
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), fill=(14, 18, 32, 225)); d.rectangle((0, 0, w, 6), fill=GOLD + (255,))
    d.text(((w - f1.getlength(label)) / 2, 18), label, font=f1, fill=GOLD)
    d.text(((w - f2.getlength(val)) / 2, 52), val, font=f2, fill=CREAM)
    return im

def num_img(n, text):
    f1 = F(ANT, 64); f2 = F(ANT, 54)
    w = int(f2.getlength(text)) + 150; h = 100
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, h), fill=(14, 18, 32, 230)); d.rectangle((0, 0, 100, h), fill=GOLD + (255,))
    d.text(((100 - f1.getlength(n)) / 2, 8), n, font=f1, fill=NAVY)
    d.text((124, 14), text, font=f2, fill=CREAM)
    return im

def cap_img(text):
    f = F(FIR, 40); words = text.split(); lines = []; cur = ''
    for w_ in words:
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > 1500 and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur)
    lh = 54; w = int(max(f.getlength(l) for l in lines)) + 56; h = lh * len(lines) + 26
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 10, fill=(8, 10, 18, 175))
    y = 12
    for l in lines:
        d.text(((w - f.getlength(l)) / 2, y), l, font=f, fill=(245, 240, 228)); y += lh
    return im
