# Ata videosunun sesi: Ömer'in kaydı (varsa) + film klipleri (kendi sesleri) + Satie yatağı + Epidemic efektleri.
# Ses dosyaları: voice.wav (kayıtların birleşmiş, zaman.json'a göre hizalı hâli) yoksa ses yok, sadece müzik/efekt (önizleme).
# Çıktı: ata_mix.wav
import os, subprocess, numpy as np, wave
import satir
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
Z = satir.zaman(); LINES = {l['id']: l for l in satir.satirlar()}
DUR = Z['END']; N = int(DUR * SR)
def L(i): return Z[i][0]
def E(i): return Z[i][1]

def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def db(x): return 10 ** (x / 20)
def fade(x, fi=0.05, fo=0.3):
    n = len(x); a = np.ones(n, np.float32)
    k = min(n, int(fi * SR)); a[:k] = np.linspace(0, 1, k)
    k = min(n, int(fo * SR)); a[n - k:] *= np.linspace(1, 0, k)
    return x * a[:, None]

out = np.zeros((N, 2), np.float32)
def put(x, t, g=0.0, dur=None, fi=0.05, fo=0.3):
    s = int(t * SR)
    if dur: x = x[:int(dur * SR)]
    x = fade(x, fi, fo) * db(g); e = min(N, s + len(x))
    if e > s: out[s:e] += x[:e - s]

# ---- ses (Ömer) ----
VO = np.zeros((N, 2), np.float32); has_vo = os.path.exists(os.path.join(B, 'voice.wav'))
if has_vo:
    v = load(os.path.join(B, 'voice.wav')); VO[:min(N, len(v))] = v[:N]

# ---- klipler ----
KL = {'1.07k': ('jack', 0.0), '1.09k': ('kural', 1.9), '1.13k': ('olum', 0.0), '2.27k': ('sopa', 0.0)}
klip_mask = np.zeros(N, np.float32)
for i, (n, off) in KL.items():
    x = load(os.path.join(B, 'klip', n + '.mp4'))[int(off * SR):]
    d = E(i) - L(i) + 0.2
    put(x, L(i), -1.0, d, 0.03, 0.25)
    s, e = int((L(i) - 0.4) * SR), int((L(i) + d + 0.4) * SR); klip_mask[max(0, s):min(N, e)] = 1

# ---- efektler (Epidemic, bu video için indirildi) ----
S = lambda n: load(os.path.join(B, 'sfx', n + '.mp3'))
CUES = [('1.04', 'whoosh', -10, 0, None), ('1.13', 'boom', -8, 0, None), ('1.37', 'boom', -12, 0, None),
        ('1.52', 'tekne', -22, 0, 14), ('1.74', 'firtina', -26, 0, 16), ('1.81', 'dalga', -22, 0, 9),
        ('2.01', 'dalga', -16, 0, 14), ('2.04', 'boom', -9, 0.3, None), ('2.05', 'dalis', -12, 0, None),
        ('2.06', 'dalga', -26, 0, 30), ('2.14', 'kapak', -4, 0.2, None), ('2.29', 'kus', -18, 0, 12),
        ('2.40', 'surtme', -8, 0.2, None), ('2.40', 'surtme', -8, 1.6, None), ('2.41', 'ates', -16, 0.4, 16),
        ('2.66', 'gitar', -6, 0, None), ('2.72', 'dalga', -18, 0, 12), ('2.76', 'dalis', -12, 0, None),
        ('2.81', 'boom', -9, 0.4, None), ('3.01', 'tekne', -18, 0, 12), ('3.14', 'dalis', -9, 0, None),
        ('3.27', 'telsiz', -18, 0, 8), ('3.51', 'boom', -10, 0, None),
        ('4.01', 'boom', -9, 0, None), ('4.48', 'dalga', -20, 0, 30), ('4.50', 'ates', -18, 0, 20)]
for i, n, g, off, d in CUES:
    if d: g -= 6          # ortam sesleri (dalga, tekne, kuş...) arka planda kalsın
    put(S(n), L(i) + off, g, d, 0.05, 1.2 if d else 0.3)

