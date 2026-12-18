# Kötülük videosu, KAYIT 1 (açılış + deprem) örnek kurgu. PIL kareleri -> ffmpeg.
# Kullanım: python3 k1.py  (çıktı: k1_video.mp4, sonra ses.py ile birleşir)
import math, random, json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
W, H, FPS = 1920, 1080, 24
NAVY = (14, 18, 32); GOLD = (222, 178, 92); CREAM = (239, 230, 212); RED = (196, 40, 36); BLACK = (6, 7, 12)

# --- kayıttan atılan tekrarlar (orijinal saniye) ---
CUTS = [(0.0, 27.9), (30.7, 35.1), (65.2, 69.8), (78.3, 86.3), (99.6, 110.7)]
END = 135.0
def to_orig(tn):
    t = tn
    for a, b in CUTS:
        if t >= a: t += b - a
    return t
DUR = END - sum(b - a for a, b in CUTS)

_f = {}
def F(n, s):
    k = (n, s)
    if k not in _f:
        p = os.path.join(B, n) if n == 'pm.ttf' else os.path.join(FD, n)
        _f[k] = ImageFont.truetype(p, s)
    return _f[k]
ANT, CAR, CARI, FIR, FIRB = 'Anton-Regular.ttf', 'Cardo-Regular.ttf', 'Cardo-Italic.ttf', 'FiraSans-Regular.ttf', 'FiraSans-Bold.ttf'

def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def eout(x): x = cl(x); return 1 - (1 - x) ** 3
def fade(t, a, d=0.4): return ss((t - a) / d)

def text(img, s, xy, font, fill, anchor='mm', alpha=1.0, shadow=True):
    if alpha <= 0: return
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if shadow:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.text((xy[0] + 4, xy[1] + 6), s, font=font, fill=(0, 0, 0, int(200 * alpha)), anchor=anchor)
        sh = sh.filter(ImageFilter.GaussianBlur(8)); img.alpha_composite(sh)
    d.text(xy, s, font=font, fill=fill + (int(255 * alpha),), anchor=anchor)
    img.alpha_composite(lay)

def vignette():
    v = Image.new('L', (W, H), 0); d = ImageDraw.Draw(v)
    for i in range(60):
        a = int(255 * (i / 60) ** 2)
        d.ellipse([-W * 0.25 + i * 12, -H * 0.3 + i * 7, W * 1.25 - i * 12, H * 1.3 - i * 7], fill=a)
    return v.filter(ImageFilter.GaussianBlur(60))
VIG = vignette()
def apply_vig(img, k=0.75):
    dark = Image.new('RGBA', (W, H), BLACK + (255,))
    m = VIG.point(lambda p: int((255 - p) * k))
    img.paste(dark, (0, 0), m)

GRAIN = [Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).convert('L') for _ in range(6)]
def grain(img, i, k=14):
    g = GRAIN[i % 6].point(lambda p: int(abs(p - 128) * k / 128 * 2))
    img.alpha_composite(Image.merge('RGBA', [g, g, g, g.point(lambda p: p)]))

