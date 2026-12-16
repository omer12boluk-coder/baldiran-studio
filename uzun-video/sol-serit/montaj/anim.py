# Sol şerit: kuşbakışı animasyon sahneleri (yol ve yürüyen merdiven). Kodla çizilir, kredisiz.
# Şekiller cairo ile (kenar yumuşatmalı), yazılar PIL ile (kanal fontları). Renkler kanalın: lacivert, altın, krem.
# Her sahne: fonksiyon(t, dur, ev) -> PIL RGB 1920x1080. ev: çapa adı -> sahnenin başına göre saniye (plan.py çözer).
import math, os, sys, random
import cairo
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus'))
from r2 import F, ANT, CAR, CARI, FIR, FIRR, ease, eout, paper_tag, cached, paste_pop

W, H = 1920, 1080
NAVY = (14, 18, 32); GOLD = (222, 178, 92); CREAM = (239, 230, 212); RED = (190, 58, 46); INK = (40, 30, 24)
ZEMIN = (17, 22, 37); ASFALT = (40, 46, 63); GRI = (150, 158, 176)

def c01(rgb, a=1.0): return (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)

def yeni():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_rgba(*c01(ZEMIN)); c.paint(); return s, c

def pil(s):
    s.flush()
    return Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).convert('RGB')

def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def glow(c, x, y, r, rgb, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *c01(rgb, a)); g.add_color_stop_rgba(1, *c01(rgb, 0))
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def yazi(im, text, x, y, size=40, renk=CREAM, font=ANT, anchor='mm', golge=True):
    d = ImageDraw.Draw(im); f = F(font, size)
    if golge: d.text((x + 3, y + 4), text, font=f, fill=(0, 0, 0), anchor=anchor)
    d.text((x, y), text, font=f, fill=renk, anchor=anchor)

def smooth(a, b, t, t0, d):
    return a + (b - a) * ease((t - t0) / d) if d > 0 else (b if t >= t0 else a)

# ============================== YOL MOTORU ==============================
# Dünya birimi metre. x yolun akış yönü (ekranda sağa), şerit 0 = sol (ekranda üst), 1 = orta, 2 = sağ, 3 = çıkış rampası.
SERIT = 3.7; ARAC_L = 4.6; ARAC_G = 2.0

class Arac:
    def __init__(s, x, serit, v, vdes, renk=GRI, uzun=ARAC_L, ad=None):
        s.x = x; s.s = serit; s.s0 = serit; s.s1 = serit; s.ts = 0; s.tsd = 1; s.v = v; s.vdes = vdes; s.renk = renk; s.L = uzun; s.ad = ad
        s.olay = []        # (zaman, fonksiyon(arac, yol, t)) bir kere çalışır
        s.dalga = 1.0      # hayalet dalgasından etkilenme katsayısı
        s.sel = []         # selektör aralıkları (t0, t1)
        s.sinyal = []      # sinyal aralıkları (t0, t1, yön)
        s.iz = None
        s.th = 1.1        # takip süresi (sn); makas atan/yapışan sürücü daha az
    def serit_degis(s, t, yeni, d=1.6): s.s0 = s.lane(t); s.s1 = yeni; s.ts = t; s.tsd = d
    def lane(s, t): return s.s0 + (s.s1 - s.s0) * ease((t - s.ts) / s.tsd) if t < s.ts + s.tsd else s.s1

def rampa_y(x, x0):
    """Çıkış rampasının sapması (metre): x0'dan sonra yumuşakça aşağı kıvrılır."""
    u = max(0.0, x - x0); return 0.0 if u <= 0 else min(u * u / 260.0, 40.0)

def serit_y(lane, x, rampa_x0=None):
    if lane <= 2: return (lane - 1) * SERIT
    # 2 ile 3 arası: rampaya geçiş
    y2 = SERIT; y3 = SERIT * 2 + (rampa_y(x, rampa_x0) if rampa_x0 is not None else 0)
    return y2 + (y3 - y2) * (lane - 2)

class Yol:
    def __init__(s, araclar, T, dt=1 / 48, dalga=None, rampa_x0=None):
        s.A = araclar; s.T = T; s.dt = dt; s.dalga = dalga; s.rampa_x0 = rampa_x0
        s.sim()

    def dalga_cap(s, a, t, x):
        d = s.dalga
        if d is None or t < d['t0']: return 1e9
        A = min(d['vmax'], d['A0'] * math.exp(max(0.0, t - d.get('tb', d['t0'])) / d['tau']))
        Xw = d['x0'] + d['c'] * (t - d['t0'])
        Wd = 25 + 1.6 * A
        u = (x - Xw) / Wd            # -1..0 bölge içinde
        if u > 0.15 or u < -1.15: return 1e9
        # düzlüklü tümsek
        p = ease((u + 1.15) / 0.3) * ease((0.15 - u) / 0.3)
        return max(0.0, a.vdes - A * a.dalga * p)

    def sim(s):
        n = int(s.T / s.dt) + 2; N = len(s.A)
        s.X = np.zeros((n, N)); s.Y = np.zeros((n, N)); s.V = np.zeros((n, N)); s.B = np.zeros((n, N))
        for k in range(n):
            t = k * s.dt
            for a in s.A:
                for ol in list(a.olay):
                    if t >= ol[0]: a.olay.remove(ol); ol[1](a, s, t)
            # her araç için önündeki
            lanes = [a.lane(t) for a in s.A]
            sira = sorted(range(N), key=lambda j: s.A[j].x)
            for pos, i in enumerate(sira):
                a = s.A[i]; hedef = a.s1; li = lanes[i]
                lider = None; g = 1e9
                for j in sira[pos + 1:]:
                    lj = lanes[j]
                    if abs(lj - hedef) < 0.6 or abs(lj - li) < 0.6:
                        b = s.A[j]; g = b.x - a.x - (a.L + b.L) / 2; lider = b; break
                vt = a.vdes
                if lider is not None:
                    gd = 3 + a.th * a.v
                    vt = min(vt, max(0.0, lider.v + (g - gd) / 1.3))
                    if g < 1.5: vt = 0.0
                vt = min(vt, s.dalga_cap(a, t, a.x))
                acc = max(-8.5, min(2.6, (vt - a.v) / 0.7))
                a.v = max(0.0, a.v + acc * s.dt)
                a.acc = acc
            for i, a in enumerate(s.A):
                a.x += a.v * s.dt
                s.X[k, i] = a.x; s.Y[k, i] = serit_y(a.lane(t), a.x, s.rampa_x0); s.V[k, i] = a.v
                fren = max(0.0, min(1.0, (-a.acc - 0.6) / 3.0)) if a.acc < -0.6 else 0.0
                if a.v < 0.6 and a.vdes > 3: fren = 1.0
                s.B[k, i] = fren
        # fren ışığını yumuşat (göz kırpması gibi titremesin)
        for k in range(1, n): s.B[k] = np.maximum(s.B[k], s.B[k - 1] - s.dt / 0.35)

    def k(s, t): return max(0, min(len(s.X) - 1, int(round(t / s.dt))))
    def ara(s, ad):
        for i, a in enumerate(s.A):
            if a.ad == ad: return i
    def poz(s, ad, t):
        i = s.ara(ad); k = s.k(t); return s.X[k, i], s.Y[k, i], s.V[k, i]

def cam_ekran(cam, x, y):
    cx, cy, z = cam; return W / 2 + (x - cx) * z, H / 2 + (y - cy) * z

