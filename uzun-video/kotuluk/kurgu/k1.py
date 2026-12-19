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
# 19 Aralık: yeni kayıt (zaman.py). Yeni zaman -> eski görsel zamanı haritası.
import json as _json
_ZP = os.path.join(B, 'zaman.json')
ZM = _json.load(open(_ZP)) if os.path.exists(_ZP) else None
if ZM:
    import numpy as _np
    _NW, _OD = zip(*ZM['anchors']); A_NEW = ZM['A_NEW']
    def M(tnew): return float(_np.interp(tnew, _NW, _OD))      # birleşik yeni -> birleşik eski
    def MINV(told): return float(_np.interp(told, _OD, _NW))
    DUR = ZM['END_NEW'] - A_NEW

_f = {}
def F(n, s):
    k = (n, s)
    if k not in _f:
        if KN.FERAH and n in (ANT, CAR, CARI, FIR, FIRB):
            big = s >= 80
            f = ImageFont.truetype(os.path.join(FD, 'Jost-VF.ttf' if big else 'Lexend-VF.ttf'), s)
            f.set_variation_by_name(('ExtraLight' if n == ANT else 'Light') if big else {FIRB: 'Medium'}.get(n, 'Regular')); _f[k] = f; return f
        p = os.path.join(B, n) if n == 'pm.ttf' else os.path.join(FD, n)
        _f[k] = ImageFont.truetype(p, s)
    return _f[k]
ANT, CAR, CARI, FIR, FIRB = 'Anton-Regular.ttf', 'Cardo-Regular.ttf', 'Cardo-Italic.ttf', 'FiraSans-Regular.ttf', 'FiraSans-Bold.ttf'
import kinetic as KN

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

# ---------------- gravür sahneleri ----------------
import gravur as G
import kinetic as KN
from kinetic import K, blurbg
from PIL import ImageChops
INK, PAP, GRED = G.INK, G.PAP, G.RED
cached = G.cached

def g_clock(v):
    rng = random.Random(100 + v); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c, r = (620, 540), 250
    ring = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(ring)
    dr.ellipse([c[0] - r - 40, c[1] - r - 40, c[0] + r + 40, c[1] + r + 40], fill=255); dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=0)
    G.ink(lay, G.hatch_mask(rng, (c[0] - r - 40, c[1] - r - 40, c[0] + r + 40, c[1] + r + 40), 45, 8, 2, ring))
    G.wcircle(d, rng, c, r + 40, 5); G.wcircle(d, rng, c, r, 3)
    for k in range(60):
        a = math.radians(k * 6 - 90); l = 34 if k % 5 == 0 else 12
        G.wline(d, rng, (c[0] + (r - 14) * math.cos(a), c[1] + (r - 14) * math.sin(a)), (c[0] + (r - 14 - l) * math.cos(a), c[1] + (r - 14 - l) * math.sin(a)), 5 if k % 5 == 0 else 2, amp=0.8)
    return lay

def g_map(v):
    rng = random.Random(300 + v); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
    for poly in POLYS: dm.polygon([(x, y + 40) for x, y in poly], fill=255)
    G.ink(lay, G.hatch_mask(rng, (300, 150, 1650, 950), 45, 12, 2, m))
    outs = [G.wpoly(rng, [(x, y + 40) for x, y in poly], seg=None, amp=1.4, closed=True) for poly in POLYS]
    return lay, outs

def g_rules():
    rng = random.Random(7); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    G.ink(lay, G.hatch_mask(rng, (200, 60, 1720, 250), 0, 32, 1), (140, 115, 90))
    return lay

