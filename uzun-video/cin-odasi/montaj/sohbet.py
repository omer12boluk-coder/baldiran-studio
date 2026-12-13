# Çin Odası: gerçekçi sohbet animasyonları (kodla çizilir, kredi yok).
#  - telefon(): gece, karanlık mod, markasız sohbet uygulaması. Kullanıcı mesajı klavyeden harf harf yazılır,
#    gönderilir, "yazıyor…" göstergesi çıkar, yapay zekânın cevabı kelime kelime akar. Ekran ışığı, hafif el titremesi,
#    yavaş yakınlaşma.
#  - terminal(): ELİZA anı için eski yeşil-siyah ekran; satırlar harf harf basılır.
# Olay listesi (zamanlar çekim başına göre saniye; plan.py çapaları sözcük zamanına çevirir):
#   ('gecmis', kim, metin)            baştan ekranda olan mesaj (kim: 'sen' | 'o')
#   ('yaz', metin, t0, t1)            kullanıcı t0..t1 arasında yazar, t1'de gönderir
#   ('akis', metin, t0, t1)           yapay zekâ cevabı: t0'dan önce ~1 sn "yazıyor…", sonra t1'e kadar kelime kelime
#   ('vurgu', t0)                     son yapay zekâ balonunu parlatır
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def _font(names, size):
    for n in names:
        for d in ('/usr/share/fonts/opentype/inter', '/usr/share/fonts/truetype/dejavu', os.path.join(os.path.dirname(__file__), '..', '..', 'theseus', 'fonts')):
            p = os.path.join(d, n)
            if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()
_FC = {}
def FI(size, w='Regular'):
    k = (size, w)
    if k not in _FC: _FC[k] = _font([f'Inter-{w}.otf', 'FiraSans-Regular.ttf', 'DejaVuSans.ttf'], size)
    return _FC[k]
def FM(size):
    k = ('mono', size)
    if k not in _FC: _FC[k] = _font(['DejaVuSansMono.ttf'], size)
    return _FC[k]

def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def eout(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3

# ---------------- telefon ----------------
PW, PH = 470, 960           # cihaz (doğal boy)
BZ = 16                     # çerçeve
SW, SH = PW - 2 * BZ, PH - 2 * BZ
BUB_SEN = (10, 132, 255); BUB_O = (38, 38, 41); TXT_O = (236, 236, 240); GRI = (142, 142, 147)
MF = 33                     # mesaj yazı boyu
KB_H = 300

def _wrap(f, s, maxw):
    out = []; cur = ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if f.getlength(t) > maxw and cur: out.append(cur); cur = w
        else: cur = t
    if cur: out.append(cur)
    return out or ['']

def _bubble(kim, metin, glow=0.0):
    f = FI(MF); lines = _wrap(f, metin, 320); lh = int(MF * 1.32)
    w = int(max(f.getlength(l) for l in lines)) + 34; h = lh * len(lines) + 22
    pad = 18
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if glow > 0:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((pad - 4, pad - 4, pad + w + 4, pad + h + 4), 26, fill=(120, 170, 255, int(200 * glow)))
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), 22, fill=(BUB_SEN if kim == 'sen' else BUB_O) + (255,))
    y = pad + 10
    for l in lines: d.text((pad + 17, y), l, font=f, fill=(255, 255, 255) if kim == 'sen' else TXT_O); y += lh
    return im, pad

def _typing_bubble(t):
    pad = 18; w, h = 92, 52
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), 22, fill=BUB_O + (255,))
    for i in range(3):
        ph = (t * 2.2 - i * 0.18) % 1.0; up = max(0, math.sin(ph * math.pi * 2)) * 5; a = 120 + int(120 * max(0, math.sin(ph * math.pi * 2)))
        cx = pad + 26 + i * 20; cy = pad + h / 2 - up
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(170, 170, 176, a))
    return im, pad

