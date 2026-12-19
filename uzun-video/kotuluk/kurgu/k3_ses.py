# K3 ses (geçici, Ömer'in kaydı yokken): Gnossienne 1, K2'nin kaldığı yerden devam + Epidemic efektleri (sfx/).
import numpy as np, subprocess, os, wave
import k2, k3
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
N = int(k3.DUR * SR); t = np.arange(N) / SR
def load(p, off=0, dur=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(off)] if off else []) + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.int16).astype(float) / 32768
full = load(os.path.join(B, 'gnossienne1.mp3')); rms = np.sqrt(np.mean(full[:SR * 60] ** 2)) + 1e-9
mu = np.tile(full, 3)[int(k2.DUR * SR):] / rms; mu = np.pad(mu, (0, max(0, N - len(mu))))[:N]
m = mu * np.interp(t, [0, 1.0, k3.DUR - 3, k3.DUR], [.03, .045, .045, 0])
def sfx(n, at, gain):
    x = load(os.path.join(B, 'sfx', n + '.mp3')); k = np.arange(len(x))
    x = x * np.minimum(1, np.minimum(k / (0.01 * SR), (len(x) - k) / (0.15 * SR))); j = int(at * SR)
    m[j:j + len(x)] += (x * gain)[:N - j]
S = {s[0]: s[1] for s in k3.S}
for n, at, gn in [('whoosh', S['soru'] + 2.2, .10), ('whoosh', 12.0, .10), ('marker', 16.0, .18), ('whoosh', S['sasirtici'] + 2.4, .10),
                  ('marker', S['meslek'] + 2.1, .14), ('marker', S['meslek'] + 3.4, .14), ('marker', S['meslek'] + 4.7, .14),
                  ('whoosh', S['suclama'] + 3.4, .10), ('hit', S['secim'] + 5.6, .16), ('whoosh', S['masum'] + 1.0, .10),
                  ('whoosh', S['sayi'] + 1.8, .12), ('whoosh', S['taraf'] + 0.4, .10), ('hit', S['son'] + 3.8, .16)]:
    sfx(n, at, gn)
m = np.clip(m, -1, 1)
w = wave.open(os.path.join(B, 'k3_mix.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.repeat((m * 32767 * 0.95).astype(np.int16), 2).tobytes()); w.close(); print('k3 ses ok')
