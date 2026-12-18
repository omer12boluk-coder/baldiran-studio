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

# ---------------- modern sahneler ----------------
import modsahne as M

def partial(pts, u):
    """Çizginin baştan u oranı kadarı (uzunluğa göre)."""
    if u >= 1: return pts
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tgt = L[-1] * u; out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= tgt: out.append(pts[i])
        else:
            a, b = pts[i - 1], pts[i]; f = (tgt - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); break
    return out

def seis_pts(t, y, x0, x1, amp, seed, calm=1.0, step=4):
    pts = []
    for x in range(int(x0), int(x1), step):
        u = (x - x0) / (x1 - x0)
        a = amp * calm * (math.sin(x * 0.11 + t * 9) * 0.5 + math.sin(x * 0.37 + seed) * 0.35 + math.sin(x * 0.053 - t * 3) * 0.4)
        pts.append((x, y + a * math.exp(-((u - 0.55) ** 2) / 0.02) + a * 0.06))
    return pts

MAPP = [[(x, y + 40) for x, y in poly] + [(poly[0][0], poly[0][1] + 40)] for poly in POLYS]
def m_mapfill():
    s = M.SS()
    for p in MAPP: s.poly(p, fill=M.FILL2 + (255,))
    return s.out()

FLOOR = dict(cx=960, base=900, fw=560, fh=95)
def m_floors():
    cx, base, fw, fh = FLOOR['cx'], FLOOR['base'], FLOOR['fw'], FLOOR['fh']; x0 = cx - fw // 2; out = []
    for i in range(6):
        y = base - (i + 1) * fh; box = (x0 - 20, y - 10, x0 + fw + 20, y + fh + 10); s = M.SS(box)
        s.rrect((x0, y, x0 + fw, y + fh), 4, fill=M.FILL2 + (255,))
        for wx in range(x0 + 50, x0 + fw - 60, 130):
            if abs(wx + 30 - cx) < 70: continue
            s.rrect((wx, y + 30, wx + 60, y + 76), 6, fill=(16, 17, 21, 255), outline=(78, 80, 90, 255), w=1.5)
        for k, xx in enumerate([x0, cx - 6, x0 + fw]):
            wd = 4 if (i < 2 and k == 1) else 14
            s.rrect((xx - wd / 2, y, xx + wd / 2, y + fh), 2, fill=(176, 172, 164, 255))
        s.rrect((x0 - 12, y - 5, x0 + fw + 12, y + 7), 5, fill=M.LINE + (255,))
        out.append((s.out(), box))
    s = M.SS((x0 - 100, base - 10, x0 + fw + 100, base + 20)); s.rrect((x0 - 80, base, x0 + fw + 80, base + 8), 4, fill=M.LINE + (255,))
    out.insert(0, (s.out(), (x0 - 100, base - 10)))
    return out

def m_bust():
    m2 = Image.new('L', (W * 2, H * 2), 0); bust(ImageDraw.Draw(m2), 2700, 1280, 2.0, 255)
    m = m2.resize((W, H), Image.LANCZOS)
    lay = M.vgrad((W, H), (58, 60, 70), (14, 15, 19)); lay.putalpha(m)
    rim = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(5)))
    r = Image.new('RGBA', (W, H), (160, 162, 172, 0)); r.putalpha(rim.point(lambda p: int(p * 0.8)))
    lay.alpha_composite(r); return lay

BLOB = None
def m_card():
    s = M.SS((0, 0, 1100, 1300))
    s.rrect((6, 6, 1094, 1294), 36, fill=(24, 25, 30, 255), outline=(62, 64, 72, 255), w=2)
    for k in range(16):
        y = 430 + k * 50; s.rrect((90, y, 1010 - (k % 4) * 130, y + 14), 7, fill=(44, 46, 54, 255))
    p = s.out(); dp = ImageDraw.Draw(p)
    dp.text((90, 90), 'SORUŞTURMA', font=KN.font('b', 92), fill=CREAM)
    dp.text((92, 245), 'Kahramanmaraş merkezli depremler · müteahhit ifadeleri', font=KN.font('n', 30), fill=M.SUB)
    return p

