# Özgür irade Shorts'u (16 Ara): uzun videonun Libet bölümü, kendi başına bir hikâye.
# "1983'te Libet..." -> "...verilmiş olabilir mi?" ("Bazı bilim insanları..." çıkarıldı, ~57 sn).
# Dikey 1080x1920: üstte büyük soru (ilk karede de var, kapak gibi), ortada sahne (4:3 kesit,
# kenarları bulanık zemine eriyor), altında büyük altyazı. Son 2 sn: uzun videoya çağrı.
# Kullanım (montaj klasöründen):
#   VOICEMAP=voice/voice_map_v2.json python3 kisa.py kare <T> <çıktı.png>       tek kare dene
#   VOICEMAP=voice/voice_map_v2.json python3 kisa.py render <i> <n> <çıktı.mp4>  n parçanın i'incisi
#   VOICEMAP=voice/voice_map_v2.json python3 kisa.py ses <miks.wav> <çıktı.wav>  uzun videonun miksinden ses
import os, sys, subprocess
os.environ['ALTYAZI'] = '0'
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import plan

W, H, FPS = 1080, 1920, 24
KR, AL = (242, 233, 214), (232, 186, 96)
KISALAR = {   # KISA ortam değişkeniyle seçilir; parçalar uzun videonun zaman çizgisinden
    'libet':   dict(parca=[(148.55, 194.65), (202.68, 211.9)],
                    soru=[('BEYNİN SENDEN', KR), ('ÖNCE Mİ KARAR', KR), ('VERİYOR?', AL)],
                    son_baslik=['Bu Videoyu Sen Açmadın'], dizin='kare'),
    'laplace': dict(parca=[(85.9, 142.75)],
                    soru=[('GELECEĞİN', KR), ('ÇOKTAN', KR), ('YAZILDI MI?', AL)],
                    son_baslik=['Bu Videoyu Aslında', 'Sen Açmadın'], dizin='kare_laplace',
                    seri='ÖZGÜR İRADE · 2/3', soru_son='Sence geleceğin yazılı mı?', son=3.6),
    'zar':     dict(parca=[(215.0, 265.7)],
                    soru=[('BEYNİNDE', KR), ('BİR ZAR', KR), ('OLSAYDI?', AL)],
                    son_baslik=['Bu Videoyu Aslında', 'Sen Açmadın'], dizin='kare_zar',
                    seri='ÖZGÜR İRADE · 3/3', soru_son='Sen hangi duvardasın?', son=3.6),
}
KS = KISALAR[os.environ.get('KISA', 'libet')]
PARCA = KS['parca']
SON = KS.get('son', 2.2)                       # kapanış kartı
SORU = KS['soru']
def F(ad, boy): return plan.r2.F(ad, boy)
MERKEZ = {'libet': 0.505}                       # 4:3 kesitin yatay merkezi (sahneye göre)
UST, ANA_Y, ANA_H = 0, 450, 729

def uzunluk(): return sum(b - a for a, b in PARCA) + SON

def kaynak_T(t):
    for a, b in PARCA:
        if t < b - a: return a + t
        t -= b - a
    return None

def sahne_anim(T):
    for s in reversed(plan.TL):
        if s['start'] <= T: return s.get('anim')

_soru = None
def soru_img():
    global _soru
    if _soru is None:
        im = Image.new('RGBA', (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = F('Anton-Regular.ttf', 104)
        y = 40
        for metin, renk in SORU:
            x = (W - d.textlength(metin, font=f)) / 2
            gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).text((x + 4, y + 6), metin, font=f, fill=(0, 0, 0, 230))
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8))); d.text((x, y), metin, font=f, fill=renk + (255,)); y += 112
        _soru = im
    return _soru

def altyazi(T):
    for a, b, c in plan.CAPS:
        if a <= T < b: return c
    return None

_cap = {}
def cap_img(c):
    if c in _cap: return _cap[c]
    f = F('FiraSans-Bold.ttf', 58); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    satir, cur = [], ''
    for w in c.split():
        tt = (cur + ' ' + w).strip()
        if d0.textlength(tt, font=f) > 940 and cur: satir.append(cur); cur = w
        else: cur = tt
    satir.append(cur)
    im = Image.new('RGBA', (W, 74 * len(satir) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    for i, s in enumerate(satir):
        x = (W - d.textlength(s, font=f)) / 2; y = 10 + 74 * i
        g.text((x + 3, y + 4), s, font=f, fill=(0, 0, 0, 255))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(6)))
    for i, s in enumerate(satir):
        x = (W - d.textlength(s, font=f)) / 2; d.text((x, 10 + 74 * i), s, font=f, fill=(250, 246, 236, 255))
    _cap[c] = im; return im

def maske():
    m = np.ones((ANA_H, W), np.float32); r = 90
    for i in range(r):
        v = (i / r) ** 1.4; m[i, :] *= v; m[-1 - i, :] *= v
    for i in range(40):
        v = (i / 40) ** 1.4; m[:, i] *= v; m[:, -1 - i] *= v
    return Image.fromarray((m * 255).astype(np.uint8))
MASKE = maske()

