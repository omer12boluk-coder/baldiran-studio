# Hamur (claymation) tarzı deneme: Turing'in taklit oyunu sahnesi. Tamamen kod, kredisiz.
# Her nesne bir maske -> kubbe yükseklik haritası -> ışık + parmak izi dokusu -> gölge.
# Kullanım: python3 hamur.py onizle <kare> out.png   |   python3 hamur.py video out.mp4
import sys, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

S = float(__import__('os').environ.get('OLCEK', '1'))
BUMPK = float(__import__('os').environ.get('BUMPK', '1'))
W, H = int(1920 * S), int(1080 * S)
FPS_ANIM = 12            # stop-motion: 12 poz/sn, her poz 2 kare
DUR = 9.0
NFR = int(DUR * FPS_ANIM)
rng0 = np.random.default_rng(7)
L = np.array([-0.45, -0.65, 0.62]); L /= np.linalg.norm(L)
HV = L + np.array([0, 0, 1.0]); HV /= np.linalg.norm(HV)
MONO = '/usr/share/fonts/truetype/freefont/FreeMono.ttf'
MONOB = '/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf'
ANTON = '/home/claude/baldiran-studio/uzun-video/theseus/fonts/Anton-Regular.ttf'

def P(x): return int(round(x * S))

# --- dokular -----------------------------------------------------------
def lumps(seed, scale, n=1):
    r = np.random.default_rng(seed)
    z = r.standard_normal((H + 64, W + 64)).astype(np.float32)
    z = cv2.GaussianBlur(z, (0, 0), scale * S)
    return z / (z.std() + 1e-6)

def thumbprints(seed, count):
    # parmak izi: küçük eş merkezli halkalar, gauss ile sönen
    r = np.random.default_rng(seed)
    f = np.zeros((H + 64, W + 64), np.float32)
    yy, xx = np.mgrid[-60:61, -60:61].astype(np.float32) * 1.0
    for _ in range(count):
        rad = r.uniform(25, 55)
        sx, sy = r.uniform(0.7, 1.3), r.uniform(0.7, 1.3)
        rr = np.sqrt((xx * sx) ** 2 + (yy * sy) ** 2)
        patch = np.sin(rr * r.uniform(0.9, 1.3)) * np.exp(-(rr / rad) ** 2)
        patch = cv2.resize(patch, None, fx=S, fy=S) if S != 1 else patch
        ph, pw = patch.shape
        x = r.integers(0, W + 64 - pw); y = r.integers(0, H + 64 - ph)
        f[y:y + ph, x:x + pw] += patch
    return f

NOISE_L = lumps(1, 14)
NOISE_F = lumps(2, 2.2)
NOISE_T = thumbprints(3, 260)

def noise_at(dx, dy):
    dx, dy = int(dx) % 60, int(dy) % 60
    return (NOISE_L[dy:dy + H, dx:dx + W] * 1.6 + NOISE_F[dy:dy + H, dx:dx + W] * 0.35
            + NOISE_T[dy:dy + H, dx:dx + W] * 0.45)

# --- şekiller ------------------------------------------------------------
def canvas(): return np.zeros((H, W), np.uint8)