def g_building(v, cx=960, base=900, fw=560, fh=95):
    rng = random.Random(500 + v); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0 = cx - fw // 2
    for i in range(6):
        y = base - (i + 1) * fh
        G.ink(lay, G.hatch_mask(rng, (x0, y, x0 + fw, y + fh), 45, 11, 2))
        for wx in range(x0 + 50, x0 + fw - 60, 130):
            if abs(wx + 30 - cx) < 70: continue
            d.rectangle([wx, y + 28, wx + 60, y + 76], fill=PAP + (255,))
            for a, b in [((wx, y + 28), (wx + 60, y + 28)), ((wx, y + 76), (wx + 60, y + 76)), ((wx, y + 28), (wx, y + 76)), ((wx + 60, y + 28), (wx + 60, y + 76))]:
                G.wline(d, rng, a, b, 2)
        G.wline(d, rng, (x0 - 10, y), (x0 + fw + 10, y), 5)
        for k, xx in enumerate([x0, cx - 6, x0 + fw]):
            G.wline(d, rng, (xx, y), (xx, y + fh), 2 if (i < 2 and k == 1) else 6)
    G.wline(d, rng, (x0 - 60, base), (x0 + fw + 60, base), 6)
    G.ink(lay, G.hatch_mask(rng, (x0 - 60, base + 4, x0 + fw + 60, base + 40), -45, 9, 2))
    return lay

CRACK = None
def crack_pts(cx=960, base=900, fh=95):
    rng = random.Random(3); pts = [(cx - 6, base - 2 * fh + 16)]
    for s in range(12): pts.append((pts[-1][0] + rng.randint(-15, 15), pts[-1][1] + (2 * fh - 16) / 12))
    return pts

def bust_mask(cx, cy, s):
    m = Image.new('L', (W, H), 0); bust(ImageDraw.Draw(m), cx, cy, s, 255); return m

def g_bust(v):
    rng = random.Random(700 + v); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    m = bust_mask(1350, 640, 1.0)
    box = (950, 290, 1750, 1080)
    G.ink(lay, G.hatch_mask(rng, box, 45, 8, 2, m)); G.ink(lay, G.hatch_mask(rng, box, -45, 12, 2, m))
    e = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
    G.ink(lay, e)
    return lay
WASH = None
def g_wash():
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([1350 - 130, 760 - 130, 1350 + 130, 760 + 130], fill=255)
    return m.filter(ImageFilter.GaussianBlur(45))

def g_desk():
    rng = random.Random(9); img = Image.blend(G.paper(), Image.new('RGBA', (W, H), (95, 70, 48, 255)), 0.6)
    G.ink(img, G.hatch_mask(rng, (0, 0, W, H), 45, 10, 2), alpha=0.3)
    return img

def g_salon(v):
    rng = random.Random(900 + v); img = G.paper()
    cone = Image.new('L', (W, H), 0); ImageDraw.Draw(cone).polygon([(900, 0), (1020, 0), (1250, 1080), (670, 1080)], fill=255)
    cone = cone.filter(ImageFilter.GaussianBlur(30)); out = ImageChops.invert(cone)
    for ang, gap in [(45, 7), (-45, 8), (0, 9)]: G.ink(img, G.hatch_mask(rng, (0, 0, W, H), ang, gap, 2, out))
    G.ink(img, G.hatch_mask(rng, (0, 0, W, H), 45, 16, 1, cone), alpha=0.6)
    d = ImageDraw.Draw(img)
    bust(d, 960, 760, 0.55, INK + (255,))
    for a, b in [((700, 380), (1220, 380)), ((1220, 380), (1220, 1000)), ((700, 1000), (700, 380))]: G.wline(d, rng, a, b, 6)
    for a, b in [((714, 394), (1206, 394)), ((1206, 394), (1206, 990)), ((714, 990), (714, 394))]: G.wline(d, rng, a, b, 2)
    G.wline(d, rng, (750, 410), (830, 960), 8, PAP, amp=1); G.wline(d, rng, (790, 410), (850, 700), 3, PAP, amp=1)
    d.rectangle([620, 960, 1300, 1080], fill=INK + (255,))
    G.wline(d, rng, (620, 962), (1300, 962), 4, (90, 70, 50))
    return img

GPAPER = None
def g_doc():
    rng = random.Random(11); p = Image.blend(Image.new('RGB', (1100, 1300), (232, 222, 198)), Image.effect_noise((1100, 1300), 30).convert('RGB'), 0.08)
    dp = ImageDraw.Draw(p)
    for k in range(16):
        y = 420 + k * 48; dp.line(G.wpoly(rng, [(110, y), (990 - (k % 4) * 120, y)], seg=10, amp=1.2), fill=(175, 160, 135), width=5)
    dp.rectangle([18, 18, 1082, 1282], outline=(120, 100, 80), width=2)
    return p