def kare(t):
    T = kaynak_T(t)
    if T is None: return kapanis(t - (uzunluk() - SON))
    fr = plan.frame_at(T)                                   # 1920x1080, altyazısız
    zem = fr.resize((int(H * 16 / 9), H), Image.BILINEAR)
    x0 = (zem.width - W) // 2; zem = zem.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(40))
    zem = Image.blend(zem, Image.new('RGB', (W, H), (10, 7, 5)), 0.55)
    cx = MERKEZ.get(sahne_anim(T), 0.5) * 1920; kw = 1600
    x0 = int(min(max(cx - kw / 2, 0), 1920 - kw))
    ana = fr.crop((x0, 0, x0 + kw, 1080)).resize((W, ANA_H), Image.LANCZOS)
    zem.paste(ana, (0, ANA_Y), MASKE)
    im = zem.convert('RGBA'); im.alpha_composite(soru_img(), (0, 50 if KS.get('seri') else 20))
    if KS.get('seri'):
        dd = ImageDraw.Draw(im); fs = F('FiraSans-Bold.ttf', 34); m = KS['seri']
        dd.text(((W - dd.textlength(m, font=fs)) / 2, 22), m, font=fs, fill=(232, 186, 96, 230))
    c = altyazi(T)
    if c: im.alpha_composite(cap_img(c), (0, ANA_Y + ANA_H + 70))
    return im.convert('RGB')

def kapanis(u):
    if KS.get('soru_son'): return kapanis_cta(u)
    im = Image.new('RGB', (W, H), (12, 9, 6)); d = ImageDraw.Draw(im)
    a = min(1.0, u / 0.35)
    k = os.environ.get('KAPAK')
    if k and os.path.exists(k):
        kp = Image.open(k).convert('RGB').resize((900, 506), Image.LANCZOS); im.paste(kp, (90, 640))
    f1 = F('Cardo-Regular.ttf', 58); f2 = F('Anton-Regular.ttf', 92)
    satirlar = [('Tamamı kanalda:', f1, 440, (200, 190, 170))] + [(m, f2, 1220 + 110 * i, (242, 233, 214)) for i, m in enumerate(KS['son_baslik'])]
    for metin, f, y, renk in satirlar:
        d.text(((W - d.textlength(metin, font=f)) / 2, y), metin, font=f, fill=renk)
    return Image.blend(Image.new('RGB', (W, H), (12, 9, 6)), im, a)

def kapanis_cta(u):
    # Yorum sorusu + kapak + uzun videonun adı + abone sebebi (17 Ara: abone taktikleri)
    im = Image.new('RGB', (W, H), (12, 9, 6)); d = ImageDraw.Draw(im)
    a = min(1.0, u / 0.35)
    fA = F('Anton-Regular.ttf', 84); fC = F('Cardo-Regular.ttf', 54); fB = F('Anton-Regular.ttf', 76); fS = F('FiraSans-Bold.ttf', 50)
    def orta(metin, f, y, renk): d.text(((W - d.textlength(metin, font=f)) / 2, y), metin, font=f, fill=renk)
    orta(KS['soru_son'], fA, 200, (232, 186, 96))
    orta('Yorumlara yaz.', fC, 310, (200, 190, 170))
    k = os.environ.get('KAPAK')
    if k and os.path.exists(k):
        kp = Image.open(k).convert('RGB').resize((900, 506), Image.LANCZOS); im.paste(kp, (90, 470))
    orta('Tamamı kanalda:', fC, 1000, (200, 190, 170))
    for i, m in enumerate(KS['son_baslik']): orta(m, fB, 1075 + 92 * i, (242, 233, 214))
    d.rounded_rectangle((150, 1310, W - 150, 1440), radius=70, outline=(232, 186, 96), width=4)
    orta('Her hafta bir soru · Abone ol', fS, 1345, (242, 233, 214))
    return Image.blend(Image.new('RGB', (W, H), (12, 9, 6)), im, a)

def render(i, n, out):
    N = int(round(uzunluk() * FPS)); a, b = N * i // n, N * (i + 1) // n
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(kare(f / FPS).tobytes())
    p.stdin.close(); p.wait()

def ses(miks, out):
    sr = 48000
    x = subprocess.run(['ffmpeg', '-v', 'error', '-i', miks, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(x, np.float32).reshape(-1, 2); xf = int(0.12 * sr); parcalar = []
    for a, b in PARCA:
        p = x[int(a * sr):int(b * sr)].copy(); r = np.linspace(0, 1, xf)[:, None]
        p[:xf] *= r; p[-xf:] *= r[::-1]; parcalar.append(p)
    son = np.zeros((int(SON * sr), 2), np.float32)
    y = np.concatenate(parcalar + [son]); y[-int(0.6 * sr) - len(son):-len(son)] *= np.linspace(1, 0, int(0.6 * sr))[:, None]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', out], input=y.astype(np.float32).tobytes())

KK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out_kisa', KS['dizin'])
def kyol(f): return os.path.join(KK, f'{f:05d}.jpg')

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'ciz':                                   # yeniden başlamaya dayanıklı: var olan kare atlanır
        i, n = int(sys.argv[2]), int(sys.argv[3]); os.makedirs(KK, exist_ok=True); N = int(round(uzunluk() * FPS))
        for f in range(i, N, n):
            if not os.path.exists(kyol(f)): kare(f / FPS).save(kyol(f) + '.tmp.jpg', quality=94); os.replace(kyol(f) + '.tmp.jpg', kyol(f))
    elif c == 'kalan':
        N = int(round(uzunluk() * FPS)); print(sum(not os.path.exists(kyol(f)) for f in range(N)), '/', N)
    if c == 'kare': kare(float(sys.argv[2])).save(sys.argv[3])
    elif c == 'render': render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif c == 'ses': ses(sys.argv[2], sys.argv[3])
    print('kısa süre', round(uzunluk(), 2))
