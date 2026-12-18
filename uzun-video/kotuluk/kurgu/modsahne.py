# Modern (Apple tarzı) çizim sahneleri: koyu grafit zemin, kenarı yumuşatılmış ince çizgiler, yumuşak ışık, tek kırmızı vurgu.
import math
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
BG0 = (10, 11, 14); BG1 = (30, 31, 37)
LINE = (214, 210, 200); SUB = (120, 122, 132); FILL = (26, 27, 33); FILL2 = (44, 46, 54)
RED = (232, 64, 52); CREAM = (239, 230, 212)

def _bg():
    m = Image.new('L', (W // 4, H // 4), 0); ImageDraw.Draw(m).ellipse([-60, -80, W // 4 + 60, H // 4 + 80], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(70)).resize((W, H), Image.BILINEAR)
    img = Image.composite(Image.new('RGB', (W, H), BG1), Image.new('RGB', (W, H), BG0), m)
    img = Image.blend(img, Image.effect_noise((W, H), 40).convert('RGB'), 0.025)
    return img.convert('RGBA')
BGIMG = _bg()
def bg(): return BGIMG.copy()

class SS:
    """2x çizip küçülterek kenar yumuşatma. box: (x0, y0, x1, y1) yalnız o bölge."""
    def __init__(s, box=(0, 0, W, H), k=2):
        s.x0, s.y0 = box[0], box[1]; s.k = k
        s.im = Image.new('RGBA', ((box[2] - box[0]) * k, (box[3] - box[1]) * k), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def P(s, p): return ((p[0] - s.x0) * s.k, (p[1] - s.y0) * s.k)
    def line(s, pts, col, w, caps=True):
        q = [s.P(p) for p in pts]
        if len(q) < 2: return
        s.d.line(q, fill=col, width=max(1, int(w * s.k)), joint='curve')
        if caps:
            r = w * s.k / 2
            for x, y in (q[0], q[-1]): s.d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    def circle(s, c, r, fill=None, outline=None, w=1):
        x, y = s.P(c); R = r * s.k
        s.d.ellipse([x - R, y - R, x + R, y + R], fill=fill, outline=outline, width=max(1, int(w * s.k)))
    def arc(s, c, r, a0, a1, col, w):
        x, y = s.P(c); R = r * s.k
        s.d.arc([x - R, y - R, x + R, y + R], a0, a1, fill=col, width=max(1, int(w * s.k)))
    def rrect(s, box, r, fill=None, outline=None, w=1):
        a = s.P(box[:2]); b = s.P(box[2:])
        s.d.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=r * s.k, fill=fill, outline=outline, width=max(1, int(w * s.k)) if outline else 0)
    def poly(s, pts, fill=None, outline=None, w=1):
        s.d.polygon([s.P(p) for p in pts], fill=fill, outline=outline, width=max(1, int(w * s.k)) if outline else 1)
    def out(s):
        return s.im.resize((s.im.width // s.k, s.im.height // s.k), Image.LANCZOS)
    def onto(s, img, alpha=1.0, off=(0, 0)):
        o = s.out()
        if alpha < 0.999: o.putalpha(o.getchannel('A').point(lambda p: int(p * alpha)))
        img.alpha_composite(o, (int(s.x0 + off[0]), int(s.y0 + off[1])))
        return o

def glow(img, lay, pos, r=18, k=1.0):
    """lay'in bulanık kopyasını ışıma olarak ekler."""
    g = lay.resize((max(1, lay.width // 4), max(1, lay.height // 4)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4))
    g = g.resize(lay.size, Image.BILINEAR)
    if k != 1.0: g.putalpha(g.getchannel('A').point(lambda p: min(255, int(p * k))))
    img.alpha_composite(g, (int(pos[0]), int(pos[1])))

def soft_blob(r, col):
    m = Image.new('L', (int(r * 4), int(r * 4)), 0); ImageDraw.Draw(m).ellipse([r, r, r * 3, r * 3], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(r * 0.6)); im = Image.new('RGBA', m.size, col + (0,)); im.putalpha(m); return im

def vgrad(size, c0, c1):
    w, h = size; g = Image.new('RGBA', (1, h))
    for y in range(h):
        u = y / max(1, h - 1); g.putpixel((0, y), tuple(int(a + (b - a) * u) for a, b in zip(c0, c1)) + (255,))
    return g.resize((w, h))

def shadow_of(im, r=30, a=160, off=(0, 18)):
    m = im.getchannel('A').resize((im.width // 4, im.height // 4)).filter(ImageFilter.GaussianBlur(r / 4)).resize(im.size)
    s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(m.point(lambda p: int(p * a / 255))); return s, off
