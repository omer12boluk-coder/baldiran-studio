# K1 ses: Ömer'in kaydından tekrarları atar, temizler; kodla üretilmiş drone + deprem gürültüsü + vuruşlar ekler.
import numpy as np, subprocess, os, wave
import k1
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
SRC = os.path.join(B, '..', 'ses', 'kayit-1.m4a')
def tn(o): return o - sum(b - a for a, b in k1.CUTS if o >= b)

# 1) ses: tutulacak aralıklar
keep, s = [], 0.0
for a, b in k1.CUTS: keep.append((s, a)); s = b
keep.append((s, k1.END))
flt = ''.join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.04}:d=0.04[s{i}];" for i, (a, b) in enumerate(keep))
flt += ''.join(f'[s{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=0:a=1,highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=9[v]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', flt, '-map', '[v]', '-ar', str(SR), '-ac', '1', os.path.join(B, 'k1_voice.wav')], check=True)

# 2) müzik/efekt
N = int(k1.DUR * SR) + SR; t = np.arange(N) / SR
rng = np.random.default_rng(1)
def env(a, b, fi=2.0, fo=2.0):
    return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)
pad = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.41 * t + 1) + 0.35 * np.sin(2 * np.pi * 110.3 * t)) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t))
pad += 0.15 * np.sin(2 * np.pi * 130.8 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t))
m = pad * 0.05 * (env(0, tn(38.0), 3, 2.5) + 0.85 * env(tn(52.6), k1.DUR, 3, 2.5))
# deprem gürültüsü
br = np.cumsum(rng.normal(0, 1, N)); cs = np.concatenate([[0], np.cumsum(br)]); K = 4801; ma = (cs[K:] - cs[:-K]) / K; br = br[K // 2:K // 2 + len(ma)] - ma; br = np.pad(br, (0, N - len(br))); br /= np.abs(br).max()
rum = br * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.1 * t))) * env(tn(43.9), tn(48.2), 0.4, 2.2) * 0.55
m += rum
def boom(at, g):
    i = int(at * SR); L = int(2.2 * SR); tt = np.arange(L) / SR
    x = np.sin(2 * np.pi * (48 + 60 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 2.6)
    x += rng.normal(0, 1, L) * np.exp(-tt * 30) * 0.3
    m[i:i + L] += x[:len(m) - i] * g
boom(tn(20.1), 0.25); boom(tn(28.2), 0.35); boom(tn(72.1), 0.25); boom(tn(96.3), 0.55); boom(tn(117.0), 0.2)
m = np.clip(m, -1, 1)
w = wave.open(os.path.join(B, 'k1_fx.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((m * 32767 * 0.9).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(B, 'k1_voice.wav'), '-i', os.path.join(B, 'k1_fx.wav'),
                '-filter_complex', '[1:a]volume=0.9[f];[0:a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]',
                '-map', '[a]', '-ar', str(SR), '-ac', '2', os.path.join(B, 'k1_mix.wav')], check=True)
print('ses ok')
