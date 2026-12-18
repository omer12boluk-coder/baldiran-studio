# Gravür tarzı: krem kâğıt, hafif titreyen mürekkep çizgileri, tarama, tek kırmızı vurgu.
# Statik katmanlar önbelleğe alınır; çizgiler saniyede 8 kez 3 varyant arasında "kaynar".
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

W, H = 1920, 1080
INK = (28, 22, 18); PAP = (226, 214, 188); RED = (170, 30, 26); BROWN = (120, 90, 60)

def var(tn, fps=8, n=3): return int(tn * fps) % n

def _paper():
    img = Image.blend(Image.new('RGB', (W, H), PAP), Image.effect_noise((W, H), 22).convert('RGB'), 0.12)
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse([-300, -250, W + 300, H + 250], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(img, Image.blend(img, Image.new('RGB', (W, H), BROWN), 0.55), v)
    return img.convert('RGBA')
PAPBG = _paper()
def paper(): return PAPBG.copy()

def jit(rng, p, a): return (p[0] + rng.uniform(-a, a), p[1] + rng.uniform(-a, a))

def wpoly(rng, pts, seg=10, amp=1.6, closed=False):
    """Noktaları bölüp titretir (elle çizilmiş çizgi)."""
    if closed: pts = list(pts) + [pts[0]]
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / 40)) if seg is None else max(1, min(seg, int(L / 12) + 1))
        for i in range(n): out.append(jit(rng, (x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n), amp))
    out.append(jit(rng, pts[-1], amp))
    return out

def wline(d, rng, a, b, w=3, col=INK, amp=1.6):
    d.line(wpoly(rng, [a, b], seg=12, amp=amp), fill=col, width=w, joint='curve')

def wcircle(d, rng, c, r, w=3, col=INK, amp=1.8, n=64, part=1.0):
    pts = [jit(rng, (c[0] + r * math.cos(2 * math.pi * k / n - math.pi / 2), c[1] + r * math.sin(2 * math.pi * k / n - math.pi / 2)), amp)
           for k in range(int(n * part) + 1)]
    if len(pts) > 1: d.line(pts, fill=col, width=w, joint='curve')

def hatch_mask(rng, box, ang=45, gap=9, w=2, clip=None):
    """box içinde çapraz tarama maskesi (L). clip: L maske ile kesilir."""
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box; h = y1 - y0; L = (x1 - x0) + h
    for k in range(-L, L, gap):
        if ang == 45: a, b = (x0 + k, y0), (x0 + k + h, y1)
        elif ang == -45: a, b = (x0 + k, y0), (x0 + k - h, y1)
        elif ang == 0: a, b = (x0, y0 + k), (x1, y0 + k)
        else: a, b = (x0 + k, y0), (x0 + k, y1)
        d.line(wpoly(rng, [a, b], seg=8, amp=1.2), fill=255, width=w)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle(box, fill=255)
    lay = ImageChops.multiply(lay, m)
    if clip is not None: lay = ImageChops.multiply(lay, clip)
    return lay

def ink(img, mask, col=INK, alpha=1.0):
    if alpha < 1: mask = mask.point(lambda p: int(p * alpha))
    img.paste(Image.new('RGBA', (W, H), col + (255,)), (0, 0), mask)

def itext(img, s, xy, font, col=INK, anchor='mm', alpha=1.0, rot=0):
    if alpha <= 0: return
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, s, font=font, fill=255, anchor=anchor)
    if rot: m = m.rotate(rot, center=xy, resample=Image.BICUBIC)
    ink(img, m, col, alpha)

_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def overlay(img, lay, alpha=1.0, off=(0, 0)):
    if alpha <= 0: return
    if alpha < 1:
        a = lay.getchannel('A').point(lambda p: int(p * alpha)); lay = lay.copy(); lay.putalpha(a)
    img.alpha_composite(lay, off)

def wipe_up(lay, u, top, bottom):
    """Katmanı alttan yukarı açar (çizilerek beliriyor hissi)."""
    if u >= 1: return lay
    y = bottom - (bottom - top) * u
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([0, y, W, H], fill=255)
    out = lay.copy(); out.putalpha(ImageChops.multiply(lay.getchannel('A'), m)); return out
