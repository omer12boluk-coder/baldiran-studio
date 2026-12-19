# Kötülük videosu, KAYIT 5 (Sebepsiz zulüm: Caligula, Vaas), ferah tarz. Ses: Ömer'in kaydı (zaman5.py -> k5_zaman.json).
# Klip: klip/J_vaas.mp4 (Far Cry 3, "deliliğin tanımı", kendi sesiyle, Türkçe alt yazı burada çizilir).
# Kullanım: python3 k5.py [a b out]  -> k5_video.mp4
import os, sys, subprocess, json
from PIL import Image, ImageFilter, ImageDraw
from ferah import *
from k2 import T, TT, CAP, BG, BL, push, GRAD, INSET, DIV, H_, C, A, ss, eo, cl, FPS
import kinetic as KN
from k4 import KSUB

G5 = os.path.join(B, 'gorsel', 'k5')
def I(n): return C('k5' + n, lambda: Image.open(os.path.join(G5, n)).convert('RGB'))
GOLD = KN.GOLD
Z = json.load(open(os.path.join(B, 'k5_zaman.json')))
def L(n): return Z[n][0]
def E(n): return Z[n][1]
def WT(n, src): return Z[n][0] + (src - Z[n][2])
DUR = Z['END']
KLIP = os.path.join(B, 'klip', 'J_vaas.mp4')
S = [('soru', 0.0, L('c2') - 0.35), ('caligula', L('c2') - 0.35, L('c3') - 0.3), ('suet', L('c3') - 0.3, L('c5') - 0.4),
     ('boyun', L('c5') - 0.4, L('c7') - 0.3), ('abarti', L('c7') - 0.3, L('c8') - 0.4), ('simge', L('c8') - 0.4, L('c10') - 0.4),
     ('vaas', L('c10') - 0.4, L('KLIP') - 0.2), ('klip', L('KLIP') - 0.2, E('KLIP') + 0.2), ('korku', E('KLIP') + 0.2, L('c14') - 0.5),
     ('amac', L('c14') - 0.5, L('c17') - 0.4), ('saf', L('c17') - 0.4, DUR)]
VSUB = [(0.38, 4.9, 'Ama deliliğin tanımı...'), (4.95, 13.0, 'Delilik, aynı lanet şeyi tekrar tekrar yapmaktır.'),
        (14.2, 16.0, 'Bir şeylerin değişmesini beklemek.'), (17.05, 19.6, 'İşte delilik bu.')]

def SOFTMASK():
    def mk():
        m = Image.new('L', (1080, 110), 0); ImageDraw.Draw(m).rounded_rectangle([30, 12, 1050, 98], 30, fill=255); return m.filter(ImageFilter.GaussianBlur(9))
    return C('k5_softm', mk)
_clip = {}
def clip_frame(tc):
    if 'f' not in _clip:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', KLIP, '-vf', f'scale={W}:{H},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        n = len(raw) // (W * H * 3); _clip['f'] = [Image.frombytes('RGB', (W, H), raw[k * W * H * 3:(k + 1) * W * H * 3]) for k in range(n)]
    fr = _clip['f']; return fr[max(0, min(int(tc * FPS), len(fr) - 1))].convert('RGBA')
def VAAS_STILL():  # klibin son (aydınlık) karesi, arka plan için
    def mk():
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '19.2', '-i', KLIP, '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        return Image.frombytes('RGB', (W, H), raw)
    return C('vaas_still', mk)
HEAD = lambda: I('caligula_getty.jpg')
def HEAD_WIDE(): return C('k5_headw', lambda: HEAD().crop((0, 700, 3285, 2548)))   # yüz, yatay kadraj
def HEAD_RIGHT():  # heykel sağda, solda yazıya yer
    def mk():
        h = HEAD(); s_ = 1180 / h.height; hh = h.resize((int(h.width * s_), 1180), Image.LANCZOS)
        im = Image.new('RGB', (W, H), (16, 17, 20)); m = Image.linear_gradient('L').rotate(90).resize((hh.width, hh.height)).point(lambda p: min(255, p * 3))
        im.paste(hh, (1020, -40), m); return im
    return C('k5_headr', mk)
def FORUM_WIDE(): return C('k5_forw', lambda: I('caligula_forum.png').crop((0, 260, 901, 767)))

