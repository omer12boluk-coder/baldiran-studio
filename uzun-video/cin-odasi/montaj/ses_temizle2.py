# Çin Odası v2 ses temizliği (13 Ara: "boğuk, burnum tıkalı gibi" notu).
# 0) Kaynak grubu başına eşleştirme EQ'su (doğrusal fazlı FIR): kayıt boyunca mikrofon/ortam değiştiği için
#    her grup ayrı düzeltilir. Gruplar: A = 486 (1489. saniyeden önce), B = 486 (sonrası, daha boğuk),
#    C = 487/488, D = 489. Eğri eq.json'dan okunur (yoksa düz). Sonra ses_temizle.py zinciri + ses-isle.sh.
# Kullanım: python3 ses_temizle2.py <kurgu-dizini> [eq.json]     Çıkış: <dizin>/kurgu-ses-islenmis.m4a
import subprocess, numpy as np, wave, sys, json, os
from scipy.signal import firwin2, fftconvolve
D = sys.argv[1].rstrip('/') + '/'; EQ = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
sr = 48000
def oku(f):
    return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'],
                                        capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def yaz(f, y):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', f], input=y.tobytes(), check=True)
def grup(k, u0): return 'A' if k == '486' and u0 < 1489 else 'B' if k == '486' else 'C' if k in ('487', '488') else 'D'
def fir(bantlar):
    fc = np.array([float(b) for b in bantlar]); g = np.array([bantlar[b] for b in bantlar])
    f = np.concatenate([[0], np.geomspace(20, 23900, 400), [24000]])
    gd = np.interp(np.log10(np.maximum(f, 20)), np.log10(fc), g)
    return firwin2(2047, f / 24000, 10 ** (gd / 20))
x = oku(D + 'kurgu-ses.wav')
kj = json.load(open(D + 'kurgu.json'))
if EQ:
    H = {g: fir(b) for g, b in EQ.items()}
    Y = {g: fftconvolve(x, h, mode='same') for g, h in H.items()}
    m = {g: np.zeros(len(x)) for g in H}; esk = np.zeros(len(x))
    for v in kj.values():
        for k, u0, u1, t in v['parcalar']:
            g = grup(k, u0); i0 = int((t - .2) * sr); i1 = int((t + u1 - u0 + .2) * sr)
            if g in m: m[g][max(0, i0):i1] = 1
    tot = sum(m.values()); kalan = (tot == 0).astype(float); tot[tot == 0] = 1
    k = np.hanning(int(.04 * sr)); k /= k.sum()
    y = x * np.convolve(kalan, k, 'same')
    for g in H: y += Y[g] * np.convolve(m[g] / tot, k, 'same')
    x = y
yaz(D + 'ses-eq.wav', x)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', D + 'ses-eq.wav', '-af', 'afftdn=nr=10:nf=-58:tn=1', '-c:a', 'pcm_s24le', D + 'ses-dn.wav'], check=True)
x = oku(D + 'ses-dn.wav')
fr = int(.01 * sr); n = len(x) // fr
db = 20 * np.log10(np.sqrt((x[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9)
sp = db > -32; m = sp.copy()
for k in range(1, 4): m[:-k] |= sp[k:]
for k in range(1, 15): m[k:] |= sp[:-k]
i = 0
while i < len(m):
    if not m[i]:
        j = i
        while j < len(m) and not m[j]: j += 1
        if i > 0 and j < len(m) and j - i < 30: m[i:j] = True
        i = j
    else: i += 1
g = np.where(m, 1.0, 10 ** (-36 / 20)); g = np.repeat(g, fr); g = np.concatenate([g, np.full(len(x) - len(g), g[-1])])
k = np.hanning(int(.015 * sr)); k /= k.sum(); g = np.convolve(g, k, mode='same')
yaz(D + 'ses-kapili.wav', x * g)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', D + 'ses-kapili.wav', '-af', 'adeclick=w=55:o=75:t=2,deesser=i=0.4:m=0.5:f=0.5,equalizer=f=3200:t=q:w=1.2:g=-1.5', '-c:a', 'pcm_s24le', D + 'ses-declick.wav'], check=True)
subprocess.run(['bash', '/mnt/project-files/baldiran/ses-isle.sh', D + 'ses-declick.wav', D + 'kurgu-ses-islenmis.m4a'], check=True)
