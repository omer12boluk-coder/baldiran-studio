# Kötülük videosu, KAYIT 4 (İyilik adına), ferah tarz. Ses: Ömer'in kaydı (zaman4.py -> k4_zaman.json).
# Death Note klibi (klip/I_light.mp4) yoksa yerine işaretli bir kart çıkar; Ömer ekran kaydını gönderince klip oynar.
# Kullanım: python3 k4.py [a b out]  -> k4_video.mp4
import os, sys, subprocess, json, random
from PIL import Image, ImageDraw, ImageFilter
from ferah import *
import k2 as K
from k2 import T, TT, CAP, BG, BL, push, GRAD, REVEAL, INSET, DIV, H_, C, A, ss, eo, cl, FPS
import kinetic as KN

G4 = os.path.join(B, 'gorsel', 'k4')
def I(n): return C('k4' + n, lambda: Image.open(os.path.join(G4, n)).convert('RGB'))
GOLD = KN.GOLD
Z = json.load(open(os.path.join(B, 'k4_zaman.json')))
def L(n): return Z[n][0]
def E(n): return Z[n][1]
def WT(n, src): return Z[n][0] + (src - Z[n][2])   # satır içindeki bir kelimenin zamanı (kaynak saniyesinden)
DUR = Z['END']
S = [('gecis', 0.0, L('d1') - 0.35), ('defter', L('d1') - 0.35, L('KLIP') - 0.2), ('klip', L('KLIP') - 0.2, E('KLIP') + 0.2),
     ('tarih', E('KLIP') + 0.2, L('r2') - 0.2), ('robes', L('r2') - 0.2, L('r4') - 0.3), ('soz', L('r4') - 0.3, L('r6') - 0.4),
     ('deyis', L('r6') - 0.4, L('SUS')), ('giyotin', L('SUS'), L('r8') - 0.25), ('sayi', L('r8') - 0.25, L('r9') - 0.4),
     ('idam', L('r9') - 0.4, L('s1') - 0.5), ('ayna', L('s1') - 0.5, L('s5') - 0.5), ('son', L('s5') - 0.5, DUR)]
KLIP = os.path.join(B, 'klip', 'I_light.mp4')

def NOTE_COVER():
    # Death Note defteri: siyah kapak, ince beyaz yazı (kodla çizilir)
    def mk():
        im = Image.new('RGBA', (620, 860), (14, 14, 16, 255)); d = ImageDraw.Draw(im)
        rnd = random.Random(4)
        for _ in range(9000):  # deri dokusu
            x, y = rnd.randrange(620), rnd.randrange(860); g = rnd.randrange(16, 30); d.point((x, y), fill=(g, g, g + 2, 255))
        im = im.filter(ImageFilter.GaussianBlur(0.6)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 619, 859], outline=(60, 60, 64, 255), width=2)
        text(im, (310, 250), 'DEATH NOTE', 58, (226, 224, 218), 'ExtraLight', 'mm', 14, 255, shadow=False)
        d.line([(170, 300), (450, 300)], fill=(120, 120, 122, 255), width=1)
        return im
    return C('dncover', mk)
def NOTE_PAGE(k):
    # açık sayfa: çizgili kâğıt, k (0-1) oranında el yazısı satırı (isimler, okunmaz çizgiler)
    base = C('dnpage', lambda: _page())
    im = base.copy(); d = ImageDraw.Draw(im); rnd = random.Random(7)
    nrow = int(28 * k)
    for r in range(28):
        y = 96 + r * 27; x = 70; ln = rnd.uniform(0.35, 0.92) * 480
        if r >= nrow: break
        pts = []; xx = x
        while xx < x + ln:
            pts.append((xx, y - 2 + rnd.uniform(-5, 4))); xx += rnd.uniform(5, 11)
        d.line(pts, fill=(28, 24, 22, 230), width=2)
    return im
def _page():
    im = Image.new('RGBA', (620, 860), (226, 220, 204, 255)); d = ImageDraw.Draw(im)
    for r in range(30): d.line([(40, 98 + r * 27), (580, 98 + r * 27)], fill=(150, 160, 175, 120), width=1)
    d.line([(58, 40), (58, 840)], fill=(190, 90, 80, 140), width=1)
    return im
def NOTE_BG():
    def mk():
        im = Image.new('RGB', (W, H), (12, 12, 14)); c = NOTE_COVER().convert('RGB').resize((1240, 1720))
        im.paste(c, (340, -320)); return BG('dnbgb', im, blur=40, dark=0.55, sat=0.3)
    return C('dnbg', mk)

_clip = {}
def clip_frame(tc):
    if 'f' not in _clip:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', KLIP, '-vf', f'scale={W}:{H},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        n = len(raw) // (W * H * 3); _clip['f'] = [Image.frombytes('RGB', (W, H), raw[k * W * H * 3:(k + 1) * W * H * 3]) for k in range(n)]
    fr = _clip['f']; return fr[max(0, min(int(tc * FPS), len(fr) - 1))].convert('RGBA')

