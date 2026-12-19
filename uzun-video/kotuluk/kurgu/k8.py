# Kötülük videosu, KAYIT 8 (Milgram ve kapanış), ferah tarz. Ses: Ömer'in kaydı y715 (zaman8.py -> k8_zaman.json).
# Görseller gorsel/k8/ (künye meta.json): Yale eski kampüs (CC BY-SA 4.0), Milgram 1974 (kamu malı), deney ilanı 1961 (kamu malı),
# deney şeması (Fred the Oyster, CC BY-SA 4.0). Klip: klip/K_milgram.mp4 (Obedience, 1962; TELİF, test kanalında denenecek).
# Şok jeneratörü paneli ve varyasyon oranları kodla çizilir (oranlar: Milgram 1974, Obedience to Authority).
# Kullanım: python3 k8.py [a b out]  -> k8_video.mp4
import os, sys, subprocess, json
from PIL import Image, ImageFile, ImageDraw
ImageFile.LOAD_TRUNCATED_IMAGES = True
from ferah import *
from k2 import T, TT, CAP, BG, BL, push, GRAD, INSET, DIV, C, A, ss, eo, cl, FPS, JOKER
import kinetic as KN

G8 = os.path.join(B, 'gorsel', 'k8')
def I(n, d=G8): return C('k8' + d + n, lambda: Image.open(os.path.join(d, n)).convert('RGB'))
def IG(sub, n): return I(n, os.path.join(B, 'gorsel', sub))
GOLD = KN.GOLD
Z = json.load(open(os.path.join(B, 'k8_zaman.json')))
def L(n): return Z[n][0]
def E(n): return Z[n][1]
DUR = Z['END']
KLIP = os.path.join(B, 'klip', 'K_milgram.mp4')
S = [('yale', 0.0, L('psi') - 0.2), ('milgram', L('psi') - 0.2, L('f2') - 0.45), ('ilan', L('f2') - 0.45, L('f3') - 0.45),
     ('panel', L('f3') - 0.45, L('f6') - 0.5), ('sema', L('f6') - 0.5, L('f9') - 0.45), ('onluk', L('f9') - 0.45, L('KLIP') - 0.2),
     ('klip', L('KLIP') - 0.2, E('KLIP') + 0.2), ('sonuna', E('KLIP') + 0.2, L('f12') - 0.6), ('degil', L('f12') - 0.6, L('f16') - 0.5),
     ('az', L('f16') - 0.5, L('f18') - 0.45), ('oran', L('f18') - 0.45, L('f22') - 0.55), ('ortam', L('f22') - 0.55, L('f26') - 0.6),
     ('baslik', L('f26') - 0.6, L('f30') - 0.5), ('uzak', L('f30') - 0.5, L('f31') - 0.4), ('zor', L('f31') - 0.4, L('f32') - 0.4),
     ('bina', L('f32') - 0.4, L('f33') - 0.5), ('hayir', L('f33') - 0.5, L('f35') - 0.6), ('melek', L('f35') - 0.6, L('f40') - 0.7),
     ('cta', L('f40') - 0.7, L('f42') - 0.5), ('soru', L('f42') - 0.5, DUR)]
XF = {'milgram'}   # cümle ortası: siyaha inmeden geçilir
def fade_out(t, at, d=0.3): return 1 - A(t, at, d)

_clip = {}
def clip_frame(tc):
    if 'f' not in _clip:
        w, h = 800, 600
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', KLIP, '-vf', f'crop=280:200:8:4,scale={w}:{h}:flags=lanczos,fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        n = len(raw) // (w * h * 3); _clip['f'] = [Image.frombytes('RGB', (w, h), raw[k * w * h * 3:(k + 1) * w * h * 3]) for k in range(n)]
    fr = _clip['f']; return fr[max(0, min(int(tc * FPS), len(fr) - 1))]
def CLIPBG(): return C('k8_clipbg', lambda: bg(clip_frame(2.0), blur=40, dark=0.7, sat=0.4))