ROWS = ['qwertyuıopğü', 'asdfghjklşi', 'zxcvbnmöç']
def _keyboard(press=None):
    kb = Image.new('RGBA', (SW, KB_H), (28, 28, 30, 255)); d = ImageDraw.Draw(kb)
    kw = (SW - 8) / 12; kh = 54; f = FI(24)
    for r, row in enumerate(ROWS):
        n = len(row); x0 = (SW - n * kw) / 2; y = 14 + r * (kh + 12)
        for i, ch in enumerate(row):
            x = x0 + i * kw
            on = press is not None and press == ch
            d.rounded_rectangle((x + 3, y, x + kw - 3, y + kh), 7, fill=(110, 110, 116) if on else (66, 66, 70))
            d.text((x + kw / 2 - f.getlength(ch) / 2, y + 12), ch, font=f, fill=(255, 255, 255))
    y = 14 + 3 * (kh + 12)
    d.rounded_rectangle((8, y, 86, y + kh), 7, fill=(46, 46, 50)); d.text((22, y + 14), '123', font=FI(20), fill=(255, 255, 255))
    on = press == ' '
    d.rounded_rectangle((96, y, SW - 96, y + kh), 7, fill=(110, 110, 116) if on else (66, 66, 70))
    d.text((SW / 2 - FI(20).getlength('boşluk') / 2, y + 15), 'boşluk', font=FI(20), fill=(220, 220, 224))
    d.rounded_rectangle((SW - 86, y, SW - 8, y + kh), 7, fill=(46, 46, 50)); d.text((SW - 70, y + 14), 'gönder', font=FI(16), fill=(220, 220, 224))
    return kb

def _durum(olaylar, t):
    """t anındaki mesaj listesi, giriş metni, klavye ve göstergeler."""
    msgs = []; giris = ''; kb = 0.0; press = None; yaziyor = False; vurgu = 0.0; typing_t = None
    for o in olaylar:
        k = o[0]
        if k == 'gecmis': msgs.append([o[1], o[2], 1.0])
        elif k == 'yaz':
            _, metin, t0, t1 = o
            if t < t0 - 0.35: continue
            kb = max(kb, ease((t - (t0 - 0.35)) / 0.3))
            if t < t1:
                n = int(len(metin) * max(0, (t - t0)) / max(0.1, t1 - t0)); giris = metin[:n]
                if 0 < n <= len(metin) and t >= t0: press = metin[n - 1].lower().replace('İ', 'i')
            else:
                msgs.append(['sen', metin, eout((t - t1) / 0.3)]); giris = ''
                kb = min(kb, 1 - ease((t - t1 - 0.25) / 0.3))
        elif k == 'akis':
            _, metin, t0, t1 = o
            if t < t0 - 1.1: continue
            if t < t0: yaziyor = True; typing_t = t; continue
            ws = metin.split(); n = max(1, min(len(ws), 1 + int(len(ws) * (t - t0) / max(0.1, t1 - t0))))
            msgs.append(['o', ' '.join(ws[:n]), eout((t - t0) / 0.25)])
        elif k == 'vurgu':
            if t >= o[1]: vurgu = min(1, (t - o[1]) / 0.4) * (0.75 + 0.25 * math.sin((t - o[1]) * 4))
    return msgs, giris, kb, press, yaziyor, typing_t, vurgu

