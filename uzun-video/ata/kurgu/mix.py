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
        ('1.57', 'tekne', -22, 0, 14), ('1.79', 'firtina', -14, 0, 16), ('1.86', 'dalga', -22, 0, 9),
        ('2.01', 'dalga', -16, 0, 14), ('2.04', 'boom', -9, 0.3, None), ('2.05', 'dalis', -12, 0, None),
        ('2.06', 'dalga', -26, 0, 30), ('2.14', 'kapak', -4, 0.2, None), ('2.29', 'kus', -18, 0, 12),
        ('2.40', 'surtme', -8, 0.2, None), ('2.40', 'surtme', -8, 1.6, None), ('2.41', 'ates', -16, 0.4, 16),
        ('2.66', 'gitar', -6, 0, None), ('2.72', 'dalga', -18, 0, 12), ('2.76', 'dalis', -12, 0, None),
        ('2.81', 'boom', -9, 0.4, None), ('3.01', 'tekne', -18, 0, 12), ('3.14', 'dalis', -9, 0, None),
        ('3.27', 'telsiz', -18, 0, 8), ('3.43', 'whoosh', -12, 0, None), ('3.54', 'boom', -10, 0, None),
        ('4.02', 'boom', -9, 0, None), ('4.05', 'zil', -16, 0, 5), ('4.50', 'dalga', -20, 0, 30), ('4.52', 'ates', -18, 0, 20)]
for i, n, g, off, d in CUES:
    put(S(n), L(i) + off, g, d, 0.05, 1.2 if d else 0.3)

# ---- müzik: her bölüm ayrı parça (20 Ara, Ömer: "tek düze, sesi yüksek") ----
# K1 Gnossienne 1 · K2 Gymnopédie 2 (Kevin MacLeod, CC BY) · K3 Gnossienne 3 (La Pianista, kamu malı) · K4 Gymnopédie 1
EQ = 'equalizer=f=2400:t=q:w=1.1:g=-7,equalizer=f=1200:t=q:w=1:g=-3,lowpass=f=5500'
KK = os.path.join(B, '..', '..', 'kotuluk', 'kurgu')
PARTS = [(0.0, L('2.01'), os.path.join(KK, 'gnossienne1.mp3')), (L('2.01'), L('3.01'), os.path.join(B, 'muzik', 'gymnopedie2.mp3')),
         (L('3.01'), L('4.01'), os.path.join(B, 'muzik', 'gnossienne3.mp3')), (L('4.01'), DUR, os.path.join(KK, 'gymnopedie1.mp3'))]
bed = np.zeros((N, 2), np.float32)
for a0, a1, f in PARTS:
    m = load(f, af=EQ); m /= np.sqrt(np.mean(m[:SR * 60] ** 2)) + 1e-9
    s0 = int((a0 + (0.6 if a0 else 0)) * SR); n = int(a1 * SR) - s0
    if n <= 0: continue
    m = np.concatenate([m] * (n // len(m) + 1))[:n]
    bed[s0:s0 + n] += fade(m, 2.5, 2.0)
bed *= db(-32)
# klipte müzik iner
k = np.convolve(klip_mask, np.ones(int(0.4 * SR)) / int(0.4 * SR), 'same')
bed *= (1 - 0.8 * k)[:, None]
bed = fade(bed, 1.5, 3.0)

mix = VO + out + bed
pk = np.max(np.abs(mix)) + 1e-9
if pk > 0.97: mix *= 0.97 / pk
w = wave.open(os.path.join(B, 'ata_mix.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print('ok ata_mix.wav', DUR, 'ses' if has_vo else 'SESSİZ ÖNİZLEME')
