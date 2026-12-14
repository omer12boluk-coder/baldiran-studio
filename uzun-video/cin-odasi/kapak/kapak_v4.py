# Çin Odası uzun video, dördüncü kapak (Aralık 14): büyük felsefe kanallarının "tek özne, siyah zemin,
# solda kalın sade yazı" düzeni. Özne: Rembrandt'ın 1659 otoportresi (kamu malı), koddan nokta bulutu
# ve tel kafes bir kafaya çevrildi: tablonun kendi ışığı ve renkleri, üstüne dijital ağ.
#   python3 kapak_v4.py <kaynak_dizini> <cikis_dizini> [referans_dizini]
import sys, glob, numpy as np, cv2
from scipy.spatial import Delaunay
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1], sys.argv[2]
REF = sys.argv[3] if len(sys.argv) > 3 else None
INTER = '/usr/share/fonts/opentype/inter/'
W, H = 1280, 720
rng = np.random.default_rng(1659)
def F(n, s): return ImageFont.truetype(INTER + n, s)

def kafa(hh=900):
    r = cv2.imread(SRC + 'rembrandt1659.jpg')[:, :, ::-1].astype(np.float32) / 255
    r = r[170:1420, 560:1660]                       # baş + yaka
    s = hh / r.shape[0]
    r = cv2.resize(r, (int(r.shape[1] * s), hh), interpolation=cv2.INTER_AREA)
    L = r @ np.array([.3, .59, .11], np.float32)
    bg = cv2.GaussianBlur(L, (0, 0), 30)
    det = np.abs(L - cv2.GaussianBlur(L, (0, 0), 3))
    # yoğunluk: yüzün ışığı + ayrıntı; koyu fon neredeyse boş kalsın
    dens = np.clip(L - .16, 0, None) ** 1.3 * 2.2 + np.clip(det - .01, 0, None) * 9
    dens = cv2.GaussianBlur(dens, (0, 0), 1.2)
    # baş silüeti: yumuşak oval maske (bere, saç, yüz, boyun); fon dokusu nokta almasın
    yy, xx = np.mgrid[0:hh, 0:r.shape[1]].astype(np.float32)
    k_ = hh / 700
    e = ((xx - 322 * k_) / (262 * k_)) ** 2 + ((yy - 300 * k_) / (285 * k_)) ** 2
    boyun = (np.abs(xx - 300 * k_) < (120 + (yy / k_ - 520) * .6) * k_) & (yy > 500 * k_) & (yy < 640 * k_)
    mask = np.clip((1.15 - e) / .3, 0, 1); mask = np.maximum(mask, boyun.astype(np.float32) * .7)
    mask = cv2.GaussianBlur(mask, (0, 0), 14)
    mask *= np.clip((660 * k_ - yy) / (80 * k_), 0, 1)
    dens = dens * mask + .015 * mask
    dens /= dens.max()
    return r, L, dens, mask

def ornekle(dens, n):
    p = dens.ravel() / dens.sum()
    idx = rng.choice(p.size, n, p=p, replace=False)
    y, x = np.divmod(idx, dens.shape[1])
    return np.stack([x + rng.random(n), y + rng.random(n)], 1)

