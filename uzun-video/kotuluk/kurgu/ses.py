# K1 ses: Ömer'in kaydından tekrarları atar, temizler; Satie + Epidemic Sound efektleri + kliplerin kendi sesi.
import numpy as np, subprocess, os, wave
import k1
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
SRC = os.path.join(B, '..', 'ses', 'kayit-1.m4a')
def tn(o):
    x = o - sum(b - a for a, b in k1.CUTS if o >= b)
    return k1.MINV(x + 27.9) - k1.A_NEW if k1.ZM else x

# 1) ses: tutulacak aralıklar
keep, s = [], 0.0
for a, b in k1.CUTS: keep.append((s, a)); s = b
keep.append((s, k1.END))
keep = [(a, b) for a, b in keep if b - a > 0.1]
flt = ''.join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.04}:d=0.04[s{i}];" for i, (a, b) in enumerate(keep))
flt += ''.join(f'[s{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=0:a=1,highpass=f=90,equalizer=f=220:t=q:w=1.0:g=-3,equalizer=f=3200:t=q:w=1.2:g=3,lowpass=f=14000,acompressor=threshold=-22dB:ratio=2:attack=10:release=150:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=11[v]'
if k1.ZM:  # yeni kayıt: zaman.py'nin hazırladığı sesten K1 kısmı
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(B, 'voice_ak.wav'), '-af', f'atrim={k1.A_NEW}:{k1.ZM["END_NEW"]},asetpts=PTS-STARTPTS',
                    '-ar', str(SR), '-ac', '1', os.path.join(B, 'k1_voice.wav')], check=True)
else: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', flt, '-map', '[v]', '-ar', str(SR), '-ac', '1', os.path.join(B, 'k1_voice.wav')], check=True)

# 2) müzik/efekt
N = int(k1.DUR * SR) + SR; t = np.arange(N) / SR
rng = np.random.default_rng(1)
def env(a, b, fi=2.0, fo=2.0):
    return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)
# alt müzik: "Sad and Raining Days" (Ömer verdi), sesin altında kısık; deprem gürültüsü ve sessizlikte susar
def load(path, mono=True):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768
MOFF = float(os.environ.get('MUSIC_OFF', '0'))  # birleşik videoda müzik açılıştan devam eder
mu = load(os.path.join(B, 'gymnopedie1.mp3'))
NORM = np.sqrt(np.mean(mu[:SR * 60] ** 2)) + 1e-9
mu = mu[int(MOFF * SR):][:N]; mu = np.pad(mu, (0, N - len(mu)))
mu /= NORM
vo = load(os.path.join(B, 'k1_voice.wav')); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
K = int(0.3 * SR)
c = np.concatenate([[0], np.cumsum(vo ** 2)]); ve = np.sqrt(np.maximum(0, (c[K:] - c[:-K]) / K)); ve = np.pad(ve, (K // 2, N - len(ve) - K // 2))
duck = 1 - 0.45 * np.clip(ve / 0.05, 0, 1)
m = mu * 0.018 * duck * (env(0, tn(44.0), 0.05 if MOFF else 1.5, 0.6) + env(tn(52.6), k1.DUR, 2.5, 2.5))
# efektler: hepsi Epidemic Sound (Higgsfield üzerinden indirildi, sfx/), kodla ses üretilmez
SFX = os.path.join(B, 'sfx')
def sfx(name, at_orig, g, off=0.0, dur=None, fi=0.01, fo=0.15):
    x = load(os.path.join(SFX, name + '.mp3'))[int(off * SR):]
    if dur: x = x[:int(dur * SR)]
    n = len(x); k = np.arange(n)
    e = np.minimum(1, np.minimum(k / max(1, fi * SR), (n - k) / max(1, fo * SR)))
    i = int(tn(at_orig) * SR); m[i:i + n] += (x * e * g)[:len(m) - i]
CUE = [  # (efekt, orijinal saniye, kazanç, başlangıç ofseti, süre, giriş, çıkış)
    ('whoosh', 28.0, .22), ('hit', 28.85, .32),
    ('whoosh', 38.8, .18),
    ('quake', 43.8, 1.5, 0, 4.4, .3, 2.0),
    ('whoosh', 54.9, .15), ('whoosh', 58.5, .10), ('whoosh', 60.2, .10), ('whoosh', 61.8, .10), ('hit', 63.8, .35),
    ('hit', 71.4, .30), ('marker', 72.1, .28), ('marker', 72.32, .28), ('hit', 74.2, .16), ('hit', 76.8, .35),
    ('whoosh', 86.4, .14),
    ('pencil', 91.15, .28, 0, 1.0), ('crack', 91.5, .45), ('pencil', 92.0, .22, 1.2, .6),
    ('riser', 93.45, .22),
    ('heart', 110.8, .40, 0, 5.0, .2, .8),
    ('paper', 115.95, .40), ('type', 122.8, .6, 0, 3.9, .02, .3), ('marker', 127.2, .35),
    ('hall', 130.1, .45, 0, 4.9, 1.0, .8),
]
for c in CUE: sfx(*c)
def amb(name, at_orig, off, dur, g, fi=0.5, fo=1.0):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(dur), '-i', os.path.join(B, 'klip', name + '.mp4'), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.int16).astype(float) / 32768
    if not len(x): return
    e = np.minimum(1, np.minimum(np.arange(len(x)) / (fi * SR), (len(x) - np.arange(len(x))) / (fo * SR)))
    i = int(tn(at_orig) * SR); m[i:i + len(x)] += (x * e * g)[:len(m) - i]
# 04:17 sahnesinde ses yok (tik ve sokak sesi beğenilmedi), sadece müzik
amb('C_enkaz_gece', 48.3, 1.0, 4.1, 0.7)   # SUS: enkaz başında gerçek ses
amb('E_kepce', 52.4, 0, 5.6, 0.12)
m = np.clip(m, -1, 1)
w = wave.open(os.path.join(B, 'k1_fx.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((m * 32767 * 0.9).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(B, 'k1_voice.wav'), '-i', os.path.join(B, 'k1_fx.wav'),
                '-filter_complex', '[1:a]volume=0.9[f];[0:a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]',
                '-map', '[a]', '-ar', str(SR), '-ac', '2', os.path.join(B, 'k1_mix.wav')], check=True)
print('ses ok')
