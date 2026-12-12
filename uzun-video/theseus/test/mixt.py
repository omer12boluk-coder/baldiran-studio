import sys, os, subprocess, numpy as np
_B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, _B); os.chdir(_B)
sys.argv = ['x', 'none']
import importlib.util
spec = importlib.util.spec_from_file_location('vt', 'test/vt.py'); vt = importlib.util.module_from_spec(spec); spec.loader.exec_module(vt)
P = vt.P; TL = P.TL; TOT = P.TOTAL
SR = 48000
def load(path, ch=2):
    raw = subprocess.run(['ffmpeg','-v','error','-i',path,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()
def db(x): return 10 ** (x / 20)
N = int((TOT + 0.5) * SR)
mus = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32)
def place(buf, a, at, gain_db, s0=0.0, dur=None, fin=0.01, fout=0.05):
    i0 = int(s0 * SR); seg = a[i0: i0 + (int(dur * SR) if dur else len(a))].copy(); n = len(seg)
    if n == 0: return
    env = np.ones(n, np.float32)
    k = min(n, int(fin * SR)); env[:k] = np.linspace(0, 1, k) if k else env[:k]
    k = min(n, int(fout * SR)); env[n-k:] *= np.linspace(1, 0, k) if k else 1
    seg *= (env * db(gain_db))[:, None]; j = int(at * SR)
    m = min(len(seg), len(buf) - j)
    if m > 0: buf[j:j+m] += seg[:m]
# ses
v = load('test/voice_clean.wav', 1)[:, 0]
voice = np.zeros(N, np.float32); j = int(vt.VOFF * SR); m = min(len(v), N - j); voice[j:j+m] = v[:m]
# müzik: tema, sesin altında kısılır
th = load('test/m_1.mp3')
place(mus, th, 0.0, -10, 0, TOT + 0.3, fin=2.0, fout=3.0)
# ducking zarfı: ses varken -10 dB
h = int(0.02 * SR); e = np.sqrt(np.convolve(voice ** 2, np.ones(h) / h, 'same'))
act = (e > db(-40)).astype(np.float32)
# yumuşat: atak 80 ms, bırakma 600 ms
g = np.zeros(N, np.float32); cur = 0.0; aa = 1 / (0.08 * SR); rr = 1 / (0.6 * SR)
for i in range(0, N, 48):
    tgt = act[i]; step = aa * 48 if tgt > cur else rr * 48
    cur = min(tgt, cur + step) if tgt > cur else max(tgt, cur - step)
    g[i:i+48] = cur
duck = db(-10 * g)
mus *= duck[:, None]
# efektler
S = {k: load('test/sfx_%s.mp3' % k) for k in ('stamp1', 'stamp2', 'pencil_short', 'card', 'whoosh')}
si = 0
for s in TL:
    T0 = s['start']
    if s.get('chapter'): place(fx, S['whoosh'], T0 - 0.3, -12, 0, 2.5, fout=0.8)
    if 'split' in s: place(fx, S['card'], T0 + 0.1, -14)
    for o in s['ov']:
        k = o[0]
        if k == 'stamp': place(fx, S['stamp%d' % (1 + si % 2)], T0 + o[4] + 0.12, -4); si += 1
        elif k == 'title': place(fx, S['whoosh'], T0 - 0.2, -13, 0, 2.5, fout=0.8)
out = mus + fx * 0.85 + voice[:, None] * 1.0
pk = float(np.abs(out).max()); print('peak', round(pk, 3))
if pk > 0.95: out *= 0.95 / pk
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=limit=0.89:level=false','-c:a','pcm_s16le','test/mix.wav'], input=out.tobytes())
