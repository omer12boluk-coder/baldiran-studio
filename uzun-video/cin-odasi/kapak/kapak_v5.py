# Çin Odası uzun video, beşinci kapak (Aralık 14): siyah zeminde yandan bakan 3B tel kafes insan başı,
# üstünde renkli veri noktaları; solda iki ağırlıklı iki satır yazı. Baş tamamen koddan: yan profil
# eğrisi + kafa genişliği eğrisiyle kurulan 3B yüzey (burun, dudak, çene, kaş, göz çukuru, kulak),
# perspektifle döndürülüp üçgen ağ olarak çizilir. Hazır model ya da yapay zekâ görseli yok.
#   python3 kapak_v5.py <cikis_dizini> [referans_dosyasi]
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; REF = sys.argv[2] if len(sys.argv) > 2 else None
INTER = '/usr/share/fonts/opentype/inter/'
W, H = 1280, 720
SS = 3                                    # süper örnekleme
rng = np.random.default_rng(7)
YAW = float(__import__('os').environ.get('YAW', -24))
def F(n, s): return ImageFont.truetype(INTER + n, s)

def ip(tab, y):
    a = np.array(tab, float); return np.interp(y, a[:, 0], a[:, 1])

# yan profil (y yukarı cm, z ileri cm); çenenin altı y=0
PROFIL = [(-14, 3.6), (-6, 4.6), (-2.2, 5.6), (-0.6, 6.6), (0.0, 8.0), (0.6, 9.1), (1.6, 9.55), (2.8, 9.35),
          (3.6, 8.8), (4.5, 9.5), (5.3, 9.85), (5.9, 9.6), (6.4, 9.75), (7.0, 10.3), (7.8, 10.3), (8.2, 10.9),
          (8.8, 12.2), (9.3, 12.6), (9.9, 12.3), (11.0, 11.6), (12.3, 10.9), (13.3, 10.3), (14.0, 10.5),
          (14.9, 10.9), (16.0, 10.8), (18.0, 10.4), (20.0, 9.5), (21.6, 8.0), (22.8, 6.0), (23.8, 3.2),
          (24.4, 0.5), (24.6, -1.5)]
TABAN = [(-14, 3.6), (-2.2, 5.6), (0.0, 7.2), (1.6, 8.4), (4, 8.6), (8, 9.2), (11, 9.6), (13.3, 10.0),
         (14.9, 10.5), (16.0, 10.6), (18.0, 10.4), (20.0, 9.5), (21.6, 8.0), (22.8, 6.0), (23.8, 3.2),
         (24.4, 0.5), (24.6, -1.5)]
GENISLIK = [(-14, 2.2), (-2.2, 2.4), (0.6, 2.6), (3, 3.0), (6, 2.8), (8, 1.5), (9.3, 1.4), (12, 1.3),
            (13.3, 2.5), (16, 6.0), (24.6, 6.0)]            # özelliğin yanlara yayılımı
ARKA = [(-14, -2.6), (-4, -3.0), (2, -4.0), (5, -5.2), (8, -6.8), (11, -8.4), (15, -9.5), (19, -9.2),
        (22, -7.2), (23.6, -5.0), (24.4, -2.6), (24.6, -1.5)]
YARIM = [(-14, 4.6), (-3, 4.8), (0, 5.2), (2, 5.8), (5, 6.6), (9, 7.2), (13, 7.5), (17, 7.7), (20.5, 7.3),
         (22.8, 5.6), (24.0, 3.2), (24.6, 0.4)]