def frame(t):
    sc = next(s for s in S if s[1] <= t < s[2]) if t < DUR else S[-1]
    n, a, b = sc
    if n == 'soru':
        img = push(BL('k5b_head', HEAD_WIDE(), dark=0.72, sat=0.3), t, a, b, 1.0, 1.05)
        T(img, t, L('c1'), (960, 450), 'Peki ya', 40, SOFT)
        T(img, t, L('c1') + 0.5, (960, 570), 'HİÇ BAHANESİ OLMAYAN?', 80, WHITE, 'Light', 'mm', 12, d=1.0)
    elif n == 'caligula':
        img = BG('k5b_head2', HEAD_WIDE(), blur=40, dark=0.62, sat=0.35).copy()
        INSET(img, t, a + 0.2, HEAD().crop((300, 450, 3000, 3950)), (330, 140, 900, 880), sat=0.95, dark=0.05)
        CAP(img, t, a + 0.8, 615, 915, 'Caligula portre başı · Getty Müzesi')
        T(img, t, L('c2'), (1330, 400), 'Roma imparatoru', 36, SOFT)
        DIV(img, t, L('c2') + 0.6, 1330, 490, 330, 'CALİGULA', 40)
        T(img, t, L('c2') + 1.1, (1330, 590), 'Milattan sonra 37 – 41', 30, FAINT)
    elif n == 'suet':
        # 19 Ara: "…Caligula, Romalı tarihçi Suetonius'a göre…" tek cümle; sahne değişmesin. Caligula portresi kalır,
        # yalnız sağdaki yazı yumuşakça Suetonius'a döner (Ömer: arada animasyon girip akışı bozuyordu).
        a0 = L('c2') - 0.35
        img = BG('k5b_head2', HEAD_WIDE(), blur=40, dark=0.62, sat=0.35).copy()
        INSET(img, t, a0 + 0.2, HEAD().crop((300, 450, 3000, 3950)), (330, 140, 900, 880), sat=0.95, dark=0.05)
        CAP(img, t, a0 + 0.8, 615, 915, 'Caligula portre başı · Getty Müzesi')
        h = 1 - A(t, a, 0.4)
        if h > 0:
            T(img, t, L('c2'), (1330, 400), 'Roma imparatoru', 36, SOFT, alpha=int(255 * h))
            T(img, t, L('c2'), (1330, 490), 'CALİGULA', 40, WHITE, 'Light', 'mm', 8, alpha=int(255 * h))
            T(img, t, L('c2'), (1330, 590), 'Milattan sonra 37 – 41', 30, FAINT, alpha=int(255 * h))
        g = 1 - A(t, L('c4') - 0.35, 0.35)
        if g > 0:
            T(img, t, L('c3') + 0.1, (1330, 380), 'Romalı tarihçi', 34, SOFT, alpha=int(255 * g))
            DIV(img, t, L('c3') + 0.8, 1330, 470, 330, 'SUETONİUS', 34)
            T(img, t, L('c3') + 2.0, (1330, 580), 'cellatlarına şöyle emir verirdi:', 34, SOFT, alpha=int(255 * g))
        if t >= L('c4') - 0.35:
            T(img, t, L('c4'), (1330, 560), '"Öyle vur ki,', 56, WHITE)
            KN.K(img, t, L('c4') + 0.9, [('öldüğünü', 'n'), ('hissetsin."', 'b', RED)], (1330, 650), 56, 'rise', 0.15)
    elif n == 'boyun':
        img = push(BG('k5_forum', FORUM_WIDE(), blur=0, dark=0.15, sat=0.75), t, a, b, 1.0, 1.08)
        GRAD(img, 'bottom', 0.6, 0.95)
        TT(img, t, L('c5'), L('c6') - 0.2, (960, 820), 'Bir gün de kalabalığa kızıp şöyle dediği anlatılır:', 38, SOFT)
        if t >= L('c6') - 0.2:
            T(img, t, L('c6'), (960, 780), '"Keşke Roma halkının', 54, WHITE)
            KN.K(img, t, WT('c6', 21.60), [('tek bir', 'n'), ('boynu', 'b', RED), ('olsaydı."', 'n')], (960, 870), 62, 'rise', 0.12)
        credit(img, 'LODOVICO POGLIAGHI · CALİGULA FORUMDA · YAKLAŞIK 1885')
    elif n == 'abarti':
        img = push(BL('k5b_forum', FORUM_WIDE(), dark=0.74, sat=0.3), t, a, b, 1.0, 1.04)
        T(img, t, L('c7'), (960, 420), 'Bugün tarihçiler', 38, SOFT)
        T(img, t, L('c7') + 0.9, (960, 520), 'bu hikâyelerin bir kısmının', 46, WHITE)
        T(img, t, WT('c7', 30.00), (960, 620), 'ABARTILDIĞINI DÜŞÜNÜYOR', 64, GOLD, 'Light', 'mm', 10, d=1.0)
    elif n == 'simge':
        img = push(BG('k5_headsh', HEAD_RIGHT(), blur=0, dark=0.1, sat=0.85), t, a, b, 1.0, 1.06, 0.75, 0.4)
        GRAD(img, 'left', 0.6, 0.9)
        T(img, t, L('c8'), (560, 380), 'Ama Caligula', 42, SOFT)
        T(img, t, L('c8') + 0.9, (560, 450), 'bir şeyin simgesi oldu:', 42, SOFT)
        T(img, t, L('c9'), (560, 580), 'SINIRSIZ GÜÇ', 84, WHITE, 'Light', 'mm', 12, d=1.0)
        KN.K(img, t, WT('c9', 2.85), [('ve o gücü', 'n'), ('acı vermek', 'b', RED), ('için kullanmak.', 'n')], (560, 690), 44, 'rise', 0.1)
        credit(img, 'CALİGULA PORTRE BAŞI · GETTY MÜZESİ')
    elif n == 'vaas':
        img = push(BL('k5b_vaas', VAAS_STILL(), dark=0.62, sat=0.4), t, a, b, 1.0, 1.05)
        DIV(img, t, L('c10') + 0.2, 960, 380, 330, 'FAR CRY 3 · 2012', 26)
        T(img, t, WT('c10', 41.3), (960, 500), 'VAAS', 110, WHITE, 'ExtraLight', 'mm', 24, d=1.0)
        T(img, t, L('c11'), (960, 620), 'Esirine deliliğin tanımını anlatıyor.', 38, SOFT)
    elif n == 'klip':
        img = clip_frame(t - a)
        # oyunun kendi İngilizce altyazısı: yumuşak kenarlı bulanıklıkla silinir (kutu yok)
        bx = (420, 880, 1500, 990); reg = img.crop((420, 770, 1500, 880)).filter(ImageFilter.GaussianBlur(22)); reg = Image.blend(reg, Image.new('RGBA', reg.size, (8, 9, 12, 255)), 0.3)  # üstteki şeritten
        img.paste(Image.composite(reg, img.crop(bx), SOFTMASK()), bx[:2])
        KSUB(img, t - a, 'FAR CRY 3 · UBISOFT · 2012', VSUB)
    elif n == 'korku':
        img = push(BL('k5b_vaas2', VAAS_STILL(), dark=0.74, sat=0.3), t, a, b, 1.0, 1.04)
        T(img, t, L('c12'), (960, 410), 'Asıl korkunç olan sözleri değil.', 40, SOFT)
        T(img, t, L('c13'), (960, 530), 'ONU HİÇBİR ŞEYİN', 66, WHITE, 'Light', 'mm', 10, d=1.0)
        T(img, t, WT('c13', 73.90), (960, 625), 'DURDURAMAYACAĞINI', 66, RED, 'Light', 'mm', 10, d=1.0)
        T(img, t, WT('c13', 74.75), (960, 720), 'bilmesi.', 40, SOFT)
    elif n == 'amac':
        img = push(BL('k5b_head3', HEAD_WIDE(), dark=0.8, sat=0.2), t, a, b, 1.0, 1.05)
        g = 1 - A(t, L('c16') - 0.3, 0.3)
        if g > 0:
            T(img, t, L('c14'), (760, 520), 'Bahanesi yok.', 56, WHITE, alpha=int(255 * g))
            T(img, t, L('c15'), (1180, 520), 'Amacı yok.', 56, WHITE, alpha=int(255 * g))
        if t >= L('c16') - 0.3:
            KN.K(img, t, L('c16'), [('Zulmün kendisi', 'n'), ('amaç.', 'b', RED)], (960, 530), 80, 'rise', 0.15)
    else:  # saf
        img = push(BL('k5b_forum2', FORUM_WIDE(), dark=0.76, sat=0.25), t, a, b, 1.0, 1.05)
        g = 1 - A(t, L('c19') - 0.35, 0.35)
        if g > 0:
            T(img, t, L('c17'), (960, 410), 'Çoğumuz buna', 40, SOFT, alpha=int(255 * g))
            T(img, t, WT('c17', 82.75), (960, 520), 'SAF KÖTÜLÜK', 96, WHITE, 'Light', 'mm', 16, d=1.0, alpha=int(255 * g))
            T(img, t, WT('c17', 83.60), (960, 615), 'deriz.', 40, SOFT, alpha=int(255 * g))
            T(img, t, L('c18'), (960, 720), 'Ve içimiz biraz rahatlar.', 36, FAINT, alpha=int(255 * g))
        if t >= L('c19') - 0.35:
            T(img, t, L('c19'), (960, 450), 'Çünkü kötülük böyle bir şeyse,', 44, SOFT)
            KN.K(img, t, WT('c19', 95.55), [('bizden çok', 'n'), ('uzakta', 'b', GOLD), ('demektir.', 'n')], (960, 570), 64, 'rise', 0.12)
    k = min(ss((t - a) / 0.35) if a > 0 else ss(t / 0.5), 1 - ss((t - (b - 0.35)) / 0.35))
    if n == 'klip': k = min(1.0, ss((t - a) / 0.25))
    if n == 'caligula': k = min(1.0, ss((t - a) / 0.35))   # Suetonius'a karartmadan geçer (tek cümle)
    if n == 'suet': k = min(1.0, 1 - ss((t - (b - 0.35)) / 0.35))
    if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
    return img.convert('RGB')

if __name__ == '__main__':
    out = os.path.join(B, 'k5_video.mp4')
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    if len(sys.argv) > 3: out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, DUR)
