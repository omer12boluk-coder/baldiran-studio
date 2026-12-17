# Baldıran noir silüet tarzı: çizim motoru. Kredisiz, tamamen kod (numpy + OpenCV + Pillow).
#
# Kural: karanlık oda, tek sıcak ışık (altın), siyah silüetler, ışığa bakan kenarda ince altın çizgi,
# ışıkta duran kâğıtlar krem, ikinci ışık gerekirse soğuk mavi (kapı altı, ekran). Sis, film greni, vinyet.
#
# Kullanım:
#   k = Kare(t)                       # t: saniye (titreme, sis kayması, gren için)
#   k.isik(maske, guc=0.6)            # hacimli ışık konisi (önce)
#   k.lamba(860, 320)                 # kenar ışığının kaynağı + ampul parıltısı
#   k.silu(maske)                     # siyah silüet (sırayla boyanır)
#   k.kagit(maske)                    # ışıkta krem kâğıt (silüetin üstünde)
#   img = k.bitir()                   # uint8 RGB, 1920x1080
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
ALTIN = np.array([1.0, 0.86, 0.6], np.float32)
SOGUK = np.array([0.72, 0.84, 1.0], np.float32)
KREM = np.array([0.93, 0.86, 0.68], np.float32)
MUREKKEP = np.array([0.12, 0.10, 0.08], np.float32)
ZEMIN = np.array([0.035, 0.045, 0.07], np.float32)     # lacivert-siyah
SILUET = np.array([0.01, 0.012, 0.018], np.float32)

_FONTDIR = __file__.rsplit('/', 3)[0] + '/theseus/fonts/'
FONT = {'anton': _FONTDIR + 'Anton-Regular.ttf', 'cardo': _FONTDIR + 'Cardo-Regular.ttf',
        'fira': _FONTDIR + 'FiraSans-SemiBold.ttf', 'cjk': '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
        'mono': '/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf'}

