# K2 + K3 ses: Ömer'in kaydı (voice_k2/voice_k3) + tek parça Gnossienne 1 (bölüm arasında kesilmez)
# + Alfred klibinin kendi sesi + Epidemic efektleri (sfx/). Müzik sesin altında kısık (Ömer: müzik çok yüksekti).
# Çıktı: k2_mix.wav, k3_mix.wav (aynı yatağın iki parçası; birleşince dikiş yok)
import numpy as np, subprocess, os, wave
import k2, k3
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
N2, N3 = int(round(k2.DUR * 24)) * SR // 24, int(round(k3.DUR * 24)) * SR // 24  # kare sayısıyla aynı uzunluk
N = N2 + N3; t = np.arange(N) / SR
def load(p, off=0, dur=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(off)] if off else []) + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.int16).astype(float) / 32768
def fit(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
vo = np.concatenate([fit(load(os.path.join(B, 'voice_k2.wav')), N2), fit(load(os.path.join(B, 'voice_k3.wav')), N3)])
full = load(os.path.join(B, 'gnossienne1.mp3')); full /= np.sqrt(np.mean(full[:SR * 60] ** 2)) + 1e-9
mu = fit(np.tile(full, 4), N)
# sesin altında ek kısma
K = int(0.3 * SR); c = np.concatenate([[0], np.cumsum(vo ** 2)]); ve = np.sqrt(np.maximum(0, (c[K:] - c[:-K]) / K))
ve = np.pad(ve, (K // 2, N - len(ve) - K // 2)); duck = 1 - 0.5 * np.clip(ve / 0.05, 0, 1)
ca, cb = k2.MINV(57.6), k2.MINV(62.6)   # Alfred klibi (yeni zaman)
TOT = N / SR
g = np.interp(t, [0, 1.5, ca - 1.2, ca - 0.2, cb + 0.3, cb + 1.5, TOT - 3, TOT], [0, .02, .02, .004, .004, .02, .02, 0])
m = mu * g * duck
cl = load(os.path.join(B, 'klip', 'H_alfred.mp4')); i = int(ca * SR); m[i:i + len(cl)] += cl[:N - i] * 0.9
def sfx(n, at, gain):
    x = load(os.path.join(B, 'sfx', n + '.mp3')); k = np.arange(len(x))
    x = x * np.minimum(1, np.minimum(k / (0.01 * SR), (len(x) - k) / (0.15 * SR))); j = int(at * SR)
    m[j:j + len(x)] += (x * gain)[:N - j]
S2 = {s[0]: s[1] for s in k2.S}; S3 = {s[0]: s[1] for s in k3.S}
for n, at, gn in [('whoosh', S2['kurt'] + 5.8, .10), ('whoosh', S2['amac'] + 2.6, .10), ('whoosh', S2['y1462'] + 0.6, .12),
                  ('hit', S2['prop'] + 2.4, .18), ('whoosh', S2['efsane'] + 1.0, .10), ('marker', S2['kaos'] + 0.8, .2),
                  ('marker', S2['kaos'] + 2.0, .2), ('hit', S2['kaos'] + 3.0, .2), ('whoosh', S2['sadizm'] + 0.4, .12),
                  ('hit', 96.4, .16), ('whoosh', S2['gundelik'] + 1.0, .12)]:
    sfx(n, k2.MINV(at), gn)
for n, at, gn in [('whoosh', S3['soru'] + 2.2, .10), ('whoosh', 12.0, .10), ('marker', 16.0, .18), ('whoosh', S3['sasirtici'] + 2.4, .10),
                  ('marker', S3['meslek'] + 2.1, .14), ('marker', S3['meslek'] + 3.4, .14), ('marker', S3['meslek'] + 4.7, .14),
                  ('whoosh', S3['suclama'] + 3.4, .10), ('hit', S3['secim'] + 5.6, .16), ('whoosh', S3['masum'] + 1.0, .10),
                  ('whoosh', S3['sayi'] + 1.8, .12), ('whoosh', S3['taraf'] + 0.4, .10), ('hit', S3['son'] + 3.8, .16)]:
    sfx(n, N2 / SR + k3.MINV(at), gn)
y = np.clip(m + vo, -1, 1)
for name, part in [('k2_mix.wav', y[:N2]), ('k3_mix.wav', y[N2:])]:
    w = wave.open(os.path.join(B, name), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.repeat((part * 32767).astype(np.int16), 2).tobytes()); w.close()
print('k2+k3 ses ok', N2 / SR, N3 / SR)