def ciz_yol(c, cam, rampa_x0=None, rampa_vurgu=0.0):
    cx, cy, z = cam
    xmin = cx - W / 2 / z - 20; xmax = cx + W / 2 / z + 20
    # banket
    top = cam_ekran(cam, 0, -1.5 * SERIT - 0.9)[1]; bot = cam_ekran(cam, 0, 1.5 * SERIT + 0.9)[1]
    c.set_source_rgba(*c01((24, 30, 47))); c.rectangle(0, top - 14 * z / 20, W, bot - top + 28 * z / 20); c.fill()
    # bariyer ve ağaçlar (dünyaya bağlı: kamera kayınca akar)
    c.set_source_rgba(*c01((70, 76, 96))); c.set_line_width(max(2, .25 * z))
    for yb in (-1.5 * SERIT - 2.6,):
        sy = cam_ekran(cam, 0, yb)[1]; c.move_to(0, sy); c.line_to(W, sy)
    c.stroke()
    x = math.floor(xmin / 9) * 9
    while x < xmax:
        h = (int(x / 9) * 2654435761) % 1000 / 1000.0
        for yy, sgn in ((-1.5 * SERIT - 7 - h * 14, -1), (1.5 * SERIT + 8 + ((h * 7) % 1) * 16, 1)):
            if rampa_x0 is not None and sgn > 0 and x > rampa_x0 - 120: continue
            if h < .55:
                px, py = cam_ekran(cam, x + h * 6, yy); r = (2.2 + 2.4 * ((h * 13) % 1)) * z
                c.set_source_rgba(0, 0, 0, .35); c.arc(px + .5 * z, py + .7 * z, r, 0, 2 * math.pi); c.fill()
                c.set_source_rgba(*c01((26, 46, 44))); c.arc(px, py, r, 0, 2 * math.pi); c.fill()
                c.set_source_rgba(*c01((36, 62, 56))); c.arc(px - r * .25, py - r * .25, r * .6, 0, 2 * math.pi); c.fill()
        x += 9
    # rampa
    if rampa_x0 is not None and xmax > rampa_x0 - 60:
        pts_u = []; pts_l = []
        x = max(xmin, rampa_x0 - 80)
        while x <= xmax:
            yc = SERIT * 2 + rampa_y(x, rampa_x0)
            # rampa şeridi başta ana yola yapışık açılır
            acik = min(1.0, max(0.0, (x - (rampa_x0 - 80)) / 80))
            yu = SERIT * 1.5 + (yc - SERIT / 2 - SERIT * 1.5) * 1.0
            yl = SERIT * 1.5 + (yc + SERIT / 2 - SERIT * 1.5) * acik
            pts_u.append(cam_ekran(cam, x, max(SERIT * 1.5, yu))); pts_l.append(cam_ekran(cam, x, max(SERIT * 1.5, yl)))
            x += 3
        if len(pts_u) > 1:
            c.set_source_rgba(*c01(ASFALT)); c.move_to(*pts_u[0])
            for p in pts_u[1:]: c.line_to(*p)
            for p in reversed(pts_l): c.line_to(*p)
            c.close_path(); c.fill()
            if rampa_vurgu > 0:
                c.set_source_rgba(*c01(GOLD, 0.35 * rampa_vurgu)); c.move_to(*pts_u[0])
                for p in pts_u[1:]: c.line_to(*p)
                for p in reversed(pts_l): c.line_to(*p)
                c.close_path(); c.fill()
            c.set_source_rgba(*c01(CREAM, 0.85)); c.set_line_width(max(2, 0.18 * z))
            c.move_to(*pts_l[0])
            for p in pts_l[1:]: c.line_to(*p)
            c.stroke()
    # asfalt
    y0 = cam_ekran(cam, 0, -1.5 * SERIT)[1]; y1 = cam_ekran(cam, 0, 1.5 * SERIT)[1]
    c.set_source_rgba(*c01(ASFALT)); c.rectangle(0, y0, W, y1 - y0); c.fill()
    # kenar çizgileri
    c.set_source_rgba(*c01(CREAM, 0.85)); c.set_line_width(max(2, 0.18 * z))
    c.move_to(0, y0 + 0.35 * z); c.line_to(W, y0 + 0.35 * z); c.stroke()
    if rampa_x0 is None:
        c.move_to(0, y1 - 0.35 * z); c.line_to(W, y1 - 0.35 * z); c.stroke()
    else:
        xa = cam_ekran(cam, rampa_x0 - 80, 0)[0]
        c.move_to(0, y1 - 0.35 * z); c.line_to(max(0, xa), y1 - 0.35 * z); c.stroke()
        # rampa ayrımı: kesik çizgi
        xr = rampa_x0 - 80
        while xr < xmax:
            a_ = cam_ekran(cam, xr, 1.5 * SERIT - 0.35); b_ = cam_ekran(cam, xr + 2, 1.5 * SERIT - 0.35)
            c.move_to(*a_); c.line_to(*b_); xr += 5
        c.stroke()
    # şerit kesikleri: 3 m çizgi, 9 m boşluk
    c.set_source_rgba(*c01(CREAM, 0.7)); c.set_line_width(max(2, 0.15 * z))
    for yl in (-0.5 * SERIT, 0.5 * SERIT):
        sy = cam_ekran(cam, 0, yl)[1]
        x = math.floor(xmin / 12) * 12
        while x < xmax:
            a_ = cam_ekran(cam, x, yl)[0]; b_ = cam_ekran(cam, x + 3, yl)[0]
            c.move_to(a_, sy); c.line_to(b_, sy); x += 12
        c.stroke()

def ciz_arac(c, cam, x, y, yon, renk, L=ARAC_L, fren=0.0, sel=0.0, sinyal=0, vurgu=0.0, alfa=1.0):
    cx, cy, z = cam; sx, sy = cam_ekran(cam, x, y)
    if sx < -200 or sx > W + 200: return
    l = L * z; g = ARAC_G * z
    c.save(); c.translate(sx, sy); c.rotate(yon)
    if sel > 0:   # selektör: ön farlardan ışık konisi
        gr = cairo.LinearGradient(l / 2, 0, l / 2 + 9 * z, 0); gr.add_color_stop_rgba(0, 1, .97, .82, .55 * sel); gr.add_color_stop_rgba(1, 1, .97, .82, 0)
        c.set_source(gr); c.move_to(l / 2, -g / 2); c.line_to(l / 2 + 9 * z, -g * 1.4); c.line_to(l / 2 + 9 * z, g * 1.4); c.line_to(l / 2, g / 2); c.close_path(); c.fill()
        glow(c, l / 2, -g * .32, g * .9, (255, 246, 210), .9 * sel); glow(c, l / 2, g * .32, g * .9, (255, 246, 210), .9 * sel)
    # gölge
    c.set_source_rgba(0, 0, 0, .35 * alfa); rrect(c, -l / 2 + .25 * z, -g / 2 + .35 * z, l, g, .5 * z); c.fill()
    if vurgu > 0:
        c.set_source_rgba(*c01(GOLD, .5 * vurgu)); rrect(c, -l / 2 - .5 * z, -g / 2 - .5 * z, l + z, g + z, .8 * z); c.fill()
    c.set_source_rgba(*c01(renk, alfa)); rrect(c, -l / 2, -g / 2, l, g, .5 * z); c.fill()
    # cam ve tavan
    c.set_source_rgba(.07, .09, .14, .85 * alfa); rrect(c, l * .08, -g * .38, l * .16, g * .76, .2 * z); c.fill()
    rrect(c, -l * .36, -g * .36, l * .11, g * .72, .2 * z); c.fill()
    c.set_source_rgba(1, 1, 1, .10 * alfa); rrect(c, -l * .24, -g * .36, l * .31, g * .72, .25 * z); c.fill()
    # stop lambaları
    rk = (255, 45, 30) if fren > 0.05 else (110, 25, 22)
    c.set_source_rgba(*c01(rk, alfa)); c.rectangle(-l / 2, -g * .44, .18 * z, g * .22); c.fill(); c.rectangle(-l / 2, g * .22, .18 * z, g * .22); c.fill()
    if fren > 0.05:
        glow(c, -l / 2, -g * .33, g * (.5 + 1.0 * fren), (255, 40, 25), .85 * fren); glow(c, -l / 2, g * .33, g * (.5 + 1.0 * fren), (255, 40, 25), .85 * fren)
    if sinyal:
        yy = -g * .45 if sinyal < 0 else g * .45
        glow(c, l / 2 - .2 * z, yy, g * .7, (255, 170, 40), .95); glow(c, -l / 2 + .2 * z, yy, g * .7, (255, 170, 40), .95)
    c.restore()

def ciz_araclar(c, yol, t, cam, ozel=None):
    k = yol.k(t); k0 = max(0, k - 2)
    for i, a in enumerate(yol.A):
        x = yol.X[k, i]; y = yol.Y[k, i]
        dx = yol.X[k, i] - yol.X[k0, i]; dy = yol.Y[k, i] - yol.Y[k0, i]
        yon = math.atan2(dy, dx) if dx > 0.05 else 0.0
        sel = 0.0
        for (a0, a1) in a.sel:
            if a0 <= t <= a1: sel = 1.0 if int((t - a0) / 0.22) % 2 == 0 else 0.0
        sin = 0
        for (a0, a1, yn) in a.sinyal:
            if a0 <= t <= a1 and int((t - a0) / 0.35) % 2 == 0: sin = yn
        o = (ozel or {}).get(a.ad, {})
        ciz_arac(c, cam, x, y, yon, o.get('renk', a.renk), a.L, yol.B[k, i], sel, sin, o.get('vurgu', 0.0), o.get('alfa', 1.0))