# ---------------- koyu tarz (v9): gece / soruşturma raporu ----------------
import koyu as KY
KBG, KLINE, KSTEEL = KY.BG, KY.LINE, KY.STEEL
_BOTL = None
def BOTG(img, k=0.62):
    # alt yazı için alttan koyulaşan geçiş (açılıştaki gibi)
    global _BOTL
    if _BOTL is None:
        g = Image.linear_gradient('L').resize((W, 380)); _BOTL = Image.new('RGBA', (W, 380), (0, 0, 0, 255)); _BOTL.putalpha(g.point(lambda p: int(p * k)))
    img.alpha_composite(_BOTL, (0, H - 380))
def k_antakya():
    a = Image.open(os.path.join(B, 'gorsel', 'antakya_gece.jpg')).convert('RGB').crop((0, 170, 2880, 1620))
    sc = 1188 / a.height; im = a.resize((round(a.width * sc), 1188), Image.LANCZOS)
    x = (im.width - 2112) // 2; return im.crop((x, 0, x + 2112, 1188))
def k_spot():
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([380, 330, 1540, 750], fill=215)
    lay = Image.new('RGBA', (W, H), (4, 5, 12, 0)); lay.putalpha(m.filter(ImageFilter.GaussianBlur(110))); return lay
def k_band():
    m = Image.linear_gradient('L').resize((W, 300)).transpose(Image.FLIP_TOP_BOTTOM)
    b = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); b.putalpha(m.point(lambda p: int(p * 0.85))); return b
def k_clockbg():
    bg = KY.cover(Image.open(os.path.join(B, 'gorsel', 'bm_zoom.jpg')))
    img = KY.darken(bg.filter(ImageFilter.GaussianBlur(30)), 0.62); KY.vig(img, 0.6); return img
def k_seispts(x0=160, x1=1760, amp=170, seed=4, peak=0.55, width=0.012):
    rng = random.Random(seed); pts = []
    for x in range(int(x0), int(x1), 3):
        u = (x - x0) / (x1 - x0)
        env = 0.04 + math.exp(-((u - peak) ** 2) / width) * (1 if u > peak - 0.02 else 0.6)
        pts.append((x, amp * env * (rng.random() * 2 - 1)))
    return pts
KMAP_OY = None
def k_map():
    bm = Image.open(os.path.join(B, 'gorsel', 'bm_turkiye.jpg')).convert('RGBA')
    mh = round(bm.height * W / bm.width); m = bm.resize((W, mh), Image.LANCZOS)
    img = KY.base((4, 5, 12)); oy = (H - mh) // 2 + 40
    img.alpha_composite(KY.darken(m, 0.15), (0, oy))
    for y0, y1, up in [(oy, oy + 160, True), (oy + mh - 160, oy + mh, False)]:
        g = Image.linear_gradient('L').resize((W, y1 - y0))
        if up: g = g.transpose(Image.FLIP_TOP_BOTTOM)
        lay = Image.new('RGBA', (W, y1 - y0), (4, 5, 12, 255)); lay.putalpha(g); img.alpha_composite(lay, (0, y0))
    ex = (37.04 - KY.LON0) / (KY.LON1 - KY.LON0) * W; ey = oy + (KY.LAT1 - 37.17) / (KY.LAT1 - KY.LAT0) * mh
    return img, (ex, ey)
KGBG = KBG  # açık lacivert denendi, beğenilmedi: koyu zemin
def k_grid():
    # ferah tarz: gerçek enkaz görüntüsünün bulanık, soluk hâli
    import ferah as FR
    fr = clipf('G_insanlar', 3.0, 0.0, 0.0).convert('RGB')
    img = FR.bg(fr, blur=5, dark=0.66, sat=0.5); FR.vig(img, 0.5); return img
def k_bina(cx, base_y, fh, fill=False):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if fill: d.rectangle([cx - 330, base_y - 6 * fh, cx + 330, base_y], fill=(16, 18, 22, 215))
    KY.building(d, cx, base_y, 620, fh); return lay