# --- önbellekli dokular ------------------------------------------------------
_C = {}
def _lowfreq(seed, scale):
    k = ('lf', seed, scale)
    if k not in _C:
        r = np.random.default_rng(seed)
        z = r.standard_normal((H // scale + 2, W // scale + 2)).astype(np.float32)
        z = cv2.resize(z, (W, H), interpolation=cv2.INTER_CUBIC)
        _C[k] = z / (z.std() + 1e-6)
    return _C[k]
def _grain(i):
    k = ('gr', i % 8)
    if k not in _C:
        z = np.random.default_rng(100 + i % 8).standard_normal((H, W)).astype(np.float32)
        _C[k] = cv2.GaussianBlur(z, (0, 0), 0.7)
    return _C[k]
def _vig():
    if 'vig' not in _C:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = ((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2
        _C['vig'] = (1 - 0.7 * np.clip(d - 0.25, 0, 1))
    return _C['vig']
_YX = None
def _yx():
    global _YX
    if _YX is None: _YX = np.mgrid[0:H, 0:W].astype(np.float32)
    return _YX

def f32(m): return m.astype(np.float32) / 255 if m.dtype == np.uint8 else m
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def aralik(t, a, b): return ease((t - a) / max(b - a, 1e-6))

class Kare:
    def __init__(self, t=0.0, zemin=ZEMIN, zemin_cizgi=760, sis=True, titreme=True):
        self.t = t
        self.img = np.ones((H, W, 3), np.float32) * zemin
        if zemin_cizgi: self.img[zemin_cizgi:] *= 1.4
        self.fog = _lowfreq(11, 160) * 0.5 + np.roll(_lowfreq(12, 60), int(t * 14), axis=1) * 0.3 if sis else 0
        self.fl = 1 + (0.035 * np.sin(t * 17) * np.sin(t * 5.3) if titreme else 0)
        self.sil = np.zeros((H, W), np.float32)
        self.kaynak = []
        self.parilti = []

    # ışıklar (silüetlerden önce çağır)
    def isik(self, m, renk=ALTIN, guc=0.6, yumusak=24, dusus=True):
        a = cv2.GaussianBlur(f32(m), (0, 0), yumusak)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        k = a * (0.55 + 0.18 * self.fog) * guc / 0.55
        if dusus: k = k * (1.1 - 0.5 * yy)
        self.img += renk * self.fl * k[..., None]
    def havuz(self, cx, cy, rx, ry, renk=ALTIN, guc=0.35):
        p = cv2.ellipse(np.zeros((H, W), np.float32), (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 1, -1)
        self.img += renk * self.fl * (cv2.GaussianBlur(p, (0, 0), max(rx, ry) / 9) * guc)[..., None]
    def lamba(self, x, y, renk=ALTIN, guc=1.0, ampul=True):
        self.kaynak.append((x, y, renk, guc))
        if ampul: self.parilti.append((x, y, renk, guc))

    # çizim (sırayla)
    def silu(self, m, renk=SILUET):
        a = f32(m)
        self.img = self.img * (1 - a[..., None]) + renk * a[..., None]
        self.sil = np.maximum(self.sil, a)
    def kagit(self, m, renk=KREM, isik=1.0):
        a = f32(m)
        self.img = self.img * (1 - a[..., None]) + renk * isik * a[..., None]
    def boya(self, m, renk, opak=1.0):
        a = f32(m) * opak
        self.img = self.img * (1 - a[..., None]) + np.asarray(renk, np.float32) * a[..., None]
    def parla(self, m, renk=ALTIN, guc=1.0, yayilma=6):
        self.img += renk * (cv2.GaussianBlur(f32(m), (0, 0), yayilma) * guc)[..., None]
        self.boya(m, np.clip(renk * 1.1, 0, 1), 1.0)

    def bitir(self, kenar=0.9, gren=0.035, vinyet=True):
        img = self.img
        if self.kaynak and self.sil.max() > 0:
            e = cv2.GaussianBlur(self.sil, (0, 0), 1.2)
            gx = cv2.Sobel(e, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(e, cv2.CV_32F, 0, 1, ksize=3)
            Y, X = _yx()
            for x, y, renk, guc in self.kaynak:
                lx, ly = x - X, y - Y
                n = np.sqrt(lx ** 2 + ly ** 2) + 1
                rim = np.clip(-(gx * lx + gy * ly) / n, 0, None) * kenar * guc
                rim *= np.clip(1.4 - n / 900, 0, 1)
                img = img + renk * self.fl * np.clip(rim, 0, 1)[..., None]
        for x, y, renk, guc in self.parilti:
            p = cv2.ellipse(np.zeros((H, W), np.float32), (int(x), int(y)), (26, 16), 0, 0, 360, 1, -1)
            img = img * (1 - cv2.GaussianBlur(p, (0, 0), 3)[..., None]) + np.array([1, 0.97, 0.88]) * cv2.GaussianBlur(p, (0, 0), 3)[..., None]
            img += renk * self.fl * (cv2.GaussianBlur(p, (0, 0), 30) * 1.2 * guc)[..., None]
        if vinyet: img = img * _vig()[..., None]
        img = img + _grain(int(round(self.t * 24)))[..., None] * gren   # her karede yeni gren (12 fps gren takılma gibi görünüyordu)
        return (np.clip(img, 0, 1) * 255).astype(np.uint8)

# --- şekil yardımcıları ---------------------------------------------------------
def bos(): return np.zeros((H, W), np.uint8)
def poly(pts, m=None):
    m = bos() if m is None else m
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA); return m
def elips(cx, cy, rx, ry, ang=0, m=None):
    m = bos() if m is None else m
    cv2.ellipse(m, (int(cx), int(cy)), (max(1, int(rx)), max(1, int(ry))), ang, 0, 360, 255, -1, cv2.LINE_AA); return m
def dik(x0, y0, x1, y1, m=None): return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], m)
def cizgi(pts, th, m=None):
    m = bos() if m is None else m
    pts = [(int(x), int(y)) for x, y in pts]
    for a, b in zip(pts, pts[1:]): cv2.line(m, a, b, 255, max(1, int(th)), cv2.LINE_AA)
    for p in pts: cv2.circle(m, p, max(1, int(th)) // 2, 255, -1, cv2.LINE_AA)
    return m
def birlestir(*ms):
    out = bos()
    for m in ms: out = np.maximum(out, m)
    return out
def yazi(txt, x, y, size, font='anton', anchor='mm', rot=0, m=None):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text((x, y), txt, font=ImageFont.truetype(FONT.get(font, font), int(size)), fill=255, anchor=anchor)
    a = np.array(im)
    if rot:
        M = cv2.getRotationMatrix2D((x, y), rot, 1.0); a = cv2.warpAffine(a, M, (W, H))
    return a if m is None else np.maximum(m, a)
def tasi(m, dx=0, dy=0, olcek=1.0, aci=0, merkez=None):
    c = merkez or (W / 2, H / 2)
    M = cv2.getRotationMatrix2D(c, aci, olcek); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)
def kamera(img, olcek=1.0, cx=W / 2, cy=H / 2):
    """Kamera yakınlaşması: (cx,cy) merkezli olcek kat büyütür."""
    # (cx,cy) sabit kalır: ölçek 1'e yaklaşınca görüntü kaymaz (eski hâli (cx,cy)'yi merkeze taşıyordu;
    # ölçek eşiği geçince kare bir anda ~70 px zıplıyordu — Ömer 17 Ara).
    if abs(olcek - 1) < 1e-4: return img
    M = np.float32([[olcek, 0, (1 - olcek) * cx], [0, olcek, (1 - olcek) * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def cember_ciz(cx, cy, rx, ry, ilerleme, th=6, bas=-100):
    """Elle çizilen çember: ilerleme 0..1 (C24 gibi)."""
    m = bos()
    if ilerleme <= 0: return m
    cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), -6, bas, bas + 380 * ilerleme, 255, th, cv2.LINE_AA)
    return m
