"""Çin Odası ses mixi: Ömer'in işlenmiş sesi + bölüm müzikleri (sesin altında kısılır) + yapı efektleri.
Kullanım: python3 miks.py <cikis.wav>   (plan.py zaman çizelgesini kullanır)"""
import json, subprocess, sys, numpy as np, plan
SR = 48000; N = int((plan.TOTAL + 0.5) * SR)
def oku(f, ch=2, extra=()):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *extra, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, ch).copy()
def db(x): return 10 ** (x / 20)
def ramp(n, up=True): r = np.linspace(0, 1, n, dtype=np.float32)[:, None]; return r if up else r[::-1]

# 1) ses
V = np.zeros((N, 1), np.float32); act = np.zeros(N, bool)
src = oku(plan.VOICE[0]['file'], 1) if plan.VOICE else None
if not plan.VOICE:   # kayıt gelmeden önizleme: ses yok, müzik kısma yerleri tahmini altyazı sürelerinden
    for a_, b_, _ in plan.CAPS: act[int(a_ * SR):int(b_ * SR)] = True
def oda_yatagi(x, n):
    # 14 Ara (Ömer: "kesimlerde her şey tamamen sessiz, konuşurken ise ufacık arka plan sesi var, sürekli cut hissi"):
    # bloklar arası boşluklar dijital sessizlik yerine Ömer'in kendi oda sesiyle dolar. İşlenmiş kaydın en sessiz
    # karelerinden spektrum çıkarılır, aynı renkte gürültü üretilir ve seviyesi eşlenir.
    x = x[:, 0].astype(np.float64); fr = 480; m = len(x) // fr
    d = 20 * np.log10(np.sqrt((x[:m * fr].reshape(m, fr) ** 2).mean(1)) + 1e-12)
    q = np.where(d <= np.percentile(d, 8))[0]; L = 2048; w = np.hanning(L); P = np.zeros(L // 2 + 1); k = 0
    for j in q:
        c = x[j * fr: j * fr + L]
        if len(c) == L: P += np.abs(np.fft.rfft(c * w)) ** 2; k += 1
    hedef = np.sqrt(np.mean(np.concatenate([x[j * fr:(j + 1) * fr] for j in q]) ** 2))
    B = 1 << 18; H = np.interp(np.linspace(0, 1, B // 2 + 1), np.linspace(0, 1, L // 2 + 1), np.sqrt(P / k))
    y = np.zeros(n + B); hw = np.hanning(B); rng = np.random.default_rng(7)
    for i in range(0, n + B // 2, B // 2):
        z = np.fft.irfft(H * np.exp(2j * np.pi * rng.random(B // 2 + 1)), B) * hw
        y[i:i + B] += z[:len(y) - i]
    y = y[B // 2:B // 2 + n]; y *= hedef / (np.sqrt(np.mean(y ** 2)) + 1e-12)
    print('oda yatağı', round(20 * np.log10(hedef), 1), 'dB', file=sys.stderr)
    return y.astype(np.float32)[:, None]
wv = np.zeros((N, 1), np.float32)
for v in plan.VOICE:
    s = src[int(v['a'] * SR):int(v['b'] * SR)].copy(); f = int(0.04 * SR)
    i = int(v['at'] * SR); s = s[:N - i]; r = np.ones((len(s), 1), np.float32)
    r[:f] = np.sin(np.linspace(0, np.pi / 2, f, dtype=np.float32))[:, None] ** 2; r[-f:] = r[:f][::-1]
    V[i:i + len(s)] += s * r; wv[i:i + len(s)] = np.maximum(wv[i:i + len(s)], r); act[i:i + len(s)] = True
if plan.VOICE: V += oda_yatagi(src, N) * (1 - wv)   # sesin olmadığı her yerde oda sesi, 40 ms çapraz geçişle

# 2) müzik: bölüm başına bir parça, -22 LUFS, 2.5 sn geçiş
# 13 Ara: Ömer önceki müziği beğenmedi ("klasik kullanalım"). Hepsi kamu malı piyano kayıtları (Wikimedia Commons).
BOL = [(0.0, 'g3.ogg')] + [(t, f) for (_, t), f in zip(plan.CHAPTERS[1:], ['g2.ogg', 'noct19.flac', 'reverie.ogg'])]
M = np.zeros((N, 2), np.float32); XF = 2.5
for k, (t0, f) in enumerate(BOL):
    t1 = BOL[k + 1][0] if k + 1 < len(BOL) else plan.TOTAL + 0.5
    m = oku('klasik/' + f, 2, ('-af', 'loudnorm=I=-25:TP=-8:LRA=11'))
    a = max(0, int((t0 - XF / 2) * SR)); b = min(N, int((t1 + XF / 2) * SR)); L = b - a
    while len(m) < L: m = np.concatenate([m, m])
    m = m[:L]; f_ = int(XF * SR)
    if k > 0: m[:f_] *= ramp(f_)
    if k + 1 < len(BOL): m[-f_:] *= ramp(f_, False)
    else: fo = int(6 * SR); m[-fo:] *= ramp(fo, False)
    M[a:b] += m
# 13 Ara (Ömer: "müzik hem çok sesli hem durmadan çalıyor, bazı yerlerde durmalı"):
# müzik yalnız giriş, bölüm başları, can alıcı cümleler ve kapanışta; anlatım bloklarında tamamen susar.
# None = bloğun tamamı, sayı = bloğun ilk o kadar saniyesi.
MUZIK = {'C01': None, 'C02': None, 'C03': None, 'C04': None, 'C06': None,
         'cI': None, 'cII': None, 'cIII': None, 'cIV': None,
         'C20': 6, 'C08y': 6, 'C33': 6, 'C44': 8,
         'C24': None, 'C29': None, 'C37': None, 'C43': None, 'C43t': None, 'C14': None, 'C49': None, 'C52': None,
         'C53': None, 'C54-gorus': None, 'C54': None}
bas, son = {}, {}
for sh in plan.TL:
    bas.setdefault(sh['sid'], sh['start']); son[sh['sid']] = sh['start'] + sh['dur']
son[plan.ORDER[-1]] = plan.TOTAL + 0.5
kap = np.zeros(N, np.float32)
for b, d in MUZIK.items():
    if b not in bas: print('UYARI müzik bloğu yok', b, file=sys.stderr); continue
    a = bas[b]; e = son[b] if d is None else min(son[b], a + d)
    kap[int(a * SR):int(e * SR)] = 1
# 14 Ara (Ömer: "bölümün tamamında müziği kapatmak değildi, sadece cümleyi tahayyül edecek ufak bir zaman"):
# müzik artık anlatım bloklarında da susmaz; MUZIK dışındaki yerlerde 7 dB daha alçak çalar.
# Nefes duraklarında müzik yükselmez, sesin altındaki seviyede kalır (kısa bir alçalma gibi duyulur).
kap = np.maximum(kap, db(-7)).astype(np.float32)
for b in plan.ORDER:
    if plan.EK_ARA.get(b, 0) >= plan.NEFES and b in son:
        t = son[b] - plan.GAP - plan.EK_ARA[b]; act[int(t * SR):int((son[b]) * SR)] = True
# ducking: ses varken -13 dB; yükselme 1.4 sn, alçalma 0.35 sn
g = (np.where(act, db(-13), 1.0) * kap).astype(np.float32); hop = 480; gg = g[::hop].copy()
for i in range(1, len(gg)):
    up = gg[i] > gg[i - 1]
    c = 1.4 if up else 0.35
    al = 1 - np.exp(-hop / SR / c * 4.6); gg[i] = gg[i - 1] + (gg[i] - gg[i - 1]) * al
M *= np.repeat(gg, hop)[:N, None]

# 3) efektler: vuruş anı o kelimenin başına
S = np.zeros((N, 2), np.float32); cfg = json.load(open('sfx.json')); yer = []
for y in cfg['yerler']:
    if y['blok'] not in plan.TXT: print('UYARI efekt bloğu yok', y['blok'], file=sys.stderr); continue
    d = cfg['dosyalar'][y['ses']]; kel = y['vurgu'].split()[0]
    t = plan.anc_abs(y['blok'], kel) - d['vurus_sn']; s = oku('sfx/' + y['ses'] + '.mp3', 2) * db(y['db'])
    if 'kuyruk_sn' in d:  # vuruştan sonraki uzun alçak frekans kuyruğu (mide guruldaması gibi duyuluyor) kısa kesilir
        k0 = int((d['vurus_sn'] + d['kuyruk_sn']) * SR); kf = int(0.5 * SR); s = s[:k0 + kf].copy()
        s[k0:] *= np.cos(np.linspace(0, np.pi / 2, len(s) - k0))[:, None] ** 2
    i = max(0, int(t * SR)); s = s[:N - i]; S[i:i + len(s)] += s; yer.append((y['blok'], y['vurgu'], round(t + d['vurus_sn'], 2)))

import anim_sfx
A, asay, nt, nr = anim_sfx.yap(N); print('animasyon sesi', asay, 'tuş örneği', nt, nr)
out = np.repeat(V, 2, 1) * db(-3.01) + M + S + A   # mono ses iki kanala: -3 dB ile -14 LUFS korunur
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'alimiter=limit=0.89:level=false',
                '-c:a', 'pcm_s24le', sys.argv[1]], input=out.astype(np.float32).tobytes(), check=True)
for x in yer: print('efekt', *x)