def yuzey(ny=44, nt=40):
    ys = np.concatenate([np.linspace(-14, -1, 8), np.linspace(-1, 24.6, ny)[1:]])
    ts = np.linspace(-np.pi, np.pi, nt, endpoint=False)
    V = np.zeros((len(ys), nt, 3))
    for i, y in enumerate(ys):
        f0, b, hw = ip(TABAN, y), ip(ARKA, y), ip(YARIM, y)
        c = (f0 + b) / 2; af, ab = f0 - c, c - b
        bump, wd = ip(PROFIL, y) - f0, ip(GENISLIK, y)
        for j, t in enumerate(ts):
            ct, st = np.cos(t), np.sin(t)
            pf = .62 if ct > 0 else .9                                   # ön taraf daha düz, arka yuvarlak
            sx = np.sign(st) * abs(st) ** pf; sz = np.sign(ct) * abs(ct) ** pf
            x = hw * sx
            z = c + (af if ct > 0 else ab) * sz
            if ct > 0:
                z += bump * np.exp(-(x / wd) ** 2)
                ax = abs(x)
                # göz çukuru, göz küresi, kaş kemeri, elmacık
                z -= 1.9 * np.exp(-((ax - 3.2) / 1.5) ** 2 - ((y - 12.5) / 1.25) ** 2)
                z += 1.0 * np.exp(-((ax - 3.2) / .95) ** 2 - ((y - 12.3) / .6) ** 2)
                z += .7 * np.exp(-((ax - 3.0) / 2.0) ** 2 - ((y - 14.4) / .7) ** 2)
                z += .6 * np.exp(-((ax - 4.4) / 1.5) ** 2 - ((y - 10.3) / 1.5) ** 2)
                # burun kanatları
                z += .9 * np.exp(-((ax - 1.3) / .55) ** 2 - ((y - 8.4) / .6) ** 2)
                # dudak çizgisi ve ağız köşeleri
                z -= .45 * np.exp(-(x / 2.4) ** 2 - ((y - 5.95) / .22) ** 2)
                z -= .5 * np.exp(-((ax - 2.6) / .6) ** 2 - ((y - 5.9) / .6) ** 2)
                # şakaklar içe
                z -= .6 * np.exp(-((ax - 6.2) / 1.2) ** 2 - ((y - 15.0) / 2.5) ** 2)
            # kulak: yan yüzeyde belirgin çıkıntı
            x += np.sign(st) * 2.2 * np.exp(-((y - 11.8) / 2.7) ** 2 - ((z + 1.3) / 1.6) ** 2) * abs(st) ** 3
            V[i, j] = (x, y, z)
    return V

def ucgenler(ny, nt):
    T = []
    for i in range(ny - 1):
        for j in range(nt):
            a, b = i * nt + j, i * nt + (j + 1) % nt
            c, d = a + nt, b + nt
            T += [(a, b, d), (a, d, c)]
    return np.array(T)

def projeksiyon(V, yaw, pitch, olcek, cx, cy, dist=90):
    P = V.reshape(-1, 3).copy()
    P[:, 1] -= 11                                          # baş merkezi
    cy_, sy_ = np.cos(yaw), np.sin(yaw); cp, sp = np.cos(pitch), np.sin(pitch)
    x = P[:, 0] * cy_ + P[:, 2] * sy_; z = -P[:, 0] * sy_ + P[:, 2] * cy_; y = P[:, 1]
    y, z = y * cp - z * sp, y * sp + z * cp
    # kamera +x tarafında değil: ekrana bakan eksen x; yüz -X ekrana dönük olsun diye z -> ekran x
    sx_ = -z; sz_ = x                                       # derinlik: kameraya uzaklık
    k = dist / (dist + sz_)
    return np.stack([cx + sx_ * olcek * k, cy - y * olcek * k], 1), sz_, (x, y, z)