# ---------------- iblis ----------------
IB = Image.open(os.path.join(B, 'iblis.png')).convert('RGB')
IBW, IBH = IB.size
IBBG = IB.resize((W, int(W * IBH / IBW))).crop((0, 300, W, 300 + H)).filter(ImageFilter.GaussianBlur(40))
IBBG = Image.blend(IBBG, Image.new('RGB', (W, H), NAVY), 0.6)
def cam(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t <= t1:
            u = ss((t - t0) / (t1 - t0)); return [x + (y - x) * u for x, y in zip(a, b)]
    return keys[-1][1:]
IBK = [(0, .5, .5, .62), (1.5, .5, .5, .64), (4.0, .3, .14, 1.15), (6.6, .32, .15, 1.2), (8.0, .44, .24, 1.4),
       (12.2, .44, .25, 1.45), (13.8, .35, .18, 1.6), (16.2, .36, .18, 1.65), (17.6, .82, .3, 1.3),
       (19.4, .83, .31, 1.33), (21.0, .55, .32, .92), (30.7, .5, .4, .8)]
CAB = Image.open(os.path.join(B, 'cabanel.jpg')).convert('RGB')
CAB = CAB.resize((2800, round(2800 * CAB.height / CAB.width)), Image.LANCZOS)
CABBG = Image.blend(CAB.resize((W, H)).filter(ImageFilter.GaussianBlur(40)), Image.new('RGB', (W, H), NAVY), 0.6)
CABK = [(27.9, .47, .36, 1.2), (30.7, .45, .34, 1.35)]
def iblis_frame(t, keys=IBK, dark=0.0, IB=IB, IBBG=IBBG):
    IBW, IBH = IB.size
    cx, cy, s = cam(keys, t)
    img = IBBG.copy()
    cw, ch = W / s, H / s
    x0, y0 = cx * IBW - cw / 2, cy * IBH - ch / 2
    x0 = min(max(x0, -cw), IBW); y0 = min(max(y0, -ch * 0.2), IBH - ch * 0.8)
    box = (x0, y0, x0 + cw, y0 + ch)
    im = IB.transform((W, H), Image.EXTENT, box, Image.BICUBIC, fillcolor=None)
    mask = Image.new('L', IB.size, 255).transform((W, H), Image.EXTENT, box, Image.BILINEAR, fillcolor=0).filter(ImageFilter.GaussianBlur(3))
    img.paste(im, (0, 0), mask)
    img = img.convert('RGBA')
    if dark > 0: img = Image.blend(img, Image.new('RGBA', (W, H), BLACK + (255,)), dark)
    return img

# ---------------- gerçek klipler (Wikimedia Commons, VOA kamu malı) ----------------
CLIPD = os.path.join(B, 'klip')
class Clip:
    def __init__(s, name): s.path = os.path.join(CLIPD, name + '.mp4'); s.p = None; s.i = -1; s.last = None
    def open(s, i):
        if s.p: s.p.kill()
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(i / FPS), '-i', s.path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-'], stdout=subprocess.PIPE)
        s.i = i - 1
    def get(s, tl):
        i = max(0, int(tl * FPS))
        if s.p is None or i < s.i or i > s.i + 48: s.open(i)
        while s.i < i:
            b = s.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            s.last = Image.frombytes('RGB', (W, H), b); s.i += 1
        return s.last
_cl = {}
def clipf(name, tl, dark=0.4, zoom=0.03):
    if name not in _cl: _cl[name] = Clip(name)
    im = _cl[name].get(tl)
    z = 1 + zoom * tl / 8
    if z > 1.001:
        cw, ch = W / z, H / z; im = im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    im = im.convert('RGBA')
    if dark > 0: im = Image.blend(im, Image.new('RGBA', (W, H), BLACK + (255,)), dark)
    return im

# ---------------- harita ----------------
GEO = json.load(open(os.path.join(B, 'tur.geo.json')))
def proj(lon, lat, sc=95, ox=960, oy=560):
    return (ox + (lon - 35.2) * sc * math.cos(math.radians(39)), oy - (lat - 39.0) * sc)
POLYS = [[proj(*p) for p in ring] for poly in GEO['features'][0]['geometry']['coordinates'] for ring in poly[:1]]
EPI = proj(37.04, 37.17)  # Pazarcık, Kahramanmaraş
ILLER = ['Kahramanmaraş', 'Hatay', 'Adıyaman', 'Malatya', 'Gaziantep', 'Osmaniye', 'Diyarbakır', 'Şanlıurfa', 'Kilis', 'Adana', 'Elazığ']

def seismo(d, t, y, x0, x1, amp, seed, col, w=4, calm=1.0):
    pts = []
    for x in range(int(x0), int(x1), 4):
        u = (x - x0) / (x1 - x0)
        a = amp * calm * (math.sin(x * 0.11 + t * 9) * 0.5 + math.sin(x * 0.37 + seed) * 0.35 + math.sin(x * 0.053 - t * 3) * 0.4)
        pts.append((x, y + a * math.exp(-((u - 0.55) ** 2) / 0.02) + a * 0.06))
    d.line(pts, fill=col, width=w, joint='curve')

def shake(t, a, d=3.0, k=18):
    if t < a or t > a + d: return (0, 0)
    e = max(0.0, 1 - (t - a) / d) ** 1.5 * k
    return (int(math.sin(t * 61) * e), int(math.cos(t * 47) * e))

# ---------------- bina ----------------
def building(d, t, t_crack, cx=960, base=900, floors=6, alpha=255):
    fw, fh = 560, 95
    x0 = cx - fw // 2
    col = (150, 150, 158, alpha)
    for i in range(floors):
        y = base - (i + 1) * fh
        d.rectangle([x0, y, x0 + fw, y + 16], fill=col)  # döşeme
        for k, cxx in enumerate([x0 + 10, x0 + fw // 2 - 12, x0 + fw - 34]):
            thin = (i < 2 and k == 1)
            wd = 10 if thin else 24
            d.rectangle([cxx + (24 - wd) // 2, y + 16, cxx + (24 - wd) // 2 + wd, y + fh], fill=col)
        for wx in range(x0 + 60, x0 + fw - 60, 110):
            if abs(wx - (cx - 12)) < 60: continue
            d.rectangle([wx, y + 34, wx + 50, y + 74], outline=(90, 95, 110, alpha), width=3)
    d.rectangle([x0 - 40, base, x0 + fw + 40, base + 10], fill=(80, 80, 90, alpha))
    u = cl((t - t_crack) / 1.5)
    if u > 0:
        random.seed(3)
        for i in range(2):
            y = base - (i + 1) * fh + 16
            px, py = cx - 6, y
            pts = [(px, py)]
            for s in range(8):
                px += random.randint(-14, 14); py += fh / 8
                pts.append((px, py))
            n = max(2, int(len(pts) * u))
            d.line(pts[:n], fill=RED + (alpha,), width=5)
    return (x0, base, fw, fh)

def tag(img, t, a, xy, tip, s, col=GOLD):
    al = fade(t, a, 0.35)
    if al <= 0: return
    d = ImageDraw.Draw(img)
    d.line([tip, xy], fill=col + (int(255 * al),), width=3)
    d.ellipse([tip[0] - 9, tip[1] - 9, tip[0] + 9, tip[1] + 9], outline=col + (int(255 * al),), width=4)
    f = F(FIRB, 34); bb = d.textbbox(xy, s, font=f, anchor='lm')
    d.rectangle([bb[0] - 14, bb[1] - 10, bb[2] + 14, bb[3] + 10], fill=(14, 18, 32, int(235 * al)), outline=col + (int(255 * al),), width=2)
    d.text(xy, s, font=f, fill=CREAM + (int(255 * al),), anchor='lm')

def stamp(img, t, a, s, xy, size=150, rot=-8, col=RED):
    if t < a: return
    u = eout((t - a) / 0.18); sc = 1.6 - 0.6 * u
    f = F(ANT, int(size * sc))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox(xy, s, font=f, anchor='mm')
    d.rectangle([bb[0] - 30, bb[1] - 24, bb[2] + 30, bb[3] + 24], outline=col + (230,), width=int(12 * sc))
    d.text(xy, s, font=f, fill=col + (235,), anchor='mm')
    lay = lay.rotate(rot, center=xy, resample=Image.BICUBIC)
    img.alpha_composite(lay)

# ---------------- silüet ----------------
def bust(d, cx, cy, s, fill):
    d.ellipse([cx - 95 * s, cy - 330 * s, cx + 95 * s, cy - 100 * s], fill=fill)
    d.polygon([(cx - 55 * s, cy - 130 * s), (cx + 55 * s, cy - 130 * s), (cx + 70 * s, cy - 40 * s), (cx + 330 * s, cy + 60 * s),
               (cx + 380 * s, cy + 400 * s), (cx - 380 * s, cy + 400 * s), (cx - 330 * s, cy + 60 * s), (cx - 70 * s, cy - 40 * s)], fill=fill)

# ---------------- kâğıt ----------------
PAPER = Image.new('RGB', (1100, 1300), (232, 224, 205))
_pd = ImageDraw.Draw(PAPER)
for i in range(16):
    _pd.line([(110, 420 + i * 48), (990 - (i % 4) * 120, 420 + i * 48)], fill=(190, 182, 165), width=6)
PAPER = Image.blend(PAPER, Image.effect_noise((1100, 1300), 30).convert('RGB'), 0.06)

def frame(tn, i):
    t = to_orig(tn)
    img = Image.new('RGBA', (W, H), BLACK + (255,))
    d = ImageDraw.Draw(img)
    if t < 30.7:  # A-B: iblis
        dark = 0.55 * ss((t - 24.0) / 1.2)
        img = iblis_frame(t, CABK, dark=0.5, IB=CAB, IBBG=CABBG)
        apply_vig(img, 0.6)
        a = fade(t, 28.1, 0.4)
        if a > 0:
            text(img, 'BAZI İNSANLARI', (1420, 400), F(ANT, 120), CREAM, alpha=a)
            text(img, 'KÖTÜ', (1420, 570), F('pm.ttf', 230), RED, alpha=fade(t, 28.9, 0.25))
            text(img, 'YAPAN NE?', (1420, 740), F(ANT, 120), CREAM, alpha=fade(t, 29.4, 0.3))
        if t < 28.5: img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, ss((t - 27.9) / 0.6))
    elif t < 38.6:  # "önce en zor yerden"
        a = 1 - fade(t, 37.6, 0.6)
        text(img, 'önce en zor yerden', (960, 540), F(CARI, 64), (170, 165, 150), alpha=fade(t, 35.6, 0.6) * a)
    elif t < 52.4:  # C-D: gerçek görüntü + tarih, saat, harita, sayı
        if t < 41.0:
            img = clipf('A_uydu', t - 38.8, 0.45)
            text(img, '6 ŞUBAT 2023', (960, 540), F(ANT, 130), CREAM, alpha=fade(t, 38.9, 0.3))
        elif t < 43.6:
            text(img, '04:17', (960, 500), F(ANT, 200), CREAM, alpha=fade(t, 41.0, 0.15))
            text(img, 'gece', (960, 650), F(CARI, 60), (210, 205, 190), alpha=fade(t, 41.3, 0.3))
        elif t < 45.7:
            ox, oy = shake(t, 44.4, 1.6, 22)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            for poly in POLYS:
                pts = [(x + ox, y + oy + 40) for x, y in poly]
                dl.polygon(pts, fill=(24, 30, 50, 255)); dl.line(pts + [pts[0]], fill=GOLD + (220,), width=3)
            ex, ey = EPI[0] + ox, EPI[1] + oy + 40
            for k in range(4):
                r = ((t - 43.6) * 160 + k * 90) % 360
                dl.ellipse([ex - r, ey - r, ex + r, ey + r], outline=RED + (int(230 * (1 - r / 360)),), width=5)
            dl.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=RED + (255,))
            dl.text((ex + 30, ey - 50), 'Kahramanmaraş', font=F(FIRB, 40), fill=CREAM + (255,), anchor='lm')
            img.alpha_composite(lay)
            text(img, '6 ŞUBAT 2023 · 04:17', (960 + ox, 130 + oy), F(ANT, 70), CREAM)
        else:
            img = clipf('D_genis', t - 43.5, 0.55) if t < 48.3 else img
            if t >= 48.3: img = Image.blend(clipf('D_genis', 4.8, 0.55), img, fade(t, 48.3, 1.2))
            u = eout((t - 45.7) / 2.4); n = int(50000 * u) // 10 * 10
            text(img, f'{n:,}'.replace(',', '.') + ('+' if u > 0.99 else ''), (960, 480), F(ANT, 230), CREAM, alpha=fade(t, 45.7, 0.2))
            text(img, 'hayatını kaybetti', (960, 640), F(CARI, 56), (220, 215, 200), alpha=fade(t, 47.2, 0.5))
            for k, s in enumerate(ILLER):
                a = fade(t, 48.6 + k * 0.3, 0.5)
                text(img, s, (160 + (k % 6) * 320, 880 + (k // 6) * 62), F(CAR, 40), (210, 205, 192), alpha=a)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 38.8, 0.3) * (1 - fade(t, 52.0, 0.4)))
    elif t < 65.2:  # E: gerçek görüntü + dört satır
        if t < 58.0:
            img = clipf('E_kepce', t - 52.4, 0.45)
            text(img, 'Kimse depreme kötü demiyor.', (960, 540), F(CAR, 72), CREAM, alpha=fade(t, 55.0, 0.4))
        else:
            seismo(ImageDraw.Draw(img), t, 220, 120, 1800, 150, 2, (120, 110, 100, 255), 4, 0.15)
            lines = [(58.6, 'Bizi seçmedi.'), (60.3, 'Bize kızmadı.'), (61.9, 'Acı çekmemizi istemedi.'), (63.8, 'Sadece oldu.')]
            for k, (a, s) in enumerate(lines):
                text(img, s, (560, 380 + k * 105), F(CAR if k < 3 else ANT, 72 if k < 3 else 82), GOLD if k == 3 else CREAM, anchor='lm', alpha=fade(t, a, 0.3))
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 52.5, 0.5))
    elif t < 78.3:  # F: acı + niyet = kötülük
        y = 540
        text(img, 'ACI', (380, y), F(ANT, 170), CREAM, alpha=fade(t, 71.4, 0.3))
        if t > 72.0:
            stamp(img, t, 72.1, 'YETMEZ', (380, y + 150), 70, -6)
        text(img, '+', (650, y), F(ANT, 140), (150, 145, 135), alpha=fade(t, 73.5, 0.3))
        text(img, 'NİYET', (930, y), F(ANT, 170), GOLD, alpha=fade(t, 74.2, 0.3))
        text(img, 'birinin bilerek yapması', (930, y + 140), F(CARI, 48), (200, 195, 180), alpha=fade(t, 75.6, 0.4))
        text(img, '=', (1230, y), F(ANT, 140), (150, 145, 135), alpha=fade(t, 76.4, 0.3))
        text(img, 'KÖTÜ', (1530, y + 10), F('pm.ttf', 170), RED, alpha=fade(t, 76.8, 0.2))
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 69.9, 0.3) * (1 - fade(t, 77.9, 0.35)))
    elif t < 91.2:  # G: gerçek yıkım
        img = clipf('F_araba', (t - 86.3) * 0.8, 0.3)
        text(img, 'Ama bir dakika.', (960, 140), F(CARI, 60), (220, 215, 200), alpha=fade(t, 86.4, 0.3) * (1 - fade(t, 88.6, 0.3)))
        text(img, 'O gece yıkılan binaların bir kısmı', (960, 960), F(CAR, 52), CREAM, alpha=fade(t, 89.3, 0.3))
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 86.3, 0.35))
    elif t < 99.6:  # H: bina
        dl = ImageDraw.Draw(img)
        ox, oy = shake(t, 91.3, 1.2, 10)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        building(dd, t, 91.5)
        img.alpha_composite(lay, (ox, oy))
        text(img, 'Ama bir dakika.', (960, 140), F(CARI, 60), (200, 195, 180), alpha=fade(t, 86.4, 0.3) * (1 - fade(t, 89.0, 0.4)))
        tag(img, t, 92.0, (1380, 700), (972 + ox, 760 + oy), 'kurallara uyulmadan')
        if t > 93.8:
            text(img, 'DEPREM', (360, 200), F(ANT, 80), (150, 145, 135), alpha=fade(t, 93.9, 0.3))
            text(img, 'kötü değil', (360, 290), F(CARI, 56), (150, 145, 135), alpha=fade(t, 94.6, 0.3))
        if t > 96.0:  # bina geri çekilir, kelime yavaşça belirir (damga yok)
            k = fade(t, 96.0, 0.8)
            img = Image.blend(img, Image.new('RGBA', (W, H), BLACK + (255,)), 0.7 * k)
            a = fade(t, 96.3, 0.9); sc = 1.08 - 0.08 * eout((t - 96.3) / 2.5)
            text(img, 'bile bile', (960, 540), F(CARI, int(150 * sc)), (225, 70, 60), alpha=a)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 91.2, 0.2) * (1 - fade(t, 99.2, 0.4)))
    elif t < 115.9:  # I: doğadan insana
        dl = ImageDraw.Draw(img)
        u = ss((t - 112.9) / 2.2)
        seismo(dl, t, 560, 0, 960 + 0 * u, 110, 5, (150, 140, 128, 255), 4, 1 - 0.5 * u)
        bust(dl, 1350, 640, 1.0, (24, 26, 36, 255))
        if t > 113.0:
            glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
            r = 40 + 80 * u
            dg.ellipse([1350 - r, 760 - r, 1350 + r, 760 + r], fill=RED + (int(200 * u),))
            glow = glow.filter(ImageFilter.GaussianBlur(50)); img.alpha_composite(glow)
            dl = ImageDraw.Draw(img)
            dl.line([(960, 560), (1100, 600), (1350, 760)], fill=RED + (int(255 * u),), width=4)
        text(img, 'Kötülük tam da burada.', (560, 300), F(CAR, 66), CREAM, alpha=fade(t, 111.0, 0.3))
        text(img, 'doğadan çıkıp', (560, 820), F(CARI, 52), (180, 175, 160), alpha=fade(t, 113.0, 0.3))
        text(img, 'insanın içine', (560, 890), F(CARI, 52), RED, alpha=fade(t, 114.0, 0.3))
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 110.7, 0.3) * (1 - fade(t, 115.6, 0.3)))
    elif t < 130.0:  # J: soruşturma dosyası
        z = 0.78 + 0.08 * ss((t - 116) / 14) + 0.08 * ss((t - 126.6) / 2.5)
        p = PAPER.copy(); dp = ImageDraw.Draw(p)
        dp.text((110, 110), 'SORUŞTURMA', font=F(ANT, 110), fill=(60, 50, 40))
        dp.text((110, 330), 'Kahramanmaraş merkezli depremler · müteahhit ifadeleri', font=F(FIR, 34), fill=(90, 80, 70))
        if t > 117.0:
            sw = Image.new('RGBA', p.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sw)
            ds.text((770, 130), 'DOSYA', font=F(ANT, 64), fill=RED + (int(200 * fade(t, 117.0, 0.15)),))
            p.paste(sw.rotate(10, center=(850, 170)), (0, 0), sw.rotate(10, center=(850, 170)))
        q1, q2 = 'Ben projeye uygun yaptım.', 'Denetim de onayladı.'
        n1 = int(len(q1) * cl((t - 122.8) / 1.8)); n2 = int(len(q2) * cl((t - 125.3) / 1.2))
        bx = Image.new('RGBA', p.size, (0, 0, 0, 0)); db = ImageDraw.Draw(bx)
        if t > 122.6:
            db.rectangle([80, 640, 1020, 900], fill=(255, 250, 236, 255), outline=(60, 50, 40, 255), width=3)
            db.text((120, 680), '“' + q1[:n1], font=F(CARI, 64), fill=(30, 24, 20, 255))
            db.text((120, 780), q2[:n2] + ('”' if n2 == len(q2) else ''), font=F(CARI, 64), fill=(30, 24, 20, 255))
            if t > 127.2:
                ul = cl((t - 127.2) / 0.8)
                db.line([(120, 870), (120 + 860 * ul, 870)], fill=GOLD + (255,), width=10)
        p = p.convert('RGBA'); p.alpha_composite(bx)
        pw, ph = int(1100 * z), int(1300 * z)
        ps = p.resize((pw, ph), Image.BICUBIC).rotate(-2, expand=True, resample=Image.BICUBIC)
        img = Image.new('RGBA', (W, H), (28, 24, 22, 255))
        cy = 540 - int(150 * ss((t - 122) / 1.5))
        img.alpha_composite(ps, (960 - ps.width // 2, cy - ps.height // 2 + 120))
        apply_vig(img, 0.7)
        text(img, 'yüzlerce müteahhit hakkında soruşturma', (960, 1010), F(FIR, 40), CREAM, alpha=fade(t, 116.3, 0.3) * (1 - fade(t, 120.0, 0.4)))
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 115.9, 0.3) * (1 - fade(t, 129.7, 0.4)))
    else:  # K: karanlık salon, cam kabin
        dl = ImageDraw.Draw(img)
        a = fade(t, 130.1, 1.2) * (1 - fade(t, 134.2, 0.8))
        light = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(light)
        dg.polygon([(900, 0), (1020, 0), (1250, 1080), (670, 1080)], fill=(255, 220, 160, int(40 * a)))
        light = light.filter(ImageFilter.GaussianBlur(40)); img.alpha_composite(light)
        dl = ImageDraw.Draw(img)
        bust(dl, 960, 760, 0.55, (3, 3, 6, int(255 * a)))
        dl.rectangle([700, 380, 1220, 1000], outline=(150, 170, 190, int(120 * a)), width=5)
        dl.line([(740, 400), (820, 980)], fill=(200, 220, 240, int(40 * a)), width=14)
        dl.rectangle([620, 960, 1300, 1080], fill=(18, 14, 12, int(255 * a)))
        text(img, 'çok daha karanlık bir salonda', (960, 160), F(CARI, 52), (190, 185, 170), alpha=fade(t, 131.0, 0.5) * (1 - fade(t, 134.0, 0.6)))
    apply_vig(img, 0.35)
    grain(img, i, 10)
    return img.convert('RGB')

if __name__ == '__main__':
    import sys
    out = os.path.join(B, 'k1_video.mp4')
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    if len(sys.argv) > 3: out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(a * FPS), int(b * FPS)):
        p.stdin.write(frame(i / FPS, i).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, DUR)
