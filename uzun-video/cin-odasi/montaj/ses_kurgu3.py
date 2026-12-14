# Çin Odası v3 kurgusu (14 Ara, Yeni Kayıt 493, tek dosya, çok okumalı).
# Ömer'in kuralları: her cümle için en iyi okuma (illa sonuncusu değil), teklemeler/tekrarlar dışarıda,
# burun çekme / nefes / ağız sesleri temizlenir ama kelimeler arasında kapı yok.
# Girdi: orijinal kayıt, kelime listesi ([s,e,kelime,olasılık]), seçim json'u (blok -> [[t0,t1(,bayrak)],...]).
# Kullanım: python3 ses_kurgu3.py <orijinal.m4a> <kelimeler.json> <secim.json> <çıkış_klasör>
# Çıkış: kurgu-ses.wav, kurgu.json (blok -> a, b, parçalar), kurgu-words.json (kurgu zamanında kelimeler).
import json, os, subprocess, sys, numpy as np, wave
ORJ, KEL, SECF, OUT = sys.argv[1:5]
SR = 48000; FR = int(.01 * SR)
SIK_ESIK = 0.9; SIK_HEDEF = 0.7      # parça içi: 0.9 sn'den uzun sessizlik 0.7 sn'ye iner
CUMLE_ARA = 0.65                     # cümle sonundan sonraki boşluk en az bu kadar (nefes payı)
PARCA_ARA = 0.45; BLOK_ARA = 1.0
ARA_SUS = 0.22                       # kelimeler arası bu kadardan uzun boşlukta konuşma dışı ses (burun çekme, nefes) susturulur
ON_PAY, SON_PAY = 0.06, 0.12         # kelime başı/sonu korunan pay; enerjiyle en çok ON_UZ / SON_UZ kadar uzar
ON_UZ, SON_UZ = 0.12, 0.25
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', ORJ, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
A = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768
W = [w[:3] for w in json.load(open(KEL))]
SEC = json.load(open(SECF))
n = len(A) // FR; DB = 20 * np.log10(np.sqrt((A[:n * FR].reshape(n, FR) ** 2).mean(1)) + 1e-9)
THR = max(np.percentile(DB, 10) + 14, np.percentile(DB, 60) - 22); SP = DB > THR

def tam(t):
    i0 = int((t - 0.12) * 100); i1 = int((t + 0.12) * 100)
    return (i0 + int(np.argmin(DB[i0:i1]))) / 100 + 0.005

def incelt(t0, t1):
    prev = max([w[1] for w in W if w[1] <= t0 - 0.05] + [t0 - 0.6]); nxt = min([w[0] for w in W if w[0] >= t1 + 0.05] + [t1 + 0.6])
    lo = int(max(prev, t0 - 0.35) * 100); hi = int(min(nxt, t1 + 0.45) * 100)
    i = int(t0 * 100); j = i
    while j > lo and SP[j - 1]: j -= 1
    if not SP[i]:
        j = i
        while j < i + 60 and not SP[j]: j += 1
    s = j / 100 - 0.07 if j <= i else max(t0 - 0.02, j / 100 - 0.15)   # yumuşak başlangıç (y, v, h) kırpılmasın
    e_i = int(t1 * 100)
    while e_i < hi and SP[e_i]: e_i += 1
    e = e_i / 100 + 0.16
    return max(s, prev + 0.02), min(e, nxt - 0.02)

def sikistir(s, e):
    sp = SP[int(s * 100):int(e * 100)]
    out = []; cur = s; i = 0; n = len(sp); y = SIK_HEDEF / 2
    while i < n:
        if not sp[i]:
            j = i
            while j < n and not sp[j]: j += 1
            if j - i > SIK_ESIK * 100 and i > 0 and j < n:
                out.append((cur, s + i / 100 + y)); cur = s + j / 100 - y
            i = j
        else: i += 1
    out.append((cur, e)); return out

