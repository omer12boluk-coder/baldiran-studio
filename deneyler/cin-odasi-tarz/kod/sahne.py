# Çin Odası sahnesi: tek geometri, birçok çizim tarzı. Kredisiz, tamamen kod.
# Oda, kural kitabına bakan adam, kapının altından kayan Çince kâğıt.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'

def blank(): return np.zeros((H, W), np.uint8)
def poly(pts, m=None):
    m = blank() if m is None else m
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA); return m
def ell(cx, cy, rx, ry, ang=0, m=None):
    m = blank() if m is None else m
    cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), ang, 0, 360, 255, -1, cv2.LINE_AA); return m
def rect(x0, y0, x1, y1, m=None): return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], m)
def line(pts, th, m=None):
    m = blank() if m is None else m
    pts = [(int(x), int(y)) for x, y in pts]
    for a, b in zip(pts, pts[1:]): cv2.line(m, a, b, 255, int(th), cv2.LINE_AA)
    for p in pts: cv2.circle(m, p, int(th) // 2, 255, -1, cv2.LINE_AA)
    return m

def text_mask(txt, x, y, size, font=CJK, rot=0):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text((x, y), txt, font=ImageFont.truetype(font, size), fill=255, anchor='mm')
    a = np.array(im)
    if rot:
        M = cv2.getRotationMatrix2D((x, y), rot, 1.0); a = cv2.warpAffine(a, M, (W, H))
    return a

def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)

