# Karakalem Sokrates: büst fotoğrafından (kamu malı, Louvre) kömür kalem çizimi + baldıran dalı. Kredisiz.
import os, sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karakalem_foto import grain, orient_hatch

PAPER = np.array([236, 230, 216], np.float32) / 255
INK = np.array([26, 24, 28], np.float32) / 255
LEAF = np.array([70, 96, 58], np.float32) / 255      # baldıran yeşili (soluk)

class Sokrates:
    """Çizimi 'mürekkep miktarı' (dep, 0..1) olarak üretir; böylece her zemine basılabilir."""
    def __init__(self, rgb_path, mask_path, poses=3, seed=7):
        rgb = np.array(Image.open(rgb_path).convert('RGB'))
        m = np.array(Image.open(mask_path).convert('L')).astype(np.float32) / 255
        self.h, self.w = m.shape
        h, w = self.h, self.w
        g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        g = cv2.createCLAHE(2.4, (8, 8)).apply(g).astype(np.float32) / 255
        g = g * m + (1 - m)
        # mermer çok açık: tonu biraz koyulaştır ki çizim dolu dursun
        g = np.clip((g - 0.12) / 0.86, 0, 1) ** 1.25
        gb = cv2.GaussianBlur(g, (0, 0), 1.2)
        inv = 1 - gb; bl = cv2.GaussianBlur(inv, (0, 0), 6)
        sk = np.clip(gb / (1 - bl + 1e-3), 0, 1)
        self.lines = np.clip((1 - sk) * 2.8 - 0.06, 0, 1) ** 1.05
        self.d = np.clip((0.95 - gb) / 0.85, 0, 1)
        # dış kontur: elle çekilmiş, yer yer kopuk
        mm = (m > 0.5).astype(np.uint8)
        cnt = np.zeros((h, w), np.float32)
        cs, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        self.contours = cs
        # alt kısım çizimde silinip gider (büstün kesik ucu görünmesin)
        yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
        self.fade = np.clip((0.97 - yy / h) / 0.16, 0, 1) ** 1.3
        self.m = m
        n = int(h * w / 50)
        self.poses = []
        for k in range(poses):
            gr = grain(h, w, seed * 10 + k)
            h1 = orient_hatch(gb, seed * 10 + k, n)
            h2 = orient_hatch(gb, seed * 10 + k + 5, int(n * 0.7), 70)
            wp = cv2.GaussianBlur(np.random.default_rng(seed + k).standard_normal((h, w, 2)).astype(np.float32), (0, 0), 25) * 40
            ol = np.zeros((h, w), np.float32)
            r = np.random.default_rng(100 + k)
            for c in cs:
                if len(c) < 50: continue
                pts = c[:, 0, :].astype(np.float32)
                jit = cv2.GaussianBlur(r.standard_normal((len(pts), 1, 2)).astype(np.float32), (0, 0), 30)[:, 0, :] * 25
                pts = (pts + jit).astype(np.int32)
                # kopuk çizgi: rastgele aralıklarla
                i = 0
                while i < len(pts) - 2:
                    L = int(r.uniform(60, 260)); seg = pts[i:i + L]
                    if len(seg) > 2:
                        cv2.polylines(ol, [seg.reshape(-1, 1, 2)], False, float(r.uniform(0.6, 1.0)), 2, cv2.LINE_AA)
                    i += L + int(r.uniform(0, 30))
            self.poses.append((gr, h1, h2, wp, ol))

    def dep(self, k=0, reveal=1.0, tone=1.0):
        gr, h1, h2, wp, ol = self.poses[k % len(self.poses)]
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        lines = cv2.remap(self.lines, xx + wp[..., 0], yy + wp[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        d = self.d
        soft = cv2.GaussianBlur(np.clip(d * 1.2 - gr * 0.5, 0, 1), (0, 0), 2.5)
        t1 = h1 * np.clip((d - 0.2) * 2.6, 0, 1)
        t2 = h2 * np.clip((d - 0.48) * 2.8, 0, 1)
        tonal = 1 - (1 - 0.55 * soft) * (1 - 0.72 * t1) * (1 - 0.78 * t2)
        ln = np.maximum(0.95 * lines, 0.85 * ol)
        if reveal < 1:
            rv = np.clip(reveal * 1.7 - gr * 0.7, 0, 1)
            ln = ln * rv
            tone = tone * np.clip((reveal - 0.35) / 0.65, 0, 1)
        dp = 1 - (1 - ln) * (1 - tonal * tone)
        dp = dp * (0.72 + 0.5 * gr)
        dp = dp * np.maximum(self.fade, 0) 
        return np.clip(dp, 0, 1)

# ---------- baldıran dalı (Conium maculatum): şemsiye çiçek + tüysü yapraklar, el çizimi ----------
def bezier(p0, p1, p2, n=60):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2

def sprig(size, seed=3, k=0):
    """size x size tuval; döndürür (ink, leaf, hl) 0..1; hl = çiçeklerin kâğıt renginde içi. Dal sol alttan sağ üste kıvrılır."""
    S = size; r = np.random.default_rng(seed * 31)
    ink = np.zeros((S, S), np.float32); leaf = np.zeros((S, S), np.float32); hl = np.zeros((S, S), np.float32)
    lw = max(1, int(round(S / 320)))
    P = lambda a: tuple(np.round(a).astype(int))
    def curve(pts, val, w):
        cv2.polylines(ink, [np.round(pts).astype(np.int32).reshape(-1, 1, 2)], False, val, w, cv2.LINE_AA)
    # ana sap: iki kez geçilmiş ince çizgi
    p0, p1, p2 = np.array([S * .10, S * .97]), np.array([S * .26, S * .52]), np.array([S * .58, S * .30])
    stem = bezier(p0, p1, p2, 140)
    curve(stem, 0.95, lw + 1); curve(stem + [S * .004, 0], 0.5, lw)
    for t in np.linspace(0.1, 0.75, 7):            # sapın mor lekeleri: kısa koyu çentikler
        p = stem[int(t * 139)]
        cv2.line(ink, P(p + [-S * .004, 0]), P(p + [S * .006, -S * .003]), 1.0, lw + 1, cv2.LINE_AA)
    def umbel(base, R, nr, tilt=0):
        # düz tepeli şemsiye: ışınların uçları yassı bir yay üzerinde
        cx, cy = base
        xs = np.linspace(-1, 1, nr)
        for xi in xs:
            tip = np.array([cx + xi * R + tilt * R * .2, cy - R * (0.95 - 0.25 * xi * xi) + r.normal(0, R * .03)])
            mid = (base + tip) / 2 + [xi * R * .12, 0]
            curve(bezier(np.array(base, float), mid, tip, 20), 0.8, lw)
            # alt şemsiye: minik ışınlar + çiçek noktaları (kubbe)
            for xj in np.linspace(-1, 1, 7):
                q = tip + [xj * R * .17, -R * (0.16 - 0.06 * xj * xj)]
                cv2.line(ink, P(tip), P(q), 0.55, max(1, lw - 1), cv2.LINE_AA)
                for qq, rr in ((q, S * .0062), (q + [r.normal(0, 2), -S * .007], S * .005)):
                    cv2.circle(hl, P(qq), max(1, int(rr)), 1.0, -1, cv2.LINE_AA)
                    cv2.circle(ink, P(qq), max(1, int(rr)), 0.9, max(1, lw - 1), cv2.LINE_AA)
    umbel(p2, S * .15, 9)
    b1 = stem[95]; t1 = b1 + np.array([S * .17, -S * .04])
    curve(bezier(b1, b1 + [S * .09, -S * .07], t1, 30), 0.85, lw)
    umbel(t1, S * .08, 6, 1)
    b2 = stem[78]; t2 = b2 + np.array([-S * .07, -S * .16])
    curve(bezier(b2, b2 + [-S * .06, -S * .05], t2, 30), 0.85, lw)
    umbel(t2, S * .075, 6, -1)
    # tüysü yaprak: iki kez bölünmüş, maydanoz benzeri
    def frond(base, ang, L, bend=0.12):
        a = np.radians(ang); d = np.array([np.cos(a), np.sin(a)]); n = np.array([-d[1], d[0]])
        tip = base + d * L; rib = bezier(base, (base + tip) / 2 + n * L * bend, tip, 60)
        curve(rib, 0.8, lw)
        for i in range(8, 58, 6):
            p = rib[i]; s = L * 0.30 * (1 - i / 64) + L * .04
            dd = rib[min(i + 1, 59)] - rib[i - 1]; dd /= np.linalg.norm(dd) + 1e-6; nn = np.array([-dd[1], dd[0]])
            for side in (-1, 1):
                q = p + (nn * side * 0.85 + dd * 0.55) * s
                cv2.line(ink, P(p), P(q), 0.6, max(1, lw - 1), cv2.LINE_AA)
                for j in range(4):           # yaprakçıklar
                    u = p + (q - p) * (0.25 + 0.22 * j)
                    ln = s * (0.34 - 0.05 * j)
                    ang2 = np.degrees(np.arctan2(*(nn * side * 0.3 + dd)[::-1])) + side * 35
                    ax = (max(1, int(ln * .55)), max(1, int(ln * .3)))
                    cv2.ellipse(leaf, P(u + (nn * side * .5 + dd * .5) * ln * .4), ax, ang2, 0, 360, 1.0, -1, cv2.LINE_AA)
                    cv2.ellipse(ink, P(u + (nn * side * .5 + dd * .5) * ln * .4), ax, ang2, 200, 340, 0.55, 1, cv2.LINE_AA)
    frond(stem[118], -5, S * .30)
    frond(stem[100], -168, S * .22, -0.1)
    frond(stem[124], -70, S * .17)
    # el titremesi: tüm tuvali hafif bük
    wr = np.random.default_rng(seed + 50 + k)
    wp = cv2.GaussianBlur(wr.standard_normal((S, S, 2)).astype(np.float32), (0, 0), S * .03) * S * .03
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    ink = cv2.remap(ink, xx + wp[..., 0], yy + wp[..., 1], cv2.INTER_LINEAR)
    leaf = cv2.remap(leaf, xx + wp[..., 0], yy + wp[..., 1], cv2.INTER_LINEAR)
    hl = cv2.remap(hl, xx + wp[..., 0], yy + wp[..., 1], cv2.INTER_LINEAR)
    gr = grain(S, S, seed + k)
    leaf = cv2.GaussianBlur(leaf, (0, 0), 1.0) * (0.75 + 0.5 * gr)
    ink = ink * (0.75 + 0.4 * gr)
    return np.clip(ink, 0, 1), np.clip(leaf, 0, 1), np.clip(hl, 0, 1)

def paper(h, w, seed=1):
    gr = grain(h, w, seed)
    p = PAPER[None, None, :] * (0.96 + 0.05 * gr[..., None])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = 1 - 0.16 * (((xx - w / 2) / w) ** 2 * 3 + ((yy - h / 2) / h) ** 2 * 3)
    return p * vig[..., None]

def ink_on(bg, dep, color=INK, x=0, y=0, alpha=1.0):
    h, w = dep.shape; H, W = bg.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return bg
    d = dep[y0 - y:y1 - y, x0 - x:x1 - x][..., None] * alpha
    bg[y0:y1, x0:x1] = bg[y0:y1, x0:x1] * (1 - d) + np.asarray(color)[None, None, :] * d
    return bg

def to8(a): return (np.clip(a, 0, 1) * 255).astype(np.uint8)

def put_sprig(bg, size, x, y, k=0, flip=False, leaf_alpha=0.75, rot=0):
    ink, leaf, hl = sprig(size, k=k)
    if flip: ink, leaf, hl = ink[:, ::-1], leaf[:, ::-1], hl[:, ::-1]
    if rot:
        M = cv2.getRotationMatrix2D((size / 2, size / 2), rot, 1.0)
        ink, leaf, hl = [cv2.warpAffine(a, M, (size, size)) for a in (ink, leaf, hl)]
    bg = ink_on(bg, leaf * leaf_alpha, LEAF, x, y)
    bg = ink_on(bg, hl, PAPER * 1.02, x, y)
    bg = ink_on(bg, ink, INK, x, y)
    return bg
