"""Özgür irade ses miksi: bölüm müzikleri (kamu malı piyano kayıtları, klasik/) + istenirse rehber ses.
Kullanım: python3 miks.py <cikis.wav>          (seslendirmesiz: yalnız müzik; konuşma yerlerinde müzik alçalır)
          SES=1 python3 miks.py <cikis.wav>    (rehber: voice_map'teki kayıt da girer)
plan.py zaman çizelgesini kullanır."""
import json, os, subprocess, sys, numpy as np, plan
SR = 48000; N = int((plan.TOTAL + 0.5) * SR)
def oku(f, ch=2, extra=()):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *extra, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, ch).copy()
def db(x): return 10 ** (x / 20)
def ramp(n, up=True): r = np.linspace(0, 1, n, dtype=np.float32)[:, None]; return r if up else r[::-1]

# 1) konuşma yerleri (altyazı aralıkları) ve istenirse rehber ses
act = np.zeros(N, bool)
for a_, b_, _ in plan.CAPS: act[int(a_ * SR):int(b_ * SR)] = True
for b in plan.CIN: act[int(plan.BSTART[b] * SR):int(plan.BEND[b] * SR)] = True
V = np.zeros((N, 1), np.float32)
if os.environ.get('SES') == '1' and plan.VOICE:
    src = oku(os.path.join(plan.KOK, plan.VOICE[0]['file']), 1)   # ses zaten temizlendi ve ayarlandı (ses_temizle); ikinci kez işlemek sesi boğuyordu
    for v in plan.VOICE:
        s = src[int(v['a'] * SR):int(v['b'] * SR)].copy(); f = int(0.04 * SR); i = int(v['at'] * SR); s = s[:N - i]
        r = np.ones((len(s), 1), np.float32); r[:f] = np.linspace(0, 1, f)[:, None]; r[-f:] = r[:f][::-1]
        V[i:i + len(s)] += s * r

# 2) müzik: bölüm başına bir parça, 2.5 sn çapraz geçiş
# Açılış, I Cin, II Üçte bir saniye, III Zar, IV Üç cevap, V Sen (+ kapanış)
SIRA = ['g3.ogg', 'gymno1.ogg', 'g3.ogg', 'reverie.ogg', 'gymno1.ogg', 'reverie.ogg']
BOL = [(0.0, SIRA[0])] + [(t, f) for (_, t), f in zip(plan.CHAPTERS, SIRA[1:])]
M = np.zeros((N, 2), np.float32); XF = 2.5; OFS = {}
TABAN = {'reverie.ogg': -2.5}   # Debussy daha yoğun ve parlak: biraz daha geride
for k, (t0, f) in enumerate(BOL):
    t1 = BOL[k + 1][0] if k + 1 < len(BOL) else plan.TOTAL + 0.5
    m = oku(os.path.join(plan.KOK, 'klasik', f), 2, ('-af', 'loudnorm=I=-21:TP=-6:LRA=11')) * db(TABAN.get(f, 0))
    bas = OFS.get(f, 0); OFS[f] = bas + int((t1 - t0) * SR)          # aynı parça ikinci kez çalarsa kaldığı yerden
    m = np.concatenate([m, m, m])[bas % len(m):]
    a = max(0, int((t0 - XF / 2) * SR)); b = min(N, int((t1 + XF / 2) * SR)); L = b - a
    while len(m) < L: m = np.concatenate([m, m])
    m = m[:L]; f_ = int(XF * SR)
    if k > 0: m[:f_] *= ramp(f_)
    if k + 1 < len(BOL): m[-f_:] *= ramp(f_, False)
    else: fo = int(6 * SR); m[-fo:] *= ramp(fo, False)
    M[a:b] += m
# konuşma yerlerinde müzik alçalır (yükselme 1.4 sn, alçalma 0.35 sn); seslendirmesiz sürümde daha az
duk = db(-19) if os.environ.get('SES') == '1' else db(-7)   # Ömer: müzik ve ses birlikte yorucu -> konuşurken müzik iyice geride
g = np.where(act, duk, 1.0).astype(np.float32); hop = 480; gg = g[::hop].copy()
for i in range(1, len(gg)):
    c = 1.4 if gg[i] > gg[i - 1] else 0.35
    gg[i] = gg[i - 1] + (gg[i] - gg[i - 1]) * (1 - np.exp(-hop / SR / c * 4.6))
M *= np.repeat(gg, hop)[:N, None]
import sfx
FX = sfx.katman(N, SR) if os.environ.get('EFEKT', '1') == '1' else 0
out = np.repeat(V, 2, 1) + M + FX
out *= db(-2.4)                                          # bütün: yaklaşık -16 LUFS (YouTube zaten -14'e indirir; daha sakin)
pk = np.abs(out).max(); out *= min(1.0, db(-1.0) / pk)   # sıkıştırıcı/sınırlayıcı yok: yalnız tepe -1 dB'e
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', sys.argv[1]], input=out.astype(np.float32).tobytes(), check=True)
print('miks', sys.argv[1], round(plan.TOTAL, 1), 'sn', 'bölümler', [(round(t, 1), f) for t, f in BOL])