def ciz():
    V = yuzey(); ny, nt = V.shape[:2]
    T = ucgenler(ny, nt)
    OL = float(__import__('os').environ.get('OL', 27)); CX = float(__import__('os').environ.get('CX', 1050)); CY = float(__import__('os').environ.get('CY', 360))
    S, D, (X3, Y3, Z3) = projeksiyon(V, yaw=np.radians(YAW), pitch=np.radians(3), olcek=OL, cx=CX, cy=CY)
    S = S * SS
    Pw = np.stack([X3, Y3, Z3], 1)
    Y0 = V.reshape(-1, 3)[:, 1]
    can = np.zeros((H * SS, W * SS, 3), np.float32)
    n = np.cross(Pw[T[:, 1]] - Pw[T[:, 0]], Pw[T[:, 2]] - Pw[T[:, 0]])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    gorus = -n[:, 0]
    L_ = np.array([-.8, .45, .55]); L_ /= np.linalg.norm(L_)
    isik = np.clip(np.abs(n @ L_) * np.sign(gorus + 1e-9), 0, 1)
    RENK = np.array([[.25, .55, 1.0], [1.0, .55, .15], [1.0, .22, .22], [1.0, .85, .25], [.3, .9, .5], [.85, .9, 1.0]])
    agr = np.array([.28, .26, .14, .14, .08, .10])
    derin = D[T].mean(1)
    sira = np.argsort(-derin)                                   # uzaktan yakına (ressam algoritması)
    govde = np.array([.018, .018, .022])
    for k_ in sira:
        tri = T[k_]
        fade = float(np.clip((Y0[tri].mean() + 12) / 9, 0, 1))
        if fade <= 0: continue
        pts = np.round(S[tri] * 4).astype(np.int32)
        cv2.fillPoly(can, [pts], govde.tolist(), cv2.LINE_AA, shift=2)
        if gorus[k_] <= 0: continue
        br = (.3 + 1.35 * isik[k_] ** 1.1) * fade
        c = (np.ones(3) * min(br, 1.4)).tolist()
        cv2.polylines(can, [pts], True, c, 2, cv2.LINE_AA, shift=2)
        # veri noktaları
        if rng.random() < .55 * (.25 + isik[k_]):
            r1, r2 = rng.random(), rng.random(); sq = np.sqrt(r1)
            p = S[tri[0]] * (1 - sq) + S[tri[1]] * sq * (1 - r2) + S[tri[2]] * sq * r2
            ci = rng.choice(len(RENK), p=agr)
            rad = SS * (.9 + 1.4 * rng.random())
            cv2.circle(can, tuple(np.round(p * 4).astype(int)), int(rad * 4), (RENK[ci] * (.35 + .9 * isik[k_]) * fade).tolist(), -1, cv2.LINE_AA, shift=2)
    # hacim içindeki renkli veri noktaları (kafatasının içi dolu görünsün)
    NV = int(__import__('os').environ.get('NV', 4800))
    Vg = V.copy(); ys_ = Vg[:, :, 1].mean(1)
    merkez = Vg[:, :, 2].mean(1)
    ii = rng.integers(0, Vg.shape[0], NV * 2); jj = rng.integers(0, Vg.shape[1], NV * 2)
    ok = ys_[ii] > -6; ii, jj = ii[ok][:NV], jj[ok][:NV]
    lam = rng.random(len(ii)) ** .5
    P = Vg[ii, jj].copy(); C = np.stack([np.zeros(len(ii)), ys_[ii], merkez[ii]], 1)
    P = C + (P - C) * (.15 + .82 * lam)[:, None]
    Sv, Dv, _ = projeksiyon(P[:, None, :], yaw=np.radians(YAW), pitch=np.radians(3), olcek=OL, cx=CX, cy=CY)
    Sv = Sv * SS
    yak = (Dv - Dv.min()) / (np.ptp(Dv) + 1e-9)
    for k_ in range(len(Sv)):
        fade = float(np.clip((P[k_, 1] + 6) / 8, 0, 1))
        ci = rng.choice(len(RENK), p=agr)
        b_ = (.45 + .9 * (1 - yak[k_])) * fade * (.6 + .6 * rng.random())
        rad = SS * (.9 + 1.8 * rng.random() ** 2)
        cv2.circle(can, tuple(np.round(Sv[k_] * 4).astype(int)), int(rad * 4), (RENK[ci] * b_).tolist(), -1, cv2.LINE_AA, shift=2)
    can = cv2.resize(can, (W, H), interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(can, (0, 0), 2.5) * .5 + cv2.GaussianBlur(can, (0, 0), 12) * .35
    return np.clip(can + glow, 0, 1)

def kapak():
    head = ciz()
    bg = np.array([10, 9, 9], np.float32) / 255
    img = np.clip(bg + head, 0, 1)
    im = Image.fromarray((img * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.text((72, 228), 'Yapay zekâ', font=F('Inter-Light.otf', 96), fill=(246, 244, 240))
    d.text((70, 340), 'anlıyor mu?', font=F('Inter-Bold.otf', 100), fill=(246, 244, 240))
    return im

if __name__ == '__main__':
    k = kapak(); k.save(OUT + 'Z1.jpg', quality=93)
    if REF:
        r = Image.open(REF).convert('RGB').resize((1280, 720), Image.LANCZOS)
        S = Image.new('RGB', (900, 640), (15, 15, 15)); d = ImageDraw.Draw(S)
        fl = F('Inter-Medium.otf', 24)
        for i, (ad, im) in enumerate([('YENİ', k), ('A Letter From AI (referans)', r)]):
            S.paste(im.resize((420, 236), Image.LANCZOS), (20 + i * 450, 20)); d.text((20 + i * 450, 264), ad, font=fl, fill=(230, 230, 230))
            S.paste(im.resize((240, 135), Image.LANCZOS), (20 + i * 450, 320))
            S.paste(im.resize((168, 94), Image.LANCZOS), (20 + i * 450, 480))
        S.save(OUT + 'sheet-v5.jpg', quality=88)
