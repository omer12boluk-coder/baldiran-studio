# Milgram kapakları, sıfırdan: kodla çizilmiş keskin şok makinesi (gerçek cihazın düzeni: 30 düğme, 15-450 volt,
# grup etiketleri, düğmelerin üstünde lamba). Basılmış düğmelerin lambası sarı yanıyor, son düğme (450 · XXX) kırmızı parlıyor.
#   python3 kapak4.py -> out/kapak4_{A,B,C}.jpg + out/kapak4_hepsi.jpg
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
KOK = os.path.dirname(os.path.abspath(__file__)); FON = os.path.join(KOK, '..', '..', 'theseus', 'fonts') + '/'
W, H = 1280, 720
def F(n, s): return ImageFont.truetype(FON + n, s)
ANT, FIR = 'Anton-Regular.ttf', 'FiraSans-Bold.ttf'
KREM = (244, 238, 226); KIR = (236, 40, 32); SARI = (255, 196, 64)

def panel(basili=29, s=2):
    """Düz panel görüntüsü (RGBA). basili: kaç düğme basılmış (lambası yanık)."""
    pw, ph = 3000 * s // 2, 760 * s // 2; k = s / 2
    im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # metal gövde: yatay fırça dokusu
    g = np.full((ph, pw, 3), (58, 62, 60), np.float32)
    g += np.random.default_rng(3).normal(0, 5, (ph, 1, 1)) + np.random.default_rng(4).normal(0, 2, (ph, pw, 1))
    g *= np.linspace(1.15, .8, ph)[:, None, None]
    im.paste(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), (0, 0))
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), int(30 * k), outline=(20, 22, 22), width=int(10 * k))
    d.text((pw / 2, 70 * k), 'ŞOK ÜRETİCİ · TİP ZLB · 15 VOLT – 450 VOLT', font=F(FIR, int(46 * k)), fill=(200, 200, 190), anchor='mm')
    x0, dx = 150 * k, (pw - 300 * k) / 29
    gruplar = [('HAFİF ŞOK', 0), ('ORTA ŞOK', 4), ('GÜÇLÜ ŞOK', 8), ('ÇOK GÜÇLÜ ŞOK', 12), ('YOĞUN ŞOK', 16),
               ('AŞIRI YOĞUN ŞOK', 20), ('TEHLİKE: AĞIR ŞOK', 24), ('XXX', 28)]
    for i in range(30):
        x = x0 + i * dx; v = 15 * (i + 1)
        d.text((x, 160 * k), str(v), font=F(FIR, int(40 * k)), fill=(225, 225, 215), anchor='mm')
        # lamba
        lr = 26 * k; yl = 250 * k
        if i < basili: lc = SARI
        elif i == 29: lc = KIR
        else: lc = (70, 30, 28)
        d.ellipse((x - lr, yl - lr, x + lr, yl + lr), fill=lc, outline=(15, 15, 15), width=int(5 * k))
        # anahtar
        bw, bh = 34 * k, 150 * k; yb = 420 * k + (30 * k if i < basili else 0)
        d.rounded_rectangle((x - bw, yb - bh / 2, x + bw, yb + bh / 2), int(10 * k), fill=(18, 18, 20) if i < 29 else (30, 8, 8),
                            outline=(100, 100, 100) if i < 29 else KIR, width=int(4 * k))
        d.rectangle((x - bw * .55, yb - bh / 2 + 12 * k, x + bw * .55, yb - bh / 2 + 22 * k), fill=(90, 90, 92))
    for ad, i0 in gruplar:
        n = 2 if ad == 'XXX' else 4; xa, xb = x0 + i0 * dx - 40 * k, x0 + (i0 + n - 1) * dx + 40 * k
        renk = KIR if i0 >= 24 else (225, 225, 215)
        d.line((xa, 560 * k, xb, 560 * k), fill=renk, width=int(5 * k))
        f = int(34 * k) if len(ad) < 14 else int(28 * k)
        d.text(((xa + xb) / 2, 620 * k), ad, font=F(FIR, f), fill=renk, anchor='mm')
    return im