def ciz_kafa():
    r, L, dens, mask = kafa()
    h, w = L.shape
    can = np.zeros((h, w, 3), np.float32)
    # tel kafes: seyrek noktalar, kısa kenarlar
    P = ornekle(mask * (.5 + dens), 2600)
    tri = Delaunay(P)
    kenar = set()
    for t in tri.simplices:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2])):
            kenar.add((min(a, b), max(a, b)))
    for a, b in kenar:
        pa, pb = P[a], P[b]
        if np.hypot(*(pa - pb)) > 38: continue
        m = ((pa + pb) / 2).astype(int)
        v = dens[min(m[1], h - 1), min(m[0], w - 1)]
        c = (np.array([.78, .86, 1.0]) * (.26 + .5 * v)).tolist()
        cv2.line(can, tuple((pa * 4).astype(int)), tuple((pb * 4).astype(int)), c, 1, cv2.LINE_AA, shift=2)
    # noktalar: tablonun kendi rengi, parlatılmış; bir kısmı soğuk dijital ton
    Q = ornekle(dens, 26000)
    for (x, y) in Q:
        xi, yi = min(int(x), w - 1), min(int(y), h - 1)
        col = r[yi, xi]; v = L[yi, xi]
        col = np.clip((col - col.mean()) * 2.2 + col.mean(), 0, 1)       # doygunluk
        col = np.clip(col / max(col.max(), 1e-3) * (.22 + 1.2 * v ** 1.15), 0, 1)
        k = rng.random()
        if k < .14: col = np.array([.35, .72, 1.0]) * (.35 + .8 * v)       # mavi
        elif k < .19: col = np.array([1.0, .98, .92]) * (.4 + .6 * v)                     # beyaz
        rad = .6 + 1.6 * dens[yi, xi] * rng.random()
        cv2.circle(can, (int(x * 4), int(y * 4)), max(1, int(rad * 4)), col.tolist(), -1, cv2.LINE_AA, shift=2)
    glow = cv2.GaussianBlur(can, (0, 0), 4) * .45 + cv2.GaussianBlur(can, (0, 0), 18) * .35
    out = np.clip(can + glow, 0, 1)
    return out

def kapak():
    head = ciz_kafa()
    h, w = head.shape[:2]
    img = np.zeros((H, W, 3), np.float32)
    img[:] = np.array([8, 8, 10]) / 255
    x0, y0 = 1000 - int(322 * h / 700), 360 - int(300 * h / 700)
    ys, xs = max(0, -y0), max(0, -x0)
    ye, xe = min(h, H - y0), min(w, W - x0)
    img[y0 + ys:y0 + ye, x0 + xs:x0 + xe] = np.clip(img[y0 + ys:y0 + ye, x0 + xs:x0 + xe] + head[ys:ye, xs:xe], 0, 1)
    # yazının arkasındaki ağ sönük kalsın
    X = np.arange(W)[None, :, None]; bg0 = np.array([8, 8, 10]) / 255
    img = bg0 + (img - bg0) * (0.25 + 0.75 * np.clip((X - 620) / 120, 0, 1))
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    ft = F('Inter-Bold.otf', 110)
    d.text((70, 190), 'Seni', font=ft, fill=(250, 248, 244))
    d.text((70, 320), 'anlıyor mu?', font=ft, fill=(250, 248, 244))
    return im

def kucuk(im, w): return im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)

if __name__ == '__main__':
    k = kapak(); k.save(OUT + 'Y1.jpg', quality=93)
    if REF:
        refs = sorted(glob.glob(REF + '*.jpg'))
        ims = [k] + [Image.open(f).convert('RGB').resize((640, 360)) for f in refs]
        names = ['YENİ'] + [f.split('/')[-1].split('.')[0].split('-', 1)[1] for f in refs]
        cols, tw_ = 3, 400
        rows = (len(ims) + cols - 1) // cols
        S = Image.new('RGB', (cols * (tw_ + 20) + 20, rows * 290 + 70), (15, 15, 15)); d = ImageDraw.Draw(S)
        d.text((20, 18), 'Telefonda öneriler boyutu: yeni kapak ve referanslar', font=F('Inter-SemiBold.otf', 30), fill=(235, 235, 235))
        for i, (im, ad) in enumerate(zip(ims, names)):
            x = 20 + (i % cols) * (tw_ + 20); y = 70 + (i // cols) * 290
            S.paste(kucuk(im, tw_), (x, y))
            d.text((x, y + 230), ad, font=F('Inter-Medium.otf', 24), fill=(255, 210, 120) if i == 0 else (190, 190, 190))
        S.save(OUT + 'sheet-v4.jpg', quality=88)