def phone_img(olaylar, t, saat='02:00', ad='Asistan'):
    msgs, giris, kb, press, yaziyor, typing_t, vurgu = _durum(olaylar, t)
    dev = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(dev)
    d.rounded_rectangle((0, 0, PW - 1, PH - 1), 70, fill=(22, 22, 24, 255), outline=(78, 78, 84, 255), width=3)
    scr = Image.new('RGBA', (SW, SH), (0, 0, 0, 255)); s = ImageDraw.Draw(scr)
    # durum çubuğu
    s.text((40, 16), saat, font=FI(21, 'SemiBold'), fill=(255, 255, 255))
    bx = SW - 70; s.rounded_rectangle((bx, 20, bx + 38, 38), 5, outline=(200, 200, 204), width=2); s.rectangle((bx + 4, 24, bx + 24, 34), fill=(255, 255, 255)); s.rectangle((bx + 40, 26, bx + 42, 32), fill=(200, 200, 204))
    for i in range(4): s.rectangle((bx - 44 + i * 8, 36 - 5 - i * 3, bx - 39 + i * 8, 36), fill=(255, 255, 255))
    s.rounded_rectangle((SW / 2 - 62, 12, SW / 2 + 62, 46), 17, fill=(10, 10, 10))       # kamera adası
    # başlık
    hy = 62; s.text((14, hy + 6), '‹', font=FI(44), fill=BUB_SEN)
    av = Image.new('RGBA', (48, 48)); ad_ = ImageDraw.Draw(av)
    for r in range(24, 0, -1):
        c = (int(90 + 70 * r / 24), int(80 + 40 * (1 - r / 24)), 230, 255); ad_.ellipse((24 - r, 24 - r, 24 + r, 24 + r), fill=c)
    ad_.text((24 - FI(24).getlength('✦') / 2, 9), '✦', font=_font(['DejaVuSans.ttf'], 24), fill=(255, 255, 255))
    scr.paste(av, (50, hy + 6), av)
    s.text((110, hy + 4), ad, font=FI(23, 'SemiBold'), fill=(255, 255, 255))
    s.text((110, hy + 33), 'yazıyor…' if yaziyor else 'çevrimiçi', font=FI(17), fill=(52, 199, 89) if yaziyor else GRI)
    s.line((0, hy + 66, SW, hy + 66), fill=(40, 40, 44), width=1)
    top = hy + 70
    # alt: giriş + klavye
    kb_y = SH - int(KB_H * kb); in_h = 64; in_y = kb_y - in_h - (6 if kb > 0 else 22)
    s.rounded_rectangle((14, in_y + 10, SW - 66, in_y + in_h - 6), 22, fill=(28, 28, 30), outline=(58, 58, 62), width=1)
    fi = FI(23)
    if giris:
        g = giris
        while fi.getlength(g) > SW - 110 and len(g) > 1: g = g[1:]
        s.text((30, in_y + 25), g, font=fi, fill=(255, 255, 255))
        if int(t * 2.4) % 2 == 0: cx = 30 + fi.getlength(g) + 2; s.line((cx, in_y + 22, cx, in_y + 50), fill=BUB_SEN, width=2)
        s.ellipse((SW - 56, in_y + 12, SW - 14, in_y + in_h - 8), fill=BUB_SEN); s.text((SW - 44, in_y + 16), '↑', font=_font(['DejaVuSans.ttf'], 26), fill=(255, 255, 255))
    else:
        s.text((30, in_y + 25), 'Mesaj', font=fi, fill=(92, 92, 98))
    if kb > 0: k_ = _keyboard(press); scr.paste(k_, (0, kb_y), k_)
    # mesajlar (alttan yukarı)
    y = in_y - 4; items = []
    if yaziyor: items.append(('typ', None, 1.0))
    for kim, metin, a in reversed(msgs): items.append((kim, metin, a))
    son_o = next((i for i, it in enumerate(items) if it[0] == 'o'), None)
    clip = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    for i, (kim, metin, a) in enumerate(items):
        if kim == 'typ': im, pad = _typing_bubble(typing_t or t)
        else: im, pad = _bubble(kim, metin, vurgu if (i == son_o and vurgu > 0) else 0)
        y -= im.height - 2 * pad + 12
        if y + im.height < top: break
        x = (SW - im.width + pad - 10) if kim == 'sen' else (10 - pad + 4)
        dy = int((1 - a) * 18)
        if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
        clip.paste(im, (int(x), int(y - pad + dy)), im)
    clip = clip.crop((0, top, SW, in_y)); scr.paste(clip, (0, top), clip)
    # ekran camı yansıması
    gl = Image.new('RGBA', (SW, SH), (0, 0, 0, 0)); ImageDraw.Draw(gl).polygon([(0, 0), (SW * .55, 0), (0, SH * .38)], fill=(255, 255, 255, 10))
    scr = Image.alpha_composite(scr, gl)
    m = Image.new('L', (SW, SH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, SW - 1, SH - 1), 56, fill=255)
    dev.paste(scr, (BZ, BZ), m)
    return dev