def parilti(base, xy, r, renk, guc=1.0):
    gl = Image.new('RGBA', base.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    for q in range(6, 0, -1):
        a = int(40 * guc * (7 - q) / 6); gd.ellipse((xy[0] - r * q, xy[1] - r * q, xy[0] + r * q, xy[1] + r * q), fill=renk + (a,))
    return Image.alpha_composite(base, gl.filter(ImageFilter.GaussianBlur(r * 1.2)))

def perspektif(pn, kose):
    """pn'yi hedef dörtgene (sol-üst, sol-alt, sağ-alt, sağ-üst) yerleştir."""
    import numpy.linalg as la
    w, h = pn.size; src = [(0, 0), (0, h), (w, h), (w, 0)]
    A, B = [], []
    for (X, Y), (x, y) in zip(kose, src):
        A.append([X, Y, 1, 0, 0, 0, -x * X, -x * Y]); B.append(x)
        A.append([0, 0, 0, X, Y, 1, -y * X, -y * Y]); B.append(y)
    c = la.solve(np.array(A, float), np.array(B, float))
    return pn.transform((W, H), Image.PERSPECTIVE, tuple(c), Image.BICUBIC)

def zemin():
    yy, xx = np.mgrid[0:H, 0:W]
    v = np.clip(1.1 - np.hypot((xx - W * .7) / W, (yy - H * .7) / H) * 1.3, .25, 1)[..., None]
    g = np.array((16, 16, 20), np.float32) * v * 1.6 + np.random.default_rng(1).normal(0, 3, (H, W, 1))
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')

def yazi(base, xy, s, f, renk, golge=12, anchor='la'):
    sh = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 5, xy[1] + 8), s, font=f, fill=(0, 0, 0, 235), anchor=anchor)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(golge)))
    ImageDraw.Draw(base).text(xy, s, font=f, fill=renk, anchor=anchor)

def rozet(base, xy, s, f, zemin_r=KIR, renk=(255, 255, 255)):
    d = ImageDraw.Draw(base); b = d.textbbox(xy, s, font=f)
    d.rectangle((b[0] - 18, b[1] - 12, b[2] + 18, b[3] + 14), fill=zemin_r); d.text(xy, s, font=f, fill=renk)

def A():   # bütün panel, eğik perspektif; sağ alttaki son düğme kırmızı parlıyor
    im = zemin(); pn = panel()
    im.alpha_composite(perspektif(pn, [(-700, 300), (-640, 800), (1230, 690), (1180, 420)]))
    im = parilti(im, (1135, 505), 30, KIR, 1.5)
    yazi(im, (56, 40), 'BASAR', F(ANT, 150), KREM); yazi(im, (56, 190), 'MIYDIN?', F(ANT, 150), KREM)
    rozet(im, (470, 92), "3 KİŞİDEN 2'Sİ BASTI", F(ANT, 46))
    return im.convert('RGB')

def B():   # son dört düğmeye yakın plan: "TEHLİKE" ve kırmızı XXX
    im = zemin(); pn = panel(s=4)
    w, h = pn.size; kes = pn.crop((int(w * .70), int(h * .12), w, int(h * .92)))
    kes = kes.resize((int(kes.width * 740 / kes.height * .95), int(740 * .95)), Image.LANCZOS)
    pk = perspektif(kes, [(600, 70), (560, 730), (1330, 760), (1300, 30)])
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    for x in range(W): md.line((x, 0, x, H), fill=int(max(0, min(255, (x - 600) / 260 * 255))))
    a = pk.getchannel('A'); pk.putalpha(Image.fromarray((np.asarray(a, np.float32) * np.asarray(m, np.float32) / 255).astype(np.uint8)))
    im.alpha_composite(pk)
    im = parilti(im, (1180, 240), 40, KIR, 1.6)
    yazi(im, (50, 120), 'BASAR', F(ANT, 165), KREM); yazi(im, (50, 290), 'MIYDIN?', F(ANT, 165), KREM)
    yazi(im, (56, 520), '450 VOLT', F(ANT, 92), KIR, 8)
    return im.convert('RGB')

def C():   # düz, yukarıdan bakış: sıra sıra yanan sarı lambalar, sonda kırmızı; üstte tek satır soru
    im = zemin(); pn = panel()
    pn = pn.resize((int(pn.width * 1500 / pn.width), int(pn.height * 1500 / pn.width)), Image.LANCZOS)
    im.alpha_composite(perspektif(pn, [(-900, 330), (-860, 760), (1240, 720), (1260, 360)]))
    im = parilti(im, (1188, 480), 30, KIR, 1.5)
    yazi(im, (W / 2, 150), 'BASAR MIYDIN?', F(ANT, 170), KREM, anchor='mm')
    return im.convert('RGB')

if __name__ == '__main__':
    os.makedirs(os.path.join(KOK, 'out'), exist_ok=True); ims = []
    for n, fn in (('A', A), ('B', B), ('C', C)):
        im = fn(); im.save(os.path.join(KOK, 'out', f'kapak4_{n}.jpg'), quality=92); ims.append(im)
    s = Image.new('RGB', (W, H * 3 + 40), (255, 255, 255))
    for i, im in enumerate(ims): s.paste(im, (0, i * (H + 20)))
    s.resize((W // 2, s.height // 2)).save(os.path.join(KOK, 'out', 'kapak4_hepsi.jpg'), quality=88); print('ok')
