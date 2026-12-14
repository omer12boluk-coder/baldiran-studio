# Çin Odası v6 kurgusu (14 Ara). v5'te Ömer'in bulduğu sorunlar:
#  - kelime başları kırpılmış ("uyuyamıyorsun"un u'su, "seni"nin s'si, "ELIZA"nın E'si): whisper kelime başlarını
#    0.25-0.35 sn geç veriyor, eski eşik (-45 dB) de yumuşak sesleri sessizlik sanıyordu.
#  - kesim aralarında mutlak sessizlik: konuşurken oda sesi var, aralarda yok, "sürekli kesilmiş" hissi.
# Yeni kural: kesim sınırı whisper'dan değil sesin kendisinden bulunur (geniş bant VEYA 2.5-11 kHz enerjisi,
# gürültü tabanının 12 dB üstü), başa 0.12 sn, sona 0.12 sn pay. Boşluklar kayıttan çıkarılan oda sesiyle dolar,
# her ek 40 ms çapraz geçişle. Kelime arasında kapı yok; yalnız sesli harf içermeyen ayrı ses parçaları (burun çekme,
# nefes) oda sesiyle değiştirilir.
# Kullanım: python3 ses_kurgu5.py <orijinal.m4a> <kelimeler.json> <secim.json> <çıkış_klasör>
import json, os, subprocess, sys, wave, numpy as np
ORJ, KEL, SECF, OUT = sys.argv[1:5]
SR = 48000; HOP = 480
ON_PAY, SON_PAY = 0.12, 0.18
GERI_MAX, ILERI_MAX = 0.7, 0.6       # sınır ararken whisper zamanından en çok bu kadar uzağa gidilir
BOSLUK_BIRLES = 0.03                  # bu kadar kısa sessizlik aynı ses parçası sayılır
SESLI_BOSLUK = 0.12                   # sesli harf içeren önceki parçaya bu kadar boşlukla bağlanılır (ör. "Ar-tık")
SIK_ESIK, SIK_HEDEF = 0.9, 0.7
CUMLE_ARA = 0.65; PARCA_ARA = 0.45; BLOK_ARA = 1.0
XF = 0.04

raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', ORJ, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
A = np.frombuffer(raw, np.float32).astype(np.float64)
n = len(A) // HOP
DB = 20 * np.log10(np.sqrt((A[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-9)
# yüksek frekans enerjisi (s, ş, f, h gibi ünsüzler)
from scipy.signal import stft, butter, sosfiltfilt
f, _, Z = stft(A, SR, nperseg=960, noverlap=480, boundary=None, padded=False)
bant = (f >= 2500) & (f <= 11000)
HF = 10 * np.log10((np.abs(Z[bant]) ** 2).sum(0) + 1e-12)
HF = np.concatenate([[HF[0]], HF])[:n]; HF = np.pad(HF, (0, n - len(HF)), constant_values=HF[-1])
TAB_DB, TAB_HF = np.percentile(DB, 5), np.percentile(HF, 5)
ACT = (DB > TAB_DB + 12) | (HF > TAB_HF + 12)
# seslilik (sesli harf / ses teli titreşimi): 300 Hz altı süzülmüş sinyalde öz-ilinti tepesi
sos = butter(4, [70, 900], 'bandpass', fs=SR, output='sos'); Lp = sosfiltfilt(sos, A)
VOI = np.zeros(n); WN = 1440
_wa = np.fft.irfft(np.abs(np.fft.rfft(np.hanning(WN), 4096)) ** 2, 4096)[:WN]; _wa /= _wa[0]   # pencere düzeltmesi
for k in range(0, n, 4000):
    idx = np.arange(k, min(n, k + 4000))
    st = np.clip(idx * HOP - WN // 2, 0, len(Lp) - WN)
    fr = Lp[st[:, None] + np.arange(WN)] * np.hanning(WN)
    F = np.fft.rfft(fr, 4096); ac = np.fft.irfft(np.abs(F) ** 2, 4096)[:, :WN]
    ac /= ac[:, :1] + 1e-12; ac /= np.maximum(_wa, 0.2)
    VOI[idx] = ac[:, int(SR / 400):int(SR / 70)].max(1)
VOICED = (VOI > 0.55) & (DB > TAB_DB + 20)          # gevşek: burun çekme/nefes ayırmada (kelime kaybetmemek için)
GUCLU = DB > TAB_DB + 30            # konuşma gücünde ses (nefes ve oda bunun altında kalır); parça 'güçlü' = içinde böyle kare var
W = [w[:3] for w in json.load(open(KEL))]
SEC = json.load(open(SECF))

def fi(t): return int(np.clip(round(t * 100), 0, n - 1))
def runs(mask, i0, i1):
    out = []; i = i0
    while i < i1:
        if mask[i]:
            j = i
            while j < i1 and mask[j]: j += 1
            out.append([i, j]); i = j
        else: i += 1
    return out

def baslangic(t0):
    """t0 (whisper) etrafında konuşmanın gerçek başlangıcını bul."""
    lo = fi(t0 - GERI_MAX); hi = fi(t0 + 0.4)
    rs = runs(ACT, lo, hi + 1)
    if not rs: return t0 - ON_PAY, 'sessiz'
    # t0'ı içeren ya da t0'dan sonraki ilk parça
    k = next((i for i, r in enumerate(rs) if r[1] > fi(t0)), len(rs) - 1)
    s = rs[k][0]
    while k > 0:
        g = (rs[k][0] - rs[k - 1][1]) / 100
        sesli = GUCLU[rs[k - 1][0]:rs[k - 1][1]].any()
        if g <= BOSLUK_BIRLES or (g <= SESLI_BOSLUK and sesli): k -= 1; s = rs[k][0]
        else: break
    durum = 'sinirda' if s <= lo + 1 else ''
    # payı önceki sesin içine taşırma
    onc = [r for r in runs(ACT, max(0, s - 40), s) if r[1] < s]
    t = s / 100 - ON_PAY
    if onc:
        r = onc[-1]; t = max(t, r[1] / 100 + 0.02)
        # önceki parça kelime değil (nefes/ağız sesi) ise en az 80 ms pay bırak; nefesin kuyruğu doğal duyulur
        if not GUCLU[r[0]:r[1]].any(): t = min(t, s / 100 - 0.08)
    return t, durum

def bitis(t1):
    lo = fi(t1 - 1.2); hi = fi(t1 + ILERI_MAX)
    rs = runs(ACT, lo, hi + 1)
    if not rs: return t1 + SON_PAY, 'sessiz'
    aday = [i for i, r in enumerate(rs) if r[0] <= fi(t1) - 3 and GUCLU[r[0]:r[1]].any()]
    k = aday[-1] if aday else max((i for i, r in enumerate(rs) if r[0] <= fi(t1)), default=0)
    e = rs[k][1]
    while k + 1 < len(rs):
        g = (rs[k + 1][0] - rs[k][1]) / 100
        if g <= BOSLUK_BIRLES: k += 1; e = rs[k][1]
        else: break
    durum = 'sinirda' if e >= hi - 1 else ''
    son = [r for r in runs(ACT, e, min(n, e + 40)) if r[0] > e]
    t = e / 100 + SON_PAY
    if son:
        r = son[0]; t = min(t, r[0] / 100 - 0.02)
        if not GUCLU[r[0]:r[1]].any(): t = max(t, e / 100 + 0.08)
    return t, durum

def tutulacak(o0, o1):
    """Parça içinde 10 ms kare maskesi: 1 = kayıttan, 0 = oda sesi. Yalnız whisper'ın hiçbir kelimesine denk gelmeyen
    ve güçlü sese yapışık olmayan ayrık ses parçaları (burun çekme, nefes, ağız sesi) oda sesiyle değişir."""
    i0, i1 = fi(o0), fi(o1); act = ACT[i0:i1].copy(); keep = np.ones(i1 - i0, bool); temiz = []
    rs = runs(act, 0, len(act))
    m = []
    for r in rs:
        if m and (r[0] - m[-1][1]) <= 3: m[-1][1] = r[1]
        else: m.append(list(r))
    ws = [(w[0] - 0.5, w[1] + 0.15) for w in W if w[1] > o0 - 1 and w[0] < o1 + 1]
    for k, (a, b) in enumerate(m):
        ta, tb = o0 + a / 100, o0 + b / 100
        if any(x0 < tb and x1 > ta for x0, x1 in ws): continue
        yap = (k > 0 and (a - m[k - 1][1]) <= 4 and GUCLU[i0 + m[k - 1][0]:i0 + m[k - 1][1]].any()) or \
              (k + 1 < len(m) and (m[k + 1][0] - b) <= 4 and GUCLU[i0 + m[k + 1][0]:i0 + m[k + 1][1]].any())
        if yap: continue
        a2, b2 = max(0, a - 2), min(len(keep), b + 2)
        keep[a2:b2] = False; temiz.append((round(o0 + a2 / 100, 2), round(o0 + b2 / 100, 2)))
    keep[~act] = False if False else keep[~act]
    return keep, temiz

def oda_sesi(N, seed=7):
    """Kayıttaki gerçek sessizliklerden spektrum çıkar, aynı renkte gürültü üret."""
    sess = ~ACT.copy()
    for k in range(1, 12): sess[k:] &= ~ACT[:-k]; sess[:-k] &= ~ACT[k:]
    sess &= DB < np.percentile(DB[sess], 80)
    fr = np.where(sess)[0]
    segs = np.stack([A[i * HOP:i * HOP + 4096] * np.hanning(4096) for i in fr[::3] if i * HOP + 4096 < len(A)])
    psd = (np.abs(np.fft.rfft(segs, axis=1)) ** 2).mean(0)
    rms_hedef = np.sqrt((np.concatenate([A[i * HOP:(i + 1) * HOP] for i in fr]) ** 2).mean())
    rng = np.random.default_rng(seed); out = np.zeros(N); B = 1 << 18; hop = B // 2; win = np.hanning(B + 1)[:B]
    fq = np.fft.rfftfreq(B); fp = np.fft.rfftfreq(4096); mag = np.sqrt(np.interp(fq, fp, psd))
    for s in range(-hop, N, hop):
        X = np.fft.rfft(rng.standard_normal(B)) * mag; y = np.fft.irfft(X, B) * win
        a = max(0, s); b = min(N, s + B); out[a:b] += y[a - s:b - s]
    out *= rms_hedef / np.sqrt((out ** 2).mean())
    return out, float(20 * np.log10(rms_hedef))

def sikistir(o0, o1, keep):
    out = []; cur = o0; i = 0; L = len(keep); y = SIK_HEDEF / 2
    while i < L:
        if not keep[i]:
            j = i
            while j < L and not keep[j]: j += 1
            if (j - i) / 100 > SIK_ESIK and i > 0 and j < L:
                out.append((cur, o0 + i / 100 + y)); cur = o0 + j / 100 - y
            i = j
        else: i += 1
    out.append((cur, o1)); return out

def nefes(u0, u1, keep_fn):
    """Cümle sonlarında en az CUMLE_ARA sn boşluk: ekleme noktası gerçek sessizliğin ortası."""
    pts = []; ws = [w for w in W if w[0] >= u0 and w[1] <= u1]
    for a, b in zip(ws, ws[1:]):
        if a[2].strip()[-1:] not in '.?!': continue
        i0, i1 = fi(a[1] - 0.1), fi(b[0] + 0.25)
        sr_ = [r for r in runs(~ACT, i0, i1) if r[1] - r[0] >= 8]
        if not sr_: continue
        r = max(sr_, key=lambda r: r[1] - r[0]); bos = (r[1] - r[0]) / 100
        if bos < CUMLE_ARA: pts.append(((r[0] + r[1]) / 200, CUMLE_ARA - bos))
    out = []; cur = u0
    for m, ek in pts:
        if u0 < m < u1: out.append((cur, m, ek)); cur = m
    out.append((cur, u1, 0.0)); return out

# ---- kurgu ----
plan_ = []; meta = {}; kw = []; rapor = []; t = 0.6
for bid, ps in SEC.items():
    a_ = t; segs = []
    for pi, p in enumerate(ps):
        s, ds = baslangic(p[0]); e, de = bitis(p[1])
        if len(p) > 2 and isinstance(p[2], (int, float)): s = p[2]
        if len(p) > 3 and isinstance(p[3], (int, float)): e = p[3]
        rapor.append(dict(blok=bid, parca=pi, whisper=[p[0], p[1]], kesim=[round(s, 3), round(e, 3)], bas=ds, son=de))
        if pi: t += PARCA_ARA
        keep, temiz = tutulacak(s, e)
        if temiz: rapor[-1]['temizlenen'] = temiz
        for (u0, u1) in sikistir(s, e, keep):
            for (o0, o1, ek) in nefes(u0, u1, None):
                plan_.append((t, o0, o1, keep[fi(o0) - fi(s):fi(o1) - fi(s)]))
                kw += [[round(t + max(w[0], o0) - o0, 3), round(t + min(w[1], o1) - o0, 3), w[2].strip()] for w in W
                       if min(w[1], o1) - max(w[0], o0) > 0.5 * (w[1] - w[0])]
                segs.append([round(o0, 3), round(o1, 3), round(t, 3)]); t += (o1 - o0) + ek
    meta[bid] = dict(a=round(a_, 3), b=round(t, 3), parcalar=segs); t += BLOK_ARA
N = int((t + 0.5) * SR)
RT, rt_db = oda_sesi(N)
x = RT.copy(); xf = int(XF * SR)
for (t0, o0, o1, keep) in plan_:
    i = int(t0 * SR); y = A[int(o0 * SR):int(o1 * SR)].copy(); L = len(y)
    if i + L > N: L = N - i; y = y[:L]
    if not len(keep): keep = np.ones(1, bool)
    km = np.repeat(keep.astype(float), HOP)[:L]; km = np.pad(km, (0, L - len(km)), constant_values=km[-1] if len(km) else 1)
    # maske geçişleri yumuşak (30 ms); ama sesli konuşmaya dokunmaz çünkü keep yalnız ayrık sessiz parçalarda 0
    k = np.hanning(int(.03 * SR)); k /= k.sum(); km = np.clip(np.convolve(km, k, 'same'), 0, 1)
    y = y * km + RT[i:i + L] * (1 - km)
    env = np.ones(L)
    if L > 2 * xf: env[:xf] = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2; env[-xf:] = np.cos(np.linspace(0, np.pi / 2, xf)) ** 2
    x[i:i + L] = x[i:i + L] * (1 - env) + y * env
os.makedirs(OUT, exist_ok=True)
with wave.open(os.path.join(OUT, 'kurgu-ses.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).clip(-32768, 32767).astype(np.int16).tobytes())
# kesim noktası denetimi: her ekin iki yanında kaynakta ses var mı?
ekler = []
for (t0, o0, o1, keep) in plan_:
    for kenar, tt in (('bas', o0), ('son', o1)):
        j = fi(tt); kk = fi(tt) - fi(o0); km_ = keep[max(0, min(len(keep) - 1, kk - (kenar == 'son')))] if len(keep) else True
        w_ = ACT[max(0, j - 1):j + 2] & km_   # kesim anı ±10 ms, kullanılan seste
        ekler.append(dict(t=round(t0 if kenar == 'bas' else t0 + o1 - o0, 2), kaynak=round(tt, 2), kenar=kenar,
                          db=round(float(DB[j]), 1), hf=round(float(HF[j]), 1), sesli=bool(w_.any())))
json.dump(meta, open(os.path.join(OUT, 'kurgu.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(kw, open(os.path.join(OUT, 'kurgu-words.json'), 'w'), ensure_ascii=False)
json.dump(dict(parcalar=rapor, ekler=ekler, oda_db=rt_db, taban=[float(TAB_DB), float(TAB_HF)]), open(os.path.join(OUT, 'kesim-raporu.json'), 'w'), ensure_ascii=False, indent=1)
print('toplam', round(t, 1), 'sn', len(meta), 'blok', len(plan_), 'ek', 'oda sesi', round(rt_db, 1), 'dB; taban', round(TAB_DB, 1), round(TAB_HF, 1))
print('sorunlu ek:', sum(e['sesli'] for e in ekler), '/', len(ekler))