_GLOW = {}
def _glow(w, h):
    k = (w, h)
    if k not in _GLOW:
        g = Image.new('RGBA', (w + 600, h + 600), (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle((300, 300, 300 + w, 300 + h), 80, fill=(70, 110, 200, 120))
        _GLOW[k] = g.filter(ImageFilter.GaussianBlur(110))
    return _GLOW[k]

def draw_phone(fr, olaylar, t, dur, cx=0.5, z0=1.0, z1=1.22, odak=(0.5, 0.7), saat='02:00'):
    """fr: RGB kare. Yavaş yakınlaşma z0->z1, hafif el titremesi, ekran ışığı. odak=(px,py) yakınlaşmanın hedefi (telefon içi 0-1)."""
    W, H = fr.size
    u = ease(t / max(dur, 0.1)); z = z0 + (z1 - z0) * u
    ph = phone_img(olaylar, t, saat)
    sc = (H * 0.86 / PH) * z
    im = ph.resize((int(PW * sc), int(PH * sc)), Image.BICUBIC)
    rot = 0.5 * math.sin(t * 0.7) + 0.25 * math.sin(t * 1.9 + 1)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    dx = 4 * math.sin(t * 1.1) + 2 * math.sin(t * 2.7); dy = 3 * math.sin(t * 0.9 + 2) + 2 * math.sin(t * 2.3)
    x = cx * W - im.width / 2 + dx; y = H * 0.465 - im.height / 2 + dy
    if odak:
        x -= (odak[0] - 0.5) * PW * sc * (z - z0) * 2.2; y -= (odak[1] - 0.5) * PH * sc * (z - z0) * 2.2
    # koyulaştır + ekran ışığı
    fr2 = fr
    g = _glow(int(PW * sc), int(PH * sc)); gx = int(x + im.width / 2 - g.width / 2); gy = int(y + im.height / 2 - g.height / 2)
    base = fr2.convert('RGBA'); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(g, (gx, gy), g)
    base = Image.alpha_composite(base, lay)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 20, y + 30, x + im.width + 10, y + im.height + 20), 70, fill=(0, 0, 0, 150))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(24)))
    base.paste(im, (int(x), int(y)), im)
    return base.convert('RGB')

# ---------------- ELİZA terminali ----------------
GREEN = (70, 255, 122)
def terminal_img(W, H, satirlar, t):
    """satirlar: [(metin, t0, t1)] t0..t1 arasında harf harf basılır; t0<0 olanlar baştan tam."""
    f = FM(56); lh = 82
    lay = Image.new('RGB', (W, H), (2, 10, 4)); d = ImageDraw.Draw(lay)
    x0, y = 130, 140; son = None
    for metin, t0, t1 in satirlar:
        if t < t0: break
        n = len(metin) if t >= t1 or t0 < 0 else int(len(metin) * (t - t0) / max(0.1, t1 - t0))
        d.text((x0, y), metin[:n], font=f, fill=GREEN); son = (x0 + f.getlength(metin[:n]), y); y += lh
    if son and int(t * 2) % 2 == 0: d.rectangle((son[0] + 6, son[1] + 6, son[0] + 38, son[1] + 64), fill=GREEN)
    glow = lay.filter(ImageFilter.GaussianBlur(7))
    out = Image.blend(lay, Image.eval(glow, lambda v: min(255, v * 2)), 0.35)
    return out

_SCAN = {}
def draw_terminal(fr, satirlar, t, t_in):
    W, H = fr.size
    if t < t_in: return fr
    a = ease((t - t_in) / 0.35)
    im = terminal_img(W, H, satirlar, t)
    if (W, H) not in _SCAN:
        sl = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(sl)
        for yy in range(0, H, 4): dd.line((0, yy, W, yy), fill=70)
        vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-W * .15, -H * .25, W * 1.15, H * 1.25), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(120))
        _SCAN[(W, H)] = (sl, vg)
    sl, vg = _SCAN[(W, H)]
    im = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), im, sl)
    im = Image.composite(im, Image.new('RGB', (W, H), (0, 0, 0)), vg)
    flick = 1 - 0.03 * (0.5 + 0.5 * math.sin(t * 37))
    im = Image.eval(im, lambda v: int(v * flick))
    return Image.blend(fr, im, a)