# ---- müzik: her bölüm ayrı parça (20 Ara, Ömer: "tek düze, sesi yüksek") ----
# K1 Gnossienne 1 · K2 Gymnopédie 2 (Kevin MacLeod, CC BY) · K3 Gnossienne 3 (La Pianista, kamu malı) · K4 Gymnopédie 1
EQ = 'equalizer=f=2400:t=q:w=1.1:g=-7,equalizer=f=1200:t=q:w=1:g=-3,lowpass=f=5500'
KK = os.path.join(B, '..', '..', 'kotuluk', 'kurgu')
# 20 Ara (Ömer, 2. tur): "müzik çok yüksek, her yerde çalmamalı, bazen susmayı da bilmeli"
# -> müzik yalnız beş anda çalar; aradaki anlatım müziksiz (sadece ses + efekt).
G1, G2 = os.path.join(KK, 'gnossienne1.mp3'), os.path.join(B, 'muzik', 'gnossienne3.mp3')
Y1, Y2 = os.path.join(KK, 'gymnopedie1.mp3'), os.path.join(B, 'muzik', 'gymnopedie2.mp3')
# 20 Ara (Ömer, 3. tur): "hiçbir yerde müzik yok" + "felsefe/Golding anlatırken klasik, çocukların
# hikâyesinde film müziği tarzı telifsiz, ama kısık". Fırtına, köle gemisi, ters köşe ve kliplerde müzik yok.
DUNE = os.path.join(B, 'muzik', 'ada_dune.mp3'); ORK = os.path.join(B, 'muzik', 'kurtulus_orkestra.mp3')
# 20 Ara (Ömer, 4. tur, yüklemeden sonra): "çok müziksiz olmuş" -> müzik neredeyse her yerde, ~6 dB daha açık.
SURUK = os.path.join(B, 'muzik', 'surukle_pad.mp3')
#        başla        bitir            parça   dB   parçada başlangıç (sn)
PARTS = [(0.0,        L('1.41'),       G1,    -26, 0),     # roman, Golding'in mesajı, "bu bir kere oldu" (klasik)
         (L('1.41'),  L('1.72'),       DUNE,  -27, 0),     # Tonga, kaçış planı (film müziği)
         (L('1.72'),  L('2.06'),       SURUK, -28, 0),     # fırtına, sürüklenme, adaya çarpma
         (L('2.06'),  L('2.28'),       G1,    -27, 95),    # köle gemisi, romana göre... (klasik, karanlık)
         (L('2.28'),  L('3.01'),       DUNE,  -27, 20),    # ilk günler, ateş, düzen, kavga kuralı, gitar, kırık bacak
         (L('3.01'),  L('3.43'),       ORK,   -27, 0),     # Warner, telsiz, cenaze, eve dönüş
         (L('3.43'),  L('4.01'),       Y2,    -26, 0),     # romanı hatırlayın, Golding'e göre, Bregman (klasik)
         (L('4.01'),  L('4.41'),       G2,    -28, 0),     # Golding'in tepesi, Tongalılar (klasik)
         (L('4.41'),  DUR,             Y1,    -26, 0)]     # kapanış (klasik)
bed = np.zeros((N, 2), np.float32)
for a0, a1, f, g, off in PARTS:
    m = load(f, af=EQ); m /= np.sqrt(np.mean(m[:SR * 60] ** 2)) + 1e-9
    m = m[int(off * SR):] if off else m
    s0 = int((a0 + (0.3 if a0 else 0)) * SR); n = min(N, int((a1 + 2.5) * SR)) - s0
    if n <= 0: continue
    m = np.concatenate([m] * (n // len(m) + 1))[:n]
    bed[s0:s0 + n] += fade(m, 3.0, 4.0) * db(g)

# klipte müzik iner
k = np.convolve(klip_mask, np.ones(int(0.4 * SR)) / int(0.4 * SR), 'same')
bed *= (1 - 0.8 * k)[:, None]
bed = fade(bed, 1.5, 3.0)

# Ömer konuşurken efekt ve müzik iner (yan zincir, ~9 dB)
if has_vo:
    def mavg(x, w):
        c = np.cumsum(np.concatenate([np.zeros(w // 2 + 1), x, np.zeros(w)])); return (c[w:w + len(x)] - c[:len(x)]) / w
    en = np.sqrt(mavg(VO[:, 0].astype(np.float64) ** 2, int(0.05 * SR)))
    act = mavg((en > 0.02).astype(np.float64), int(0.35 * SR)); act = np.clip(act * 1.5, 0, 1).astype(np.float32)
    duck = (1 - 0.6 * act)[:, None]; out *= duck; bed *= duck
mix = VO + out + bed
pk = np.max(np.abs(mix)) + 1e-9
if pk > 0.97: mix *= 0.97 / pk
w = wave.open(os.path.join(B, 'ata_mix.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('ok ata_mix.wav', DUR, 'ses' if has_vo else 'SESSİZ ÖNİZLEME')