def nefes(u0, u1):
    noktalar = []
    ws = [w for w in W if w[0] >= u0 and w[1] <= u1]
    for a, b in zip(ws, ws[1:]):
        if a[2].strip()[-1:] in '.?!' and b[0] - a[1] < CUMLE_ARA:
            i0 = int(a[1] * 100); i1 = max(i0 + 1, int(b[0] * 100))
            m = (i0 + int(np.argmin(DB[i0:i1]))) / 100 + 0.005
            noktalar.append((m, CUMLE_ARA - (b[0] - a[1])))
    out = []; cur = u0
    for m, ek in noktalar:
        out.append((cur, m, ek)); cur = m
    out.append((cur, u1, 0.0)); return out

def maske(o0, o1):
    """Parçada kelimelerin dışında kalan uzun boşlukları susturur (burun çekme, nefes, ağız sesi). Kelime arası kısa boşluğa dokunmaz."""
    ws = [w for w in W if w[1] > o0 and w[0] < o1]
    L = int((o1 - o0) * SR); g = np.zeros(L)
    if not ws: return np.ones(L)
    for w in ws:
        a = w[0] - ON_PAY; k = int(w[0] * 100)
        while k > 0 and SP[k - 1] and (w[0] - (k - 1) / 100) <= ON_UZ: k -= 1
        a = min(a, k / 100)
        b = w[1] + SON_PAY; k = int(w[1] * 100)
        while k < len(SP) and SP[k] and ((k + 1) / 100 - w[1]) <= SON_UZ: k += 1
        b = max(b, k / 100)
        g[max(0, int((a - o0) * SR)):max(0, int((b - o0) * SR))] = 1
    # kısa boşlukları (kelime arası) doldur: kapı yok
    i = 0; m = g > 0
    while i < L:
        if not m[i]:
            j = i
            while j < L and not m[j]: j += 1
            if j - i < ARA_SUS * SR: g[i:j] = 1
            i = j
        else: i += 1
    k = np.hanning(int(.03 * SR)); k /= k.sum()
    return np.convolve(g, k, mode='same')

def fade(y, ms=6):
    m = int(SR * ms / 1000); y = y.copy()
    if len(y) > 2 * m: y[:m] *= np.linspace(0, 1, m); y[-m:] *= np.linspace(1, 0, m)
    return y

parcalar = []; meta = {}; kw = []; t = 0.6
for bid, ps in SEC.items():
    a = t; segs = []
    for pi, p in enumerate(ps):
        t0, t1 = p[0], p[1]; fl = p[2] if len(p) > 2 else ''
        s, e = incelt(t0, t1)
        if 's' in fl: s = tam(t0)
        if 'e' in fl: e = tam(t1)
        if pi: t += PARCA_ARA
        for (u0, u1) in sikistir(s, e):
            for (o0, o1, ek) in nefes(u0, u1):
                y = A[int(o0 * SR):int(o1 * SR)]; mk = maske(o0, o1)
                mk = np.pad(mk, (0, max(0, len(y) - len(mk))), constant_values=1)[:len(y)]; y = y * mk
                parcalar.append((t, fade(y)))
                kw += [[round(t + max(w[0], o0) - o0, 3), round(t + min(w[1], o1) - o0, 3), w[2].strip()] for w in W
                       if min(w[1], o1) - max(w[0], o0) > 0.5 * (w[1] - w[0])]
                segs.append([round(o0, 3), round(o1, 3), round(t, 3)]); t += (o1 - o0) + ek
    meta[bid] = dict(a=round(a, 3), b=round(t, 3), parcalar=segs); t += BLOK_ARA
N = int((t + 0.5) * SR); x = np.zeros(N)
for (t0, y) in parcalar: i = int(t0 * SR); x[i:i + len(y)] += y
os.makedirs(OUT, exist_ok=True)
with wave.open(os.path.join(OUT, 'kurgu-ses.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).clip(-32768, 32767).astype(np.int16).tobytes())
json.dump(meta, open(os.path.join(OUT, 'kurgu.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(kw, open(os.path.join(OUT, 'kurgu-words.json'), 'w'), ensure_ascii=False)
print('toplam ses', round(t, 1), 'sn', len(meta), 'blok')
