# Karakalem tarzı deneme: aynı Turing sahnesi, kömür kalemle çizilmiş gibi. Tamamen kod, kredisiz.
# Sahnenin ışığı hamur.py'den gelir (dokusuz); burada tonlar taramaya, kenarlar titreyen çizgiye döner.
import os, sys, subprocess
os.environ.setdefault('BUMPK', '0.12')
import numpy as np, cv2
from PIL import Image
import hamur as Hm

W, H, S = Hm.W, Hm.H, Hm.S
PAPER = np.array([234, 228, 214], np.float32) / 255
INK = np.array([28, 26, 30], np.float32) / 255

def grain(seed):
    r = np.random.default_rng(seed)
    g = r.random((H, W)).astype(np.float32)
    fib = cv2.GaussianBlur(r.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8 * S + 0.3)
    fib = cv2.resize(cv2.resize(fib, (W // 3, H)), (W, H))      # yatay kâğıt lifleri
    g = 0.65 * g + 0.35 * (fib - fib.min()) / (np.ptp(fib) + 1e-6)
    return g

def hatch(seed, ang, n, lmin, lmax):
    r = np.random.default_rng(seed)
    m = np.zeros((H, W), np.float32)
    ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    for _ in range(n):
        x, y = r.uniform(-50, W + 50), r.uniform(-50, H + 50)
        l = r.uniform(lmin, lmax) * S
        a2 = np.radians(ang + r.uniform(-6, 6))
        dx, dy = np.cos(a2) * l / 2, np.sin(a2) * l / 2
        cv2.line(m, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), float(r.uniform(0.4, 1.0)), max(1, int(r.uniform(1, 2.6) * S)), cv2.LINE_AA)
    return np.clip(m, 0, 1)

G = [grain(10 + k) for k in range(3)]
H1 = [hatch(20 + k, 38, int(26000 * S * S), 18, 46) for k in range(3)]
H2 = [hatch(30 + k, -52, int(20000 * S * S), 16, 40) for k in range(3)]
WARP = [cv2.GaussianBlur(np.random.default_rng(40 + k).standard_normal((H, W, 2)).astype(np.float32), (0, 0), 18 * S) * 60 * S for k in range(3)]

def warp(img, k, amt=1.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    w = WARP[k] * amt
    return cv2.remap(img, xx + w[..., 0], yy + w[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def frame(i):
    k = (i // 2) % 3                       # çizgiler 6 kez/sn titrer (el çizimi "kaynaması")
    src = Hm.frame(i).astype(np.float32) / 255
    lum = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
    lum = cv2.GaussianBlur(lum, (0, 0), 1.0 * S + 0.3)
    d = np.clip((0.86 - lum) / 0.7, 0, 1) ** 0.9            # koyuluk
    # kenar çizgileri: ışık farkının olduğu yerler
    gx = cv2.Sobel(lum, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(lum, cv2.CV_32F, 0, 1, ksize=3)
    e = np.clip(np.sqrt(gx * gx + gy * gy) * 2.2 - 0.12, 0, 1)
    e = warp(e, k, 0.06)
    e = np.maximum(e, warp(e, (k + 1) % 3, 0.12) * 0.6)     # ikinci, kayık çizgi: elle iki kez geçilmiş
    # tonlar: yumuşak kömür + iki yön tarama
    g = G[k]
    soft = np.clip(d * 1.25 - g * 0.55, 0, 1)
    soft = cv2.GaussianBlur(soft, (0, 0), 2.2 * S)           # parmakla dağıtılmış kömür
    h1 = H1[k] * np.clip((d - 0.28) * 3, 0, 1)
    h2 = H2[k] * np.clip((d - 0.55) * 3, 0, 1)
    dep = 1 - (1 - 0.55 * soft) * (1 - 0.65 * h1) * (1 - 0.7 * h2) * (1 - 0.9 * e)
    dep *= (0.75 + 0.45 * g)                                 # kâğıt dokusu kömürü kırar
    # açılış: ilk 1.2 sn çizgiler, sonra tonlar belirir
    t = i / Hm.FPS_ANIM
    if t < 1.6:
        rv = np.clip((t / 1.2) * 1.4 - G[0] * 0.6, 0, 1)
        tv = np.clip((t - 0.5) / 1.1, 0, 1)
        dep = 1 - (1 - 0.9 * e * rv) * (1 - (dep - 0.9 * e).clip(0, 1) * tv)
    out = PAPER[None, None, :] * (1 - dep[..., None]) + INK[None, None, :] * dep[..., None]
    # silgiyle açılmış ışık: en parlak yerler kâğıda döner
    hl = np.clip((lum - 0.8) * 5, 0, 1)
    out = out * (1 - 0.5 * hl[..., None]) + PAPER[None, None, :] * 0.5 * hl[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.22 * (((xx - W / 2) / W) ** 2 * 3 + ((yy - H / 2) / H) ** 2 * 3)
    return (np.clip(out * vig[..., None], 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1] == 'onizle':
        Image.fromarray(frame(int(sys.argv[2]))).save(sys.argv[3])
    else:
        out = sys.argv[2]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                              '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(Hm.NFR):
            f = frame(i).tobytes(); p.stdin.write(f); p.stdin.write(f)
        p.stdin.close(); p.wait()
