# 20 Ara: Voided Thoughts sırası. K1 K2 K3 K4 K5 K7 K8a(Milgram) K6(İblis-Nietzsche) K8b(kapanış).
# Ses: k23_ses.py'nin sakladığı müziksiz ön plan + müzik zarfı, yeni sırada; Gnossienne yeni sırada kesintisiz döşenir.
import numpy as np, subprocess, os, wave
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
d = np.load(os.path.join(B, 'parts', 'katman.npz')); n = d['n']; fg, mg = d['fg'], d['mg']
o = np.concatenate([[0], np.cumsum(n)]); P = {k: (o[i], o[i + 1]) for i, k in enumerate(['k2', 'k3', 'k4', 'k5', 'k6', 'k7', 'k8'])}
CUT = 2014 * SR // 24   # K8: 'ortamı değiştirmeye yetiyordu' / 'Başlıkta bir soru sorduk' arası sessizlik (83.92 sn)
def seg(k, a=0, b=None):
    s, e = P[k]; return (s + a, s + b if b is not None else e)
SIRA = [seg('k2'), seg('k3'), seg('k4'), seg('k5'), seg('k7'), seg('k8', 0, CUT), seg('k6'), seg('k8', CUT)]
F = np.concatenate([fg[a:b] for a, b in SIRA]); M = np.concatenate([mg[a:b] for a, b in SIRA]); N = len(F)
full = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(B, 'gnossienne1.mp3'), '-af', 'equalizer=f=2400:t=q:w=1.1:g=-6,equalizer=f=1200:t=q:w=1:g=-2,lowpass=f=6000', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16).astype(float) / 32768
full /= np.sqrt(np.mean(full[:SR * 60] ** 2)) + 1e-9
mu = np.tile(full, 5)[:N]
y = np.clip(F + mu * M, -1, 1)
w = wave.open(os.path.join(B, 'parts', 'sira_a.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.repeat((y * 32767).astype(np.int16), 2).tobytes()); w.close()
print('sira ses ok', N / SR, 'K8 kesim', CUT / SR)