def m_rrect(x0, y0, x1, y1, rad, m=None):
    m = canvas() if m is None else m
    x0, y0, x1, y1, rad = P(x0), P(y0), P(x1), P(y1), P(rad)
    cv2.rectangle(m, (x0 + rad, y0), (x1 - rad, y1), 255, -1, cv2.LINE_AA)
    cv2.rectangle(m, (x0, y0 + rad), (x1, y1 - rad), 255, -1, cv2.LINE_AA)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad), (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        cv2.circle(m, (cx, cy), rad, 255, -1, cv2.LINE_AA)
    return m

def m_ell(cx, cy, rx, ry, ang=0, m=None):
    m = canvas() if m is None else m
    cv2.ellipse(m, (P(cx), P(cy)), (max(1, P(rx)), max(1, P(ry))), ang, 0, 360, 255, -1, cv2.LINE_AA)
    return m

def m_poly(pts, m=None):
    m = canvas() if m is None else m
    cv2.fillPoly(m, [np.array([[P(x), P(y)] for x, y in pts], np.int32)], 255, cv2.LINE_AA)
    return m

def m_line(pts, th, m=None):
    m = canvas() if m is None else m
    pts = [(P(x), P(y)) for x, y in pts]
    for a, b in zip(pts, pts[1:]): cv2.line(m, a, b, 255, max(1, P(th)), cv2.LINE_AA)
    for p in pts: cv2.circle(m, p, max(1, P(th) // 2), 255, -1, cv2.LINE_AA)
    return m

def m_text(txt, x, y, size, font=ANTON, anchor='mm'):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text((P(x), P(y)), txt, font=ImageFont.truetype(font, P(size)), fill=255, anchor=anchor)
    return np.array(im)

def wobble(m, dx, dy, ang=0, sc=1.0, c=None):
    if not (dx or dy or ang or sc != 1): return m
    c = c or (W / 2, H / 2)
    M = cv2.getRotationMatrix2D((P(c[0]), P(c[1])), ang, sc); M[0, 2] += dx * S; M[1, 2] += dy * S
    return cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)

# --- ışık ----------------------------------------------------------------
def shade(mask, color, bevel=40, bump=1.0, nofs=(0, 0), spec=0.22, engrave=None, height=1.0):
    a = mask.astype(np.float32) / 255
    d = cv2.distanceTransform((mask > 127).astype(np.uint8), cv2.DIST_L2, 5)
    r = max(2.0, bevel * S)
    t = np.clip(d / r, 0, 1)
    h = r * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * height
    h = cv2.GaussianBlur(h, (0, 0), 1.2 * S + 0.3)
    h = h + noise_at(*nofs) * bump * 0.9 * S * BUMPK
    if engrave is not None:
        e = cv2.GaussianBlur(engrave.astype(np.float32) / 255, (0, 0), 1.6 * S)
        h = h - e * 16 * S
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(n @ L, 0, 1)
    sp = np.clip(n @ HV, 0, 1) ** 28 * spec
    col = np.array(color, np.float32) / 255
    rgb = col[None, None, :] * (0.38 + 0.78 * diff[..., None]) + sp[..., None]
    # kenarlarda hafif koyuluk (kil kenarı aşağı kıvrılır)
    rgb *= (0.82 + 0.18 * np.sqrt(t))[..., None]
    if engrave is not None: rgb *= (1 - 0.55 * e)[..., None]
    return rgb, a

def drop_shadow(img, mask, off=(14, 18), blur=14, k=0.5):
    a = mask.astype(np.float32) / 255
    M = np.float32([[1, 0, off[0] * S], [0, 1, off[1] * S]])
    s = cv2.warpAffine(a, M, (W, H))
    s = cv2.GaussianBlur(s, (0, 0), blur * S)
    return img * (1 - k * s)[..., None]

def put(img, layer, shadow=True, off=(14, 18), blur=14, k=0.5):
    rgb, a = layer
    if shadow: img = drop_shadow(img, (a * 255).astype(np.uint8), off, blur, k)
    return img * (1 - a[..., None]) + rgb * a[..., None]

# --- sahne ---------------------------------------------------------------
NAVYC = (58, 70, 98); CREAM = (226, 213, 188); GOLD = (214, 170, 86); WOOD = (128, 84, 52)
SKIN = (222, 170, 132); HAIR = (70, 52, 40); SUIT = (92, 96, 84); GREY = (96, 100, 104); DARK = (40, 40, 44)

Q = 'SORU: Forth Köprüsü üzerine\nbir şiir yazar mısın?'
A = 'CEVAP: Bu sefer beni sayma.\nHiç şiir yazamadım.'

def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)

def frame(i):
    r = np.random.default_rng(1000 + i)
    j = lambda k=1.0: r.uniform(-1, 1) * k           # stop-motion titremesi
    t = i / FPS_ANIM
    img = np.zeros((H, W, 3), np.float32)
    # duvar (tek büyük kil levha, ince bump)
    img = put(img, shade(np.full((H, W), 255, np.uint8), NAVYC, bevel=4, bump=0.55, nofs=(3, 5)), shadow=False)
    # kapılar A ve B
    for k, (x0, lab) in enumerate(((1180, 'A'), (1520, 'B'))):
        fr = m_rrect(x0 - 18, 170, x0 + 258, 790, 22)
        img = put(img, shade(fr, (48, 36, 30), bevel=16, bump=0.8, nofs=(11 + k, 7)), off=(10, 12), blur=10, k=0.45)
        door = m_rrect(x0, 190, x0 + 240, 790, 14)
        door = wobble(door, j(0.6), j(0.6))
        img = put(img, shade(door, CREAM, bevel=26, bump=1.0, nofs=(21 + k * 9, 4)), off=(6, 8), blur=8, k=0.35)
        pl = m_ell(x0 + 120, 330, 58, 58)
        eng = m_text(lab, x0 + 120, 334, 78)
        img = put(img, shade(pl, GOLD, bevel=22, bump=0.7, nofs=(30 + k * 5, 9), spec=0.35, engrave=eng), off=(6, 8), blur=7, k=0.4)
        kn = m_ell(x0 + 205, 520, 16, 16)
        img = put(img, shade(kn, GOLD, bevel=14, bump=0.3, nofs=(40, 2), spec=0.5), off=(4, 5), blur=4, k=0.4)
    # kapılardan gelen kablolar: masadaki makineye
    cab = m_line([(1300, 790), (1260, 860), (1000, 880), (900, 800)], 16)
    cab = m_line([(1640, 790), (1600, 900), (1050, 910), (940, 810)], 16, cab)
    img = put(img, shade(cab, DARK, bevel=8, bump=0.4, nofs=(13, 17)), off=(6, 8), blur=6, k=0.4)
    # masa
    desk = m_poly([(-40, 820), (1960, 820), (1960, 1120), (-40, 1120)])
    img = put(img, shade(desk, WOOD, bevel=30, bump=1.2, nofs=(17, 23)), off=(0, -6), blur=18, k=0.35)
    # kâğıt (makineden yukarı çıkar): soru 0.5-3 sn, cevap 5-8 sn
    nq = int(len(Q) * ease((t - 0.4) / 2.6) ** 0.8) if t > 0.4 else 0
    na = int(len(A) * ease((t - 5.0) / 2.6) ** 0.8) if t > 5.0 else 0
    lines = Q[:nq] + ('\n\n' + A[:na] if na else '')
    nl = lines.count('\n') + 1 if lines else 0
    top = 640 - 40 - nl * 34
    paper = m_rrect(540, top, 940, 660, 6)
    paper = wobble(paper, j(0.4), 0)
    prgb, pa = shade(paper, (238, 232, 214), bevel=10, bump=0.02, nofs=(5, 31), spec=0.05)
    tim = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(tim)
    fnt = ImageFont.truetype(MONOB, P(20))
    y = top + 20
    for ln in lines.split('\n'):
        dr.text((P(556), P(y)), ln, font=fnt, fill=255); y += 34
    ink = np.array(tim).astype(np.float32) / 255
    ink = cv2.GaussianBlur(ink, (0, 0), 0.5 * S + 0.2)
    prgb = prgb * (1 - 0.85 * ink[..., None]) + np.array([30, 28, 34])[None, None, :] / 255 * 0.85 * ink[..., None]
    img = put(img, (prgb, pa), off=(8, 6), blur=8, k=0.3)
    # makine (teleprinter)
    body = m_rrect(500, 640, 960, 850, 46)
    body = wobble(body, j(0.5), j(0.5))
    img = put(img, shade(body, GREY, bevel=44, bump=1.0, nofs=(7, 43), spec=0.3), off=(16, 14), blur=16, k=0.5)
    slot = m_rrect(560, 650, 900, 672, 8)
    img = put(img, shade(slot, (30, 30, 34), bevel=6, bump=0.2, nofs=(9, 3)), shadow=False)
    keys = canvas()
    for row in range(3):
        for c in range(9 - row):
            m_ell(560 + row * 22 + c * 42, 720 + row * 38, 15, 12, m=keys)
    typing = (0.4 < t < 3.0)
    keys = wobble(keys, j(0.5), j(0.5) + (2 if typing and (i % 2) else 0))
    img = put(img, shade(keys, CREAM, bevel=12, bump=0.5, nofs=(19, 29), spec=0.4), off=(4, 6), blur=4, k=0.45)
    # hakem: gövde, kafa, saç, burun, göz, kol
    look = 0.0
    if 3.2 < t < 4.2: look = ease((t - 3.2) / 0.6)          # kapılara dönüp bakar
    elif 4.2 <= t < 5.0: look = 1 - ease((t - 4.2) / 0.6)
    if t > 7.8: look = ease((t - 7.8) / 0.6) * 0.6
    tilt = -6 * look
    torso = m_poly([(120, 1100), (150, 640), (250, 560), (370, 570), (450, 660), (470, 1100)])
    torso = wobble(torso, j(0.6), j(0.6))
    img = put(img, shade(torso, SUIT, bevel=60, bump=1.3, nofs=(23, 37), spec=0.15), off=(14, 10), blur=18, k=0.45)
    coll = m_poly([(250, 560), (320, 650), (370, 570)])
    img = put(img, shade(coll, (226, 222, 210), bevel=16, bump=0.6, nofs=(33, 11)), off=(5, 6), blur=5, k=0.4)
    hc = (310, 430)
    head = m_ell(310, 430, 112, 124)
    nose = m_ell(418, 452, 34, 26, 15)
    ear = m_ell(262, 438, 26, 34)
    hair = m_poly([(200, 420), (205, 345), (260, 305), (340, 300), (405, 330), (420, 370), (360, 350), (290, 360), (250, 400), (240, 450)])
    bob = (2 if typing and (i % 4 < 2) else 0)
    hw = lambda m: wobble(m, j(0.7), j(0.7) + bob, tilt, 1.0, hc)
    img = put(img, shade(hw(head), SKIN, bevel=70, bump=1.2, nofs=(41, 13), spec=0.2), off=(12, 12), blur=14, k=0.45)
    img = put(img, shade(hw(ear), SKIN, bevel=18, bump=0.8, nofs=(43, 19)), off=(5, 5), blur=5, k=0.35)
    img = put(img, shade(hw(nose), SKIN, bevel=22, bump=0.6, nofs=(47, 23), spec=0.3), off=(8, 6), blur=6, k=0.45)
    img = put(img, shade(hw(hair), HAIR, bevel=30, bump=2.2, nofs=(51, 29), spec=0.12), off=(6, 8), blur=8, k=0.45)
    blink = (int(t * FPS_ANIM) in (30, 31, 70))
    eye = m_ell(372, 408, 22, 3 if blink else 22)
    img = put(img, shade(hw(eye), (240, 238, 232), bevel=12, bump=0.2, nofs=(3, 53), spec=0.6), off=(3, 4), blur=3, k=0.4)
    if not blink:
        px = 378 + 6 * look; py = 405 - 10 * look
        pup = m_ell(px, py, 10, 10)
        img = put(img, shade(hw(pup), (20, 20, 24), bevel=8, bump=0.1, nofs=(7, 57), spec=0.9), shadow=False)
    brow = m_line([(352, 376), (395, 372)], 9)
    img = put(img, shade(hw(brow), HAIR, bevel=5, bump=0.5, nofs=(59, 3)), off=(3, 3), blur=3, k=0.3)
    # kol: omuzdan tuşlara; yazarken el iner kalkar
    hy = 712 + (8 if typing and (i % 2) else 0)
    arm = m_line([(330, 640), (420, 760), (590, hy)], 70)
    arm = wobble(arm, j(0.6), j(0.6))
    img = put(img, shade(arm, SUIT, bevel=34, bump=1.2, nofs=(61, 41)), off=(12, 10), blur=12, k=0.45)
    hand = m_ell(610, hy, 42, 30, -10)
    img = put(img, shade(wobble(hand, j(0.6), j(0.6)), SKIN, bevel=26, bump=1.0, nofs=(13, 61), spec=0.2), off=(8, 8), blur=8, k=0.45)
    # sıcak ışık + vinyet + hafif film tanesi
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.38 * (((xx - W * 0.45) / W) ** 2 * 2.2 + ((yy - H * 0.45) / H) ** 2 * 2.0)
    img = img * vig[..., None] * np.array([1.06, 1.0, 0.9])[None, None, :]
    img += r.normal(0, 0.012, (H, W, 1)).astype(np.float32)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'onizle':
        Image.fromarray(frame(int(sys.argv[2]))).save(sys.argv[3])
    elif cmd == 'video':
        out = sys.argv[2]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-',
                              '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(NFR):
            f = frame(i).tobytes()
            p.stdin.write(f); p.stdin.write(f)   # her poz iki kare (stop-motion)
        p.stdin.close(); p.wait()
