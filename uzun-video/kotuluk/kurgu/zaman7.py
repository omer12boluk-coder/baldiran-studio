# Kayıt 7 (Eichmann, Arendt), ses/y714 (19 Aralık). En iyi tekrarlar, sessizlik kırpılır, cümleler sırayla dizilir.
# Görseller (k7.py) bu dosyanın yazdığı k7_zaman.json'daki cümle zamanlarına göre çizilir.
# Çıktılar: voice_k7.wav, k7_zaman.json {ad: [başlangıç, bitiş]}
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
def trim(a, b, n='y714'):
    X, R, THR = src(n)
    r = R[int(a * 50):int(b * 50)]; on = np.where(r > THR)[0]
    if not len(on): raise SystemExit(f'ses yok {a}-{b}')
    i0 = int(a * 50) + on[0]; i1 = int(a * 50) + on[-1]; k = 0
    while i0 > 0 and R[i0 - 1] > THR * 0.5 and k < 40: i0 -= 1; k += 1
    k = 0
    while i1 + 1 < len(R) and R[i1 + 1] > THR * 0.5 and k < 40: i1 += 1; k += 1
    return i0 / 50 - 0.07, (i1 + 1) / 50 + 0.14

# (ad, kaynak başı, kaynak sonu, önündeki boşluk) — her cümlenin son temiz okuması
LINES = [
    ('e1', 0.9, 3.0, 0.6),        # Peki ya içeriden bakarsak?
    ('e2', 3.6, 6.4, 0.8),        # Bin dokuz yüz altmış bir, Kudüs.
    ('e3', 6.6, 10.0, 0.5),       # Cam bir kabinin içinde bir adam oturuyor.
    ('e4', 10.0, 11.8, 0.5),      # Adolf Eichmann. (19 Ara: 13,0'a kadar açıktı, ilk okumanın 'Milyon' başı giriyordu)
    ('e5', 21.0, 27.5, 0.7),      # Milyonlarca Yahudi'nin ölüm kamplarına taşınmasını organize etmiş bir Nazi subayı. (2. okuma)
    ('e6', 27.8, 29.9, 1.0),      # Salonda bir filozof var.
    ('e6b', 29.95, 31.8, 0.4),    # Hannah Arendt.
    ('e7', 32.5, 34.85, 0.6),     # Bir canavar görmeyi bekliyor.
    ('e8', 34.9, 37.15, 0.6),     # Ama karşısında canavar yok.
    ('e9', 37.15, 39.5, 0.4),     # Sıradan bir memur var.
    ('e10', 39.5, 44.9, 0.6),     # Tren saatlerinden, evraklardan, terfisinden bahseden sıradan bir adam.
    ('e11', 51.1, 53.4, 0.6),     # Ve durmadan aynı şeyi söylüyor: (2. okuma)
    ('e12', 53.5, 56.2, 0.45),    # "Ben sadece emirleri uyguladım."
    ('e13', 57.2, 60.2, 0.9),     # Arendt buna kötülüğün sıradanlığı dedi.
    ('e14', 83.5, 87.0, 1.0),     # Bu fikir çok tartışıldı. (3. okuma)
    ('e15', 87.0, 93.25, 0.5),    # Bazı tarihçilere göre sonradan ortaya çıkan kayıtlar, Eichmann'ın o kadar da sıradan olmadığını,
    ('e16', 93.25, 96.35, 0.3),   # yaptığına inanan bir Nazi olduğunu gösterdi.
    ('e17', 96.35, 98.9, 0.5),    # Mahkemede rol yapmış olabilir.
    ('e18', 99.4, 102.2, 1.0),    # Ama Arendt'in asıl sorusu yine ayakta:
    ('e19', 102.6, 105.0, 0.6),   # Milyonlarca insanın ölümü için,
    ('e20', 105.0, 107.3, 0.3),   # milyonlarca canavar gerekmiyor.
    ('e21', 107.4, 109.6, 0.6),   # Trenleri zamanında kaldıran,
    ('e22', 109.6, 111.15, 0.3),  # evrakları imzalayan,
    ('e23', 111.15, 113.9, 0.3),  # soru sormayan insanlar yeterli.
    ('e24', 122.0, 125.5, 1.2),   # En büyük kötülükleri her zaman canavarlar yapmıyor. (3. okuma)
    ('e25', 125.5, 129.0, 0.6),   # Düşünmeyi bırakan, sıradan insanlar yapıyor.
]
t, out, clips = 0.0, {}, []
prev = None
for L_ in LINES:
    name, a, b, gap = L_[:4]; sn = L_[4] if len(L_) > 4 else 'y714'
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
raw = os.path.join(B, 'voice_k7_raw.wav')
w = wave.open(raw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
from ses_zinciri import CH  # ortak zincir (19 Ara: daha az bas, daha kısık)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', CH + ',apad', '-t', str(END), '-ar', str(SR), '-ac', '1', os.path.join(B, 'voice_k7.wav')], check=True)
json.dump(out, open(os.path.join(B, 'k7_zaman.json'), 'w'), indent=0)
for k, v in out.items():
    if k != 'END': print(f'{k:5s} {v[0]:6.2f}-{v[1]:6.2f}')
print('K7 süre', round(END, 2))
