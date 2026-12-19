# K7 (Eichmann, Arendt) için tek başına önizleme sesi: voice_k7 + Gnossienne yatağı (k23_ses ile aynı EQ/düzey/kısma) + efektler.
# Tam birleştirmede K7, k23_ses.py'deki tek parça yatağa eklenecek; bu dosya yalnız önizleme için.
import numpy as np, subprocess, os, wave
import k7
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
N = int(round(k7.DUR * 24)) * SR // 24; t = np.arange(N) / SR
def load(p, af=None):
    a = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.int16).astype(float) / 32768
def fit(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
vo = fit(load(os.path.join(B, 'voice_k7.wav')), N)
full = load(os.path.join(B, 'gnossienne1.mp3'), af='equalizer=f=2400:t=q:w=1.1:g=-6,equalizer=f=1200:t=q:w=1:g=-2,lowpass=f=6000')
full /= np.sqrt(np.mean(full[:SR * 60] ** 2)) + 1e-9
mu = fit(np.tile(full, 2), N)
K = int(0.3 * SR); c = np.concatenate([[0], np.cumsum(vo ** 2)]); ve = np.sqrt(np.maximum(0, (c[K:] - c[:-K]) / K))
ve = np.pad(ve, (K // 2, N - len(ve) - K // 2)); duck = 1 - 0.6 * np.clip(ve / 0.05, 0, 1)
TOT = N / SR
g = np.interp(t, [0, 1.5, TOT - 3, TOT], [0, .016, .016, 0])
m = mu * g * duck
def sfx(n, at, gain):
    x = load(os.path.join(B, 'sfx', n + '.mp3')); k = np.arange(len(x))
    x = x * np.minimum(1, np.minimum(k / (0.01 * SR), (len(x) - k) / (0.15 * SR))); j = int(at * SR)
    m[j:j + len(x)] += (x * gain)[:N - j]
S7 = {s[0]: s[1] for s in k7.S}
for n, at, gn in [('whoosh', S7['kudus'] + 0.2, .10), ('hit', S7['eichmann'] + 0.4, .12), ('whoosh', S7['tren'] + 0.2, .08),
                  ('paper', S7['arendt'] + 0.3, .10), ('hit', k7.L('e12') + 0.1, .12), ('whoosh', k7.L('e13') + 0.9, .10),
                  ('paper', S7['arsiv'] + 0.3, .12), ('whoosh', S7['soru'] + 0.2, .08), ('hit', k7.L('e23') + 0.1, .14),
                  ('hit', k7.L('e25') + 1.3, .12)]:
    sfx(n, at, gn)
y = np.clip(m + vo, -1, 1)
w = wave.open(os.path.join(B, 'k7_mix.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.repeat((y * 32767).astype(np.int16), 2).tobytes()); w.close(); print('k7 ses ok', N / SR)