def k_crack(cx, base_y, fh):
    rng = random.Random(3); pts = [(cx - 2, base_y - 2 * fh + 14)]
    for s_ in range(12): pts.append((pts[-1][0] + rng.randint(-12, 12), pts[-1][1] + (2 * fh - 14) / 12))
    return pts
def k_bust(cy, s=1.25):
    m = Image.new('L', (W, H), 0); KY.bust(ImageDraw.Draw(m), 960, cy, s, 255)
    rim = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(7)), m).filter(ImageFilter.GaussianBlur(2))
    lay = Image.new('RGBA', (W, H), (3, 4, 8, 0)); lay.putalpha(m)
    r = Image.new('RGBA', (W, H), KLINE + (0,)); r.putalpha(rim.point(lambda p: int(p * 0.6))); lay.alpha_composite(r)
    return lay
def k_desk():
    import ferah as FR
    fr = clipf('C_enkaz_gece', 2.0, 0.0, 0.0).convert('RGB')
    img = FR.bg(fr, blur=5, dark=0.68, sat=0.45); FR.vig(img, 0.5); return img
def k_doc():
    p = Image.new('RGBA', (1100, 1300), (16, 18, 22, 205)); dp = ImageDraw.Draw(p)
    dp.rectangle([0, 0, 1099, 1299], outline=(240, 238, 232, 60), width=2)
    KY.label(dp, (60, 70), 'DOSYA', 22, (200, 198, 192), 'la', 5); KY.label(dp, (1040, 70), 'KAHRAMANMARAŞ MERKEZLİ DEPREMLER', 20, (140, 140, 138), 'ra', 4)
    dp.line([(0, 120), (1100, 120)], fill=(240, 238, 232, 50), width=2)
    dp.text((550, 200), 'SORUŞTURMA', font=KN.font('n', 96), fill=(240, 238, 232), anchor='mm')
    dp.line([(250, 290), (530, 290)], fill=(240, 238, 232, 110), width=2); dp.line([(570, 290), (850, 290)], fill=(240, 238, 232, 110), width=2)
    dp.polygon([(550, 282), (558, 290), (550, 298), (542, 290)], outline=(240, 238, 232, 200))
    for k in range(5):
        y = 360 + k * 46; dp.rectangle([60, y, 1040 - (k % 3) * 160, y + 6], fill=(240, 238, 232, 40))
    for k in range(4):
        y = 960 + k * 46; dp.rectangle([60, y, 1040 - (k % 2) * 260, y + 6], fill=(240, 238, 232, 40))
    return p

def topband():
    m = Image.new('L', (1, 380))
    for y in range(380): m.putpixel((0, y), int(235 * (1 - y / 380) ** 1.3))
    b = Image.new('RGBA', (W, 380), BLACK + (0,)); b.putalpha(m.resize((W, 380))); return b

