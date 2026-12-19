# Kayıt 5 (Sebepsiz zulüm, Caligula), ses/y627 (19 Aralık). En iyi tekrarlar, sessizlik kırpılır, cümleler sırayla dizilir.
# Görseller (k5.py) bu dosyanın yazdığı k5_zaman.json'daki cümle zamanlarına göre çizilir.
# Çıktılar: voice_k5.wav, k5_zaman.json {ad: [başlangıç, bitiş]}
import numpy as np, subprocess, os, json, wave
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000; HOP = int(0.02 * SR)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768
X = load(os.path.join(B, '..', 'ses', 'y627.m4a'))
n = len(X) // HOP; R = np.sqrt(np.mean(X[:n * HOP].reshape(n, HOP) ** 2, 1) + 1e-12); FLOOR = np.percentile(R, 15)
THR = max(FLOOR * 5, 10 ** (-42 / 20))
def trim(a, b):
    r = R[int(a * 50):int(b * 50)]; on = np.where(r > THR)[0]
    if not len(on): raise SystemExit(f'ses yok {a}-{b}')
    i0 = int(a * 50) + on[0]; i1 = int(a * 50) + on[-1]; k = 0
    while i0 > 0 and R[i0 - 1] > THR * 0.5 and k < 40: i0 -= 1; k += 1
    k = 0
    while i1 + 1 < len(R) and R[i1 + 1] > THR * 0.5 and k < 40: i1 += 1; k += 1
    return i0 / 50 - 0.07, (i1 + 1) / 50 + 0.14

# (ad, kaynak başı, kaynak sonu, önündeki boşluk)  'KLIP'/'SUS': ses yok, süre kadar boşluk
LINES = [
    ('c1', 0.8, 2.9, 0.6),        # Peki ya hiç bahanesi olmayan?
    ('c2', 3.9, 5.85, 0.7),       # Roma imparatoru Caligula.
    ('c3', 5.85, 10.6, 0.7),      # Romalı tarihçi Suetonius'a göre cellatlarına şöyle emir verirdi:
    ('c4', 10.7, 14.0, 0.5),      # "Öyle vur ki, öldüğünü hissetsin."
    ('c5', 52.9, 56.75, 0.9),     # Bir gün de kalabalığa kızıp şöyle dediği anlatılır: (son tekrar)
    ('c6', 56.8, 60.6, 0.45),     # "Keşke Roma halkının tek bir boynu olsaydı."
    ('SUS', 1.0, None, 0.0),
    ('c7', 61.0, 66.0, 0.0),      # Bugün tarihçiler bu hikâyelerin bir kısmının abartıldığını düşünüyor.
    ('c8', 74.3, 77.3, 0.8),      # Ama Caligula bir şeyin simgesi oldu: (2. tekrar)
    ('c9', 77.45, 81.5, 0.4),     # Sınırsız güç ve o gücü acı vermek için kullanmak.
    ('c10', 89.9, 93.6, 1.0),     # Far Cry 3 oyunundaki Vaas'ı hatırlayın. (2. tekrar)
    ('c11', 93.6, 96.9, 0.35),    # Esirine deliliğin tanımını anlatıyor.
    ('KLIP', 19.6, None, 0.5),    # Vaas: "the definition of insanity"
    ('c12', 102.9, 105.95, 0.7),  # Asıl korkunç olan sözleri değil.
    ('c13', 106.0, 109.3, 0.35),  # Onu hiçbir şeyin durduramayacağını bilmesi.
    ('c14', 114.0, 115.85, 1.0),  # Bahanesi yok. (2. tekrar)
    ('c15', 115.9, 117.35, 0.3),  # Amacı yok.
    ('c16', 117.4, 119.5, 0.45),  # Zulmün kendisi amaç.
    ('c17', 119.5, 122.5, 1.0),   # Çoğumuz buna saf kötülük deriz.
    ('c18', 122.55, 124.7, 0.35), # Ve içimiz biraz rahatlar.
    ('c19', 125.9, 131.4, 0.6),   # Çünkü kötülük böyle bir şeyse, bizden çok uzakta demektir.
]
t, out, clips = 0.0, {}, []
prev = None
for name, a, b, gap in LINES:
    st = t + gap
    if b is None: out[name] = [st, st + a]; t = st + a; continue
    if a == 'AT':
        p = out[prev]; x = p[0] + (b - p[2]); out[name] = [x, p[1], b]; continue
    s, e = trim(a, b); clips.append((s, e, st)); out[name] = [st, st + e - s, s]; t = st + e - s
    prev = name
END = t + 3.0; out['END'] = END
v = np.zeros(int(END * SR) + SR)
for s, e, st in clips:
    x = X[int(s * SR):int(e * SR)].copy(); f = int(0.012 * SR)
    x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3); i = int(st * SR); v[i:i + len(x)] += x
v = v[:int(END * SR)]
raw = os.path.join(B, 'voice_k5_raw.wav')
w = wave.open(raw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
CH = 'highpass=f=90,equalizer=f=220:t=q:w=1.0:g=-3,equalizer=f=3200:t=q:w=1.2:g=3,lowpass=f=14000,acompressor=threshold=-22dB:ratio=2:attack=10:release=150:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=11'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', CH + ',apad', '-t', str(END), '-ar', str(SR), '-ac', '1', os.path.join(B, 'voice_k5.wav')], check=True)
json.dump(out, open(os.path.join(B, 'k5_zaman.json'), 'w'), indent=0)
for k, v in out.items():
    if k != 'END': print(f'{k:5s} {v[0]:6.2f}-{v[1]:6.2f}')
print('K5 süre', round(END, 2))
