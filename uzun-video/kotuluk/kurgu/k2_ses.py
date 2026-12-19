# K2 ses (geçici, Ömer'in kaydı yokken): Satie Gnossienne 1 + Alfred klibinin sesi + Epidemic efektleri (sfx/).
# Kayıt gelince ses.py gibi sesin altına kısılarak karışır.
import numpy as np, subprocess, os, wave
import k2
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
N = int(k2.DUR * SR); t = np.arange(N) / SR
def load(p, off=0, dur=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(off)] if off else []) + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.int16).astype(float) / 32768
mu = load(os.path.join(B, 'gnossienne1.mp3')); mu /= np.sqrt(np.mean(mu[:SR * 60] ** 2)) + 1e-9
mu = np.pad(mu, (0, max(0, N - len(mu))))[:N]
a, b = [(s[1], s[2]) for s in k2.S if s[0] == 'klip'][0]
g = np.interp(t, [0, 1.5, a - 1.2, a - 0.2, b + 0.3, b + 1.5, k2.DUR - 3, k2.DUR], [0, .045, .045, .008, .008, .045, .045, 0])
m = mu * g
cl = load(os.path.join(B, 'klip', 'H_alfred.mp4')); i = int(a * SR); m[i:i + len(cl)] += cl[:N - i] * 0.9
def sfx(n, at, gain, dur=None):
    x = load(os.path.join(B, 'sfx', n + '.mp3'), 0, dur); k = np.arange(len(x))
    x = x * np.minimum(1, np.minimum(k / (0.01 * SR), (len(x) - k) / (0.15 * SR))); j = int(at * SR)
    m[j:j + len(x)] += (x * gain)[:N - j]
S = {s[0]: s[1] for s in k2.S}
for n, at, gn in [('whoosh', S['kurt'] + 5.8, .10), ('whoosh', S['amac'] + 2.6, .10), ('whoosh', S['y1462'] + 0.6, .12),
                  ('hit', S['prop'] + 2.4, .18), ('whoosh', S['efsane'] + 1.0, .10), ('marker', S['kaos'] + 0.8, .2),
                  ('marker', S['kaos'] + 2.0, .2), ('hit', S['kaos'] + 3.0, .2), ('whoosh', S['sadizm'] + 0.4, .12),
                  ('hit', 96.4, .16), ('whoosh', S['gundelik'] + 1.0, .12)]:
    sfx(n, at, gn)
m = np.clip(m, -1, 1)
w = wave.open(os.path.join(B, 'k2_mix.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.repeat((m * 32767 * 0.95).astype(np.int16), 2).tobytes()); w.close(); print('k2 ses ok')
