# Çin Odası sahnesini 6 tarzda çizer. Kullanım: python3 tarzlar.py <tarz|hepsi> [t]
import sys, os
import numpy as np, cv2
from sahne import scene, COLORS, LIGHT, W, H

rng = np.random.default_rng(3)

def f32(m): return m.astype(np.float32) / 255
def lowfreq(seed, scale, amp=1.0):
    r = np.random.default_rng(seed)
    z = r.standard_normal((H // scale + 2, W // scale + 2)).astype(np.float32)
    z = cv2.resize(z, (W, H), interpolation=cv2.INTER_CUBIC)
    return z / (z.std() + 1e-6) * amp
def fine(seed, k=1.0):
    r = np.random.default_rng(seed)
    z = r.standard_normal((H, W)).astype(np.float32)
    return cv2.GaussianBlur(z, (0, 0), k)
def warp(img, dx, dy):
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    return cv2.remap(img, gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def edges(m, th=3):
    b = (m > 127).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (th, th))
    return cv2.morphologyEx(b, cv2.MORPH_GRADIENT, k).astype(np.float32)
def comp(img, col, a):
    col = np.asarray(col, np.float32)
    if col.ndim == 1: col = col[None, None, :] / (255 if col.max() > 1.5 else 1)
    return img * (1 - a[..., None]) + col * a[..., None]
def shadow(img, m, off, blur, k):
    M = np.float32([[1, 0, off[0]], [0, 1, off[1]]])
    s = cv2.warpAffine(f32(m), M, (W, H))
    if blur: s = cv2.GaussianBlur(s, (0, 0), blur)
    return img * (1 - k * s)[..., None]
def vignette(img, k=0.45):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2
    return img * (1 - k * np.clip(d - 0.25, 0, 1))[..., None]
def out(img): return (np.clip(img, 0, 1) * 255).astype(np.uint8)

# ---------------------------------------------------------------- 1. düz vektör
def duz(L, t):
    P = dict(COLORS)
    P.update({'wall': (32, 42, 66), 'floor': (58, 46, 52), 'door': (196, 118, 70), 'doorframe': (150, 86, 52),
              'torso': (214, 98, 74), 'arm': (196, 86, 64), 'leg': (40, 56, 88), 'hair': (36, 30, 40),
              'desk_top': (222, 178, 92), 'desk': (176, 134, 64), 'books': (214, 98, 74), 'shelf': (176, 134, 64),
              'chair': (90, 108, 140), 'shade': (222, 178, 92), 'rules': (64, 84, 120)})
    img = np.zeros((H, W, 3), np.float32)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    for r, m in L:
        a = f32(m)
        if r in ('cone', 'spill'):
            g = cv2.GaussianBlur(a, (0, 0), 2) * (0.4 if r == 'cone' else 0.48)
            img = img * (1 - g[..., None]) + np.array([1.0, 0.8, 0.42]) * g[..., None]
            continue
        if r not in ('wall', 'floor', 'cone', 'spill', 'rules', 'slip_text', 'eye', 'gap', 'ear', 'nose', 'hair', 'neck', 'hand', 'knob', 'bulb'):
            img = shadow(img, m, (26, 20), 0, 0.28)          # uzun, sert, düz gölge
        col = np.array(P[r], np.float32)[None, None] / 255
        if r == 'wall': col = col * (1.15 - 0.35 * y)
        if r == 'floor': col = col * (0.9 + 0.3 * y)
        img = comp(img, col, a)
    return vignette(img, 0.25)

# ---------------------------------------------------------------- 2. noir silüet
def noir(L, t):
    img = np.zeros((H, W, 3), np.float32)
    fog = (lowfreq(11, 160) * 0.5 + np.roll(lowfreq(12, 60), int(t * 14), axis=1) * 0.3)
    fl = 1 + 0.035 * np.sin(t * 17) * np.sin(t * 5.3)       # lamba hafif titrer
    gold = np.array([1.0, 0.86, 0.6]) * fl
    M = {r: f32(m) for r, m in L}
    base = np.array([0.035, 0.045, 0.07])
    img[:] = base
    img[760:] = base * 1.4
    # ışık hacimleri
    cone = cv2.GaussianBlur(M['cone'], (0, 0), 24)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    img += gold * (cone * (0.55 + 0.18 * fog) * (1.1 - 0.5 * yy))[..., None]
    sp = cv2.GaussianBlur(M['spill'] + M['gap'] * 2, (0, 0), 14)
    img += np.array([0.75, 0.85, 1.0]) * (sp * (0.6 + 0.2 * fog))[..., None]
    pool = cv2.GaussianBlur(cv2.ellipse(np.zeros((H, W), np.float32), (860, 700), (420, 70), 0, 0, 360, 1, -1), (0, 0), 40)
    img += gold * (pool * 0.35)[..., None]
    sil = np.zeros((H, W), np.float32)
    for r in ('shelf', 'books', 'doorframe', 'door', 'chair', 'leg', 'shoe', 'torso', 'neck', 'head', 'nose', 'ear', 'hair',
              'arm', 'hand', 'desk_top', 'desk', 'cord', 'shade'):
        sil = np.maximum(sil, M[r])
    img = img * (1 - sil[..., None]) + np.array([0.01, 0.012, 0.018]) * sil[..., None]
    # kenar ışığı (lambaya bakan kenarlar)
    e = cv2.GaussianBlur(sil, (0, 0), 1.2)
    gx = cv2.Sobel(e, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(e, cv2.CV_32F, 0, 1, ksize=3)
    lx, ly = 860 - np.mgrid[0:H, 0:W][1], 320 - np.mgrid[0:H, 0:W][0]
    n = np.sqrt(lx ** 2 + ly ** 2) + 1
    rim = np.clip(-(gx * lx + gy * ly) / n, 0, None) * 0.9
    rim *= np.clip(1.4 - n / 900, 0, 1)
    img += gold * np.clip(rim, 0, 1)[..., None]
    # kâğıtlar ve kitap ışıkta
    for r in ('book_l', 'book_r', 'page', 'stack'):
        if r in M: img = comp(img, np.array([0.93, 0.85, 0.66]), M[r] * 0.95)
    img = comp(img, np.array([0.12, 0.1, 0.08]), M['rules'] * 0.8)
    img = comp(img, np.array([0.86, 0.9, 1.0]), M['slip'])
    img = comp(img, np.array([0.05, 0.05, 0.06]), M['slip_text'])
    img = comp(img, np.array([1, 0.97, 0.88]), cv2.GaussianBlur(M['bulb'], (0, 0), 3))
    img += gold * cv2.GaussianBlur(M['bulb'], (0, 0), 30)[..., None] * 1.2
    img = vignette(img, 0.7)
    img += fine(5 + int(t * 12) % 6, 0.7)[..., None] * 0.035     # film greni
    return img

# ---------------------------------------------------------------- 3. kâğıt kesik
def kagit(L, t):
    P = dict(COLORS)
    P.update({'wall': (52, 64, 96), 'floor': (92, 70, 58), 'torso': (176, 70, 56), 'arm': (160, 62, 50),
              'leg': (58, 66, 84), 'door': (186, 132, 84), 'desk_top': (214, 166, 96), 'desk': (168, 118, 70),
              'books': (176, 70, 56), 'shade': (222, 178, 92), 'chair': (110, 84, 64)})
    img = np.ones((H, W, 3), np.float32) * 0.2
    for i, (r, m) in enumerate(L):
        if r in ('rules', 'slip_text', 'eye', 'gap'):
            a = f32(m)
            img = comp(img, np.array(P[r]) / 255, a * 0.9); continue
        # yırtık/kesik kenar: maskeyi küçük gürültüyle boz
        dx = lowfreq(100 + i, 14, 2.2) + fine(200 + i, 0.6) * 0.8
        dy = lowfreq(300 + i, 14, 2.2)
        mm = warp(m.astype(np.float32), dx, dy)
        a = np.clip((mm - 110) / 30, 0, 1)
        if r in ('cone', 'spill'):
            g = cv2.GaussianBlur(a, (0, 0), 3) * (0.42 if r == 'cone' else 0.5)
            img = img * (1 - g[..., None]) + np.array([1.0, 0.8, 0.42]) * g[..., None] * 1.1; continue
        if r not in ('wall', 'floor'):
            img = shadow(img, (a * 255).astype(np.uint8), (7, 10), 6, 0.45)
        fib = fine(400 + i, 1.0) * 0.035 + lowfreq(500 + i, 40, 0.03)
        col = np.array(P[r], np.float32)[None, None] / 255 * (1 + fib[..., None])
        # kesik kâğıdın açık kenarı
        ed = np.clip(a - cv2.erode(a, np.ones((5, 5), np.uint8)), 0, 1)
        col = col * (1 - ed[..., None] * 0.0) + ed[..., None] * 0.12
        img = comp(img, col, a)
    img += fine(9, 1.4)[..., None] * 0.012
    return vignette(img, 0.3)

# ---------------------------------------------------------------- 4. mürekkep + suluboya
def suluboya(L, t):
    paper = np.array([0.95, 0.92, 0.85], np.float32)
    img = np.ones((H, W, 3), np.float32) * paper
    tex = lowfreq(21, 8, 0.012) + fine(22, 0.8) * 0.012
    img *= (1 + tex)[..., None]
    P = dict(COLORS)
    P.update({'wall': (70, 92, 128), 'floor': (150, 110, 80), 'torso': (186, 80, 62), 'arm': (176, 74, 58),
              'door': (178, 120, 70), 'desk_top': (210, 160, 90), 'desk': (170, 120, 70), 'leg': (70, 80, 104),
              'books': (186, 80, 62), 'hair': (60, 48, 40), 'chair': (120, 90, 64)})
    ink = np.zeros((H, W), np.float32)
    for i, (r, m) in enumerate(L):
        dx = lowfreq(600 + i, 40, 2.5); dy = lowfreq(700 + i, 40, 2.5)
        mm = f32(warp(m.astype(np.float32), dx, dy).astype(np.uint8))
        if r in ('cone', 'spill', 'gap', 'bulb'):
            continue
        if r not in ('rules', 'slip_text', 'eye'):
            a = cv2.GaussianBlur(mm, (0, 0), 2.5)
            gran = np.clip(1 + fine(800 + i, 2.0) * 0.08 + lowfreq(900 + i, 60, 0.12), 0.6, 1.4)
            edge = np.clip(a - cv2.GaussianBlur(a, (0, 0), 8), 0, 1) * 1.8      # kenarda boya birikir
            dens = (0.6 if r in ('wall', 'floor') else 0.72) * (gran + 0.6 * edge)
            if r in ('wall', 'floor'): dens = 0.55 * (1 + lowfreq(900 + i, 120, 0.06))
            if r == 'wall': dens *= np.clip(1.15 - np.linspace(0, 1, H)[:, None] * 0.5, 0, 2)
            col = np.array(P[r], np.float32) / 255
            # suluboya çarpmalı karışır (pigment üst üste)
            absorb = (1 - col)[None, None] * (a * dens)[..., None]
            img = img * (1 - absorb * 0.85)
        # mürekkep çizgisi: titrek, kalınlığı değişen
        if r not in ('wall', 'floor', 'cone', 'spill'):
            th = 3 if r not in ('rules', 'eye', 'slip_text') else 0
            e = edges((mm * 255).astype(np.uint8), 3) if th else mm
            w8 = np.clip(0.7 + lowfreq(1000 + i, 20, 0.5), 0.15, 1.2)
            ink = np.maximum(ink, cv2.GaussianBlur(e, (0, 0), 0.7) * w8)
    # duvar/zemin sınırı ve ışık: boyanmamış kâğıt bırak (ışık = kâğıdın kendisi)
    M = {r: f32(m) for r, m in L}
    light = cv2.GaussianBlur(np.maximum(M['cone'] * 0.6, M['spill'] * 0.8), (0, 0), 14)
    img = img * (1 - light[..., None] * 0.4) + paper * light[..., None] * 0.4
    img += np.array([0.25, 0.18, 0.0]) * (light * 0.18)[..., None]
    # gölgelere tarama
    yy, xx = np.mgrid[0:H, 0:W]
    hatch = ((((xx + yy) % 14) < 2) & (warp(fine(1200, 0.5), 0, 0) > -0.3)).astype(np.float32)
    shadowzone = np.clip(1 - cv2.GaussianBlur(M['cone'] + M['spill'], (0, 0), 60) * 3, 0, 1)
    shadowzone *= np.maximum(M['wall'] * (yy > 40), M['floor'])
    ink = np.maximum(ink, cv2.GaussianBlur(hatch, (0, 0), 0.6) * shadowzone * 0.45)
    ink = np.maximum(ink, M['slip_text'] * 0.95)
    img = img * (1 - ink[..., None] * 0.85) + np.array([0.08, 0.07, 0.09]) * ink[..., None] * 0.85
    return img

# ---------------------------------------------------------------- 5. tebeşir tahtası
def tebesir(L, t):
    board = np.array([0.16, 0.22, 0.2], np.float32)
    img = np.ones((H, W, 3), np.float32) * board
    smudge = np.clip(lowfreq(31, 120, 0.5) * 0.5 + lowfreq(32, 30, 0.3), -1, 1)
    img *= (1 + 0.12 * smudge)[..., None]
    img += np.clip(cv2.GaussianBlur(fine(33, 3), (0, 0), 25) * 8, 0, 1)[..., None] * 0.05
    grain = fine(34, 0.6)
    grain2 = cv2.resize(np.random.default_rng(35).random((H // 2, W // 2)).astype(np.float32), (W, H))
    chalk = lambda a: np.clip(a * (0.65 + 0.6 * grain) * (grain2 > 0.22), 0, 1)
    P = {'wall': None, 'floor': None}
    pastel = {'torso': (236, 150, 130), 'arm': (236, 150, 130), 'hand': (246, 214, 186), 'head': (246, 214, 186),
              'neck': (246, 214, 186), 'nose': (246, 214, 186), 'ear': (246, 214, 186), 'hair': (200, 200, 200),
              'door': (240, 200, 140), 'desk_top': (250, 226, 150), 'slip': (250, 250, 250), 'book_l': (250, 250, 240),
              'book_r': (250, 250, 240), 'page': (250, 250, 240), 'books': (236, 150, 130), 'shade': (250, 226, 150),
              'leg': (160, 190, 230), 'chair': (200, 200, 200), 'stack': (250, 250, 240)}
    yy, xx = np.mgrid[0:H, 0:W]
    for i, (r, m) in enumerate(L):
        dx = lowfreq(1300 + i, 25, 3); dy = lowfreq(1400 + i, 25, 3)
        mm = warp(m.astype(np.float32), dx, dy).astype(np.uint8)
        a = f32(mm)
        if r == 'floor':
            e = np.zeros((H, W), np.float32); e[758:764] = 1
            img = comp(img, np.array([0.92, 0.92, 0.9]), chalk(e) * 0.8); continue
        if r == 'wall': continue
        if r in ('cone', 'spill'):
            st = (((xx * 0.3 - yy) % 26) < 3).astype(np.float32) if r == 'cone' else (((xx + yy * 0.2) % 22) < 3).astype(np.float32)
            img = comp(img, np.array([0.98, 0.9, 0.6]), chalk(st * a) * 0.35); continue
        if r not in ('rules', 'slip_text', 'eye', 'gap', 'cord', 'knob', 'bulb'):
            img = comp(img, board * (1 + 0.12 * smudge)[..., None], cv2.erode(a, np.ones((7, 7), np.uint8)) * 0.92)
        if r in pastel:
            ang = (i * 37) % 180
            c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
            st = ((((xx * c + yy * s) % 11) < 4.5)).astype(np.float32)
            img = comp(img, np.array(pastel[r]) / 255, chalk(st * a) * 0.55)
        e = cv2.GaussianBlur(edges(mm, 5), (0, 0), 0.8)
        if r in ('rules', 'slip_text', 'eye', 'gap', 'cord', 'knob', 'bulb'): e = a
        img = comp(img, np.array([0.95, 0.95, 0.93]), chalk(e) * 0.95)
    # tahta yazısı köşede
    return vignette(img, 0.35)

# ---------------------------------------------------------------- 6. oyun hamuru
def hamur_t(L, t):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'hamur'))
    import hamur as HM
    P = dict(COLORS)
    P.update({'wall': (56, 74, 110), 'floor': (120, 92, 70), 'torso': (200, 84, 60), 'arm': (190, 78, 56),
              'leg': (64, 80, 120), 'door': (190, 130, 80), 'desk_top': (222, 178, 92), 'desk': (176, 130, 70),
              'books': (200, 84, 60), 'hair': (70, 52, 40), 'chair': (110, 140, 170)})
    img = np.zeros((H, W, 3), np.float32)
    for i, (r, m) in enumerate(L):
        if r in ('cone', 'spill'):
            img += np.array([1.0, 0.88, 0.6]) * (cv2.GaussianBlur(f32(m), (0, 0), 18) * (0.12 if r == 'cone' else 0.2))[..., None]
            continue
        if r in ('rules', 'slip_text', 'eye', 'gap'):
            img = comp(img, np.array(P[r]) / 255, f32(m)); continue
        bev = {'wall': 6, 'floor': 6, 'cord': 4, 'rules': 2}.get(r, 26)
        lay = HM.shade(m, P[r], bevel=bev, bump=0.6 if r in ('wall', 'floor') else 1.0, nofs=(i * 13 % 200, i * 29 % 200), spec=0.18)
        img = HM.put(img, lay, shadow=r not in ('wall', 'floor'), off=(10, 14), blur=10, k=0.45)
    return vignette(img, 0.3)

TARZ = {'duz': duz, 'noir': noir, 'kagit': kagit, 'suluboya': suluboya, 'tebesir': tebesir, 'hamur': hamur_t}

if __name__ == '__main__':
    which = sys.argv[1]; t = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
    names = list(TARZ) if which == 'hepsi' else [which]
    L = scene(t)
    for n in names:
        img = TARZ[n](L, t)
        cv2.imwrite(f'out_{n}.png', cv2.cvtColor(out(img), cv2.COLOR_RGB2BGR))
        print('ok', n, flush=True)
