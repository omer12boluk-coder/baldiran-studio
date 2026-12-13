# Fotoğraf/tablo -> kömür kalem çizimi (kredisiz). Kullanım: python3 karakalem_foto.py girdi.jpg cikti.png [poz]
import sys
import numpy as np, cv2
from PIL import Image

PAPER = np.array([236, 230, 216], np.float32) / 255
INK = np.array([26, 24, 28], np.float32) / 255

def grain(h, w, seed):
    r = np.random.default_rng(seed)
    g = r.random((h, w)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.7)
    fib = cv2.GaussianBlur(r.standard_normal((h // 6 + 1, w // 2 + 1)).astype(np.float32), (0, 0), 1.0)
    fib = cv2.resize(fib, (w, h))
    g = 0.7 * (g - g.min()) / (np.ptp(g) + 1e-6) + 0.3 * (fib - fib.min()) / (np.ptp(fib) + 1e-6)
    return g

def orient_hatch(gray, seed, n, ang_off=0, lmin=14, lmax=40):
    # yapıya uyan tarama: çizgi yönü, görüntünün yerel yönünü izler (kalem formu sarar)
    h, w = gray.shape
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=5)
    jxx = cv2.GaussianBlur(gx * gx, (0, 0), 9); jyy = cv2.GaussianBlur(gy * gy, (0, 0), 9); jxy = cv2.GaussianBlur(gx * gy, (0, 0), 9)
    th = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2 + np.radians(ang_off)   # kenar boyunca
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-6)
    base = np.radians(40 + ang_off)
    r = np.random.default_rng(seed)
    m = np.zeros((h, w), np.float32)
    xs = r.uniform(0, w, n).astype(int); ys = r.uniform(0, h, n).astype(int)
    for x, y in zip(xs, ys):
        c = min(1.0, coh[y, x] * 1.5)
        a = c * th[y, x] + (1 - c) * base + r.uniform(-0.12, 0.12)
        l = r.uniform(lmin, lmax) * (h / 1080)
        dx, dy = np.cos(a) * l / 2, np.sin(a) * l / 2
        cv2.line(m, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), float(r.uniform(0.35, 1.0)), 1 + int(r.random() < 0.35), cv2.LINE_AA)
    return np.clip(m, 0, 1)

class Charcoal:
    def __init__(self, rgb, seed=0, poses=3):
        self.h, self.w = rgb.shape[:2]
        g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        g = cv2.createCLAHE(2.0, (8, 8)).apply(g).astype(np.float32) / 255
        self.g = g
        gb = cv2.GaussianBlur(g, (0, 0), 1.2)
        # dodge: çizgi taslağı
        inv = 1 - gb; bl = cv2.GaussianBlur(inv, (0, 0), 6)
        sk = np.clip(gb / (1 - bl + 1e-3), 0, 1)
        self.lines = np.clip((1 - sk) * 2.4 - 0.05, 0, 1) ** 1.1
        self.d = np.clip((0.92 - gb) / 0.8, 0, 1)
        n = int(self.h * self.w / 55)
        self.poses = []
        for k in range(poses):
            gr = grain(self.h, self.w, seed * 10 + k)
            h1 = orient_hatch(gb, seed * 10 + k, n)
            h2 = orient_hatch(gb, seed * 10 + k + 5, int(n * 0.7), 70)
            wp = cv2.GaussianBlur(np.random.default_rng(seed + k).standard_normal((self.h, self.w, 2)).astype(np.float32), (0, 0), 25) * 40
            self.poses.append((gr, h1, h2, wp))

    def draw(self, k=0, reveal=1.0, tone=1.0):
        gr, h1, h2, wp = self.poses[k % len(self.poses)]
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        lines = cv2.remap(self.lines, xx + wp[..., 0], yy + wp[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        d = self.d
        soft = cv2.GaussianBlur(np.clip(d * 1.2 - gr * 0.5, 0, 1), (0, 0), 2.5)
        t1 = h1 * np.clip((d - 0.22) * 2.6, 0, 1)
        t2 = h2 * np.clip((d - 0.5) * 2.8, 0, 1)
        tonal = 1 - (1 - 0.5 * soft) * (1 - 0.7 * t1) * (1 - 0.75 * t2)
        ln = 0.95 * lines
        if reveal < 1: ln = ln * np.clip(reveal * 1.6 - gr * 0.6 + 0.0, 0, 1)
        dep = 1 - (1 - ln) * (1 - tonal * tone)
        dep = dep * (0.7 + 0.5 * gr)
        dep = np.clip(dep, 0, 1)
        out = PAPER[None, None, :] * (1 - dep[..., None]) + INK[None, None, :] * dep[..., None]
        return (np.clip(out, 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    im = np.array(Image.open(sys.argv[1]).convert('RGB'))
    s = 1080 / im.shape[0]
    if s < 1: im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    c = Charcoal(im, poses=1)
    Image.fromarray(c.draw(0)).save(sys.argv[2])
