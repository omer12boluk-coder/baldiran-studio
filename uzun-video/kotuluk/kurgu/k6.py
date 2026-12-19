# Kötülük videosu, KAYIT 6 (İblis, Augustinus, Nietzsche), ferah tarz. Ses: Ömer'in kaydı y711 (zaman6.py -> k6_zaman.json).
# Görseller gorsel/k6/ (hepsi kamu malı, kaynaklar meta.json): İblis minyatürleri, Botticelli'nin Augustinus'u,
# Brookes köle gemisi planı (1788), Vanderlyn'in Kolomb'un karaya çıkışı (1847), Nietzsche (1882).
# Kullanım: python3 k6.py [a b out]  -> k6_video.mp4
import os, sys, subprocess, json
from PIL import Image, ImageFilter, ImageDraw
from ferah import *
from k2 import T, TT, CAP, BG, BL, push, GRAD, INSET, DIV, C, A, ss, eo, cl, FPS
import kinetic as KN

G6 = os.path.join(B, 'gorsel', 'k6')
def I(n): return C('k6' + n, lambda: Image.open(os.path.join(G6, n)).convert('RGB'))
GOLD = KN.GOLD
Z = json.load(open(os.path.join(B, 'k6_zaman.json')))
def L(n): return Z[n][0]
def E(n): return Z[n][1]
DUR = Z['END']
S = [('ad', 0.0, L('d3') - 0.4), ('secde', L('d3') - 0.4, L('d5') - 0.35), ('haric', L('d5') - 0.35, L('d9') - 0.5),
     ('suc', L('d9') - 0.5, L('d12') - 0.45), ('augustinus', L('d12') - 0.45, L('d14') - 0.4), ('isik', L('d14') - 0.4, L('d17') - 0.45),
     ('sorun', L('d17') - 0.45, L('d21') - 0.45), ('kolelik', L('d21') - 0.45, L('d23') - 0.4), ('fetih', L('d23') - 0.4, L('d25') - 0.45),
     ('nietzsche', L('d25') - 0.45, L('d26') - 0.45), ('guclu', L('d26') - 0.45, L('d30') - 0.5), ('kelime', L('d30') - 0.5, DUR)]

def IBLIS_FIG(): return C('k6_ibf', lambda: I('iblis3.jpg').crop((0, 300, 1100, 1511)))   # İblis'in durduğu sol yan
def BROOKES(): return C('k6_brk', lambda: I('brookes.jpg').crop((300, 1180, 3000, 2080)))  # alt güverte planı
def GLOW(u):
    # ortada sönen bir ışık: "karanlık, ışığın yokluğu"
    m = Image.new('L', (W, H), 0); r = 260 + 120 * (1 - u)
    ImageDraw.Draw(m).ellipse([960 - r, 540 - r, 960 + r, 540 + r], fill=255)
    lay = Image.new('RGBA', (W, H), (236, 214, 168, 255)); lay.putalpha(m.filter(ImageFilter.GaussianBlur(160)).point(lambda p: int(p * 0.22 * (1 - u))))
    return lay

def fade_out(t, at, d=0.3): return 1 - A(t, at, d)

