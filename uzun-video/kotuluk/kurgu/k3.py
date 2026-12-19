# Kötülük videosu, KAYIT 3 (Empati), ferah tarz. Ömer'in sesi henüz yok: zamanlar tahmini.
# Ses gelince S ve sahne içi saniyeler sesin satırlarına göre güncellenir.
# Kullanım: python3 k3.py [a b out]  -> k3_video.mp4
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter
from ferah import *
import k2 as K
from k2 import T, TT, CAP, BG, BL, push, GRAD, REVEAL, INSET, DIV, H_, C, A, ss, eo, cl, FPS

G3 = os.path.join(B, 'gorsel', 'k3')
def I(n): return C('k3' + n, lambda: Image.open(os.path.join(G3, n)).convert('RGB'))

S = [('ortak', 0.0, 6.2), ('soru', 6.2, 11.0), ('yuzde', 11.0, 19.6), ('sasirtici', 19.6, 25.0), ('meslek', 25.0, 31.7),
     ('masa', 31.7, 35.6), ('suclama', 35.6, 45.2), ('secim', 45.2, 53.4), ('masum', 53.4, 58.0), ('fener', 58.0, 68.0),
     ('sayi', 68.0, 74.0), ('taraf', 74.0, 84.0), ('son', 84.0, 92.0)]
DUR = S[-1][2]