# ---- şok jeneratörü (kodla): 30 anahtar, 15-450 volt ----
GRP = ['HAFİF', 'ORTA', 'GÜÇLÜ', 'ÇOK GÜÇLÜ', 'YOĞUN', 'AŞIRI YOĞUN', 'TEHLİKE: AĞIR', 'XXX']
def PANEL(img, lit, y0=300, alpha=1.0):
    """lit: kaç anahtarın yandığı (0-30, ondalık olabilir)."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, x1 = 210, 1710; d.rounded_rectangle([x0 - 40, y0 - 70, x1 + 40, y0 + 190], 14, fill=(28, 30, 34, int(235 * alpha)), outline=(90, 92, 96, int(200 * alpha)), width=2)
    step = (x1 - x0) / 29
    for i in range(30):
        x = x0 + i * step; on = min(1.0, max(0.0, lit - i))
        col = (int(60 + 180 * on), int(40 + 20 * on), int(36 + 10 * on), int(255 * alpha))
        d.ellipse([x - 9, y0 - 9, x + 9, y0 + 9], fill=col)
        if on > 0: d.ellipse([x - 20, y0 - 20, x + 20, y0 + 20], outline=(240, 90, 70, int(90 * on * alpha)), width=3)
        d.rounded_rectangle([x - 12, y0 + 40, x + 12, y0 + 92], 5, fill=(16, 17, 20, int(255 * alpha)), outline=(120, 120, 124, int(180 * alpha)))
    img.alpha_composite(lay)
    for i in range(30):
        if i % 3 == 0 or i == 29: text(img, (round(x0 + i * step), y0 + 125), f'{15 * (i + 1)}', 18, SOFT, 'Regular', 'mm', 0, int(220 * alpha))
    for g in range(8):
        a_, b_ = g * 4, min(29, g * 4 + 3)
        cx = round(x0 + (a_ + b_) / 2 * step); text(img, (cx, y0 - 42), GRP[g], 15, RED if g >= 6 else FAINT, 'Regular', 'mm', 3, int(230 * alpha))
    text(img, (W // 2, y0 + 165), 'VOLT', 15, FAINT, 'Regular', 'mm', 8, int(200 * alpha))

FR = ['üçte ikisi', 'beşte biri', 'onda biri']   # Milgram 1974: ana deney 26/40; telefonla yaklaşık beşte bir; iki kişi reddedince 4/40
def BARS(img, t, items, y0=330):
    # (etiket, yüzde, başlangıç zamanı)
    for k, (lab, p, t0) in enumerate(items):
        u = eo((t - t0) / 1.1)
        if u <= 0: continue
        y = y0 + k * 150; al = int(255 * min(1, (t - t0) / 0.4))
        text(img, (360, y), lab, 30, WHITE, 'Light', 'lm', 0, al)
        wbar = 900 * p / 100 * u; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rectangle([360, y + 34, 1260, y + 44], fill=(255, 255, 255, 30))
        d.rectangle([360, y + 34, 360 + wbar, y + 44], fill=(*(GOLD if k == 0 else RED), al)); img.alpha_composite(lay)
        text(img, (1300, y + 39), FR[k], 36, GOLD if k == 0 else RED, 'Light', 'lm', 0, al)

def JK():   # Kara Şövalye, Joker'in ekrandaki yüzü (gözler görünür kare), H_alfred_ham 1,6 sn
    def mk():
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1.6', '-i', os.path.join(B, 'klip', 'H_alfred_ham.mp4'), '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        return Image.frombytes('RGB', (W, H), raw).crop((420, 200, 980, 860))
    return C('k8_jk', mk)
CAB = lambda: C('k8_cab', lambda: Image.open(os.path.join(B, 'cabanel.jpg')).convert('RGB'))
def MELEK(t, a, b):
    im = CAB(); cw, ch = im.size; u = ss((t - a) / (b - a))
    w0, w1 = cw, 1150; cx0, cy0, cx1, cy1 = cw / 2, ch / 2, 1340, 850
    w_ = w0 + (w1 - w0) * u; h_ = w_ * 9 / 16; cx = cx0 + (cx1 - cx0) * u; cy = cy0 + (cy1 - cy0) * u
    box = (cx - w_ / 2, max(0, cy - h_ / 2), cx + w_ / 2, max(0, cy - h_ / 2) + h_)
    return im.transform((W, H), Image.EXTENT, box, Image.BICUBIC).convert('RGBA')

def scene(n, a, b, t):
    if n == 'yale':
        img = push(BG('k8_yale', I('yale.jpg'), blur=0, dark=0.25, sat=0.6), t, a, b, 1.0, 1.06)
        GRAD(img, 'left', 0.62, 0.96)
        T(img, t, L('f1'), (520, 420), '1961', 96, WHITE, 'ExtraLight', 'mm', 20, d=1.0)
        T(img, t, L('f1') + 1.0, (520, 520), 'AMERİKA · YALE ÜNİVERSİTESİ', 30, GOLD, 'Light', 'mm', 10, d=1.0)
        credit(img, 'YALE ÜNİVERSİTESİ ESKİ KAMPÜS · FOTOĞRAF: POLITOLOGISTA · CC BY-SA 4.0')
    elif n == 'milgram':
        img = BG('k8b_mil', I('milgram1974.jpg'), blur=40, dark=0.66, sat=0.2).copy()
        INSET(img, t, a, I('milgram1974.jpg').crop((0, 300, 2032, 2900)), (380, 130, 900, 860), sat=1.0, dark=0.05)
        CAP(img, t, a + 0.5, 640, 900, 'Stanley Milgram · 1974')
        T(img, t, L('psi'), (1340, 380), 'Psikolog', 34, SOFT)
        DIV(img, t, L('psi') + 0.5, 1340, 470, 330, 'STANLEY MILGRAM', 40)
        T(img, t, L('psi') + 1.1, (1340, 565), '1933 – 1984', 28, FAINT)
        KN.K(img, t, L('psi') + 1.6, [('bir', 'n'), ('deney', 'b', GOLD), ('yaptı.', 'n')], (1340, 690), 46, 'rise', 0.1)
    elif n == 'ilan':
        img = BG('k8b_ilan', I('ilan.png'), blur=40, dark=0.7, sat=0.2).copy()
        INSET(img, t, a + 0.2, I('ilan.png').crop((0, 0, 633, 700)), (420, 140, 880, 860), sat=1.0, dark=0.1)
        CAP(img, t, a + 0.8, 650, 900, 'Deneyin gazete ilanı · New Haven · 1961')
        T(img, t, L('f2'), (1340, 380), 'Gönüllülere,', 40, WHITE)
        T(img, t, L('f2') + 0.9, (1340, 450), 'yan odadaki birine,', 40, WHITE)
        T(img, t, L('f2') + 2.0, (1340, 560), 'her yanlış cevapta', 34, SOFT)
        KN.K(img, t, L('f2') + 2.9, [('elektrik', 'b', GOLD), ('vermeleri söylendi.', 'n')], (1340, 640), 44, 'rise', 0.1)
    elif n in ('panel', 'sonuna', 'zor'):
        img = push(BL('k8b_clip', clip_frame(2.0), dark=0.82, sat=0.3), t, a, b, 1.0, 1.04)
        if n == 'panel':
            PANEL(img, 1 + 21 * eo((t - L('f3')) / 4.5), 300)
            T(img, t, L('f3'), (960, 640), 'Voltaj her seferinde arttı.', 44, WHITE)
            T(img, t, L('f4'), (960, 730), 'Yan odadan bağırışlar geldi.', 38, SOFT)
            KN.K(img, t, L('f5'), [('Duvarlara', 'n'), ('vuruldu.', 'b', RED)], (960, 830), 50, 'rise', 0.12)
        elif n == 'sonuna':
            PANEL(img, 22 + 8 * eo((t - L('f10') - 1.5) / 2.5), 300)
            T(img, t, L('f10'), (960, 640), 'Gönüllülerin', 36, SOFT)
            KN.K(img, t, L('f10') + 0.75, [('üçte ikiye yakını', 'b', GOLD), ('en sona kadar gitti.', 'n')], (960, 720), 46, 'rise', 0.1)
            T(img, t, L('f11'), (960, 850), '450 VOLTA KADAR', 64, RED, 'Light', 'mm', 14, d=1.0)
            T(img, t, L('f11') + 0.8, (960, 950), 'Milgram, 1963: 40 gönüllüden 26\'sı', 22, FAINT, 'Regular')
        else:
            PANEL(img, 0.0, 300, alpha=0.55)
            T(img, t, L('f31'), (960, 620), 'Zor olan,', 36, SOFT)
            T(img, t, L('f31') + 1.15, (960, 700), 'Milgram\'ın odasında o düğmenin başında oturanın,', 38, WHITE)
            KN.K(img, t, L('f31') + 4.4, [('kendimiz', 'b', GOLD), ('olabileceğini kabul etmek.', 'n')], (960, 800), 52, 'rise', 0.12)
    elif n == 'sema':
        img = BG('k8b_sema', I('sema.png'), blur=40, dark=0.78, sat=0.3).copy()
        INSET(img, t, a + 0.2, I('sema.png'), (380, 120, 920, 806), sat=0.9, dark=0.05)
        CAP(img, t, a + 0.8, 650, 860, 'E: deneyci · T: gönüllü · L: oyuncu')
        text(img, (650, 895), 'ŞEMA: FRED THE OYSTER · CC BY-SA 4.0', 13, FAINT, 'Regular', 'mm', 4, 200)
        T(img, t, L('f6'), (1410, 380), 'Aslında elektrik falan yoktu.', 38, WHITE)
        T(img, t, L('f7'), (1410, 480), 'Yan odadaki adam', 34, SOFT)
        KN.K(img, t, L('f7') + 1.0, [('sadece bir', 'n'), ('oyuncuydu.', 'b', GOLD)], (1410, 545), 40, 'rise', 0.1)
        T(img, t, L('f8'), (1410, 670), 'Ama gönüllüler bunu bilmiyordu.', 34, SOFT)
    elif n == 'onluk':
        img = push(CLIPBG().copy(), t, a, b, 1.0, 1.04)
        T(img, t, L('f9'), (960, 470), 'Beyaz önlüklü bir adam,', 46, WHITE)
        T(img, t, L('f9') + 1.6, (960, 570), 'sadece şunu söylüyordu:', 40, SOFT)
    elif n == 'klip':
        img = CLIPBG().copy(); tc = t - L('KLIP')
        fr = clip_frame(max(0, tc)).convert('RGBA'); img.alpha_composite(fr, (560, 150))
        hair(img, 560, 145, 1360, 60); hair(img, 560, 755, 1360, 60)
        text(img, (60, 56), 'OBEDIENCE · STANLEY MILGRAM · 1962', 15, FAINT, 'Regular', 'lm', 6, 210)
        for a_, b_, s_ in [(0.35, 2.35, 'Deney, devam etmenizi gerektiriyor, öğretmen.'), (2.4, 3.9, 'Üç yüz otuz volt.')]:
            if a_ <= tc < b_:
                al = min(1, (tc - a_) / 0.12, (b_ - tc) / 0.12); text(img, (960, 850), s_, 40, WHITE, 'Light', 'mm', 0, int(255 * al))
    elif n == 'degil':
        img = push(BL('k8b_mil2', I('milgram1974.jpg'), dark=0.86, sat=0.2), t, a, b, 1.0, 1.04)
        T(img, t, L('f12'), (960, 330), 'Onlar sadist değildi.', 44, WHITE)
        T(img, t, L('f13'), (960, 420), 'Psikopat değildi.', 44, WHITE)
        T(img, t, L('f14'), (960, 510), 'Hatta bir davaya bile inanmıyorlardı.', 38, SOFT)
        KN.K(img, t, L('f15'), [('Sadece biri onlara', 'n'), ('"devam"', 'b', GOLD), ('demişti.', 'n')], (960, 680), 60, 'rise', 0.12)
    elif n == 'az':
        img = BG('k8b_mil3', I('milgram1974.jpg'), blur=40, dark=0.7, sat=0.2).copy()
        INSET(img, t, a + 0.2, I('milgram1974.jpg').crop((0, 300, 2032, 2900)), (380, 130, 900, 860), sat=1.0, dark=0.05)
        T(img, t, L('f16'), (1340, 420), 'Ama deneyin daha az bilinen', 38, WHITE)
        T(img, t, L('f16') + 1.3, (1340, 490), 'bir tarafı var.', 38, WHITE)
        KN.K(img, t, L('f17'), [('Milgram deneyi', 'n'), ('onlarca', 'b', GOLD), ('farklı biçimde tekrarladı.', 'n')], (1380, 620), 32, 'rise', 0.1)
    elif n == 'oran':
        img = push(BL('k8b_clip2', clip_frame(2.0), dark=0.86, sat=0.2), t, a, b, 1.0, 1.03)
        text(img, (360, 200), 'SONUNA KADAR GİDENLER', 22, FAINT, 'Regular', 'lm', 8, int(255 * A(t, a + 0.2, 0.5)))
        BARS(img, t, [('Deneyci odada', 65, a + 0.3), ('Talimatlar telefonla', 21, L('f20')), ('Yanında reddeden iki kişi', 10, L('f21') + 4.5)], 300)
        T(img, t, L('f18'), (960, 820), 'Deneyi yöneten adam odadan çıkıp, talimatları telefonla verdiğinde', 30, SOFT, alpha=int(255 * fade_out(t, L('f21') - 0.3)))
        if t >= L('f21') - 0.3: T(img, t, L('f21'), (960, 820), 'Yanına devam etmeyi reddeden iki kişi oturtulduğunda', 30, SOFT)
        text(img, (W - 60, H - 50), 'MILGRAM, OBEDIENCE TO AUTHORITY, 1974', 13, FAINT, 'Regular', 'rm', 5, 200)
    elif n == 'ortam':
        img = push(BL('k8b_clip3', clip_frame(2.0), dark=0.88, sat=0.2), t, a, b, 1.0, 1.04)
        g = fade_out(t, L('f24') - 0.35)
        if g > 0:
            T(img, t, L('f22'), (960, 450), 'Yani düğmeye basan elin arkasında,', 42, WHITE, alpha=int(255 * g))
            T(img, t, L('f23'), (960, 540), 'çoğu zaman bir kötülük yoktu.', 42, SOFT, alpha=int(255 * g))
        if t >= L('f24') - 0.35:
            KN.K(img, t, L('f24'), [('Bir', 'n'), ('ortam', 'b', GOLD), ('vardı.', 'n')], (960, 420), 84, 'rise', 0.15)
            KN.K(img, t, L('f25'), [('Ve birinin', 'n'), ('hayır', 'b', GOLD), ('demesi,', 'n')], (960, 590), 46, 'rise', 0.1)
            T(img, t, L('f25') + 2.0, (960, 670), 'o ortamı değiştirmeye yetiyordu.', 42, WHITE)
    elif n == 'baslik':
        img = push(BL('k8b_cab', CAB(), dark=0.8, sat=0.3), t, a, b, 1.0, 1.04)
        g = fade_out(t, L('f28') - 0.35)
        if g > 0:
            T(img, t, L('f26'), (960, 420), 'Başlıkta bir soru sorduk:', 36, SOFT, alpha=int(255 * g))
            T(img, t, L('f27'), (960, 540), 'BAZI İNSANLARI KÖTÜ YAPAN NE?', 64, WHITE, 'Light', 'mm', 10, d=1.0, alpha=int(255 * g))
        if t >= L('f28') - 0.35:
            T(img, t, L('f28'), (960, 440), 'Belki de soru yanlış.', 50, WHITE)
            KN.K(img, t, L('f29'), [('Belki', 'n'), ('"bazı insanlar"', 'b', GOLD), ('diye bir şey yok.', 'n')], (960, 570), 50, 'rise', 0.12)
    elif n == 'uzak':
        img = push(BL('k8b_cab2', CAB(), dark=0.86, sat=0.2), t, a, b, 1.0, 1.03)
        for k, (im, lab, dt) in enumerate([(IG('k2', 'vlad_ambras.jpg'), 'VOYVODA', 0.07), (IG('k5', 'caligula_getty.jpg'), 'CALIGULA', 0.97), (JK(), 'JOKER', 2.07)]):
            cx = 480 + k * 480; t0 = L('f30') + dt
            INSET(img, t, t0, im, (cx - 170, 200, cx + 170, 640), sat=0.6, dark=0.2)
            T(img, t, t0 + 0.2, (cx, 690), lab, 26, SOFT, 'Light', 'mm', 10)
        KN.K(img, t, L('f30') + 2.8, [('uzakta', 'b', GOLD), ('tutmak kolay.', 'n')], (960, 830), 56, 'rise', 0.12)
    elif n == 'bina':
        img = push(BL('k8b_ant', Image.open(os.path.join(B, 'gorsel', 'antakya_gece.jpg')).convert('RGB'), dark=0.66, sat=0.4), t, a, b, 1.0, 1.05)
        T(img, t, L('f32'), (960, 430), 'Ya da o binayı yaparken,', 42, SOFT)
        KN.K(img, t, L('f32') + 1.85, [('"Ben sadece', 'n'), ('işimi', 'b', GOLD), ('yaptım"', 'n')], (960, 550), 64, 'rise', 0.12)
        T(img, t, L('f32') + 3.4, (960, 650), 'diyenin.', 38, SOFT)
    elif n == 'hayir':
        img = push(BL('k8b_clip4', clip_frame(2.0), dark=0.86, sat=0.2), t, a, b, 1.0, 1.04)
        T(img, t, L('f33'), (960, 420), 'Ama aynı oda bize başka bir şey de gösteriyor.', 40, SOFT)
        KN.K(img, t, L('f34'), [('Hayır', 'b', GOLD), ('diyen biri,', 'n')], (960, 560), 64, 'rise', 0.12)
        T(img, t, L('f34') + 1.3, (960, 660), 'yanındakileri de durdurabiliyor.', 44, WHITE)
    elif n == 'melek':
        img = MELEK(t, a, b); GRAD(img, 'bottom', 0.45, 0.9)
        seq = [('f35', 'Başta gördüğümüz o düşmüş meleğe dönelim.', SOFT, 'f36'), ('f36', 'Öfkeyle bakıyor.', WHITE, 'f37'), ('f37', 'Ama ağlıyor.', GOLD, 'f38'),
               ('f38', 'Belki öfkesi bize değildir.', WHITE, 'f39'), ('f39', 'Belki bize bir şey gösteriyordur.', WHITE, None)]
        for k_, s_, c_, nx in seq:
            if L(k_) - 0.1 <= t and (nx is None or t < L(nx) - 0.1):
                g = 1.0 if nx is None else fade_out(t, L(nx) - 0.35)
                T(img, t, L(k_), (960, 900), s_, 46, c_, alpha=int(255 * g))
        credit(img, 'ALEXANDRE CABANEL · DÜŞMÜŞ MELEK · 1847')
    elif n == 'cta':
        img = push(BL('k8b_cab3', CAB(), dark=0.86, sat=0.25), t, a, b, 1.0, 1.03)
        T(img, t, L('f40'), (960, 470), 'Videoyu beğendiysen,', 40, SOFT)
        KN.K(img, t, L('f41') + 2.0, [('kanala', 'n'), ('abone', 'b', GOLD), ('olabilirsin.', 'n')], (960, 570), 50, 'rise', 0.1)
    else:  # soru
        img = push(BL('k8b_cab4', CAB(), dark=0.9, sat=0.2), t, a, b, 1.0, 1.04)
        T(img, t, L('f42'), (960, 430), 'Peki sen olsan,', 46, SOFT)
        KN.K(img, t, L('f42') + 1.4, [('o', 'n'), ('düğmeye', 'b', GOLD), ('basar mıydın?', 'n')], (960, 550), 76, 'rise', 0.15)
        T(img, t, L('f43'), (960, 700), 'Yorumlarda buluşalım.', 32, FAINT)
    return img

def frame(t):
    i = next(j for j, s in enumerate(S) if s[1] <= t < s[2]) if t < DUR else len(S) - 1
    n, a, b = S[i]
    img = scene(n, a, b, t)
    if n in XF and t < a + 0.4:
        pn, pa, pb = S[i - 1]; img = Image.blend(scene(pn, pa, pb, t), img, ss((t - a) / 0.4))
    nxt = S[i + 1][0] if i + 1 < len(S) else None
    k_in = 1.0 if n in XF else (min(1.0, ss((t - a) / 0.25)) if n == 'klip' else (ss((t - a) / 0.35) if a > 0 else ss(t / 0.5)))
    k_out = 1.0 if nxt in XF else (1 - ss((t - (b - 0.35)) / 0.35) if nxt else 1 - ss((t - (b - 1.5)) / 1.5))
    k = min(k_in, k_out)
    if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
    return img.convert('RGB')

if __name__ == '__main__':
    out = os.path.join(B, 'k8_video.mp4')
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    if len(sys.argv) > 3: out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, DUR)