def hiz_tabelasi(im, x, y, n, r=46):
    d = ImageDraw.Draw(im)
    d.ellipse((x - r - 3, y - r + 2, x + r + 3, y + r + 6), fill=(0, 0, 0))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(245, 242, 235)); d.ellipse((x - r, y - r, x + r, y + r), outline=(200, 30, 30), width=int(r * .2))
    d.text((x, y + 2), str(n), font=F(ANT, int(r * 0.95)), fill=(20, 20, 20), anchor='mm')

def serit_etiketleri(im, cam, alfa=1.0, x=110, neler=('SOL', 'ORTA', 'SAĞ')):
    if alfa <= 0: return
    for i, ad in enumerate(neler):
        sy = cam_ekran(cam, 0, (i - 1) * SERIT)[1]
        lay = Image.new('RGBA', (300, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.text((150, 40), ad, font=F(ANT, 44), fill=GOLD + (int(255 * alfa),), anchor='mm')
        im.paste(lay, (int(x - 150), int(sy - 40)), lay)

# ============================== MERDİVEN MOTORU ==============================
# Kuşbakışı yürüyen merdiven: ekranda aşağıdan yukarı akar. Sol şerit ekranda solda (yolcunun solu).
MX = 960; MS = 170          # merdiven ortası, şerit genişliği (px)
MY0 = 90; MY1 = 800        # üst ve alt plaka
XL = MX - MS / 2; XR = MX + MS / 2

def ciz_merdiven(c, t, ve, tabela=True, normal=True, ox=0):
    # zemin
    c.set_source_rgba(*c01((22, 27, 44))); c.rectangle(0, 0, W, H); c.fill()
    # üst ve alt sahanlık (fayans)
    for (y0, y1) in ((0, MY0), (MY1, H)):
        c.set_source_rgba(*c01((30, 36, 56))); c.rectangle(0, y0, W, y1 - y0); c.fill()
        c.set_source_rgba(1, 1, 1, .035); c.set_line_width(2)
        for gx in range(0, W, 90): c.move_to(gx, y0); c.line_to(gx, y1)
        for gy in range(y0, y1, 90): c.move_to(0, gy); c.line_to(W, gy)
        c.stroke()
    if normal:   # solda aşağı inen yürüyen merdiven (istasyon havası)
        _bant(c, MX - 2 * MS - 150 + ox, -t, ve, insanli=True)
    x0 = MX - MS + ox; x1 = MX + MS + ox
    # korkuluklar
    for xx in (x0 - 34, x1 + 6):
        c.set_source_rgba(*c01((8, 10, 18))); rrect(c, xx, MY0 - 20, 28, MY1 - MY0 + 40, 14); c.fill()
        c.set_source_rgba(*c01((60, 66, 84))); rrect(c, xx + 6, MY0 - 14, 16, MY1 - MY0 + 28, 8); c.fill()
    # basamaklar
    c.set_source_rgba(*c01((52, 58, 78))); c.rectangle(x0, MY0, x1 - x0, MY1 - MY0); c.fill()
    adim = 46; kay = (t * ve) % adim
    c.set_source_rgba(*c01((30, 34, 48))); c.set_line_width(5)
    y = MY1 - kay
    while y > MY0:
        c.move_to(x0, y); c.line_to(x1, y); y -= adim
    c.stroke()
    c.set_source_rgba(1, 1, 1, .05); c.set_line_width(2)
    y = MY1 - kay - 6
    while y > MY0:
        c.move_to(x0, y); c.line_to(x1, y); y -= adim
    c.stroke()
    # orta ayrım (hayali): ince altın kesik çizgi
    c.set_source_rgba(*c01(GOLD, .28)); c.set_line_width(3)
    y = MY1
    while y > MY0: c.move_to(MX + ox, y); c.line_to(MX + ox, y - 18); y -= 36
    c.stroke()
    # tarak plakaları
    for yy in (MY0 - 8, MY1 - 8):
        c.set_source_rgba(*c01((150, 140, 110))); c.rectangle(x0, yy, x1 - x0, 16); c.fill()
    if normal:   # yanında normal merdiven
        nx0 = x1 + 150; nx1 = nx0 + 260
        c.set_source_rgba(*c01((44, 48, 64))); c.rectangle(nx0, MY0, nx1 - nx0, MY1 - MY0); c.fill()
        c.set_source_rgba(*c01((28, 32, 44))); c.set_line_width(5)
        for y in range(MY1, MY0, -54): c.move_to(nx0, y); c.line_to(nx1, y)
        c.stroke()
        c.set_source_rgba(*c01((70, 76, 96))); c.set_line_width(8)
        c.move_to(nx0 - 6, MY0); c.line_to(nx0 - 6, MY1); c.move_to(nx1 + 6, MY0); c.line_to(nx1 + 6, MY1); c.stroke()

PS = 1.3
def _bant(c, cx, t, ve, insanli=False):
    x0 = cx - MS; x1 = cx + MS
    for xx in (x0 - 34, x1 + 6):
        c.set_source_rgba(*c01((8, 10, 18))); rrect(c, xx, MY0 - 20, 28, MY1 - MY0 + 40, 14); c.fill()
        c.set_source_rgba(*c01((60, 66, 84))); rrect(c, xx + 6, MY0 - 14, 16, MY1 - MY0 + 28, 8); c.fill()
    c.set_source_rgba(*c01((46, 51, 70))); c.rectangle(x0, MY0, x1 - x0, MY1 - MY0); c.fill()
    adim = 46; kay = (t * ve) % adim
    c.set_source_rgba(*c01((28, 32, 46))); c.set_line_width(5)
    y = MY1 - kay
    while y > MY0: c.move_to(x0, y); c.line_to(x1, y); y -= adim
    c.stroke()
    for yy in (MY0 - 8, MY1 - 8):
        c.set_source_rgba(*c01((120, 112, 90))); c.rectangle(x0, yy, x1 - x0, 16); c.fill()
    if insanli:   # inenler: sağda duran gri insanlar (yolcunun sağı = ekranın solu, aşağı bakıyor)
        R = random.Random(5); tt = -t
        for k in range(-20, 40):
            tb = k * 3.1 + R.uniform(0, 1.2); y = MY0 + 20 + ve * (tt - tb)
            if MY0 < y < MY1 - 10: insan(c, cx - MS / 2 + R.uniform(-6, 6), y, (118, 126, 144), yon=math.pi / 2, alfa=.85)

def insan(c, x, y, renk, yuruyor=False, t=0.0, alfa=1.0, yon=-math.pi / 2, vurgu=0.0, olcek=1.0):
    """Kuşbakışı insan: omuz elipsi + baş. yon: yürüme yönü (varsayılan yukarı)."""
    c.save(); c.translate(x, y); c.rotate(yon + math.pi / 2); c.scale(olcek * PS, olcek * PS)
    if vurgu > 0: glow(c, 0, 0, 62, GOLD, .45 * vurgu)
    c.set_source_rgba(0, 0, 0, .35 * alfa); c.save(); c.translate(5, 7); c.scale(1, .55); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore(); c.fill()
    if yuruyor:   # adım: ayaklar öne arkaya
        sw = math.sin(t * 9) * 12
        c.set_source_rgba(*c01((20, 22, 30), alfa))
        for sx, s_ in ((-11, sw), (11, -sw)):
            c.save(); c.translate(sx, -s_); c.scale(1, 1.6); c.arc(0, 0, 7, 0, 2 * math.pi); c.restore(); c.fill()
    dark = tuple(int(v * .72) for v in renk)
    c.set_source_rgba(*c01(renk, alfa)); c.save(); c.scale(1, .55); c.arc(0, 0, 31, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgba(*c01(dark, alfa)); c.arc(0, -1, 14, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, .12 * alfa); c.arc(-4, -5, 6, 0, 2 * math.pi); c.fill()
    c.restore()

def balon(im, text, x, y, renk=CREAM, fg=INK, size=40, kuyruk='alt', maxw=560, alfa=1.0):
    f = F(FIR, size); words = text.split(); lines = []; cur = ''
    for w_ in words:
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > maxw and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur); lh = int(size * 1.25)
    w = int(max(f.getlength(l) for l in lines)) + 56; h = lh * len(lines) + 34
    lay = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((8, 12, w + 8, h + 12), 26, fill=(0, 0, 0, 110))
    d.rounded_rectangle((0, 0, w, h), 26, fill=renk + (255,))
    if kuyruk == 'alt': d.polygon([(w * .3, h - 2), (w * .3 + 34, h - 2), (w * .3 + 4, h + 34)], fill=renk + (255,))
    elif kuyruk == 'sag': d.polygon([(w - 2, h * .45), (w - 2, h * .45 + 30), (w + 34, h * .45 + 26)], fill=renk + (255,))
    elif kuyruk == 'sol': d.polygon([(2, h * .45), (2, h * .45 + 30), (-30, h * .45 + 26)], fill=renk + (255,))
    yy = 17
    for l in lines: d.text((28, yy), l, font=f, fill=fg); yy += lh
    if alfa < 1: lay.putalpha(lay.split()[3].point(lambda v: int(v * alfa)))
    if kuyruk == 'alt': im.paste(lay, (int(x - w * .3 - 4), int(y - h - 34)), lay)
    elif kuyruk == 'sag': im.paste(lay, (int(x - w - 34), int(max(16, y - h * .45 - 26))), lay)
    else: im.paste(lay, (int(x + 34), int(max(16, y - h * .45 - 26))), lay)

def tabela_img(t1='LÜTFEN SAĞDA BEKLEYİN', t2='SOLDAN GİDENLERE YOL VERİN', size=40):
    f = F(FIR, size); w = int(max(f.getlength(t1), f.getlength(t2))) + 150; h = int(size * 2.9)
    im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 12, w + 8, h + 12), 12, fill=(0, 0, 0, 140))
    d.rounded_rectangle((0, 0, w, h), 12, fill=(20, 60, 120, 255), outline=(240, 240, 240, 255), width=4)
    # piktogram: duran / yürüyen
    cx = 62; d.ellipse((cx - 13, 22, cx + 13, 48), fill=(255, 255, 255)); d.rounded_rectangle((cx - 16, 52, cx + 16, h - 18), 8, fill=(255, 255, 255))
    d.text((112, h * .30), t1, font=f, fill=(255, 255, 255), anchor='lm'); d.text((112, h * .70), t2, font=f, fill=(255, 220, 120), anchor='lm')
    return im

