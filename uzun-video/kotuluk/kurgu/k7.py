# Kötülük videosu, KAYIT 7 (Eichmann, Arendt), ferah tarz. Ses: Ömer'in kaydı y714 (zaman7.py -> k7_zaman.json).
# Görseller gorsel/k7/ (kaynaklar meta.json): Eichmann davası salonu (USHMM 65289), Eichmann 1961, Auschwitz Albümü 1a,
# Arendt Kudüs'te (1961), dava arşivi (CC BY-SA 4.0, Talmoryair), Eichmann 1942.
# Kullanım: python3 k7.py [a b out]  -> k7_video.mp4
import os, sys, subprocess, json
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
from ferah import *
from k2 import T, TT, CAP, BG, BL, push, GRAD, INSET, DIV, C, A, ss, eo, cl, FPS
import kinetic as KN

G7 = os.path.join(B, 'gorsel', 'k7')
def I(n): return C('k7' + n, lambda: Image.open(os.path.join(G7, n)).convert('RGB'))
GOLD = KN.GOLD
Z = json.load(open(os.path.join(B, 'k7_zaman.json')))
def L(n): return Z[n][0]
def E(n): return Z[n][1]
DUR = Z['END']
S = [('giris', 0.0, L('e2') - 0.4), ('kudus', L('e2') - 0.4, L('e4') - 0.35), ('eichmann', L('e4') - 0.35, L('e5') - 0.45),
     ('tren', L('e5') - 0.45, L('e6') - 0.5), ('arendt', L('e6') - 0.5, L('e8') - 0.4), ('memur', L('e8') - 0.4, L('e11') - 0.45),
     ('emir', L('e11') - 0.45, L('e13') - 0.5), ('banal', L('e13') - 0.5, L('e14') - 0.55), ('arsiv', L('e14') - 0.55, E('e15') + 0.05),
     ('nazi', E('e15') + 0.05, L('e18') - 0.5), ('soru', L('e18') - 0.5, L('e21') - 0.45), ('liste', L('e21') - 0.45, L('e24') - 0.6),
     ('son', L('e24') - 0.6, DUR)]
XF = {'nazi'}   # bu sahnelere siyaha inmeden çapraz geçilir (cümle ortası)

def KABIN(): return C('k7c_kab', lambda: I('eichmann_kabin.jpg').crop((0, 300, 2436, 1670)))
def DAVA(): return C('k7c_dav', lambda: I('eichmann_dava.jpg').crop((0, 120, 1753, 1106)))
def ARSIV(): return C('k7c_ars', lambda: I('arsiv.jpg').crop((0, 300, 2838, 1896)))
def fade_out(t, at, d=0.3): return 1 - A(t, at, d)