def frame(t):
    sc = next(s for s in S if s[1] <= t < s[2]) if t < DUR else S[-1]
    n, a, b = sc
    if n == 'ad':
        img = push(BL('k6b_ib3', I('iblis3.jpg'), dark=0.72, sat=0.35), t, a, b, 1.0, 1.05)
        T(img, t, L('d1'), (960, 430), 'Saf kötülüğün en eski adı', 40, SOFT)
        T(img, t, L('d2'), (960, 565), 'İBLİS', 130, GOLD, 'ExtraLight', 'mm', 34, d=1.1)
    elif n == 'secde':
        img = BG('k6b_ib2', I('iblis2.jpg'), blur=40, dark=0.64, sat=0.4).copy()
        INSET(img, t, a + 0.2, I('iblis2.jpg'), (360, 120, 900, 840), sat=0.95, dark=0.05)
        CAP(img, t, a + 0.8, 630, 885, 'Melekler Âdem\'e secde ediyor · İran minyatürü · British Library')
        T(img, t, L('d3'), (1340, 360), 'Kur\'an\'daki anlatıda', 34, SOFT)
        T(img, t, L('d3') + 1.0, (1340, 440), 'Allah meleklere', 40, WHITE)
        KN.K(img, t, L('d3') + 2.5, [('Âdem\'e', 'n'), ('secde', 'b', GOLD), ('etmelerini emreder.', 'n')], (1340, 520), 40, 'rise', 0.1)
        T(img, t, L('d4'), (1340, 650), 'HEPSİ SECDE EDER.', 50, WHITE, 'Light', 'mm', 8, d=1.0)
    elif n == 'haric':
        img = push(BG('k6_ib3s', I('iblis3.jpg'), blur=0, dark=0.22, sat=0.8), t, a, b, 1.0, 1.06, 0.2, 0.5)
        GRAD(img, 'right', 0.72, 0.98); GRAD(img, 'right', 0.5, 0.6)
        KN.K(img, t, L('d5'), [('İblis', 'b', RED), ('hariç.', 'n')], (1400, 330), 76, 'rise', 0.15)
        T(img, t, L('d6'), (1400, 450), 'Gerekçesi tek bir cümle:', 34, SOFT)
        T(img, t, L('d7'), (1400, 560), '"Ben ondan hayırlıyım.', 46, WHITE)
        KN.K(img, t, L('d8'), [('Beni', 'n'), ('ateşten,', 'b', GOLD)], (1400, 640), 42, 'rise', 0.1)
        KN.K(img, t, L('d8') + 1.46, [('onu', 'n'), ('çamurdan', 'b'), ('yarattın."', 'n')], (1400, 710), 42, 'rise', 0.1)
        T(img, t, L('d7') + 0.6, (1400, 800), 'Kur\'an, Araf Suresi, 12. ayet', 22, FAINT, 'Regular', rise=0)
        credit(img, 'ÂDEM VE MELEKLER, İBLİS İZLİYOR · TOPKAPI SARAYI MÜZESİ · BAĞDAT 282')
    elif n == 'suc':
        img = push(BL('k6b_ibf', IBLIS_FIG(), dark=0.78, sat=0.3), t, a, b, 1.0, 1.05)
        T(img, t, L('d9'), (960, 390), 'Dikkat edin.', 38, SOFT)
        T(img, t, L('d10'), (960, 490), 'İblis\'in suçu birine işkence etmek değil.', 44, WHITE)
        KN.K(img, t, L('d11'), [('Kendini', 'n'), ('üstün', 'b', GOLD), ('görmek.', 'n')], (960, 630), 84, 'rise', 0.15)
    elif n == 'augustinus':
        img = BG('k6b_aug', I('augustinus.jpg'), blur=40, dark=0.64, sat=0.4).copy()
        INSET(img, t, a + 0.2, I('augustinus.jpg').crop((0, 250, 1763, 2600)), (350, 120, 910, 870), sat=0.95, dark=0.05)
        CAP(img, t, a + 0.8, 630, 910, 'Sandro Botticelli · Aziz Augustinus · 1480')
        T(img, t, L('d12'), (1340, 380), 'Hristiyan düşünür', 34, SOFT)
        DIV(img, t, L('d12') + 1.0, 1340, 470, 330, 'AUGUSTİNUS', 40)
        T(img, t, L('d12') + 1.6, (1340, 565), 'Milattan sonra 354 – 430', 28, FAINT)
        T(img, t, L('d13'), (1340, 690), 'Kötülüğün kendi varlığı yoktur.', 38, WHITE)
    elif n == 'isik':
        img = push(BL('k6b_aug2', I('augustinus.jpg'), dark=0.86, sat=0.25), t, a, b, 1.0, 1.04)
        img.alpha_composite(GLOW(A(t, L('d14') + 0.5, 3.5)))
        g = fade_out(t, L('d15') - 0.35)
        if g > 0:
            T(img, t, L('d14'), (960, 450), 'Karanlık, ışığın yokluğu.', 44, SOFT, alpha=int(255 * g))
            KN.K(img, t, L('d14') + 2.38, [('Kötülük,', 'n'), ('iyiliğin', 'b', GOLD), ('yokluğu.', 'n')], (960, 560), 58, 'rise', 0.12)
        if t >= L('d15') - 0.35:
            T(img, t, L('d15'), (960, 470), 'Bir şey yaratmaz.', 52, WHITE)
            KN.K(img, t, L('d16'), [('Sadece', 'n'), ('bozar.', 'b', RED)], (960, 600), 84, 'rise', 0.15)
    elif n == 'sorun':
        img = push(BL('k6b_aug3', I('augustinus.jpg'), dark=0.82, sat=0.25), t, a, b, 1.0, 1.04)
        g = fade_out(t, L('d19') - 0.35)
        if g > 0:
            T(img, t, L('d17'), (960, 450), 'Bu fikir güçlü.', 50, WHITE, alpha=int(255 * g))
            T(img, t, L('d18'), (960, 550), 'Ama bir sorunu var.', 40, SOFT, alpha=int(255 * g))
        if t >= L('d19') - 0.35:
            T(img, t, L('d19'), (960, 380), 'Kötüyü tanımak için', 38, SOFT)
            KN.K(img, t, L('d19') + 1.67, [('önce', 'n'), ('iyiyi', 'b', GOLD), ('bilmemiz gerekiyor.', 'n')], (960, 470), 50, 'rise', 0.1)
            T(img, t, L('d20'), (960, 640), 'PEKİ İYİ NE?', 92, WHITE, 'Light', 'mm', 14, d=1.0)
    elif n == 'kolelik':
        img = push(BL('k6b_brk', BROOKES(), dark=0.74, sat=0.3), t, a, b, 1.0, 1.04)
        g = fade_out(t, L('d22') - 0.4)
        if g > 0: T(img, t, L('d21'), (960, 530), 'Tarih bu konuda pek güven vermiyor.', 48, WHITE, alpha=int(255 * g))
        if t >= L('d22') - 0.4:
            INSET(img, t, L('d22') - 0.3, BROOKES(), (270, 140, 1650, 600), sat=0.9, dark=0.05)
            CAP(img, t, L('d22') + 0.3, 960, 640, 'Brookes köle gemisinin yük planı · 1788')
            T(img, t, L('d22'), (960, 740), 'Yüzyıllarca', 34, SOFT)
            KN.K(img, t, L('d22') + 0.75, [('kölelik,', 'b', RED), ('düzenin doğal bir parçası sayıldı.', 'n')], (960, 830), 46, 'rise', 0.1)
    elif n == 'fetih':
        img = push(BG('k6_fetih', I('fetih2.jpg'), blur=0, dark=0.15, sat=0.8), t, a, b, 1.0, 1.07, 0.5, 0.4)
        GRAD(img, 'bottom', 0.6, 0.95)
        g = fade_out(t, L('d24') - 0.35)
        if g > 0:
            T(img, t, L('d23'), (960, 790), 'Fetihler,', 40, SOFT, alpha=int(255 * g))
            KN.K(img, t, L('d23') + 0.72, [('"medeniyet götürmek"', 'b', GOLD), ('diye kutlandı.', 'n')], (960, 875), 52, 'rise', 0.1)
        if t >= L('d24') - 0.35:
            T(img, t, L('d24'), (960, 790), 'Bir dönemin iyisi,', 40, SOFT)
            KN.K(img, t, L('d24') + 1.61, [('sonraki dönemin', 'n'), ('utancı', 'b', RED), ('oldu.', 'n')], (960, 875), 58, 'rise', 0.12)
        credit(img, 'JOHN VANDERLYN · KOLOMB\'UN KARAYA ÇIKIŞI · 1847')
    elif n == 'nietzsche':
        img = BG('k6b_nie', I('nietzsche.jpg'), blur=40, dark=0.62, sat=0.3).copy()
        INSET(img, t, a + 0.2, I('nietzsche.jpg').crop((0, 60, 1274, 1640)), (360, 130, 900, 860), sat=1.0, dark=0.05)
        CAP(img, t, a + 0.8, 630, 900, 'Friedrich Nietzsche · 1882')
        T(img, t, L('d25'), (1340, 380), 'Alman filozof', 34, SOFT)
        DIV(img, t, L('d25') + 0.84, 1340, 470, 330, 'NIETZSCHE', 40)
        T(img, t, L('d25') + 1.4, (1340, 565), '1844 – 1900', 28, FAINT)
        KN.K(img, t, L('d25') + 2.24, [('çok', 'n'), ('sert', 'b', GOLD), ('bir iddia', 'n')], (1340, 690), 44, 'rise', 0.1)
    elif n == 'guclu':
        # iki sütun: GÜÇLÜ / ZAYIF. Önce güçlülerin sözlüğü (iyi / aşağı), sonra kelimeler ters döner (kötü / iyi).
        img = push(BL('k6b_nie2', I('nietzsche.jpg'), dark=0.86, sat=0.2), t, a, b, 1.0, 1.04)
        T(img, t, L('d26'), (960, 250), 'Ona göre en başta', 32, SOFT)
        T(img, t, L('d26') + 1.11, (620, 430), 'GÜÇLÜ', 60, WHITE, 'Light', 'mm', 14, d=1.0)
        T(img, t, L('d27'), (1300, 430), 'ZAYIF', 60, WHITE, 'Light', 'mm', 14, d=1.0)
        hu = eo((t - (L('d26') + 1.3)) / 1.0)
        if hu > 0: hair(img, 960 - 540 * hu, 480, 960 + 540 * hu, 60)
        flip = L('d28') + 2.85   # "kelimeleri tersine çevirdi"
        g = fade_out(t, flip + 0.2, 0.5)
        if g > 0:
            T(img, t, L('d26') + 2.71, (620, 560), 'iyi', 58, GOLD, alpha=int(255 * g))
            T(img, t, L('d27') + 0.76, (1300, 560), 'aşağı', 58, SOFT, alpha=int(255 * g))
        g2 = fade_out(t, L('d29') - 0.4, 0.4)
        if t >= L('d28') - 0.3 and g2 > 0:
            T(img, t, L('d28'), (960, 760), 'Ezilenler, ezenleri güçle yenemedikleri için', 32, SOFT, alpha=int(255 * g2))
            KN.K(img, t, flip, [('kelimeleri', 'n'), ('tersine çevirdi.', 'b', GOLD)], (960, 830), 40, 'rise', 0.1)
        T(img, t, L('d29') + 0.86, (620, 560), 'kötü', 58, RED)
        T(img, t, L('d29') + 3.16, (1300, 560), 'iyi', 58, GOLD)
        if t >= L('d29') - 0.2:
            T(img, t, L('d29'), (960, 800), 'Güçlünün gücüne kötü, kendi çaresizliklerine iyi dediler.', 30, SOFT)
        credit(img, 'NIETZSCHE · AHLAKIN SOYKÜTÜĞÜ ÜZERİNE · 1887')
    else:  # kelime
        img = push(BL('k6b_ib3b', I('iblis3.jpg'), dark=0.8, sat=0.3), t, a, b, 1.0, 1.05)
        g = fade_out(t, L('d32') - 0.35)
        if g > 0:
            T(img, t, L('d30'), (960, 430), 'Nietzsche haklı mı?', 50, WHITE, alpha=int(255 * g))
            T(img, t, L('d30') + 1.61, (960, 520), 'Tartışılır.', 38, SOFT, alpha=int(255 * g))
            T(img, t, L('d31'), (960, 640), 'Ama bir şeyi gösteriyor:', 36, SOFT, alpha=int(255 * g))
        if t >= L('d32') - 0.35:
            T(img, t, L('d32'), (960, 400), '"Kötü" kelimesi neredeyse hep', 44, WHITE)
            KN.K(img, t, L('d32') + 1.95, [('dışarıdan', 'b', GOLD), ('söylenir.', 'n')], (960, 495), 60, 'rise', 0.12)
            KN.K(img, t, L('d33'), [('Hep', 'n'), ('başkası', 'b', RED), ('içindir.', 'n')], (960, 660), 88, 'rise', 0.15)
    k = min(ss((t - a) / 0.35) if a > 0 else ss(t / 0.5), 1 - ss((t - (b - 0.35)) / 0.35))
    if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
    return img.convert('RGB')

if __name__ == '__main__':
    out = os.path.join(B, 'k6_video.mp4')
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    if len(sys.argv) > 3: out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, DUR)