def kalabalik_yerleri(n, cx=MX, top=MY1 + 30, seed=4):
    """Merdiven girişinin önünde yarım daire kalabalık: girişe en yakından başlar."""
    R = random.Random(seed); pts = []
    for i in range(400):
        a = R.uniform(math.pi * 0.05, math.pi * 0.95); r = 40 + (i ** 0.5) * 40 + R.uniform(-8, 8)
        pts.append((cx + math.cos(a) * r * 1.9, top + math.sin(a) * r * .55 + 10, R.random()))
    pts.sort(key=lambda p: (p[0] - cx) ** 2 / 4 + (p[1] - top) ** 2)
    return pts[:n]

# ============================== SAHNELER ==============================
SAHNE = {}
def sahne(f): SAHNE[f.__name__] = f; return f

# ---------- 1. Merdiven hikâyesi (S01-S03) ----------
@sahne
def merdiven_hikaye(t, dur, ev):
    t_tab = ev.get('tabela', 3.0); t_adam = ev.get('adam', 9.0); t_gec = ev.get('gec', 12.0); t_yuru = ev.get('yuru', 15.0)
    t_cevap = ev.get('cevap', 19.0); t_ust = ev.get('yukari', 22.0); t_git = ev.get('gitti', 23.5); t_kala = ev.get('kala', 25.0)
    t_ust = max(t_ust, t_cevap + 1.5)
    yR0 = 700.0; ve = (yR0 - (MY0 + 10)) / t_ust          # adam tam "yukarı götürdü"de tepeye varır
    s, c = yeni(); ciz_merdiven(c, t, ve)
    # sağda duranlar (birkaç kişi)
    R = random.Random(7)
    for k in range(-6, 14):
        tb = k * 2.6 + 0.8 + R.uniform(0, 1.6); y = MY1 - 20 - ve * (t - tb)
        if R.random() < .25: continue
        if MY0 - 40 < y < MY1 - 5: insan(c, XR + R.uniform(-8, 8), y, (150, 158, 176))
        elif y >= MY1 - 5 and y < H + 60:   # sırada bekleyen (merdivene binmeden önce)
            pass
    # kırmızı: solda duran adam
    yR = yR0 - ve * t
    if t < t_git or yR > MY0 - 10:
        xr = XL; yy = max(yR, MY0 - 20)
        if t > t_git: yy = MY0 - 20 - 260 * eout((t - t_git) / 2.2); xr = XL + 300 * ease((t - t_git) / 2.2)
        insan(c, xr, yy, RED, yuruyor=t > t_git, t=t, vurgu=0.5 if t_adam <= t < t_adam + 2.5 else 0)
    elif t >= t_git:
        u = (t - t_git) / 2.2; yy = MY0 - 20 - 260 * eout(u); xr = XL + 300 * ease(u)
        if yy > -60: insan(c, xr, yy, RED, yuruyor=True, t=t)
    # anlatıcı (altın): alttan gelir, sola biner, yürür, adamın arkasında durur
    tb = 1.2
    if t < tb:
        u = t / tb; x = 700 + (XL - 700) * ease(u); y = 1050 + (MY1 - 1050) * ease(u); yur = True
    else:
        # yürüme hızı: adamın arkasına t_adam+1 civarında varır
        hedef_t = max(tb + 1.5, t_adam + 0.8); vy = (MY1 - (yR0 - ve * hedef_t + 78)) / (hedef_t - tb)
        y = MY1 - vy * (t - tb); arkasi = yR + 78
        yur = y > arkasi
        y = max(y, arkasi); x = XL
        if t >= t_git:   # tepeye varınca sahanlıkta kalır
            y = max(MY0 + 50 - 20 * eout((t - t_git) / 1.0), MY0 + 30) if y <= MY0 + 60 else y
            yur = False
    insan(c, x, y, GOLD, yuruyor=yur, t=t)
    im = pil(s)
    # yazılar
    yazi(im, 'YÜRÜYEN MERDİVEN', MX, MY1 + 120, 34, (150, 158, 176), FIR)
    yazi(im, 'MERDİVEN', MX + MS + 280, MY1 + 120, 34, (150, 158, 176), FIR)
    yazi(im, 'SOL', XL, MY1 + 40, 30, GOLD, ANT); yazi(im, 'SAĞ', XR, MY1 + 40, 30, GOLD, ANT)
    if t >= t_tab:
        tb_ = cached(('tabela',), tabela_img); paste_pop(im, tb_, 330, 875, t, t_tab, -1.5)
    if t_gec <= t < t_cevap + 1.5:
        a = min(1, (t - t_gec) / .2, (t_cevap + 1.5 - t) / .3)
        balon(im, 'Geçebilir miyim?', x - 30, y - 50, GOLD, NAVY, 40, 'sag', alfa=a)
    if t_yuru <= t < t_git:
        a = min(1, (t - t_yuru) / .2, (t_git - t) / .3)
        balon(im, 'Yürümek istiyorsan normal merdivenden git.', XL + 40, yR - 40, CREAM, INK, 40, 'sol', 520, alfa=a)
    if t >= t_kala:
        a = min(1, (t - t_kala) / .3); balon(im, '…', x + 10, y - 40, GOLD, NAVY, 54, 'alt', alfa=a)
    return im