def m_salon():
    img = Image.blend(M.bg(), Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.45)
    cone = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(cone).polygon([(225, 0), (255, 0), (312, 270), (168, 270)], fill=255)
    cone = cone.filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR)
    lc = Image.new('RGBA', (W, H), (255, 232, 196, 0)); lc.putalpha(cone.point(lambda p: int(p * 0.2))); img.alpha_composite(lc)
    s = M.SS()
    s.rrect((700, 380, 1220, 1000), 10, fill=(170, 190, 210, 14), outline=(150, 162, 178, 200), w=3)
    s.line([(760, 420), (860, 960)], (230, 236, 244, 40), 16)
    bust(s.d, 1920, 1520, 1.1, (4, 4, 6, 255))
    s.rrect((600, 958, 1320, 1100), 6, fill=(8, 8, 10, 255)); s.line([(600, 960), (1320, 960)], (90, 90, 100, 255), 2, caps=False)
    img.alpha_composite(s.out()); return img

def frame(tn, i):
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
            K(img, t, 28.85, [('KÖTÜ', 'pm')], (1420, 570), 230, 'letters')
            K(img, t, 29.4, [('YAPAN NE?', 'b')], (1420, 740), 100, 'drop', 0.12)
        if t < 28.5: img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, ss((t - 27.9) / 0.6))
    elif t < 38.6:  # "önce en zor yerden"
        a = 1 - fade(t, 37.6, 0.6)
        K(img, t, 35.6, [('önce en', 'si', KN.DIM), ('zor', 'a'), ('yerden', 'si', KN.DIM)], (960, 540), 64, 'rise', 0.14, t_out=37.7)
    elif t < 52.4:  # C-D: gerçek görüntü + tarih, saat, harita, sayı
        if t < 41.0:
            img = clipf('A_uydu', t - 38.8, 0.45)
            K(img, t, 38.9, [('6 Şubat', 'b'), ('2023', 'a')], (960, 540), 120, 'rise', 0.12)
        elif t < 43.6:  # modern saat
            img = M.bg(); PS[0] = True
            c, R = (620, 540), 250; u = eout((t - 41.0) / 0.7)
            sk = M.SS((c[0] - 300, c[1] - 300, c[0] + 300, c[1] + 300))
            sk.circle(c, R, fill=M.FILL + (255,))
            sk.arc(c, R, -90, -90 + 360 * u, M.LINE + (255,), 3)
            for k in range(60):
                if k / 60 > u: break
                a = math.radians(k * 6 - 90); l, w, col = (28, 5, M.LINE) if k % 5 == 0 else (10, 2, M.SUB)
                sk.line([(c[0] + (R - 22) * math.cos(a), c[1] + (R - 22) * math.sin(a)), (c[0] + (R - 22 - l) * math.cos(a), c[1] + (R - 22 - l) * math.sin(a))], col + (255,), w)
            mm = 16 + KN.ease_back((t - 42.0) / 0.3, 2.5) if t > 42.0 else 16
            am = math.radians(mm * 6 - 90); ah = math.radians((4 + mm / 60) * 30 - 90); ha = fade(t, 41.2, 0.4)
            sk.line([c, (c[0] + 130 * math.cos(ah), c[1] + 130 * math.sin(ah))], M.LINE + (int(255 * ha),), 10)
            sk.line([c, (c[0] + 205 * math.cos(am), c[1] + 205 * math.sin(am))], M.LINE + (int(255 * ha),), 6)
            sk.circle(c, 12, fill=M.RED + (int(255 * ha),))
            sk.onto(img, fade(t, 41.0, 0.25))
            bl = cached('blob14', lambda: M.soft_blob(22, M.RED)); M.glow
            if ha > 0: KN._paste(img, bl, (bl.width / 2, bl.height / 2), c[0], c[1], 0.7 * ha)
            K(img, t, 41.0, [('04:17', 'b')], (1280, 480), 200, 'letters')
            K(img, t, 41.4, [('gece', 'si', KN.DIM)], (1280, 650), 72, 'rise')
        elif t < 45.7:  # modern harita
            img = M.bg(); PS[0] = True
            ox, oy = shake(t, 44.4, 1.6, 22)
            KN._paste(img, cached('mapfill', m_mapfill), (0, 0), ox, oy, fade(t, 43.9, 0.4))
            sk = M.SS(); u = eout((t - 43.6) / 0.7)
            for p in MAPP: sk.line([(x + ox, y + oy) for x, y in partial(p, u)], M.LINE + (255,), 2.5)
            ex, ey = EPI[0] + ox, EPI[1] + oy + 40
            for k in range(4):
                r = ((t - 43.6) * 160 + k * 90) % 360
                if r > 8: sk.circle((ex, ey), r, outline=M.RED + (int(230 * (1 - r / 360)),), w=3)
            sk.circle((ex, ey), 11, fill=M.RED + (255,))
            sk.onto(img)
            bl = cached('blob14', lambda: M.soft_blob(22, M.RED)); KN._paste(img, bl, (bl.width / 2, bl.height / 2), ex, ey, 0.8)
            K(img, t, 44.0, [('Kahramanmaraş', 'n')], (ex + 34, ey - 48), 36, 'rise', anchor='l')
            K(img, t, 43.65, [('6 Şubat 2023', 'b'), ('·', 'l', KN.DIM), ('04:17', 'l')], (960 + ox, 120 + oy), 56, 'drop', 0.08)
        else:
            img = clipf('D_genis', t - 43.5, 0.55) if t < 48.3 else img
            if t >= 48.3: img = Image.blend(clipf('D_genis', 4.8, 0.55), img, fade(t, 48.3, 1.2))
            u = eout((t - 45.7) / 2.4); n = 50000 if u > 0.99 else int(50000 * u) // 10 * 10
            text(img, f'{n:,}'.replace(',', '.') + ('+' if u > 0.99 else ''), (960, 480), KN.font('b', 200), CREAM, alpha=fade(t, 45.7, 0.2))
            K(img, t, 47.2, [('hayatını', 'si'), ('kaybetti', 'a')], (960, 672), 60, 'rise', 0.15)
            for k, s in enumerate(ILLER):
                a = fade(t, 48.6 + k * 0.3, 0.5)
                text(img, s, (160 + (k % 6) * 320, 880 + (k // 6) * 62), KN.font('l', 36), (210, 205, 192), alpha=a)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 38.8, 0.3) * (1 - fade(t, 52.0, 0.4)))
    elif t < 65.2:  # E: gerçek görüntü + dört satır
        if t < 58.0:
            img = blurbg(clipf('E_kepce', t - 52.4, 0.35), ss((t - 54.7) / 0.6), 0.4)
            K(img, t, 55.0, [('Kimse depreme', 'n'), ('kötü', 'a'), ('demiyor.', 'n')], (960, 540), 92, 'rise', 0.13)
        else:
            img = blurbg(clipf('E_kepce', 5.6 + (t - 58.0) * 0.3, 0.35), 1.0, 0.5)
            L = [(58.6, 60.15, [('Bizi', 'n'), ('seçmedi.', 'a', KN.GOLD)]), (60.3, 61.75, [('Bize', 'n'), ('kızmadı.', 'a', KN.GOLD)]),
                 (61.9, 63.6, [('Acı çekmemizi', 'n'), ('istemedi.', 'a', KN.GOLD)]), (63.8, None, [('Sadece', 'n'), ('oldu.', 'a')])]
            for k, (a, o, parts) in enumerate(L):
                K(img, t, a, parts, (960, 540), 110 if k == 3 else 96, 'drop' if k == 3 else 'rise', 0.12, t_out=o)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 52.5, 0.5))
    elif t < 78.3:  # F: acı + niyet = kötülük
        img = blurbg(clipf('E_kepce', 7.8, 0.35), 1.0, 0.72); y = 540; v = G.var(tn)
        K(img, t, 71.4, [('ACI', 'b')], (380, y), 150, 'drop')
        if t > 72.1:  # kırmızı kalemle üstü çizilir
            dd = ImageDraw.Draw(img)
            for k, (a, y0, y1) in enumerate([(72.1, y + 18, y - 22), (72.32, y - 30, y + 28)]):
                u = eout((t - a) / 0.22)
                if u <= 0: continue
                pts = G.wpoly(random.Random(60 + k * 3 + v), [(240, y0), (520, y1)], seg=14, amp=2.5)
                dd.line(pts[:max(2, int(len(pts) * u))], fill=KN.RED + (255,), width=11, joint='curve')
        K(img, t, 72.4, [('yetmez', 'a')], (380, y + 150), 58, 'rise')
        K(img, t, 73.5, [('+', 'b', KN.DIM)], (650, y), 120, 'pop')
        K(img, t, 74.2, [('NİYET', 'b', KN.GOLD)], (930, y), 150, 'drop')
        if t > 74.6:
            u = eout((t - 74.6) / 0.5); pts = G.wpoly(random.Random(80 + v), [(790, y + 100), (1070, y + 93)], seg=14, amp=1.8)
            ImageDraw.Draw(img).line(pts[:max(2, int(len(pts) * u))], fill=KN.GOLD + (255,), width=5, joint='curve')
        K(img, t, 75.6, [('birinin', 'si', KN.DIM), ('bilerek', 'si'), ('yapması', 'si', KN.DIM)], (930, y + 155), 46, 'rise', 0.12)
        K(img, t, 76.4, [('=', 'b', KN.DIM)], (1230, y), 120, 'pop')
        K(img, t, 76.8, [('KÖTÜ', 'pm')], (1530, y + 10), 170, 'letters')
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 69.9, 0.3) * (1 - fade(t, 77.9, 0.35)))
    elif t < 91.2:  # G: gerçek yıkım
        img = clipf('F_araba', (t - 86.3) * 0.8, 0.3)
        img = blurbg(img, ss((t - 86.3) / 0.4) * (1 - ss((t - 88.5) / 0.6)), 0.4)
        K(img, t, 86.4, [('Ama', 'si'), ('bir', 'si'), ('dakika.', 'a')], (960, 540), 96, 'rise', 0.14, t_out=88.6)
        K(img, t, 89.3, [('O gece yıkılan binaların', 'n'), ('bir kısmı', 'a', KN.GOLD)], (960, 960), 56, 'rise', 0.09)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 86.3, 0.35))
    elif t < 99.6:  # H: bina
        img = M.bg(); PS[0] = True
        ox, oy = shake(t, 91.3, 1.2, 10)
        fl = cached('floors', m_floors)
        for k, (im, box) in enumerate(fl):
            u = eout((t - 91.15 - k * 0.05) / 0.35)
            KN._paste(img, im, (0, 0), box[0] + ox, box[1] + oy + (1 - u) * 40, u)
        u = cl((t - 91.5) / 1.5)
        if u > 0:
            pts = cached('crack', crack_pts)
            sk = M.SS((860, 650, 1060, 930)); sk.line([(x + ox, y + oy) for x, y in partial(pts, u)], M.RED + (255,), 5)
            o = sk.onto(img); M.glow(img, o, (sk.x0, sk.y0), 16, 1.6)
        a = fade(t, 92.0, 0.35)
        if a > 0:
            tip = (972 + ox, 760 + oy); sk = M.SS((900, 640, 1400, 820))
            sk.arc(tip, 22, -90, -90 + 360 * a, M.RED + (255,), 3)
            sk.line([(tip[0] + 22, tip[1] - 6), (tip[0] + 22 + (1340 - tip[0] - 40) * a, 700)], M.LINE + (255,), 2)
            sk.onto(img)
            K(img, t, 92.1, [('kurallara', 'n'), ('uyulmadan', 'a')], (1340, 698), 46, 'rise', 0.12, anchor='l')
        if t > 93.8:
            K(img, t, 93.9, [('DEPREM', 'b')], (360, 200), 72, 'drop')
            K(img, t, 94.6, [('kötü', 'si', KN.DIM), ('değil', 'si', KN.DIM)], (360, 285), 54, 'rise', 0.12)
        if t > 96.0:  # çizim geri çekilir, kelime belirir
            img = Image.blend(img, M.bg(), 0.82 * fade(t, 96.0, 0.8))
            K(img, t, 96.3, [('bile', 'a'), ('bile', 'a')], (960, 540), 170, 'letters')
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 91.2, 0.2) * (1 - fade(t, 99.2, 0.4)))
    elif t < 115.9:  # I: doğadan insana
        img = M.bg(); PS[0] = True
        u = ss((t - 112.9) / 2.2)
        img.alpha_composite(cached('mbust', m_bust))
        sk = M.SS((0, 380, 1000, 740))
        sk.line(seis_pts(t, 560, 0, 960, 110, 5, 1 - 0.5 * u), M.LINE + (255,), 2.5)
        if t > 113.0:
            sk.line(partial([(960, 560), (1100, 600), (1350, 760)], u), M.RED + (255,), 4)
        o = sk.onto(img); M.glow(img, o, (sk.x0, sk.y0), 14, 0.8)
        if t > 113.0:
            sk2 = M.SS((950, 540, 1400, 800)); sk2.line(partial([(960, 560), (1100, 600), (1350, 760)], u), M.RED + (255,), 4); sk2.onto(img)
            bl = cached('blob120', lambda: M.soft_blob(120, M.RED)); KN._paste(img, bl, (bl.width / 2, bl.height / 2), 1350, 760, 0.85 * u)
            bc = cached('blob40', lambda: M.soft_blob(46, (255, 120, 100))); KN._paste(img, bc, (bc.width / 2, bc.height / 2), 1350, 760, u)
        K(img, t, 111.0, [('Kötülük', 'n'), ('tam da', 'n'), ('burada.', 'a')], (560, 300), 62, 'rise', 0.12)
        K(img, t, 113.0, [('doğadan', 'si', KN.DIM), ('çıkıp', 'si', KN.DIM)], (560, 820), 52, 'rise', 0.12)
        K(img, t, 114.0, [('insanın', 'a'), ('içine', 'a')], (560, 895), 52, 'rise', 0.12)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 110.7, 0.3) * (1 - fade(t, 115.6, 0.3)))
    elif t < 130.0:  # J: soruşturma dosyası
        z = 0.78 + 0.08 * ss((t - 116) / 14) + 0.08 * ss((t - 126.6) / 2.5)
        p = cached('card', m_card).copy(); PS[0] = True
        if t > 117.0:
            a = fade(t, 117.0, 0.2); sk = M.SS((0, 0, 1100, 1300))
            sk.rrect((800, 104, 1010, 168), 32, fill=M.RED + (int(255 * a),)); pl = sk.out()
            ImageDraw.Draw(pl).text((905, 136), 'DOSYA', font=KN.font('b', 30), fill=(255, 255, 255, int(255 * a)), anchor='mm')
            p.alpha_composite(pl)
        q1, q2 = 'Ben projeye uygun yaptım.', 'Denetim de onayladı.'
        n1 = int(len(q1) * cl((t - 122.8) / 1.8)); n2 = int(len(q2) * cl((t - 125.3) / 1.2))
        bx = Image.new('RGBA', p.size, (0, 0, 0, 0))
        if t > 122.6:
            a = fade(t, 122.6, 0.3); sk = M.SS((0, 0, 1100, 1300))
            sk.rrect((70, 630, 1030, 910), 22, fill=(36, 37, 45, int(255 * a)))
            sk.rrect((70, 630, 80, 910), 4, fill=M.RED + (int(255 * a),))
            if t > 127.2: sk.line(partial([(120, 872), (980, 872)], eout((t - 127.2) / 0.8)), M.RED + (255,), 6)
            bx = sk.out(); db = ImageDraw.Draw(bx)
            db.text((120, 690), '“' + q1[:n1], font=KN.font('si', 70), fill=CREAM + (255,))
            db.text((120, 780), q2[:n2] + ('”' if n2 == len(q2) else ''), font=KN.font('si', 70), fill=CREAM + (255,))
        p = p.convert('RGBA'); p.alpha_composite(bx)
        pw, ph = int(1100 * z), int(1300 * z)
        ps = p.resize((pw, ph), Image.LANCZOS)
        img = M.bg()
        cy = 540 - int(150 * ss((t - 122) / 1.5))
        sh, off = M.shadow_of(ps, 40, 170)
        img.alpha_composite(sh, (960 - ps.width // 2 + off[0], cy - ps.height // 2 + 120 + off[1]))
        img.alpha_composite(ps, (960 - ps.width // 2, cy - ps.height // 2 + 120))
        K(img, t, 116.3, [('yüzlerce müteahhit hakkında', 'n'), ('soruşturma', 'a', KN.GOLD)], (960, 1000), 44, 'rise', 0.08, t_out=120.0)
        img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, fade(t, 115.9, 0.3) * (1 - fade(t, 129.7, 0.4)))
    else:  # K: karanlık salon, cam kabin
        a = fade(t, 130.1, 1.2) * (1 - fade(t, 134.2, 0.8)); v = G.var(tn)
        img = Image.blend(img, cached('msalon', m_salon), a)
        K(img, t, 131.0, [('çok daha', 'si'), ('karanlık', 'a', KN.GOLD), ('bir salonda', 'si')], (960, 160), 56, 'rise', 0.13, t_out=134.0)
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