def SPOTLIGHT(img_dark, img_sharp, cx, cy, r, soft=0.45):
    # el feneri: karanlık tablonun üstünde yumuşak kenarlı aydınlık bir daire
    q = 4; m = Image.new('L', (W // q, H // q), 0)
    ImageDraw.Draw(m).ellipse([(cx - r) / q, (cy - r) / q, (cx + r) / q, (cy + r) / q], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(r * soft / q)).resize((W, H), Image.BILINEAR)
    out = img_dark.copy(); out.paste(img_sharp, (0, 0), m); return out
def HALF(img_dark, img_sharp, x, soft=260):
    # kendi tarafımız aydınlık, karşı taraf karanlık
    g = Image.linear_gradient('L').rotate(-90, expand=True).resize((soft, H))
    m = Image.new('L', (W, H), 0); m.paste(255, (0, 0, max(0, int(x - soft / 2)), H)); m.paste(g, (int(x - soft / 2), 0))
    out = img_dark.copy(); out.paste(img_sharp, (0, 0), m); return out

def frame(t):
    sc = next(s for s in S if s[1] <= t < s[2]) if t < S[-1][2] else S[-1]
    n, a, b = sc
    if n == 'ortak':
        img = push(BL('k3b_vlad', K.I('vlad_ambras.jpg'), focus=(250, 600, 2780, 2023)), t, a, b, 1.0, 1.03)
        INSET(img, t, a + 0.3, K.JOKER().crop((120, 180, 1500, 860)), (330, 200, 910, 620))
        INSET(img, t, a + 1.0, K.I('vlad_ambras.jpg').crop((250, 500, 2780, 2200)), (1010, 200, 1590, 620))
        CAP(img, t, a + 0.8, 620, 655, 'Joker · Kara Şövalye, 2008')
        CAP(img, t, a + 1.4, 1300, 655, 'Kazıklı Voyvoda · Ambras portresi')
        T(img, t, a + 0.6, (960, 770), 'İkisinin ortak bir eksiği var:', 34, SOFT)
        T(img, t, a + 3.3, (960, 860), 'KARŞISINDAKİNİN ACISINI HİSSETMİYORLAR', 54, WHITE, 'Light', 'mm', 8, d=1.0)
    elif n == 'soru':
        img = push(BL('k3b_cab', K.CAB(), dark=0.68, focus=(500, 300, 2900, 1650)), t, a, b, 1.0, 1.04)
        T(img, t, a + 0.3, (960, 450), 'Peki kötülük bu mu?', 40, SOFT)
        T(img, t, a + 2.2, (960, 570), 'EMPATİ EKSİKLİĞİ Mİ?', 96, WHITE, 'Light', 'mm', 12, d=1.0)
    elif n in ('yuzde', 'sasirtici'):
        img = push(BL('k3b_coc', I('cocuk.jpg'), dark=0.72, sat=0.35), t, 11.0, 25.0, 1.0, 1.06)
        T(img, t, 11.3, (960, 150), 'PSİKOLOGLAR BU İNSANLARA', 22, SOFT, 'Regular', 'mm', 8)
        T(img, t, 12.0, (960, 240), 'PSİKOPAT DİYOR', 84, WHITE, 'Light', 'mm', 14, d=1.0)
        # yüz kişi: 10 x 10 küçük daire, biri kırmızı
        u0 = A(t, 14.4, 1.2)
        if u0 > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            for i in range(100):
                x = 960 - 4.5 * 46 + (i % 10) * 46; y = 360 + (i // 10) * 46
                ui = cl(u0 * 2.2 - (i / 100) * 1.2)
                if ui <= 0: continue
                red = i == 67 and t > 16.0
                k = A(t, 16.0, 0.5) if red else 0
                col = tuple(int(WHITE[j] * (1 - k) + RED[j] * k) for j in range(3))
                rr = 9 + 3 * k
                if red: d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(255 * ui),))
                else: d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col + (int(150 * ui),), width=2)
            img.alpha_composite(lay)
        if n == 'yuzde':
            T(img, t, 16.2, (960, 880), 'Araştırmalara göre yaklaşık her yüz kişiden biri', 32, SOFT)
            T(img, t, 17.4, (960, 930), 'bu özellikleri güçlü biçimde taşıyor.', 32, SOFT)
        else:
            T(img, t, a + 0.2, (960, 880), 'Ama işin şaşırtıcı yanı şu:', 32, SOFT)
            T(img, t, a + 2.4, (960, 950), 'ÇOĞU KİMSEYE ZARAR VERMİYOR', 50, WHITE, 'Light', 'mm', 8, d=1.0)
    elif n == 'meslek':
        img = BL('k3b_staal', I('staal.jpg'), dark=0.7, sat=0.4).copy()
        T(img, t, a + 0.2, (960, 140), 'Bazı araştırmacılara göre', 32, SOFT)
        for (im, box, lab, cap, at) in [(I('avukat.jpg'), (200, 230, 680, 770), 'AVUKAT', 'Daumier · Üç Avukat', a + 2.1),
                                         (I('tulp.jpg'), (720, 230, 1200, 770), 'CERRAH', 'Rembrandt · Anatomi Dersi', a + 3.4),
                                         (I('staal.jpg'), (1240, 230, 1720, 770), 'YÖNETİCİ', 'Rembrandt · Kumaşçılar Loncası', a + 4.7)]:
            INSET(img, t, at, im, box, sat=0.95, dark=0.05)
            cx = (box[0] + box[2]) / 2
            T(img, t, at + 0.2, (cx, 830), lab, 30, WHITE, 'Regular', 'mm', 8)
            CAP(img, t, at + 0.5, cx, 880, cap)
    elif n == 'masa':
        img = push(BG('k3_degas', I('degas.jpg'), blur=0, dark=0.12, sat=0.85, focus=(0, 200, 3000, 1890)), t, a, b, 1.0, 1.06, 0.4, 0.5)
        GRAD(img, 'bottom', 0.6, 0.97)
        T(img, t, a + 0.3, (960, 900), 'Belki de yan masada oturuyorlar.', 46)
        credit(img, 'EDGAR DEGAS · NEW ORLEANS PAMUK BÜROSU · 1873')
    elif n == 'suclama':
        img = push(BL('k3b_tulp', I('tulp.jpg'), dark=0.7, sat=0.4), t, a, b, 1.0, 1.04)
        T(img, t, a + 0.3, (960, 360), 'Eğer kötülük empati eksikliği olsaydı,', 36, SOFT)
        T(img, t, a + 3.4, (960, 470), 'HİÇBİR ŞEY YAPMAMIŞ BİRİNİ', 64, WHITE, 'Light', 'mm', 10, d=1.0)
        T(img, t, a + 4.4, (960, 560), 'SUÇLAMAMIZ GEREKİRDİ', 64, WHITE, 'Light', 'mm', 10, d=1.0)
        DIV(img, t, a + 6.6, 960, 660, 220)
        T(img, t, a + 7.2, (960, 740), 'Sadece beyni öyle çalıştığı için.', 34, SOFT)
    elif n == 'secim':
        img = push(BL('k3b_avk', I('avukat.jpg'), dark=0.7, sat=0.4, focus=(0, 600, 2395, 1950)), t, a, b, 1.0, 1.04)
        TT(img, t, a + 0.3, a + 2.6, (960, 540), 'Bu bize haksızlık gibi geliyor.', 46)
        T(img, t, a + 2.7, (960, 420), 'Çünkü kötülük için', 36, SOFT)
        T(img, t, a + 3.4, (960, 520), 'BİR EYLEM ARIYORUZ', 76, WHITE, 'Light', 'mm', 12, d=1.0)
        DIV(img, t, a + 5.2, 960, 620, 220)
        T(img, t, a + 5.6, (960, 710), 'Bir seçim.', 50, RED, 'Light')
    elif n == 'masum':
        img = push(BL('k3b_coc2', I('cocuk.jpg'), dark=0.72, sat=0.35, focus=(600, 400, 2400, 1700)), t, a, b, 1.0, 1.05)
        T(img, t, a + 0.3, (960, 450), 'Üstelik', 36, SOFT)
        T(img, t, a + 1.0, (960, 560), 'EMPATİ DE MASUM DEĞİL', 88, WHITE, 'Light', 'mm', 12, d=1.0)
    elif n == 'fener':
        sh = BG('k3_coc', I('cocuk.jpg'), blur=0, dark=0.05, sat=0.9)
        dk = BG('k3_cocd', I('cocuk.jpg'), blur=2, dark=0.9, sat=0.2)
        # fener önce dolaşır, sonra tek bir çocukta durur ve daralır
        u = ss((t - a) / 6.0); v = ss((t - a - 6.4) / 1.6)
        cx = 520 + 900 * u - 200 * v; cy = 640 - 260 * ss((t - a) / 3.0) + 200 * u; r = 300 - 150 * v
        img = SPOTLIGHT(dk, sh, cx, cy, r * A(t, a + 0.2, 0.8) + 1)
        T(img, t, a + 0.3, (960, 110), 'PSİKOLOG PAUL BLOOM\'A GÖRE', 22, SOFT, 'Regular', 'mm', 8)
        T(img, t, a + 1.0, (960, 180), 'Empati bir el feneri gibi.', 44)
        TT(img, t, a + 4.2, a + 6.6, (960, 980), 'Neye tutarsak onu aydınlatıyor.', 34, SOFT)
        T(img, t, a + 6.8, (960, 980), 'Tek bir çocuğun acısı bizi ağlatır,', 36)
        credit(img, 'PIETER BRUEGEL · ÇOCUK OYUNLARI · 1560')
    elif n == 'sayi':
        img = push(BG('k3_olum', I('olum.jpg'), blur=0, dark=0.55, sat=0.15), t, a, b, 1.08, 1.0)
        SP = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(SP)
        T(img, t, a + 0.3, (960, 430), 'binlerce yabancının ölümü ise', 38, SOFT)
        T(img, t, a + 1.8, (960, 560), 'BİR SAYIYA DÖNÜŞÜR', 92, WHITE, 'Light', 'mm', 14, d=1.2)
        credit(img, 'PIETER BRUEGEL · ÖLÜMÜN ZAFERİ · 1562')
    elif n == 'taraf':
        sh = BG('k3_iss', I('issus.jpg'), blur=0, dark=0.1, sat=0.9, focus=(0, 1560, 2296, 2852))
        dk = BG('k3_issd', I('issus.jpg'), blur=3, dark=0.88, sat=0.2, focus=(0, 1560, 2296, 2852))
        x = 40 + 980 * ss((t - a - 0.4) / 2.6)
        img = HALF(dk, sh, x)
        T(img, t, a + 1.6, (480, 140), 'KENDİ TARAFIMIZ', 24, WHITE, 'Regular', 'mm', 8)
        T(img, t, a + 2.4, (1440, 140), 'KARŞI TARAF', 24, FAINT, 'Regular', 'mm', 8)
        T(img, t, a + 3.8, (1440, 470), 'Karşı tarafa yapılan her şey', 34, SOFT)
        T(img, t, a + 6.2, (1440, 560), 'HAKLI GÖRÜNMEYE', 58, WHITE, 'Light', 'mm', 8, d=1.0)
        T(img, t, a + 6.9, (1440, 635), 'BAŞLIYOR', 58, WHITE, 'Light', 'mm', 8, d=1.0)
        credit(img, 'ALBRECHT ALTDORFER · İSSOS SAVAŞI · 1529')
    else:  # son
        img = push(BL('k3b_iss', I('issus.jpg'), dark=0.66, focus=(0, 1560, 2296, 2852)), t, a, b, 1.0, 1.04)
        T(img, t, a + 0.3, (960, 440), 'Yani empatisi olmayanlar kötülük yapabiliyor.', 40, SOFT)
        T(img, t, a + 3.8, (960, 560), 'AMA EMPATİSİ OLANLAR DA', 80, WHITE, 'Light', 'mm', 12, d=1.0)
        img = REVEAL(img, push(BG('k3_iss', I('issus.jpg'), blur=0, dark=0.1, sat=0.9, focus=(0, 1560, 2296, 2852)), t, a, b, 1.0, 1.04), t, a + 6.0, 1.4)
    k = min(ss((t - a) / 0.35) if a > 0 else ss(t / 0.5), 1 - ss((t - (b - 0.35)) / 0.35))
    if n in ('yuzde',): k = min(k, 1.0) if t < b - 0.35 else 1.0  # yüzde -> şaşırtıcı aynı sahne, kararma yok
    if n == 'sasirtici' and t < a + 0.35: k = 1.0
    if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
    return img.convert('RGB')

# Ömer'in kaydı (zaman2.py): yeni zaman -> eski görsel zamanı. Görseller aynı, yalnız zamanlama sese oturur.
import json as _json, numpy as _np
_Z = os.path.join(B, 'zaman2.json')
ZM = _json.load(open(_Z)).get('k3') if os.path.exists(_Z) else None
if ZM:
    _NW, _OD = zip(*ZM['anchors'])
    def M(tn): return float(_np.interp(tn, _NW, _OD))
    def MINV(to): return float(_np.interp(to, _OD, _NW))
    _frame_eski = frame
    def frame(t): return _frame_eski(M(t))
    DUR = ZM['END']

if __name__ == '__main__':
    out = os.path.join(B, 'k3_video.mp4')
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    if len(sys.argv) > 3: out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, DUR)