# ---------- 2. Merdiven genel durumlar (S05, S15, S16, S18, S19, S20, S32, S33) ----------
def _merdiven_akis(t, ve, mod, ev, n0=0, lam=1.6):
    """mod: 'acik' (sol yürüyenlere açık), 'kapali' (solda biri duruyor), 'yanyana', 'tek' (yalnız kırmızı adam), 'bos'"""
    s, c = yeni(); ciz_merdiven(c, t, ve, normal=False)
    ar_sag = 2.3; ar_sol = 0.55 if mod == 'acik' else 2.3
    hiz_sol = ve + 140 if mod == 'acik' else ve
    boy = MY1 - MY0
    R = random.Random(11)
    # sağ şerit: duranlar
    if mod != 'bos':
        for k in range(-30, 60):
            tb = k * ar_sag; y = MY1 - 10 - ve * (t - tb)
            if MY0 - 30 < y < MY1 - 5: insan(c, XR + R.uniform(-6, 6), y, (150, 158, 176))
    # sol şerit
    sol_n = 0
    if mod == 'acik':
        for k in range(-30, 80):
            tb = k * ar_sol; y = MY1 - 10 - hiz_sol * (t - tb)
            if MY0 - 30 < y < MY1 - 5: insan(c, XL + R.uniform(-5, 5), y, GOLD, True, t + k)
    elif mod in ('kapali', 'tek'):
        yk = MY1 - 10 - ve * (t + 3.0)      # kırmızı adam
        insan(c, XL, max(yk, MY0 - 10), RED, vurgu=ev.get('_vurgu', 0))
        if mod == 'kapali':
            for k in range(1, 30):
                y = yk + k * 92
                if y < MY1 - 5: insan(c, XL + R.uniform(-4, 4), y, GOLD)
    elif mod == 'yanyana':
        for k in range(-30, 60):
            tb = k * ar_sag + 0.15; y = MY1 - 10 - ve * (t - tb)
            if MY0 - 30 < y < MY1 - 5: insan(c, XL + R.uniform(-6, 6), y, (150, 158, 176))
    return s, c

@sahne
def merdiven_kural(t, dur, ev):
    """S15: kırmızı adam solda duruyor, sağda duranlar; tabela altta."""
    s, c = _merdiven_akis(t, 40, 'tek', ev); im = pil(s)
    tb_ = cached(('tabela',), tabela_img); paste_pop(im, tb_, 330, 875, t, 0.2, -1.5)
    yazi(im, 'SOL', XL, MY1 + 40, 30, GOLD); yazi(im, 'SAĞ', XR, MY1 + 40, 30, GOLD)
    return im

@sahne
def merdiven_yanyana(t, dur, ev):
    """S16: önce iki şerit de duran (kimse geçemez), 'boş' çapasında sol şerit boşalır, hayali bir yürüyen belirir."""
    t_bos = ev.get('bos', dur * .45)
    if t < t_bos:
        s, c = _merdiven_akis(t, 40, 'yanyana', ev); im = pil(s)
        yazi(im, 'İKİ ŞERİT DE DURUYOR', MX, MY1 + 80, 44, GOLD)
    else:
        s, c = _merdiven_akis(t, 40, 'bos', ev)
        R = random.Random(11)
        for k in range(-30, 60):
            tb = k * 2.3; y = MY1 - 10 - 40 * (t - tb)
            if MY0 - 30 < y < MY1 - 5: insan(c, XR + R.uniform(-6, 6), y, (150, 158, 176))
        # hayali yürüyen: kesik çizgili altın halka
        u = ((t - t_bos) % 4.0) / 4.0; y = MY1 - 20 - (MY1 - MY0) * u
        c.set_source_rgba(*c01(GOLD, .9)); c.set_line_width(4); c.set_dash([10, 8])
        c.save(); c.translate(XL, y); c.scale(1, .55); c.arc(0, 0, 31, 0, 2 * math.pi); c.restore(); c.stroke()
        c.arc(XL, y - 1, 14, 0, 2 * math.pi); c.stroke(); c.set_dash([])
        im = pil(s)
        yazi(im, 'SOL: BİR GÜN ACELESİ OLACAK BİRİ İÇİN', MX, MY1 + 80, 44, GOLD)
    return im

@sahne
def merdiven_acik(t, dur, ev):
    """S18: sol açık. Aşağıdaki kalabalık eriyor (sayaç)."""
    lam = 1.2; n0 = 26; servis = 1 / 2.3 + 1 / 0.55
    n = max(2, int(round(n0 + lam * t - servis * t)))
    s, c = _merdiven_akis(t, 40, 'acik', ev)
    for (x, y, r) in kalabalik_yerleri(n):
        insan(c, x, y, GOLD if r < .55 else (150, 158, 176), olcek=.85)
    im = pil(s)
    _sayac(im, 'AŞAĞIDA BEKLEYEN', n)
    yazi(im, 'YÜRÜYENLER', XL - 190, MY0 + 140, 34, GOLD); yazi(im, 'DURANLAR', XR + 170, MY0 + 140, 34, (190, 196, 210))
    return im

@sahne
def merdiven_kapali(t, dur, ev):
    """S19-S20: solda bir kişi duruyor. Sol şerit de durana döner, kalabalık büyür."""
    lam = 1.6; n0 = 5; servis = 2 / 2.3
    n = min(150, max(2, int(round(n0 + (lam - servis) * (t + ev.get('_ofs', 0))))))
    s, c = _merdiven_akis(t, 40, 'kapali', dict(ev, _vurgu=1.0 if t < 2.5 else 0))
    for (x, y, r) in kalabalik_yerleri(n):
        insan(c, x, y, GOLD if r < .55 else (150, 158, 176), olcek=.85)
    im = pil(s)
    _sayac(im, 'AŞAĞIDA BEKLEYEN', n)
    return im

def _sayac(im, label, n):
    f1 = F(ANT, 30); f2 = F(ANT, 96); w = 330; h = 170; x0 = 1440; y0 = 820
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((0, 0, w, h), fill=(14, 18, 32, 230)); d.rectangle((0, 0, w, 6), fill=GOLD + (255,))
    d.text((w / 2, 30), label, font=f1, fill=GOLD, anchor='mm'); d.text((w / 2, 104), str(n), font=f2, fill=CREAM, anchor='mm')
    im.paste(lay, (x0, y0), lay)

@sahne
def merdiven_son(t, dur, ev):
    """S32-S33: boş merdiven, tepede tek başına anlatıcı."""
    s, c = yeni(); ciz_merdiven(c, t, 40)
    insan(c, XL, MY0 + 40, GOLD, yon=-math.pi / 2)
    return pil(s)

# ---------- 3. Yol: kural (S09-S10) ----------
_YC = {}
def _yol(ad, ev, kur):
    key = (ad, tuple(sorted((k, round(v, 2)) for k, v in ev.items() if not k.startswith('_'))))
    if key not in _YC: _YC[key] = kur()
    return _YC[key]

