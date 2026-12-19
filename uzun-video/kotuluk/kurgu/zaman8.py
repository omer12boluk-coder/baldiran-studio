# Kayıt 8 (Milgram ve kapanış), ses/y715 (19 Aralık). En iyi tekrarlar, sessizlik kırpılır, cümleler sırayla dizilir.
# Görseller (k8.py) bu dosyanın yazdığı k8_zaman.json'daki cümle zamanlarına göre çizilir.
# Çıktılar: voice_k8.wav, k8_zaman.json {ad: [başlangıç, bitiş]}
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
def trim(a, b, n='y715'):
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
    ('f1', 2.9, 8.7, 0.6),          # Aynı yıl Amerika'da, Yale Üniversitesi'nde, psikolog Stanley Milgram bir deney yaptı.
    ('psi', 'AT', 5.75, 0),         # 'psikolog' (f1 içinde)
    ('f2', 11.8, 16.9, 0.8),        # Gönüllülere, yan odadaki birine, her yanlış cevapta elektrik vermeleri söylendi.
    ('f3', 32.3, 34.35, 0.8),       # Voltaj her seferinde arttı. (3. okuma)
    ('f4', 34.4, 36.7, 0.45),       # Yan odadan bağırışlar geldi.
    ('f5', 36.8, 38.8, 0.4),        # Duvarlara vuruldu.
    ('f6', 62.9, 65.15, 0.9),       # Aslında elektrik falan yoktu. (4. okuma)
    ('f7', 65.3, 67.95, 0.4),       # Yan odadaki adam sadece bir oyuncuydu.
    ('f8', 68.1, 70.5, 0.5),        # Ama gönüllüler bunu bilmiyordu.
    ('f9', 71.2, 75.0, 0.8),        # Beyaz önlüklü bir adam, sadece şunu söylüyordu:
    ('KLIP', 4.0, None, 0.4),       # Obedience (1962): "The experiment requires that you continue."
    ('f10', 79.4, 83.2, 0.8),       # Gönüllülerin üçte ikiye yakını en sona kadar gitti.
    ('f11', 101.2, 103.6, 0.5),     # Dört yüz elli volta kadar. (4. okuma)
    ('f12', 103.7, 105.6, 2.0),     # Onlar sadist değildi.  (önünde SUS 2 sn)
    ('f13', 105.7, 107.2, 0.4),     # Psikopat değildi.
    ('f14', 107.3, 109.8, 0.4),     # Hatta bir davaya bile inanmıyorlardı.
    ('f15', 110.0, 113.0, 0.8),     # Sadece biri onlara devam demişti.
    ('f16', 117.1, 119.9, 1.2),     # Ama deneyin daha az bilinen bir tarafı var. (2. okuma)
    ('f17', 120.2, 123.4, 0.6),     # Milgram deneyi onlarca farklı biçimde tekrarladı.
    ('f18', 123.6, 125.85, 0.6),    # Deneyi yöneten adam odadan çıkıp,
    ('f19', 125.9, 128.05, 0.25),   # talimatları telefonla verdiğinde,
    ('f20', 128.1, 129.95, 0.3),    # itaat birden düştü.
    ('f21', 130.9, 137.45, 0.8),    # Gönüllünün yanına, devam etmeyi reddeden iki kişi oturtulduğunda, neredeyse herkes durdu.
    ('f22', 166.5, 169.0, 1.0),     # Yani düğmeye basan elin arkasında, (4. okuma)
    ('f23', 169.05, 171.15, 0.3),   # çoğu zaman bir kötülük yoktu.
    ('f24', 171.2, 172.8, 0.6),     # Bir ortam vardı.
    ('f25', 172.85, 177.3, 0.5),    # Ve birinin hayır demesi, o ortamı değiştirmeye yetiyordu.
    ('f26', 178.3, 180.3, 1.4),     # Başlıkta bir soru sorduk:
    ('f27', 180.4, 182.6, 0.4),     # Bazı insanları kötü yapan ne?
    ('f28', 189.5, 191.3, 1.2),     # Belki de soru yanlış. (2. okuma)
    ('f29', 191.5, 194.0, 0.5),     # Belki bazı insanlar diye bir şey yok.
    ('f30', 194.4, 198.7, 1.0),     # Voyvoda'yı, Caligula'yı, Joker'i, uzakta tutmak kolay.
    ('f31', 199.1, 205.6, 0.7),     # Zor olan, Milgram'ın odasında o düğmenin başında oturanın, kendimiz olabileceğini kabul etmek.
    ('f32', 211.6, 215.9, 0.8),     # Ya da o binayı yaparken, ben sadece işimi yaptım diyenin. (2. okuma)
    ('f33', 235.2, 238.4, 1.2),     # Ama aynı oda bize başka bir şey de gösteriyor. (3. okuma)
    ('f34', 238.8, 242.6, 0.5),     # Hayır diyen biri, yanındakileri de durdurabiliyor.
    ('f35', 277.9, 280.8, 1.4),     # Başta gördüğümüz o düşmüş meleğe dönelim. (son okuma)
    ('f36', 281.2, 282.95, 0.6),    # Öfkeyle bakıyor.
    ('f37', 283.0, 284.9, 0.4),     # Ama ağlıyor.
    ('f38', 292.0, 294.9, 1.0),     # Belki öfkesi bize değildir. (2. okuma)
    ('f39', 295.0, 298.2, 0.5),     # Belki bize bir şey gösteriyordur.
    ('f40', 304.0, 306.3, 1.6),     # Videoyu beğendiysen, (1. okuma; son okumada yok)
    ('f41', 333.5, 337.55, 0.3),    # daha fazla bu tarzda video için kanalıma abone olabilirsin. (son okuma)
    ('f42', 337.6, 341.75, 1.0),    # Peki sen olsan, o düğmeye basar mıydın?
    ('f43', 341.8, 344.4, 1.2),     # Yorumlarda buluşalım.
]
t, out, clips = 0.0, {}, []
prev = None
for L_ in LINES:
    name, a, b, gap = L_[:4]; sn = L_[4] if len(L_) > 4 else 'y715'
    st = t + gap
    if b is None: out[name] = [st, st + a]; t = st + a; continue
    if a == 'AT':
        p = out[prev]; x = p[0] + (b - p[2]); out[name] = [x, p[1], b]; continue
    s, e = trim(a, b, sn); clips.append((s, e, st, sn)); out[name] = [st, st + e - s, s]; t = st + e - s
    prev = name
END = t + 4.0; out['END'] = END
v = np.zeros(int(END * SR) + SR)
for s, e, st, sn in clips:
    X = src(sn)[0]; x = X[int(s * SR):int(e * SR)].copy(); f = int(0.012 * SR)
    x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3); i = int(st * SR); v[i:i + len(x)] += x
v = v[:int(END * SR)]
raw = os.path.join(B, 'voice_k8_raw.wav')
w = wave.open(raw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
from ses_zinciri import CH  # ortak zincir (19 Ara: daha az bas, daha kısık)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', CH + ',apad', '-t', str(END), '-ar', str(SR), '-ac', '1', os.path.join(B, 'voice_k8.wav')], check=True)
json.dump(out, open(os.path.join(B, 'k8_zaman.json'), 'w'), indent=0)
for k, v in out.items():
    if k != 'END': print(f'{k:5s} {v[0]:6.2f}-{v[1]:6.2f}')
print('K8 süre', round(END, 2))
