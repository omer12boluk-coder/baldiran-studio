# Kayıt 6 (İblis, Augustinus, Nietzsche), ses/y711 (19 Aralık). En iyi tekrarlar, sessizlik kırpılır, cümleler sırayla dizilir.
# Görseller (k6.py) bu dosyanın yazdığı k6_zaman.json'daki cümle zamanlarına göre çizilir.
# Çıktılar: voice_k6.wav, k6_zaman.json {ad: [başlangıç, bitiş]}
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
def trim(a, b, n='y711'):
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
    ('d1', 1.8, 5.1, 0.6),        # Saf kötülüğün en eski adı da belli:
    ('d2', 5.2, 6.8, 0.5),        # İblis.
    ('d3', 7.0, 12.6, 0.9),       # Kur'an'daki anlatıda, Allah meleklere, Âdem'e secde etmelerini emreder.
    ('d4', 12.6, 14.6, 0.5),      # Hepsi secde eder.
    ('d5', 14.8, 16.6, 0.5),      # İblis hariç.
    ('d6', 16.8, 19.3, 0.9),      # Gerekçesi tek bir cümle:
    ('d7', 19.3, 21.2, 0.45),     # "Ben ondan hayırlıyım.
    ('d8', 21.25, 24.5, 0.3),     # Beni ateşten, onu çamurdan yarattın."
    ('d9', 25.3, 26.8, 1.0),     # Dikkat edin.
    ('d10', 26.85, 29.9, 0.7),    # İblis'in suçu birine işkence etmek değil.
    ('d11', 30.0, 31.9, 0.4),     # Kendini üstün görmek.
    ('d12', 60.2, 64.3, 1.1),     # Hristiyan düşünür Augustinus da benzer bir şey söyler: (3. okuma)
    ('d13', 64.4, 66.6, 0.4),     # Kötülüğün kendi varlığı yoktur.
    ('d14', 67.0, 71.8, 0.7),     # Karanlık nasıl ışığın yokluğuysa, kötülük de iyiliğin yokluğudur.
    ('d15', 71.8, 73.6, 0.6),     # Bir şey yaratmaz.
    ('d16', 73.6, 75.4, 0.35),    # Sadece bozar.
    ('d17', 76.4, 78.1, 1.0),     # Bu fikir güçlü.
    ('d18', 78.15, 79.9, 0.35),   # Ama bir sorunu var.
    ('d19', 80.3, 84.0, 0.8),     # Kötüyü tanımak için, önce iyiyi bilmemiz gerekiyor.
    ('d20', 84.1, 85.7, 0.45),    # Peki iyi ne?
    ('d21', 87.1, 89.8, 1.0),     # Tarih bu konuda pek güven vermiyor.
    ('d22', 120.1, 124.2, 0.8),   # Yüzyıllarca kölelik, düzenin doğal bir parçası sayıldı. (son okuma)
    ('d23', 124.4, 128.1, 0.6),   # Fetihler, medeniyet götürmek diye kutlandı.
    ('d24', 128.3, 132.4, 0.8),   # Bir dönemin iyisi, sonraki dönemin utancı oldu.
    ('d25', 133.3, 137.9, 1.0),   # Alman filozof Nietzsche, bunun üzerine çok sert bir iddiada bulundu.
    ('d26', 151.1, 155.2, 0.9),   # Ona göre en başta, güçlüler kendilerine iyi diyordu, (son okuma)
    ('d27', 155.3, 157.5, 0.3),   # zayıflara da aşağı.
    ('d28', 158.1, 163.7, 0.9),   # Ezilenler, ezenleri güçle yenemedikleri için, kelimeleri tersine çevirdi.
    ('d29', 164.0, 168.9, 0.6),   # Güçlünün gücüne kötü, kendi çaresizliklerine iyi dediler.
    ('d30', 185.4, 188.3, 1.2),   # Nietzsche haklı mı, tartışılır. (son okuma)
    ('d31', 188.4, 190.35, 0.4),  # Ama bir şeyi gösteriyor:
    ('d32', 190.5, 194.3, 0.8),   # Kötü kelimesi neredeyse hep dışarıdan söylenir.
    ('d33', 194.4, 196.6, 0.7),   # Hep başkası içindir.
]
t, out, clips = 0.0, {}, []
prev = None
for L_ in LINES:
    name, a, b, gap = L_[:4]; sn = L_[4] if len(L_) > 4 else 'y711'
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
raw = os.path.join(B, 'voice_k6_raw.wav')
w = wave.open(raw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
from ses_zinciri import CH  # ortak zincir (19 Ara: daha az bas, daha kısık)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', CH + ',apad', '-t', str(END), '-ar', str(SR), '-ac', '1', os.path.join(B, 'voice_k6.wav')], check=True)
json.dump(out, open(os.path.join(B, 'k6_zaman.json'), 'w'), indent=0)
for k, v in out.items():
    if k != 'END': print(f'{k:5s} {v[0]:6.2f}-{v[1]:6.2f}')
print('K6 süre', round(END, 2))