@sahne
def yol_kural(t, dur, ev):
    """S09: sabit kamera, yol çizilir, şerit adları, sağda çıkış (bir araç örnek olarak çıkar).
    S10: kamera altın aracı izler: ortada gider, yavaş aracı soldan geçer, ortaya döner, sonunda sağdan çıkışa girer."""
    b9 = ev.get('_s10', 11.0)
    t_uc = ev.get('uc', 4.0); t_cik = ev.get('cikis', 8.0)
    t_sag = ev.get('sag', b9 + .5); t_orta = ev.get('orta', b9 + 4); t_sol = ev.get('sol', b9 + 7.5); t_don = ev.get('don', b9 + 11.5); t_dongu = ev.get('dongu', b9 + 14)
    t_sag_gec = max(t_don + 2.4, t_dongu + 0.6)
    vh = 30.0
    RX = 60.0 + vh * (t_sag_gec + 2.0 - b9)       # altın araç çıkışa tam sonda varır
    def kur():
        A = []
        xh0 = 0.0 - vh * b9                        # b9'da x=0
        for k in range(-4, 14): A.append(Arac(-140 + k * 62, 2, 22, 22, (120, 128, 146), 9.0 if k % 2 else ARAC_L, 'kamyon%d' % k))
        yav_v = 21.0; xh_sol = vh * (t_sol - b9)
        A.append(Arac(xh_sol + 48 - yav_v * t_sol, 1, yav_v, yav_v, GRI, ad='yavas'))
        A.append(Arac(xh_sol + 110 - yav_v * t_sol, 1, yav_v, yav_v, GRI, ad='onde'))
        h = Arac(xh0, 1, vh, vh, GOLD, ad='hero'); A.append(h)
        h.olay.append((t_sol - 0.4, lambda a, y, t: (a.serit_degis(t, 0, 1.4), a.sinyal.append((t - 1.0, t + 1.0, -1)), setattr(a, 'vdes', 36.0))))
        def don(a, y, t):
            a.serit_degis(t, 1, 1.6); a.sinyal.append((t - 1.0, t + 1.0, 1)); a.vdes = 30.0
        h.olay.append((t_don - 0.3, don))
        h.olay.append((t_sag_gec, lambda a, y, t: (a.serit_degis(t, 2, 1.6), a.sinyal.append((t - .8, t + 6, 1)))))
        h.olay.append((t_sag_gec + 1.7, lambda a, y, t: a.serit_degis(t, 3, 2.5)))
        # S09 örneği: bir araç t_cik'te çıkışa girer
        o = Arac(RX - 40 - 26 * (t_cik + 0.4), 2, 26, 26, (175, 182, 200), ad='ornek')
        o.olay.append((t_cik + 0.4, lambda a, y, t: a.serit_degis(t, 3, 2.2)))
        A.append(o)
        return Yol(A, dur + 1, rampa_x0=RX)
    yol = _yol('kural', dict(ev, _d=dur), kur)
    s, c = yeni()
    if t < b9:
        cam = (RX + 6, 4.0, 25.0)
        acil = eout((t - t_uc + .4) / 1.6) if t < t_uc + 1.6 else 1.0
        if acil > 0:
            ciz_yol(c, cam, RX, rampa_vurgu=max(0, min(1, (t - t_cik) / .5, (t_cik + 3.5 - t) / .5)))
            ciz_araclar(c, yol, t, cam, ozel={'hero': {'alfa': 0.0}})
            if acil < 1:
                c.set_source_rgba(*c01(ZEMIN)); c.rectangle(W * acil, 0, W, H); c.fill()
        im = pil(s)
        if acil > 0:
            serit_etiketleri(im, cam, min(1, (t - t_uc - .6) / .5), x=120)
            if t >= t_cik:
                tg = cached(('cikis',), lambda: _yesil_tabela('ÇIKIŞ')); px = cam_ekran(cam, RX + 10, 0)[0]
                paste_pop(im, tg, px, cam_ekran(cam, 0, 1.5 * SERIT)[1] - 70, t, t_cik, 0)
        return im
    hx, hy, _ = yol.poz('hero', t)
    cam = (hx + 10, smooth(0.0, 3.0, t, t_sag_gec - 1, 2.5), 27.0)
    ciz_yol(c, cam, RX)
    ciz_araclar(c, yol, t, cam, ozel={'hero': {'vurgu': 1.0}, 'ornek': {'alfa': 0.0}})
    if t_sag <= t < t_orta + .3:   # baştan sonu göster: çıkışa kadar kesik ok
        a_ = min(1, (t - t_sag) / .4, (t_orta + .3 - t) / .4)
        sx, sy = cam_ekran(cam, hx, hy)
        c.set_source_rgba(*c01(GOLD, .95 * a_)); c.set_line_width(7); c.set_dash([18, 12])
        c.move_to(sx + 60, sy); c.curve_to(sx + 500, sy, sx + 650, sy + SERIT * cam[2], W + 40, sy + SERIT * cam[2] * 1.6); c.stroke(); c.set_dash([])
    im = pil(s)
    serit_etiketleri(im, cam, .55, x=90)
    if t_sag <= t < t_orta + .3:
        yazi(im, 'ÇIKIŞIN YAKLAŞINCA: SAĞ', W - 330, cam_ekran(cam, 0, 1.5 * SERIT)[1] + 70, 44, GOLD)
    px = cam_ekran(cam, RX + 10, 0)[0]
    if px < W + 200:
        tg = cached(('cikis',), lambda: _yesil_tabela('ÇIKIŞ')); im.paste(tg, (int(px - tg.width / 2), int(cam_ekran(cam, 0, 1.5 * SERIT)[1] - 110)), tg)
    if t_sol <= t < t_don + 1.0:
        yazi(im, 'GEÇMEK İÇİN SOLA', W / 2, cam_ekran(cam, 0, -1.5 * SERIT)[1] - 60, 50, GOLD)
    if t_don <= t < t_dongu + 1.5 and t >= t_don + 1.0:
        yazi(im, 'GEÇİNCE ORTAYA', W / 2, cam_ekran(cam, 0, -1.5 * SERIT)[1] - 60, 50, GOLD)
    return im

def _yesil_tabela(text, size=54):
    f = F(FIR, size); w = int(f.getlength(text)) + 60; h = int(size * 1.6)
    im = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, h + 10), 10, fill=(0, 0, 0, 140))
    d.rounded_rectangle((0, 0, w, h), 10, fill=(18, 110, 70, 255), outline=(240, 240, 240, 255), width=4)
    d.text((w / 2, h / 2), text, font=f, fill=(255, 255, 255), anchor='mm'); return im

