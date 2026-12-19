# Kayıt 5 (Sebepsiz zulüm, Caligula), ses/y648 (19 Aralık, Ömer'in 2. okuması; c9 y627'den: y648'de 'acı çekmek' okunmuş). En iyi tekrarlar, sessizlik kırpılır, cümleler sırayla dizilir.
# Görseller (k5.py) bu dosyanın yazdığı k5_zaman.json'daki cümle zamanlarına göre çizilir.
# Çıktılar: voice_k5.wav, k5_zaman.json {ad: [başlangıç, bitiş]}
import numpy as np, subprocess, os, json, wave
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000; HOP = int(0.02 * SR)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768
SRC = {}
def src(n):
    if n not in SRC:
        X = load(os.path.join(B, '..', 'ses', n + '.m4a'))
        k = len(X) // HOP; R = np.sqrt(np.mean(X[:k * HOP].reshape(k, HOP) ** 2, 1) + 1e-12)
        SRC[n] = (X, R, max(np.percentile(R, 15) * 5, 10 ** (-42 / 20)))
    return SRC[n]
def trim(a, b, n='y648'):
    X, R, THR = src(n)
    r = R[int(a * 50):int(b * 50)]; on = np.where(r > THR)[0]
    if not len(on): raise SystemExit(f'ses yok {a}-{b}')
    i0 = int(a * 50) + on[0]; i1 = int(a * 50) + on[-1]; k = 0
    while i0 > 0 and R[i0 - 1] > THR * 0.5 and k < 40: i0 -= 1; k += 1
    k = 0
    while i1 + 1 < len(R) and R[i1 + 1] > THR * 0.5 and k < 40: i1 += 1; k += 1
    return i0 / 50 - 0.07, (i1 + 1) / 50 + 0.14

# (ad, kaynak başı, kaynak sonu, önündeki boşluk)  'KLIP'/'SUS': ses yok, süre kadar boşluk
LINES = [
    ('c1', 2.0, 4.9, 0.6),        # Peki ya hiç bahanesi olmayan?
    ('c2', 5.4, 7.75, 0.7),       # Roma imparatoru Caligula.
    ('c3', 7.8, 12.6, 0.7),       # Romalı tarihçi Suetonius'a göre cellatlarına şöyle emir verirdi:
    ('c4', 12.6, 15.7, 0.5),      # "Öyle vur ki, öldüğünü hissetsin."
    ('c5', 15.8, 20.25, 0.9),     # Bir gün de kalabalığa kızıp şöyle dediği anlatılır:
    ('c6', 20.3, 23.9, 0.45),     # "Keşke Roma halkının tek bir boynu olsaydı."
    ('SUS', 1.0, None, 0.0),
    ('c7', 26.0, 31.7, 0.0),      # Bugün tarihçiler bu hikâyelerin bir kısmının abartıldığını düşünüyor.
    ('c8', 31.8, 34.9, 0.8),      # Ama Caligula bir şeyin simgesi oldu:
    ('c9', 77.45, 81.5, 0.4, 'y627'),  # Sınırsız güç ve o gücü acı vermek için kullanmak. (y648'de "acı çekmek" okunmuş)
    ('c10', 39.3, 42.9, 1.0),     # Far Cry 3 oyunundaki Vaas'ı hatırlayın.
    ('c11', 42.9, 46.2, 0.35),    # Esirine deliliğin tanımını anlatıyor.
    ('KLIP', 19.6, None, 0.5),    # Vaas: "the definition of insanity"
    ('c12', 69.8, 72.5, 0.7),     # Asıl korkunç olan sözleri değil. (son tekrar)
    ('c13', 72.6, 75.8, 0.35),    # Onu hiçbir şeyin durduramayacağını bilmesi.
    ('c14', 75.9, 77.5, 1.0),     # Bahanesi yok.
    ('c15', 77.5, 78.9, 0.3),     # Amacı yok.
    ('c16', 78.95, 81.5, 0.45),   # Zulmün kendisi amaç.
    ('c17', 81.6, 84.35, 1.0),    # Çoğumuz buna saf kötülük deriz.
    ('c18', 84.35, 86.8, 0.35),   # Ve içimiz biraz rahatlar.
    ('c19', 93.3, 98.4, 0.6),     # Çünkü kötülük böyle bir şeyse, bizden çok uzakta demektir. (2. tekrar)
]
t, out, clips = 0.0, {}, []
prev = None
for L_ in LINES:
    name, a, b, gap = L_[:4]; sn = L_[4] if len(L_) > 4 else 'y648'
    st = t + gap
    if b is None: out[name] = [st, st + a]; t = st + a; continue
    if a == 'AT':
        p = out[prev]; x = p[0] + (b - p[2]); out[name] = [x, p[1], b]; continue
    s, e = trim(a, b, sn); clips.append((s, e, st, sn)); out[name] = [st, st + e - s, s]; t = st + e - s
    prev = name
END = t + 3.0; out['END'] = END
v = np.zeros(int(END * SR) + SR)
for s, e, st, sn in clips:
    X = src(sn)[0]; x = X[int(s * SR):int(e * SR)].copy(); f = int(0.012 * SR)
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
