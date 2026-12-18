# Kötülük kapağı, Ömer'in istediği hâl (18 Ara): iblis minyatürü olduğu gibi, yazısız.
# Sadece temizlenir (filigran, sağ üstteki komşu figür parçası; sol çerçeve çizgisi kadraj dışına alınır) ve parşömen yanlara uzatılarak 1280x720 yapılır.
# Uzatılan parşömen, minyatürün kendi parşömen renginden (satır satır) üretilir; desen tekrarı yok.
# Kaynak: Seyyid Muhammed es-Suûdî, Matâliü's-Saâde (1582), kamu malı. Çalıştırma: python3 sade.py <kaynak.png> <çıkış.jpg>
import sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
W, H = 1280, 720
src = Image.open(SRC).convert('RGB')
# sol çerçeve çizgisi yalnız ilk 12 piksel; iblisin sırtı ve şalvarı o çizgiye kadar uzanıyor, ona dokunulmaz
src = src.crop((12, 0, src.width, src.height)); a = np.array(src).astype(float); sh, sw = a.shape[:2]
R, G, B = a[..., 0], a[..., 1], a[..., 2]
# figür maskesi (iblis): pembe, mavi, altın ve koyu çizgiler; parşömen dışarıda kalır
fig = (R - G > 55) | (B - R > 8) | ((G - B > 55) & (R < 205)) | ((R + G + B) < 330)
fig[575:, 318:] = False; fig[:70, 403:] = False
fig = nd.binary_closing(fig, iterations=3); fig = nd.binary_fill_holes(fig)
lab, n = nd.label(fig); fig = lab == (np.argmax(nd.sum(fig, lab, range(1, n + 1))) + 1)
fig = nd.binary_dilation(fig, iterations=6)
parsomen = ~fig
parsomen[:, :6] = False; parsomen[575:, 318:] = False; parsomen[:70, 403:] = False   # temizlenecek yerler örnek olmasın

# satır başına parşömen rengi (yumuşatılmış)
satir = np.zeros((sh, 3))
for y in range(sh):
    p = a[y][parsomen[y]]
    satir[y] = np.median(p, 0) if len(p) > 20 else np.nan
for c in range(3):
    v = satir[:, c]; ok = ~np.isnan(v); satir[:, c] = np.interp(np.arange(sh), np.where(ok)[0], v[ok])
satir = nd.gaussian_filter1d(satir, 25, axis=0)

def parsomen_dokusu(w, h, seed=1):
    rng = np.random.default_rng(seed)
    rows = np.array([satir[min(sh - 1, int(y * sh / h))] for y in range(h)])
    base = np.repeat(rows[:, None, :], w, 1)
    leke = nd.gaussian_filter(rng.standard_normal((h, w)), 60); leke = leke / leke.std() * 4.5
    orta = nd.gaussian_filter(rng.standard_normal((h, w)), 6); orta = orta / orta.std() * 2.0
    tane = rng.standard_normal((h, w)) * 2.2
    return np.clip(base + (leke + orta + tane)[..., None], 0, 255)

# temizlik: filigran, sol çerçeve, sağ üst parça -> üretilmiş parşömen
temiz = parsomen_dokusu(sw, sh, seed=7)
sil = np.zeros((sh, sw), bool); sil[575:, 318:] = True; sil[:70, 403:] = True
sil &= ~nd.binary_erosion(fig, iterations=6)          # figüre dokunma
yum = nd.gaussian_filter(sil.astype(float), 4)
a2 = a * (1 - yum[..., None]) + temiz * yum[..., None]

# 16:9 tuval: figür yüksekliğe sığar, kenarlar üretilmiş parşömene yumuşakça geçer
s = H / sh; fw = int(round(sw * s))
figim = Image.fromarray(a2.astype('uint8')).resize((fw, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
can = parsomen_dokusu(W, H, seed=3)
x0 = 0   # figür sola dayalı: kaynaktaki çerçeve kesiği kapağın kenarına denk gelir, boşluk sağda
al = np.ones((H, fw)); r = 70
ramp = np.linspace(0, 1, r) ** 1.2
al[:, -r:] *= ramp[::-1]   # yalnız sağ kenar parşömene erir
fm = np.array(Image.fromarray(fig.astype('uint8') * 255).resize((fw, H))) > 127   # figürün kendisi hiç solmasın
al = np.maximum(al, nd.gaussian_filter(fm.astype(float), 3))
reg = can[:, x0:x0 + fw]
can[:, x0:x0 + fw] = reg * (1 - al[..., None]) + np.array(figim).astype(float) * al[..., None]
Image.fromarray(can.astype('uint8')).save(OUT, quality=94)