def scene(t=3.0):
    """Arkadan öne katmanlar: (rol, maske). t saniye: kâğıt kayar, adam başını çevirir, sayfa döner."""
    L = []
    L.append(('wall', rect(0, 0, W, 770)))
    L.append(('floor', rect(0, 760, W, H)))
    # duvarda raf ve kural kitapları
    L.append(('shelf', rect(90, 300, 520, 322)))
    bk = blank()
    x = 110
    for wdt, hh in ((34, 120), (28, 104), (40, 128), (30, 96), (36, 116), (26, 90), (42, 124), (32, 110)):
        rect(x, 300 - hh, x + wdt, 300, bk); x += wdt + 6
    L.append(('books', bk))
    # kapı
    L.append(('doorframe', rect(1450, 230, 1790, 770)))
    L.append(('door', rect(1478, 256, 1762, 752)))
    L.append(('knob', ell(1720, 520, 14, 14)))
    L.append(('gap', rect(1478, 752, 1762, 764)))
    L.append(('spill', poly([(1478, 764), (1762, 764), (1840, 900), (1330, 900)])))
    # kapının altından kayan kâğıt
    u = ease((t - 0.3) / 2.2)
    px = 1560 - 230 * u
    pts = [(px, 800), (px + 210, 790), (px + 230, 852), (px + 14, 864)]
    L.append(('slip', poly(pts)))
    L.append(('slip_text', text_mask('你懂吗？', px + 116, 826, 40, rot=3)))
    # lamba ve ışık konisi
    L.append(('cone', poly([(770, 318), (950, 318), (1290, 700), (430, 700)])))
    L.append(('cord', line([(860, 0), (860, 255)], 6)))
    L.append(('shade', poly([(800, 250), (920, 250), (968, 322), (752, 322)])))
    L.append(('bulb', ell(860, 326, 26, 16)))
    # sandalye
    ch = rect(210, 470, 244, 930)
    rect(244, 740, 480, 768, ch); rect(440, 768, 466, 930, ch)
    L.append(('chair', ch))
    # adam: bacak, gövde, kol, kafa
    L.append(('leg', line([(300, 752), (560, 770), (580, 930)], 66)))
    L.append(('shoe', ell(612, 936, 46, 20)))
    L.append(('torso', poly([(250, 760), (262, 560), (300, 520), (420, 508), (470, 560), (480, 760)])))
    look = ease((t - 2.6) / 0.7) - ease((t - 4.4) / 0.6)     # kapıya bakar, sonra kitaba döner
    hx, hy = 432 + 6 * look, 438 - 4 * look
    L.append(('neck', rect(400, 470, 448, 530)))
    L.append(('head', ell(hx, hy, 64, 74, -8 * look)))
    L.append(('nose', ell(hx + 62, hy + 10 - 6 * look, 18, 13)))
    L.append(('ear', ell(hx - 28, hy + 6, 15, 20)))
    L.append(('hair', poly([(hx - 70, hy + 10), (hx - 64, hy - 52), (hx - 20, hy - 80), (hx + 40, hy - 76), (hx + 66, hy - 38),
                            (hx + 30, hy - 44), (hx - 20, hy - 36), (hx - 40, hy - 4), (hx - 44, hy + 30)])))
    L.append(('eye', ell(hx + 34, hy - 8 - 6 * look, 7, 7)))
    # masa
    L.append(('desk_top', poly([(520, 640), (1260, 640), (1290, 668), (500, 668)])))
    dk = rect(540, 668, 570, 930); rect(1220, 668, 1250, 930, dk); rect(520, 668, 1270, 700, dk)
    L.append(('desk', dk))
    # kâğıt yığını
    st = blank()
    for k in range(6): rect(1080 + (k % 2) * 6, 600 - k * 7, 1220 + (k % 2) * 6, 606 - k * 7, st)
    L.append(('stack', st))
    # açık kural kitabı (sayfa döner)
    flip = ease((t - 4.9) / 0.6)
    L.append(('book_l', poly([(700, 640), (860, 636), (860, 574), (712, 584)])))
    L.append(('book_r', poly([(860, 636), (1020, 640), (1008, 584), (860, 574)])))
    if 0 < flip < 1:
        xm = 860 + 150 * np.cos(np.pi * flip)
        L.append(('page', poly([(860, 636), (xm, 638), (xm - 4 * np.sin(np.pi * flip), 560), (860, 574)])))
    rl = blank()
    for k in range(5):
        cv2.line(rl, (726, 596 + k * 9), (840, 592 + k * 9), 255, 3, cv2.LINE_AA)
        cv2.line(rl, (880, 592 + k * 9), (996, 596 + k * 9), 255, 3, cv2.LINE_AA)
    L.append(('rules', rl))
    # kol ve el: parmak kitaptaki kuralı izler
    fx = 760 + 160 * ((t * 0.35) % 1) if t < 2.6 else 930
    L.append(('arm', line([(420, 560), (560, 650), (fx - 40, 612)], 54)))
    L.append(('hand', ell(fx - 18, 608, 30, 20, -10)))
    return L

COLORS = {  # temel renkler: tarzlar bunları kendine göre değiştirir
    'wall': (40, 52, 78), 'floor': (64, 50, 44), 'shelf': (92, 66, 48), 'books': (150, 64, 52),
    'doorframe': (70, 50, 40), 'door': (120, 88, 62), 'knob': (222, 178, 92), 'gap': (255, 236, 180), 'spill': (255, 226, 160),
    'slip': (240, 232, 210), 'slip_text': (30, 28, 34), 'cone': (255, 226, 160), 'cord': (30, 30, 34), 'shade': (222, 178, 92),
    'bulb': (255, 246, 214), 'chair': (88, 62, 46), 'leg': (52, 58, 70), 'shoe': (34, 30, 30), 'torso': (150, 120, 84),
    'neck': (214, 164, 128), 'head': (224, 172, 134), 'nose': (214, 160, 122), 'ear': (210, 156, 120), 'hair': (54, 42, 34),
    'eye': (24, 22, 26), 'desk_top': (150, 104, 66), 'desk': (112, 76, 50), 'stack': (232, 224, 204),
    'book_l': (238, 230, 206), 'book_r': (232, 222, 196), 'page': (246, 240, 220), 'rules': (110, 96, 80),
    'arm': (140, 112, 78), 'hand': (224, 172, 134),
}
LIGHT = ('gap', 'spill', 'cone', 'bulb')