# ---------- 4. Kural özeti (S11): yol | merdiven ----------
@sahne
def kural_ozet(t, dur, ev):
    t_mer = ev.get('merdiven', dur * .35); t_dur = ev.get('duranlar', dur * .7)
    def kur():
        A = []
        for k in range(8): A.append(Arac(-120 + k * 42, 2, 22, 22, (120, 128, 146), 9.0))
        for k in range(8): A.append(Arac(-140 + k * 33 + 10, 1, 27, 27, GRI))
        for k in range(3): A.append(Arac(-200 + k * 70, 0, 36, 36, GOLD))
        return Yol(A, dur + 1)
    yol = _yol('ozet', {'d': dur}, kur)
    s, c = yeni()
    camx = 27 * t
    cam = (camx, 0, 24.0)
    ciz_yol(c, cam); ciz_araclar(c, yol, t, cam)
    im_yol = pil(s)
    s2, c2 = _merdiven_akis(t, 40, 'acik', ev); im_mer = pil(s2)
    fr = Image.new('RGB', (W, H), ZEMIN)
    u = ease((t - t_mer) / .8)       # merdiven geldikçe ekran ikiye bölünür
    if u <= 0:
        fr = im_yol
        yazi(fr, 'SOL ŞERİT = GEÇİŞ ŞERİDİ', W / 2, 200, 64, GOLD)
    else:
        wl = int(W - W / 2 * u)
        fr.paste(im_yol.crop(((W - wl) // 2, 0, (W - wl) // 2 + wl, H)), (0, 0))
        fr.paste(im_mer.crop((W // 4, 0, W // 4 + W - wl, H)), (wl, 0))
        ImageDraw.Draw(fr).rectangle((wl - 4, 0, wl + 4, H), fill=GOLD)
        yazi(fr, 'GEÇENLER SOLDA', wl / 2, 200, 54, GOLD)
        if u >= 1: yazi(fr, 'ACELESİ OLANLAR SOLDA', W * .75, 860, 44, GOLD)
        if t >= t_dur: yazi(fr, 'DURANLAR SAĞDA', W * .75, 930, 44, (200, 206, 220))
    return fr

# ---------- 5. Sol şeritte 90 (S06) ----------
@sahne
def sol90(t, dur, ev):
    t_bos = ev.get('bos', 3.5); t_sira = ev.get('sira', 6.0); t_sel = ev.get('selektor', 9.0)
    def kur():
        A = []; vR = 25.0
        A.append(Arac(0, 0, vR, vR, RED, ad='R'))
        ara = 3 + 0.35 * vR + ARAC_L
        for k in range(1, 9):
            gir = 0.0 if k <= 2 else (t_sira - 1.5) + (k - 3) * 0.9      # 3. araçtan sonrası sonradan yetişir
            a = Arac(-k * ara - 8.0 * gir, 0, vR if k <= 2 else 33, 33, GRI, ad='L%d' % k); a.th = 0.35; A.append(a)
        A[1].sel = [(t_sel, t_sel + 1.6)]
        A[3].sel = [(t_sel + 1.2, t_sel + 2.4)]
        for k in range(10): A.append(Arac(-60 + k * 34 + (k % 3) * 4, 1, 27, 27, GRI))
        for k in range(6): A.append(Arac(-80 + k * 55, 2, 23, 23, (120, 128, 146), 9.0))
        return Yol(A, dur + 1)
    yol = _yol('sol90', {'d': dur, 's': t_sel}, kur)
    xR, yR, _ = yol.poz('R', t)
    cam = (xR - 6 - 22 * ease((t - t_sira + 1) / 3), 0, 27.0 - 9.0 * ease((t - t_sira + 1) / 3))
    s, c = yeni(); ciz_yol(c, cam); ciz_araclar(c, yol, t, cam)
    if t >= t_bos:   # önü boş: köşeli parantez
        a_ = min(1, (t - t_bos) / .4)
        x0, y0 = cam_ekran(cam, xR + 4, -SERIT * 1.5 + .6); x1, _ = cam_ekran(cam, xR + 70, 0)
        c.set_source_rgba(*c01(GOLD, a_)); c.set_line_width(5); c.set_dash([16, 10])
        c.rectangle(x0, y0, x1 - x0 + 200, SERIT * cam[2] - 1.2 * cam[2]); c.stroke(); c.set_dash([])
    im = pil(s)
    sx, sy = cam_ekran(cam, xR, yR)
    hiz_tabelasi(im, sx, sy - 120, 90, 50)
    if t >= t_bos: yazi(im, 'BOMBOŞ', min(W - 150, sx + 330), cam_ekran(cam, 0, -SERIT * 1.5)[1] - 50, 48, GOLD)
    return im

# ---------- 6. Hayalet sıkışıklık (S22-S25) ----------
def _hayalet_kur(ev, T):
    t_ilk = ev.get('ilk', 7.0); t_iki = ev.get('iki', 10.5); t_uc = ev.get('uc', 13.0)
    t_gec = ev.get('gec', 19.0); t_gaz = ev.get('gaz', 31.0); t_dur = ev.get('dur', 52.0)
    vR = 25.0; vM = 27.0; A = []
    R_ = Arac(0, 0, vR, vR, RED, ad='R'); A.append(R_)
    th = 0.28; ara = 3 + th * vR + ARAC_L
    for k, tk in enumerate((t_ilk, t_iki, t_uc), 1):
        a = Arac(-k * ara - 8.0 * tk, 0, 33, 33, GRI, ad='L%d' % k); a.th = th; A.append(a)
    for k in range(4, 8):
        a = Arac(-k * ara - 8.0 * (t_uc + 1.6 * (k - 3)), 0, 33, 33, GRI, ad='L%d' % k); a.th = th; A.append(a)
    U = A[1]; U.renk = (205, 120, 60); U.ad = 'U'
    # U, t_gec'te orta şeride geçer: tam önüne girdiği orta şerit aracı M0 (12 m arkada), önündeki M-1 (60 m ileride)
    xU = vR * t_gec - ara
    def M(x_tgec, ad): return Arac(x_tgec - vM * t_gec, 1, vM, vM, GRI, ad=ad)
    A.append(M(xU + 62, 'Mo1')); A.append(M(xU + 110, 'Mo2')); A.append(M(xU + 160, 'Mo3'))
    for k in range(0, 70): A.append(M(xU - 13 - k * 33.0 - (k * 7 % 5), 'M%d' % k))
    def sola_don(a, y, t): a.serit_degis(t, 0, 1.3); a.sinyal.append((t - .8, t + 1.2, -1)); a.vdes = 33.0
    def kontrol(a, y, t):
        if a.x > y.A[0].x + 9 and a.s1 == 1: sola_don(a, y, t)
        else: a.olay.append((t + 0.1, kontrol))
    def gec(a, y, t):
        a.serit_degis(t, 1, 1.1); a.vdes = 36.0; a.th = 0.35; a.sinyal.append((t - .9, t + 1.0, 1)); a.olay.append((t + 1.2, kontrol))
    U.olay.append((t_gec, gec))
    for k in range(-3, 40):
        A.append(Arac(20 - k * 66.0 + (k * 13 % 9), 2, 23, 23, (120, 128, 146), 9.0 if k % 2 == 0 else ARAC_L, ad='S%d' % k))
    for k in range(9, 32):
        A.append(Arac(-k * 55.0 - 300, 0, 31, 31, GRI, ad='LL%d' % k))
    for a in A:
        if a.s == 0: a.dalga = 0.55
        if a.s == 2: a.dalga = 0.45
    x0 = xU - 13 + vM * 1.2         # kesişin olduğu yer (M0'ın t_gec+1.2'deki yeri)
    tau = max(3.0, (t_dur - t_gaz - 1.0) / math.log(vM / 2.5))
    return Yol(A, T, dalga=dict(t0=t_gec + 1.2, tb=t_gaz, x0=x0, c=-5.0, A0=2.5, tau=tau, vmax=vM))

@sahne
def hayalet(t, dur, ev):
    T = ev.get('_son', dur) + 1
    yol = _yol('hayalet', dict(ev, _T=T), lambda: _hayalet_kur(ev, T))
    t_ilk = ev.get('ilk', 7.0); t_gec = ev.get('gec', 19.0); t_orta = ev.get('orta', 29.0); t_gaz = ev.get('gaz', 31.0)
    t_dalga = ev.get('dalga', 41.0); t_km = ev.get('km', 45.0); t_dur = ev.get('dur', 50.0); t_kaza = ev.get('kaza', 53.0)
    t_tehlike = ev.get('tehlike', t_gec + 3); t_ihlal = ev.get('ihlal', t_gec + 5)
    if ev.get('_donuk') is not None: t = ev['_donuk']
    xR, _, _ = yol.poz('R', t); xU, yU, _ = yol.poz('U', t)
    d = yol.dalga
    def Xw(tt): return d['x0'] + d['c'] * max(0, tt - d['t0'])
    # kamera: önce R ve arkasındaki kuyruk; sonra U'nun sağdan geçişi; sonra dalganın önü; en sonda geniş plan
    u1 = ease((t - t_ilk + 1) / 4)
    cx = xR - 12 - 24 * u1; z = 32.0 - 11.0 * u1; cy = 0.0
    u2 = ease((t - t_gec + 0.5) / 2.0)
    cx = cx * (1 - u2) + (max(xU, xR) - 4) * u2; z = z * (1 - u2) + 27.0 * u2; cy = 1.6 * u2
    u3 = ease((t - t_orta) / 2.5)
    cx = cx * (1 - u3) + (Xw(t) + 10) * u3; z = z * (1 - u3) + 25.0 * u3
    z = smooth(z, 10.5, t, t_dalga, 4.0); cx = smooth(cx, Xw(t) + 40, t, t_dalga, 4.0)
    z = smooth(z, 8.5, t, t_kaza, 3.0); cx = smooth(cx, Xw(t) + 80, t, t_kaza, 3.5)
    cam = (cx, cy, z)
    s, c = yeni(); ciz_yol(c, cam)
    oz = {'R': {'vurgu': .6 if t < t_gec - 1 else 0}, 'U': {'vurgu': 1.0 if t_gec - .5 <= t < t_ihlal + 3 else 0}}
    ciz_araclar(c, yol, t, cam, oz)
    im = pil(s)
    sx, sy = cam_ekran(cam, *yol.poz('R', t)[:2])
    if t < t_orta + 1 and -100 < sx < W + 100: hiz_tabelasi(im, sx, sy - 40 - 2.6 * cam[2], 90, 44)
    if t_tehlike <= t < t_ihlal + 3:
        px, py = cam_ekran(cam, xU, yU)
        if int((t - t_tehlike) / 0.25) % 2 == 0 or t >= t_ihlal:
            d_ = ImageDraw.Draw(im); rx = 3.6 * cam[2]; ry = 2.2 * cam[2]; d_.ellipse((px - rx, py - ry, px + rx, py + ry), outline=(230, 60, 50), width=6)
    # gazdan çekme / fren: dalganın önünde en sert fren yapan orta şerit aracı altın halkayla
    if t_gaz - 0.3 <= t < t_dalga:
        k = yol.k(t); best = 0.05; fi = None
        for i, a in enumerate(yol.A):
            if a.s1 == 1 and abs(yol.X[k, i] - Xw(t)) < 30 and yol.B[k, i] > best: best = yol.B[k, i]; fi = i
        if fi is not None:
            px, py = cam_ekran(cam, yol.X[k, fi], yol.Y[k, fi]); r = 2.8 * cam[2]
            ImageDraw.Draw(im).ellipse((px - r, py - r * .62, px + r, py + r * .62), outline=GOLD, width=5)
    hedef = None
    if t >= t_dur - 0.5:
        k = yol.k(t); best = 1e9
        for i, a in enumerate(yol.A):
            if a.s1 == 1 and yol.V[k, i] < 0.8:
                dx = abs(yol.X[k, i] - (Xw(t) - 20))
                if dx < best: best = dx; hedef = i
    if hedef is not None:
        k = yol.k(t); px, py = cam_ekran(cam, yol.X[k, hedef], yol.Y[k, hedef])
        d_ = ImageDraw.Draw(im); r = 20 + 3.0 * cam[2]
        d_.ellipse((px - r, py - r * .7, px + r, py + r * .7), outline=GOLD, width=6)
        if t < t_kaza + 3: hiz_tabelasi(im, px, py - r - 45, 0, 38)
    if t_km <= t < t_dur + 3:
        yazi(im, '◀  DAHA GERİDE', 330, 140, 52, GOLD)
    return im

# ---------- 7. Dikiz aynası (S26) ----------
@sahne
def ayna(t, dur, ev):
    t_far = ev.get('far', 3.0)
    s, c = yeni()
    # gökyüzü ve yol (ön cam): perspektif
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .03, .04, .08); g.add_color_stop_rgb(.55, .08, .10, .17); g.add_color_stop_rgb(1, .05, .06, .1)
    c.set_source(g); c.paint()
    vx, vy = W / 2, 470
    c.set_source_rgba(*c01(ASFALT)); c.move_to(vx - 30, vy); c.line_to(vx + 30, vy); c.line_to(W * 1.25, H); c.line_to(-W * .25, H); c.close_path(); c.fill()
    # şerit çizgileri akar
    c.set_source_rgba(*c01(CREAM, .7))
    for lx in (-1 / 3, 1 / 3):
        for k in range(14):
            u = ((k / 14) + t * 0.55) % 1.0; u2 = u + 0.03
            p = lambda uu: (vx + lx * (W * .75) * uu ** 2 * 1.5, vy + (H - vy) * uu ** 2)
            if u2 > 1: continue
            a_, b_ = p(u), p(u2); w_ = 2 + 10 * u
            c.set_line_width(w_); c.move_to(*a_); c.line_to(*b_); c.stroke()
    # torpido ve tavan karartma
    c.set_source_rgba(.02, .02, .03, 1); c.move_to(0, H); c.line_to(0, 860); c.curve_to(500, 800, 1400, 800, W, 860); c.line_to(W, H); c.close_path(); c.fill()
    c.rectangle(0, 0, W, 70); c.fill()
    # gösterge
    glow(c, 330, 930, 120, (222, 178, 92), .12)
    # ayna
    mx, my, mw, mh = W / 2 - 330, 110, 660, 200
    c.set_source_rgba(.01, .01, .02, 1); rrect(c, mx - 14, my - 14, mw + 28, mh + 28, 36); c.fill()
    c.save(); rrect(c, mx, my, mw, mh, 28); c.clip()
    g2 = cairo.LinearGradient(0, my, 0, my + mh); g2.add_color_stop_rgb(0, .05, .06, .1); g2.add_color_stop_rgb(1, .1, .11, .16); c.set_source(g2); c.paint()
    c.set_source_rgba(*c01(ASFALT)); c.move_to(W / 2 - 14, my + 70); c.line_to(W / 2 + 14, my + 70); c.line_to(mx + mw + 60, my + mh); c.line_to(mx - 60, my + mh); c.close_path(); c.fill()
    # arkadaki araç farları
    yan = 1.0 if t >= t_far and int((t - t_far) / 0.28) % 2 == 0 else 0.25
    for dx in (-48, 48): glow(c, W / 2 + dx, my + 130, 60 + 70 * yan, (255, 246, 210), .5 + .5 * yan)
    for dx in (-48, 48):
        c.set_source_rgba(1, .98, .9, .6 + .4 * yan); c.arc(W / 2 + dx, my + 130, 11, 0, 2 * math.pi); c.fill()
    for dx, dd in ((-200, .6), (190, .5)):
        for ex in (-22, 22): glow(c, W / 2 + dx + ex, my + 100, 22, (255, 246, 210), .35 * dd)
    c.restore()
    c.set_source_rgba(1, 1, 1, .08); c.set_line_width(3); rrect(c, mx, my, mw, mh, 28); c.stroke()
    im = pil(s)
    hiz_tabelasi(im, 330, 930, 90, 62)
    return im

# ---------- 8. Son anda çıkış (S27) ----------
@sahne
def cikis(t, dur, ev):
    t_kala = ev.get('kala', 3.5); t_dalga = ev.get('dalga', dur - 2.5)
    RX = 420.0
    def kur():
        A = []
        for k in range(-2, 16): A.append(Arac(RX - 60 - k * 30 + (k % 3) * 3, 1, 26, 26, GRI, ad='M%d' % k))
        for k in range(-2, 12): A.append(Arac(RX - 40 - k * 38, 2, 23, 23, (120, 128, 146), 9.0 if k % 2 else ARAC_L, ad='S%d' % k))
        for k in range(0, 6): A.append(Arac(RX - 320 - k * 70, 0, 33, 33, GRI))
        # kesen araç: t_kala'da çıkışa ~200 m kala ortada
        v = 33.0; xk = RX - 115 - v * t_kala
        k_ = Arac(xk, 0, v, v, (205, 120, 60), ad='K'); A.append(k_)
        def kes(a, y, t):
            a.serit_degis(t, 2, 2.4); a.sinyal.append((t - .2, t + 2.6, 1)); a.vdes = 26.0
        k_.olay.append((t_kala, kes))
        k_.olay.append((t_kala + 2.6, lambda a, y, t: a.serit_degis(t, 3, 2.0)))
        for a in A:
            if a.ad and a.ad[0] in 'MS': a.dalga = 1.0 if a.ad[0] == 'M' else .8
        x0 = RX - 150
        return Yol(A, dur + 1, dalga=dict(t0=t_kala + 1.4, x0=x0, c=-5.0, A0=6.0, tau=2.6, vmax=26.0), rampa_x0=RX)
    yol = _yol('cikis', {'d': dur, 'k': t_kala}, kur)
    d = yol.dalga; Xw = d['x0'] + d['c'] * max(0, t - d['t0'])
    cam = (smooth(RX - 55, Xw + 20, t, t_kala + 2.5, 3.0), 3.0, 17.0)
    s, c = yeni(); ciz_yol(c, cam, RX); ciz_araclar(c, yol, t, cam, {'K': {'vurgu': 1.0}})
    im = pil(s)
    tg = cached(('cikis',), lambda: _yesil_tabela('ÇIKIŞ')); px, py = cam_ekran(cam, RX - 25, -1.5 * SERIT)
    if -200 < px < W + 200: im.paste(tg, (int(px - tg.width / 2), int(py - 120)), tg)
    return im

# ---------- 9. Akan yol (S28) ----------
@sahne
def akis(t, dur, ev):
    def kur():
        A = []
        for k in range(14): A.append(Arac(-40 + k * 42 + (k * 5 % 7), 1, 28, 28, GRI, ad='M%d' % k))
        for k in range(8): A.append(Arac(-60 + k * 60, 2, 24, 24, (120, 128, 146), 9.0 if k % 2 else ARAC_L))
        A = [x for x in A if not (x.s == 1 and -40 < x.x < 30)]
        a = Arac(-12, 1, 28, 33, GOLD, ad='G'); A.append(a)
        a.olay.append((1.0, lambda a_, y, t: (a_.serit_degis(t + 1.0, 0, 1.4), a_.sinyal.append((t, t + 2.2, -1)))))
        a.olay.append((7.0, lambda a_, y, t: (a_.serit_degis(t + 1.0, 1, 1.6), a_.sinyal.append((t, t + 2.4, 1)))))
        return Yol(A, dur + 1)
    yol = _yol('akis', {'d': dur}, kur)
    cam = (28 * t + 10, 0, 22.0)
    s, c = yeni(); ciz_yol(c, cam); ciz_araclar(c, yol, t, cam, {'G': {'vurgu': .8}})
    return pil(s)

def kare(ad, t, dur, ev):
    return SAHNE[ad](t, dur, ev)

if __name__ == '__main__':
    # hızlı deneme: python3 anim.py <sahne> <t> <dur> out.jpg
    ad, t, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    kare(ad, t, dur, {}).save(out, quality=88)