def scene(n, a, b, t):
    if n == 'giris':
        img = push(BL('k7b_kab', KABIN(), dark=0.8, sat=0.3), t, a, b, 1.0, 1.05)
        T(img, t, L('e1'), (960, 540), 'Peki ya içeriden bakarsak?', 56, WHITE)
    elif n == 'kudus':
        img = push(BG('k7_kab', KABIN(), blur=0, dark=0.2, sat=0.75), t, a, b, 1.0, 1.22, 0.12, 0.25)
        GRAD(img, 'right', 0.6, 0.95)
        T(img, t, L('e2'), (1490, 400), '1961', 96, WHITE, 'ExtraLight', 'mm', 20, d=1.0)
        T(img, t, L('e2') + 1.0, (1490, 500), 'KUDÜS', 40, GOLD, 'Light', 'mm', 16, d=1.0)
        T(img, t, L('e3'), (1490, 640), 'Cam bir kabinin içinde', 40, SOFT)
        T(img, t, L('e3') + 1.2, (1490, 700), 'bir adam oturuyor.', 40, WHITE)
        credit(img, 'EICHMANN DAVASI, KUDÜS · 1961 · ISRAEL GOVERNMENT PRESS OFFICE')
    elif n == 'eichmann':
        img = BG('k7b_dav', DAVA(), blur=40, dark=0.64, sat=0.35).copy()
        INSET(img, t, a + 0.2, I('eichmann_dava.jpg').crop((0, 60, 1753, 2337)), (360, 120, 900, 870), sat=0.95, dark=0.05)
        CAP(img, t, a + 0.8, 630, 910, 'Adolf Eichmann duruşmada · Kudüs · 1961')
        DIV(img, t, L('e4') + 0.2, 1340, 480, 360, 'ADOLF EICHMANN', 42)
        T(img, t, L('e4') + 1.2, (1340, 580), '1906 – 1962', 28, FAINT)
    elif n == 'tren':
        img = push(BG('k7_tren', I('tren.jpg'), blur=0, dark=0.15, sat=0.6), t, a, b, 1.0, 1.07, 0.5, 0.4)
        GRAD(img, 'bottom', 0.6, 0.95)
        KN.K(img, t, L('e5'), [('Milyonlarca', 'b', RED), ('Yahudi\'nin', 'n'), ('ölüm kamplarına taşınmasını', 'n')], (960, 790), 44, 'rise', 0.1)
        T(img, t, L('e5') + 2.9, (960, 870), 'organize etmiş bir Nazi subayı.', 44, WHITE)
        credit(img, 'AUSCHWITZ-BIRKENAU RAMPASI · 1944 · AUSCHWITZ ALBÜMÜ')
    elif n == 'arendt':
        img = push(BG('k7_arn', I('arendt_kudus.jpg'), blur=0, dark=0.15, sat=0.85), t, a, b, 1.0, 1.08, 0.75, 0.35)
        GRAD(img, 'left', 0.62, 0.96)
        T(img, t, L('e6'), (480, 360), 'Salonda bir filozof var.', 36, SOFT)
        DIV(img, t, L('e6b'), 480, 460, 300, 'HANNAH ARENDT', 40)
        T(img, t, L('e6b') + 0.6, (480, 555), '1906 – 1975', 28, FAINT)
        KN.K(img, t, L('e7'), [('Bir', 'n'), ('canavar', 'b', GOLD), ('görmeyi bekliyor.', 'n')], (480, 680), 40, 'rise', 0.1)
        credit(img, 'HANNAH ARENDT, EICHMANN DAVASINDA · KUDÜS · 1961')
    elif n == 'memur':
        img = push(BG('k7_dav', DAVA(), blur=0, dark=0.2, sat=0.7), t, a, b, 1.0, 1.06, 0.6, 0.3)
        GRAD(img, 'left', 0.66, 0.97)
        g = fade_out(t, L('e10') - 0.35)
        if g > 0:
            T(img, t, L('e8'), (520, 430), 'Ama karşısında canavar yok.', 42, SOFT, alpha=int(255 * g))
            KN.K(img, t, L('e9'), [('Sıradan', 'n'), ('bir', 'n'), ('memur', 'b', GOLD), ('var.', 'n')], (520, 560), 64, 'rise', 0.12)
        if t >= L('e10') - 0.35:
            T(img, t, L('e10'), (520, 400), 'Tren saatlerinden,', 40, WHITE)
            T(img, t, L('e10') + 1.2, (520, 470), 'evraklardan,', 40, WHITE)
            T(img, t, L('e10') + 2.0, (520, 540), 'terfisinden bahseden', 40, WHITE)
            KN.K(img, t, L('e10') + 3.4, [('sıradan', 'b', GOLD), ('bir adam.', 'n')], (520, 650), 52, 'rise', 0.12)
    elif n == 'emir':
        img = push(BL('k7b_dav', DAVA(), dark=0.84, sat=0.25), t, a, b, 1.0, 1.04)
        T(img, t, L('e11'), (960, 400), 'Ve durmadan aynı şeyi söylüyor:', 38, SOFT)
        KN.K(img, t, L('e12'), [('"Ben', 'n'), ('sadece', 'n'), ('emirleri', 'b', GOLD), ('uyguladım."', 'n')], (960, 560), 76, 'rise', 0.14)
    elif n == 'banal':
        img = push(BL('k7b_arn', I('arendt_kudus.jpg'), dark=0.84, sat=0.25), t, a, b, 1.0, 1.04)
        T(img, t, L('e13'), (960, 420), 'Arendt buna', 38, SOFT)
        KN.K(img, t, L('e13') + 0.9, [('kötülüğün', 'n'), ('sıradanlığı', 'b', GOLD)], (960, 540), 92, 'rise', 0.18)
        T(img, t, L('e13') + 2.3, (960, 650), 'dedi.', 38, SOFT)
        credit(img, 'HANNAH ARENDT · KUDÜS\'TE EICHMANN · 1963')
    elif n == 'arsiv':
        img = push(BG('k7_ars', ARSIV(), blur=0, dark=0.4, sat=0.45), t, a, b, 1.0, 1.07)
        GRAD(img, 'bottom', 0.8, 0.99)
        g = fade_out(t, L('e15') - 0.35)
        if g > 0: T(img, t, L('e14'), (960, 800), 'Bu fikir çok tartışıldı.', 50, WHITE, alpha=int(255 * g))
        if t >= L('e15') - 0.35:
            T(img, t, L('e15'), (960, 740), 'Bazı tarihçilere göre, sonradan ortaya çıkan kayıtlar', 36, SOFT)
            KN.K(img, t, L('e15') + 3.3, [('Eichmann\'ın', 'n'), ('o kadar da', 'n'), ('sıradan', 'b', GOLD), ('olmadığını', 'n')], (960, 830), 44, 'rise', 0.1)
        credit(img, 'EICHMANN DAVASI ARŞİVİ · FOTOĞRAF: TALMORYAIR · CC BY-SA 4.0')
    elif n == 'nazi':
        img = BG('k7b_42', I('eichmann_1942.jpg'), blur=40, dark=0.66, sat=0.2).copy()
        INSET(img, t, a + 0.1, I('eichmann_1942.jpg').crop((0, 40, 827, 1297)), (400, 130, 880, 860), sat=1.0, dark=0.05)
        CAP(img, t, a + 0.6, 640, 900, 'Adolf Eichmann · SS üniforması · 1940\'lar')
        KN.K(img, t, L('e16'), [('yaptığına', 'n'), ('inanan', 'b', RED)], (1340, 430), 54, 'rise', 0.12)
        T(img, t, L('e16') + 1.3, (1340, 520), 'bir Nazi olduğunu gösterdi.', 40, WHITE)
        T(img, t, L('e17'), (1340, 660), 'Mahkemede rol yapmış olabilir.', 36, SOFT)
    elif n == 'soru':
        img = push(BL('k7b_kab2', KABIN(), dark=0.84, sat=0.25), t, a, b, 1.0, 1.04)
        g = fade_out(t, L('e19') - 0.35)
        if g > 0:
            T(img, t, L('e18'), (960, 470), 'Ama Arendt\'in asıl sorusu', 46, WHITE, alpha=int(255 * g))
            T(img, t, L('e18') + 1.5, (960, 560), 'yine ayakta:', 40, SOFT, alpha=int(255 * g))
        if t >= L('e19') - 0.35:
            T(img, t, L('e19'), (960, 440), 'Milyonlarca insanın ölümü için', 44, SOFT)
            KN.K(img, t, L('e20'), [('milyonlarca', 'n'), ('canavar', 'b', GOLD), ('gerekmiyor.', 'n')], (960, 570), 68, 'rise', 0.14)
    elif n == 'liste':
        img = push(BL('k7b_tren', I('tren.jpg'), dark=0.82, sat=0.25), t, a, b, 1.0, 1.04)
        T(img, t, L('e21'), (960, 380), 'Trenleri zamanında kaldıran,', 46, WHITE)
        T(img, t, L('e22'), (960, 470), 'evrakları imzalayan,', 46, WHITE)
        KN.K(img, t, L('e23'), [('soru', 'b', RED), ('sormayan', 'b', RED), ('insanlar', 'n'), ('yeterli.', 'n')], (960, 610), 64, 'rise', 0.12)
    else:  # son
        img = push(BL('k7b_kab3', KABIN(), dark=0.88, sat=0.2), t, a, b, 1.0, 1.05)
        T(img, t, L('e24'), (960, 430), 'En büyük kötülükleri', 44, SOFT)
        T(img, t, L('e24') + 1.3, (960, 500), 'her zaman canavarlar yapmıyor.', 44, WHITE)
        KN.K(img, t, L('e25'), [('Düşünmeyi bırakan,', 'n'), ('sıradan', 'b', GOLD), ('insanlar yapıyor.', 'n')], (960, 650), 60, 'rise', 0.14)
    return img

def frame(t):
    i = next(j for j, s in enumerate(S) if s[1] <= t < s[2]) if t < DUR else len(S) - 1
    n, a, b = S[i]
    img = scene(n, a, b, t)
    if n in XF and t < a + 0.4:
        pn, pa, pb = S[i - 1]
        img = Image.blend(scene(pn, pa, pb, t), img, ss((t - a) / 0.4))
    nxt = S[i + 1][0] if i + 1 < len(S) else None
    k_in = 1.0 if n in XF else (ss((t - a) / 0.35) if a > 0 else ss(t / 0.5))
    k_out = 1.0 if nxt in XF else (1 - ss((t - (b - 0.35)) / 0.35) if nxt else 1 - ss((t - (b - 0.6)) / 0.6))
    k = min(k_in, k_out)
    if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
    return img.convert('RGB')

if __name__ == '__main__':
    out = os.path.join(B, 'k7_video.mp4')
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    if len(sys.argv) > 3: out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, DUR)