def KSUB(img, t, label, subs):
    # klip üstü Türkçe alt yazı (kutusuz) + sol üstte künye; subs = [(baş, son, yazı), ...] klip saniyesi
    GRAD(img, 'bottom', 0.3, 0.85)
    text(img, (60, 56), label, 15, FAINT, 'Regular', 'lm', 6, 210)
    for a_, b_, s_ in subs:
        if a_ <= t < b_:
            al = min(1, (t - a_) / 0.12, (b_ - t) / 0.12); text(img, (960, 950), s_, 40, WHITE, 'Light', 'mm', 0, int(255 * al))

def frame(t):
    sc = next(s for s in S if s[1] <= t < s[2]) if t < DUR else S[-1]
    n, a, b = sc
    if n == 'gecis':
        img = push(BL('k4b_cab', K.CAB(), dark=0.68, focus=(500, 300, 2900, 1650)), t, a, b, 1.0, 1.04)
        T(img, t, L('g1'), (960, 450), 'Seçime bakınca', 40, SOFT)
        T(img, t, L('g1') + 1.2, (960, 570), 'İŞLER DAHA DA KARIŞIYOR', 76, WHITE, 'Light', 'mm', 12, d=1.0)
    elif n == 'defter':
        img = NOTE_BG().copy()
        # sol: defter. d5'te açılır, isimler çoğalır; d6'da sayfa kararır
        op = A(t, L('d5') - 0.3, 0.8)
        cov = NOTE_COVER(); y = 110 + (1 - eo((t - a) / 1.2)) * 30
        if op < 1: img.alpha_composite(cov if op <= 0 else Image.blend(cov, NOTE_PAGE(0), op), (250, int(y)))
        else:
            k = cl((t - L('d5')) / (E('d5') - L('d5') + 1.0)) ** 1.6
            pg = NOTE_PAGE(k)
            dk = A(t, L('d6'), 1.2) * 0.6
            if dk > 0: pg = Image.blend(pg, Image.new('RGBA', pg.size, (10, 10, 12, 255)), dk)
            img.alpha_composite(pg, (250, int(y)))
        cx = 1330
        g1 = 1 - A(t, L('d3') - 0.35, 0.35); g2 = 1 - A(t, L('d5') - 0.35, 0.35); g3 = 1 - A(t, L('d6') - 0.35, 0.35)
        if g1 > 0:
            DIV(img, t, L('d1') + 0.2, cx, 300, 330, 'DEATH NOTE · 2006', 24)
            T(img, t, WT('d1', 9.30), (cx, 400), 'Light Yagami', 58, WHITE, alpha=int(255 * g1))
            T(img, t, WT('d1', 11.84), (cx, 490), 'adını yazdığı herkesi', 34, SOFT, alpha=int(255 * g1))
            T(img, t, WT('d1', 12.90), (cx, 540), 'öldürebiliyor.', 34, SOFT, alpha=int(255 * g1))
            T(img, t, L('d2') + 0.3, (cx, 650), 'suçlulara karşı', 44, GOLD, alpha=int(255 * g1))
        if g2 > 0 and t >= L('d3') - 0.4:
            T(img, t, L('d3'), (cx, 430), 'AMACI KÖTÜ DEĞİL', 70, WHITE, 'Light', 'mm', 10, d=1.0, alpha=int(255 * g2))
            T(img, t, L('d4'), (cx, 540), 'Suçun olmadığı bir dünya istiyor.', 34, SOFT, alpha=int(255 * g2))
        if g3 > 0 and t >= L('d5') - 0.4:
            T(img, t, L('d5') + 0.2, (cx, 400), 'İsimler çoğaldıkça', 36, SOFT, alpha=int(255 * g3))
            T(img, t, WT('d5', 26.12), (cx, 500), 'KİMİN YAŞAYACAĞINA', 46, WHITE, 'Light', 'mm', 6, d=1.0, alpha=int(255 * g3))
            T(img, t, WT('d5', 27.74), (cx, 580), 'KENDİSİ KARAR VERİYOR', 46, WHITE, 'Light', 'mm', 6, d=1.0, alpha=int(255 * g3))
        if t >= L('d6') - 0.4:
            T(img, t, L('d6') + 0.1, (cx, 430), 'Sonunda kendini', 36, SOFT)
            T(img, t, WT('d6', 31.32), (cx, 540), 'YENİ DÜNYANIN', 70, RED, 'Light', 'mm', 10, d=1.0)
            T(img, t, WT('d6', 32.40), (cx, 625), 'TANRISI', 70, RED, 'Light', 'mm', 10, d=1.0)
    elif n == 'klip':
        if os.path.exists(KLIP):
            img = clip_frame(t - a); KSUB(img, t - a, 'DEATH NOTE · 1. BÖLÜM · 2006', [(0.3, 2.3, 'Ve ben...'), (4.1, 6.4, 'yeni dünyanın tanrısı olacağım!')])
        else:  # yer tutucu: Ömer'in ekran kaydı gelince klip oynar
            img = NOTE_BG().copy()
            T(img, t, a + 0.2, (960, 470), 'KLİP · DEATH NOTE, 1. BÖLÜM (2006)', 22, FAINT, 'Regular', 'mm', 8)
            T(img, t, a + 0.6, (960, 560), '"Yeni dünyanın tanrısı olacağım."', 46, WHITE)
    elif n == 'tarih':
        img = push(BL('k4b_l16', I('louis16.jpg'), dark=0.6, sat=0.4), t, a, b, 1.0, 1.04)
        T(img, t, L('r1'), (960, 460), 'Tarihte bunun', 40, SOFT)
        T(img, t, L('r1') + 0.7, (960, 570), 'GERÇEĞİ DE VAR', 90, WHITE, 'Light', 'mm', 14, d=1.0)
    elif n == 'robes':
        img = BG('k4b_rob', I('robespierre.jpg'), blur=40, dark=0.62, sat=0.4).copy()
        INSET(img, t, a + 0.2, I('robespierre.jpg'), (330, 150, 890, 860), sat=0.95, dark=0.05)
        CAP(img, t, a + 0.8, 610, 895, 'Anonim portre · yaklaşık 1790')
        T(img, t, L('r2') + 0.1, (1330, 360), 'Fransız Devrimi\'nin liderlerinden', 32, SOFT)
        DIV(img, t, WT('r2', 118.40), 1330, 450, 330, 'ROBESPİERRE', 34)
        T(img, t, L('r3'), (1330, 560), '1794', 96, WHITE, 'ExtraLight', 'mm', 12, d=1.0)
        T(img, t, L('r3') + 0.8, (1330, 650), 'meclis kürsüsünde şöyle dedi:', 32, SOFT)
    elif n == 'soz':
        img = push(BL('k4b_rob2', I('robespierre.jpg'), dark=0.72, sat=0.35), t, a, b, 1.0, 1.04)
        T(img, t, L('r4'), (960, 330), '"Terör dediğimiz şey,', 44)
        T(img, t, L('r4') + 1.5, (960, 410), 'hızlı, sert ve taviz vermeyen adaletten', 44)
        T(img, t, L('r4') + 4.0, (960, 490), 'başka bir şey değildir.', 44)
        H_(img, t, L('r5') - 0.2, 760, 580, 1160, 70)
        KN.K(img, t, L('r5') + 0.1, [('Yani terör,', 'n'), ('erdemin', 'b', GOLD), ('bir ürünüdür."', 'n')], (960, 680), 60, 'rise', 0.1)
        credit(img, 'ROBESPİERRE · ULUSAL KONVANSİYON KONUŞMASI · 5 ŞUBAT 1794')
    elif n == 'deyis':
        img = push(BL('k4b_emi', I('giyotin_emigre.jpg'), dark=0.66, sat=0.3), t, a, b, 1.0, 1.04)
        T(img, t, L('r6') + 0.1, (960, 400), 'Başka bir deyişle:', 38, SOFT)
        T(img, t, WT('r6', 144.90), (960, 510), 'İNSANLARI KORKUTMAK VE ÖLDÜRMEK', 64, WHITE, 'Light', 'mm', 8, d=1.0)
        T(img, t, WT('r6', 147.26), (960, 610), 'iyi olmanın bir parçasıydı.', 44, RED)
    elif n == 'giyotin':
        sh = BG('k4_emi', I('giyotin_emigre.jpg'), blur=0, dark=0.12, sat=0.8, focus=(40, 40, 2273, 1300))
        img = push(sh, t, a, b, 1.0, 1.12, 0.47, 0.28)
        hit = L('SUS') + 0.75
        if hit <= t < hit + 0.3:  # giyotin düşerken kısa sarsıntı
            dx = int(10 * (1 - (t - hit) / 0.3) * (1 if int(t * 48) % 2 else -1)); img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, 0))
        GRAD(img, 'bottom', 0.45, 0.85)
        KN.K(img, t, L('r7'), [('Erdem adına', 'n', GOLD), ('giyotin çalıştı.', 'n')], (960, 960), 58, 'rise', 0.1)
        credit(img, 'ANONİM GRAVÜR · DOKUZ GÖÇMEN GİYOTİNDE · 1792')
    elif n == 'sayi':
        img = push(BG('k4_gir', I('girondins.jpg'), blur=0, dark=0.15, sat=0.6, focus=(0, 60, 1830, 1090)), t, a, b, 1.0, 1.06)
        GRAD(img, 'bottom', 0.72, 0.98)
        T(img, t, L('r8') + 0.1, (960, 640), 'RESMİ KAYITLARA GÖRE', 22, SOFT, 'Regular', 'mm', 8)
        u = eo((t - WT('r8', 158.70)) / 1.4)
        if u > 0:
            v = int(round(16000 * u / 100.0) * 100); s_ = f'{v:,}'.replace(',', '.')
            text(img, (960, 760), s_, 130, WHITE, 'ExtraLight', 'mm', 10, int(255 * min(1, u * 3)))
        T(img, t, WT('r8', 159.70), (960, 870), 'civarında insan idam edildi.', 36, SOFT)
        credit(img, 'ANONİM GRAVÜR · GİRONDENLERİN İDAMI · 1793')
    elif n == 'idam':
        img = BG('k4b_idm', I('robespierre_idam.jpg'), blur=40, dark=0.6, sat=0.4, focus=(0, 400, 3080, 2400)).copy()
        INSET(img, t, a + 0.2, I('robespierre_idam.jpg').crop((0, 150, 3080, 3420)), (1080, 120, 1640, 860), sat=0.95, dark=0.05)
        CAP(img, t, a + 0.8, 1360, 895, 'Robespierre\'in idamı · 28 Temmuz 1794 · Aliprandi gravürü')
        T(img, t, L('r9') + 0.1, (560, 430), 'Birkaç ay sonra,', 40, SOFT)
        T(img, t, L('r10'), (560, 530), 'sıra Robespierre\'in', 52, WHITE)
        T(img, t, L('r10') + 1.4, (560, 610), 'kendisine geldi.', 52, RED)
    elif n == 'ayna':
        def mk():
            im = Image.new('RGBA', (W, H), (0, 0, 0, 255))
            l = Image.new('RGBA', (W, H), (12, 12, 14, 255)); cv = NOTE_COVER().resize((470, 652)); l.alpha_composite(cv, (880 - 235, 214)); r = BG('k4_ay_r', I('robespierre.jpg'), blur=0, dark=0.45, sat=0.6, focus=(0, 300, 2426, 1665))
            im.paste(l.crop((480, 0, 1440, 1080)), (0, 0)); im.paste(r.crop((480, 0, 1440, 1080)), (960, 0))
            return im
        img = push(C('k4_ayna', mk), t, a, b, 1.0, 1.03)
        vhair(img, 960, 60, 1020, 120)
        dk = A(t, L('s3') - 0.3, 0.8) * 0.9
        if dk > 0: img = Image.blend(img, Image.new('RGBA', (W, H), (8, 9, 12, 255)), dk)
        TT(img, t, L('s1'), L('s3') - 0.2, (960, 450), 'Light da Robespierre de,', 46)
        TT(img, t, WT('s1', 173.6), L('s3') - 0.2, (960, 530), 'kendini iyi sanıyordu.', 46, SOFT)
        TT(img, t, L('s2'), L('s3') - 0.2, (960, 650), 'Ama ikisinde de aynı cümleyi duyuyoruz:', 32, FAINT)
        T(img, t, L('s3'), (960, 460), '"DOĞRUYU BEN BİLİYORUM.', 76, WHITE, 'Light', 'mm', 10, d=1.0)
        KN.K(img, t, L('s4'), [('Bu yüzden', 'n'), ('sizin canınız', 'b', RED), ('bana ait."', 'n')], (960, 590), 56, 'rise', 0.1)
    else:  # son
        img = push(BL('k4b_son', I('louis16.jpg'), dark=0.7, sat=0.3), t, a, b, 1.0, 1.05)
        T(img, t, L('s5'), (960, 420), 'Demek ki iyi niyet de kurtarmıyor.', 40, SOFT)
        T(img, t, L('s6'), (960, 540), 'KENDİNİ HAKLI SANMAK', 84, WHITE, 'Light', 'mm', 12, d=1.0)
        KN.K(img, t, WT('s6', 196.48), [('kötülüğün en iyi', 'n'), ('kılığı', 'b', GOLD), ('olabilir.', 'n')], (960, 650), 54, 'rise', 0.1)
    k = min(ss((t - a) / 0.35) if a > 0 else ss(t / 0.5), 1 - ss((t - (b - 0.35)) / 0.35))
    if n == 'klip' and os.path.exists(KLIP): k = 1 - ss((t - (b - 1.3)) / 1.1)  # sonda yumuşakça kararır (Ömer: çok ani kesiliyordu)
    if k < 1: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, max(0.0, k))
    return img.convert('RGB')

if __name__ == '__main__':
    out = os.path.join(B, 'k4_video.mp4')
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    if len(sys.argv) > 3: out = sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('ok', out, DUR)
