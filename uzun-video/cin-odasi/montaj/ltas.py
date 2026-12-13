# Grup başına uzun süreli ortalama spektrum (1/3 oktav, 1 kHz bandına göre dB). Kullanım: python3 ltas.py <kurgu-dizini> <ses-dosyası>
import subprocess, numpy as np, json, sys
D = sys.argv[1].rstrip('/') + '/'; F = sys.argv[2]; sr = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', F, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True).stdout, np.float32).astype(np.float64)
kj = json.load(open(D + 'kurgu.json'))
B = [100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000]
N = 4096; f = np.fft.rfftfreq(N, 1 / sr); w = np.hanning(N)
P = {}
def grup(k, u0): return 'A' if k == '486' and u0 < 1489 else 'B' if k == '486' else 'C' if k in ('487', '488') else 'D'
for v in kj.values():
    for k, u0, u1, t in v['parcalar']:
        g = grup(k, u0); seg = x[int(t * sr):int((t + u1 - u0) * sr)]
        for i in range(0, len(seg) - N, N // 2):
            fr = seg[i:i + N]
            if np.sqrt((fr ** 2).mean()) < 10 ** (-40 / 20): continue
            P.setdefault(g, []).append(np.abs(np.fft.rfft(fr * w)) ** 2)
out = {}
for g, ps in sorted(P.items()):
    p = np.mean(ps, 0); r = []
    for b in B:
        sel = (f >= b / 2 ** (1 / 6)) & (f < b * 2 ** (1 / 6)); r.append(10 * np.log10(p[sel].sum() + 1e-20))
    r = np.array(r); r -= r[B.index(1000)]; out[g] = dict(zip(map(str, B), np.round(r, 1).tolist()))
    print(g, len(ps), ' '.join(f'{b}:{v:+.0f}' for b, v in zip(B, r)))
json.dump(out, open(D + 'ltas.json', 'w'))