def frame(tn, i):
    if ZM: tn = M(tn + A_NEW) - 27.9
    t = to_orig(tn); PS = [False]
    img = Image.new('RGBA', (W, H), BLACK + (255,))
    d = ImageDraw.Draw(img)
    if t < 30.7:  # A-B: iblis
        dark = 0.55 * ss((t - 24.0) / 1.2)
        img = iblis_frame(t, CABK, dark=0.5, IB=CAB, IBBG=CABBG)
        apply_vig(img, 0.6)
        a = fade(t, 28.1, 0.4)
        if a > 0:
            K(img, t, 28.1, [('BAZI İNSANLARI', 'b')], (1420, 400), 100, 'drop', 0.12)
            K(img, t, 28.85, [('KÖTÜ', 'b', KN.RED)], (1420, 570), 190, 'letters')
            K(img, t, 29.4, [('YAPAN NE?', 'b')], (1420, 740), 100, 'drop', 0.12)
        if t < 28.5: img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, ss((t - 27.9) / 0.6))
    elif t < 38.6:  # "önce en zor yerden"
        a = 1 - fade(t, 37.6, 0.6)
        K(img, t, 35.6, [('önce en', 'si', KN.DIM), ('zor', 'a'), ('yerden', 'si', KN.DIM)], (960, 540), 64, 'rise', 0.14, t_out=37.7)
    elif t < 52.4:  # C-D: gerçek görüntü + tarih, saat, harita, sayı
        if t < 41.0:  # gerçek uydu, tek plan: bölgenin gece ışıkları, yavaş yaklaşma
            big = cached('bmz', lambda: Image.open(os.path.join(B, 'gorsel', 'bm_zoom.jpg')).convert('RGBA'))
            u = ss((t - 38.8) / 2.2); bw, bh = big.size
            k = 0.62 - 0.08 * u; cw, ch = bw * k, bw * k * 9 / 16; ex, ey = 0.45 * bw, 0.5 * bh
            img = big.resize((W, H), Image.BICUBIC, box=(ex - cw / 2, ey - ch / 2, ex + cw / 2, ey + ch / 2))
            img = KY.darken(img, 0.45); img.alpha_composite(cached('kspot', k_spot))
            a = fade(t, 39.2, 0.4)
            if a > 0:
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                KY.label(ImageDraw.Draw(lay), (W - 40, H - 30), 'NASA BLACK MARBLE · VIIRS', 16, (150, 150, 150), 'rs', 2)
                G.overlay(img, lay, a)
            K(img, t, 38.9, [('6 Şubat', 'b'), ('2023', 'a')], (960, 540), 120, 'rise', 0.12)
        elif t < 43.6:  # 04:17 + sismogram
            img = cached('clockbg', k_clockbg).copy(); d = ImageDraw.Draw(img)
            a = fade(t, 41.0, 0.3)
            if a > 0:
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
                KY.label(dl, (960, 250), 'PAZARTESİ · YEREL SAAT', 26, (170, 168, 160), 'mm', 8)
                dl.line([(160, 760), (1760, 760)], fill=KSTEEL, width=1)
                for k in range(33):
                    x = 160 + k * 50; dl.line([(x, 752), (x, 768 if k % 4 == 0 else 760)], fill=KSTEEL, width=1)
                KY.label(dl, (160, 820), '04:16', 20, KSTEEL, 'la', 4); KY.label(dl, (1760, 820), '04:18', 20, KSTEEL, 'ra', 4)
                G.overlay(img, lay, a)
            K(img, t, 41.0, [('04:17', 'b')], (960, 440), 300, 'letters')
            pts = cached('seis', k_seispts); n = int(len(pts) * cl((t - 41.3) / 2.1))
            if n > 1: d.line([(x, 760 + y) for x, y in pts[:n]], fill=KN.RED + (255,), width=3, joint='curve')
        elif t < 45.7:  # gerçek uydu haritası: Türkiye geceleri, merkez üssü
            mp, (ex, ey) = cached('kmap', k_map)
            z = 1 + 0.06 * ss((t - 43.6) / 2.1); ox, oy = shake(t, 44.4, 1.6, 14)
            bx0 = ex - ex / z; by0 = ey - ey / z
            img = mp.resize((W, H), Image.BILINEAR, box=(bx0, by0, bx0 + W / z, by0 + H / z))
            if ox or oy: img = ImageChops.offset(img, ox, oy)
            ex, ey = ex + ox, ey + oy
            rl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(rl)
            for k in range(4):
                r = ((t - 43.6) * 150 + k * 80) % 320
                if r > 10: dl.ellipse([ex - r, ey - r, ex + r, ey + r], outline=KN.RED + (int(230 * (1 - r / 320)),), width=2)
            img.alpha_composite(rl)
            d = ImageDraw.Draw(img); d.ellipse([ex - 9, ey - 9, ex + 9, ey + 9], fill=KN.RED)
            a = fade(t, 44.1, 0.4)
            if a > 0:
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
                dl.line([(ex + 12, ey - 12), (ex + 150, ey - 150), (ex + 420, ey - 150)], fill=KLINE, width=2)
                dl.text((ex + 160, ey - 162), 'Pazarcık, Kahramanmaraş', font=KN.font('n', 34), fill=CREAM, anchor='ls')
                KY.label(dl, (ex + 160, ey - 110), 'MERKEZ ÜSSÜ', 20, (190, 185, 175), 'ls', 5)
                KY.label(dl, (W - 40, H - 40), 'NASA BLACK MARBLE · VIIRS', 16, (130, 130, 130), 'rs', 2)
                G.overlay(img, lay, a)
            K(img, t, 43.65, [('6 Şubat 2023', 'b'), ('·', 'b', KN.DIM), ('04:17', 'b', KN.RED)], (960, 120), 58, 'drop', 0.08)
        else:
            img = clipf('D_genis', t - 43.5, 0.55) if t < 48.3 else img
            if t >= 48.3: img = Image.blend(clipf('D_genis', 4.8, 0.55), img, fade(t, 48.3, 1.2))
            u = eout((t - 45.7) / 2.4); n = 50000 if u > 0.99 else int(50000 * u) // 10 * 10
            text(img, f'{n:,}'.replace(',', '.') + ('+' if u > 0.99 else ''), (960, 480), F(ANT, 230), CREAM, alpha=fade(t, 45.7, 0.2))
            K(img, t, 47.2, [('hayatını', 'si'), ('kaybetti', 'a')], (960, 672), 60, 'rise', 0.15)
            for k, s in enumerate(ILLER):
                a = fade(t, 48.6 + k * 0.3, 0.5)
                text(img, s, (160 + (k % 6) * 320, 880 + (k // 6) * 62), F(CAR, 40), (210, 205, 192), alpha=a)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 38.8, 0.3) * (1 - fade(t, 52.0, 0.4)))
    elif t < 65.2:  # E: gerçek görüntü + dört satır
        if t < 58.0:
            img = clipf('E_kepce', t - 52.4, 0.2); BOTG(img)
            K(img, t, 55.0, [('Kimse depreme', 'n'), ('kötü', 'a', KN.RED), ('demiyor.', 'n')], (960, 955), 60, 'rise', 0.13)
        else:
            img = clipf('E_kepce', 5.6 + (t - 58.0) * 0.3, 0.2); BOTG(img)
            L = [(58.6, 60.15, [('Bizi', 'n'), ('seçmedi.', 'a', KN.GOLD)]), (60.3, 61.75, [('Bize', 'n'), ('kızmadı.', 'a', KN.GOLD)]),
                 (61.9, 63.6, [('Acı çekmemizi', 'n'), ('istemedi.', 'a', KN.GOLD)]), (63.8, None, [('Sadece', 'n'), ('oldu.', 'a')])]
            for k, (a, o, parts) in enumerate(L):
                K(img, t, a, parts, (960, 955), 64 if k == 3 else 60, 'rise', 0.12, t_out=o)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 52.5, 0.5))
    elif t < 78.3:  # F: acı + niyet = kötülük
        img = blurbg(clipf('E_kepce', 7.8, 0.35), 1.0, 0.72); y = 540; v = G.var(tn)
        K(img, t, 71.4, [('ACI', 'b')], (380, y), 118, 'drop')
        if t > 72.1:  # kırmızı kalemle üstü çizilir
            dd = ImageDraw.Draw(img)
            for k, (a, y0, y1) in enumerate([(72.1, y + 18, y - 22), (72.32, y - 30, y + 28)]):
                u = eout((t - a) / 0.22)
                if u <= 0: continue
                pts = G.wpoly(random.Random(60 + k * 3 + v), [(270, y0), (490, y1)], seg=14, amp=2.5)
                dd.line(pts[:max(2, int(len(pts) * u))], fill=KN.RED + (255,), width=11, joint='curve')
        K(img, t, 72.4, [('yetmez', 'n', KN.RED)], (380, y + 140), 46, 'rise')
        K(img, t, 73.5, [('+', 'b', KN.DIM)], (655, y), 96, 'pop')
        K(img, t, 74.2, [('NİYET', 'b', KN.GOLD)], (930, y), 118, 'drop')
        if t > 74.6:
            u = eout((t - 74.6) / 0.5); pts = G.wpoly(random.Random(80 + v), [(790, y + 100), (1070, y + 93)], seg=14, amp=1.8)
            ImageDraw.Draw(img).line(pts[:max(2, int(len(pts) * u))], fill=KN.GOLD + (255,), width=5, joint='curve')
        K(img, t, 75.6, [('birinin', 'n', KN.DIM), ('bilerek', 'n'), ('yapması', 'n', KN.DIM)], (930, y + 140), 40, 'rise', 0.12)
        K(img, t, 76.4, [('=', 'b', KN.DIM)], (1235, y), 96, 'pop')
        K(img, t, 76.8, [('KÖTÜ', 'b', KN.RED)], (1530, y), 118, 'letters')
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 69.9, 0.3) * (1 - fade(t, 77.9, 0.35)))
    elif t < 91.2:  # G: gerçek yıkım
        img = clipf('F_araba', (t - 86.3) * 0.8, 0.3)
        BOTG(img)
        K(img, t, 86.4, [('Ama', 'n'), ('bir', 'n'), ('dakika.', 'a', KN.GOLD)], (960, 955), 64, 'rise', 0.14, t_out=88.6)
        K(img, t, 89.3, [('O gece yıkılan binaların', 'n'), ('bir kısmı', 'a', KN.GOLD)], (960, 955), 58, 'rise', 0.09)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 86.3, 0.35))
    elif t < 99.6:  # H: bina, teknik kesit
        img = cached('kgrid', k_grid).copy(); cx, by, fh = 820, 930, 100
        ox, oy = shake(t, 91.3, 1.2, 8)
        G.overlay(img, G.wipe_up(cached('kbina', lambda: k_bina(cx, by, fh)), eout((t - 91.2) / 0.6), 300, 960), 1.0, (ox, oy))
        u = cl((t - 91.5) / 1.5)
        if u > 0:
            pts = cached('kcrack', lambda: k_crack(cx, by, fh)); n = max(2, int(len(pts) * u))
            ImageDraw.Draw(img).line([(x + ox, y + oy) for x, y in pts[:n]], fill=KN.RED + (255,), width=4, joint='curve')
        a = fade(t, 92.0, 0.35)
        if a > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); tip = (cx, by - fh - 20)
            dl.ellipse([tip[0] - 26, tip[1] - 26, tip[0] + 26, tip[1] + 26], outline=KN.RED, width=2)
            dl.line([(tip[0] + 26, tip[1]), (tip[0] + 26 + 394 * a, tip[1])], fill=KLINE, width=2)
            if a > 0.9: dl.line([(1240, tip[1]), (1270, tip[1] - 60)], fill=KLINE, width=2)
            KY.label(dl, (1280, tip[1] - 120), 'TAŞIYICI KOLON', 22, (190, 185, 175), 'la', 5)
            KY.label(dl, (80, 60), 'KESİT A-A · ÖRNEK ÇİZİM', 20, KSTEEL, 'la', 5)
            G.overlay(img, lay, a)
            K(img, t, 92.1, [('kurallara', 'n'), ('uyulmadan', 'b', KN.RED)], (1280, tip[1] - 62), 50, 'rise', 0.12, anchor='l')
        K(img, t, 93.9, [('DEPREM', 'b')], (240, 190), 76, 'drop', anchor='l')
        K(img, t, 94.6, [('kötü değil', 'n', KN.DIM)], (240, 270), 46, 'rise', anchor='l')
        KY.vig(img, 0.5)
        if t > 96.0:
            img = Image.blend(img, KY.base(KGBG), 0.94 * fade(t, 96.0, 0.8))
            K(img, t, 96.3, [('bile', 'b', KN.RED), ('bile', 'b', KN.RED)], (960, 540), 180, 'letters')
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 91.2, 0.2) * (1 - fade(t, 99.2, 0.4)))
    elif t < 115.9:  # I: aynı enkaz, ama arkasında bir insan var
        img = cached('kgrid', k_grid).copy(); cx, by, fh = 960, 870, 90
        u = eout((t - 112.7) / 1.6)
        if u > 0:
            lay = cached('kbust', lambda: k_bust(800, 1.85)); sh = int(420 * (1 - u))
            m = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m.alpha_composite(lay.crop((0, 0, W, H - sh)), (0, sh))
            G.overlay(img, m, min(1.0, u * 1.5))
        img.alpha_composite(cached('kbina2', lambda: k_bina(cx, by, fh, True)))
        ImageDraw.Draw(img).line(cached('kcrack2', lambda: k_crack(cx, by, fh)), fill=KN.RED + (255,), width=4, joint='curve')
        K(img, t, 111.0, [('İşte kötülük', 'n'), ('burada başlıyor.', 'b', KN.RED)], (960, 85), 62, 'rise', 0.12)
        K(img, t, 113.0, [('Aynı enkaz,', 'n', KN.DIM)], (960, 950), 48, 'rise')
        K(img, t, 113.8, [('ama bu sefer arkasında', 'n'), ('bir insan var.', 'b', KN.RED)], (960, 1022), 48, 'rise', 0.1)
        KY.vig(img, 0.45)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 110.7, 0.3) * (1 - fade(t, 115.6, 0.3)))
    elif t < 130.0:  # J: soruşturma dosyası, koyu masa
        z = (0.78 + 0.08 * ss((t - 116) / 14) + 0.08 * ss((t - 126.6) / 2.5)) * 0.82
        p = cached('kdoc', k_doc).copy()
        q1, q2 = 'Ben projeye uygun yaptım.', 'Denetim de onayladı.'
        n1 = int(len(q1) * cl((t - 122.8) / 1.8)); n2 = int(len(q2) * cl((t - 125.3) / 1.2))
        if t > 122.6:
            db = ImageDraw.Draw(p)
            db.rectangle([60, 640, 1040, 900], fill=(10, 12, 15, 235), outline=(240, 238, 232, 70), width=2)
            KY.label(db, (90, 670), 'MÜTEAHHİT İFADESİ', 18, (150, 150, 148), 'la', 4)
            f = KN.font('si', 60)
            db.text((90, 760), '“' + q1[:n1], font=f, fill=(240, 238, 232), anchor='ls')
            db.text((90, 850), q2[:n2] + ('”' if n2 == len(q2) else ''), font=f, fill=(240, 238, 232), anchor='ls')
            if t > 127.2:
                ul = cl((t - 127.2) / 0.8); db.line([(90, 868), (90 + 550 * ul, 868)], fill=KN.RED, width=5)
        pw, ph = int(1100 * z), int(1300 * z)
        ps = p.resize((pw, ph), Image.BICUBIC).rotate(-2, expand=True, resample=Image.BICUBIC)
        img = cached('kdesk', k_desk).copy()
        # savunma yazılırken alıntı kutusu ekranın ortasında kalır (yukarı kaçmaz)
        cy_q = 560 + ph / 2 - 770 * z
        cy = int(470 + (cy_q - 470) * ss((t - 122) / 1.2))
        shd = Image.new('RGBA', ps.size, (0, 0, 0, 0)); shd.putalpha(ps.getchannel('A').point(lambda v: int(v * 0.6)))
        img.alpha_composite(shd.filter(ImageFilter.BoxBlur(18)), (960 - ps.width // 2 + 20, cy - ps.height // 2 + 30))
        img.alpha_composite(ps, (960 - ps.width // 2, cy - ps.height // 2))
        KY.vig(img, 0.7)
        K(img, t, 116.3, [('yüzlerce müteahhit hakkında', 'n'), ('soruşturma', 'b', KN.GOLD)], (960, 1010), 44, 'rise', 0.08, t_out=120.0)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 115.9, 0.3) * (1 - fade(t, 129.7, 0.4)))
    else:  # K: karanlık salon, cam kabin
        a = fade(t, 130.1, 1.2) * (1 - fade(t, 134.2, 0.8))
        sal = cached('ksalon', lambda: KY.s8(False)); zz = 1 + 0.04 * ss((t - 130.1) / 5)
        cw, ch = W / zz, H / zz
        sal = sal.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        img = Image.blend(img, sal, a)
        K(img, t, 131.0, [('çok daha', 'n'), ('karanlık', 'n', KN.GOLD), ('bir salonda', 'n')], (960, 130), 62, 'rise', 0.13, t_out=134.0)
    if PS[0]: grain(img, i, 5)
    else:
        apply_vig(img, 0.35); grain(img, i, 10)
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
