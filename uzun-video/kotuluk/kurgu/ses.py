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
keep = [(a, b) for a, b in keep if b - a > 0.1]
flt = ''.join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.04}:d=0.04[s{i}];" for i, (a, b) in enumerate(keep))
flt += ''.join(f'[s{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=0:a=1,highpass=f=90,equalizer=f=220:t=q:w=1.0:g=-3,equalizer=f=3200:t=q:w=1.2:g=3,lowpass=f=14000,acompressor=threshold=-22dB:ratio=2:attack=10:release=150:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=11[v]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', flt, '-map', '[v]', '-ar', str(SR), '-ac', '1', os.path.join(B, 'k1_voice.wav')], check=True)

# 2) müzik/efekt
N = int(k1.DUR * SR) + SR; t = np.arange(N) / SR
rng = np.random.default_rng(1)
def env(a, b, fi=2.0, fo=2.0):
    return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)
# alt müzik: "Sad and Raining Days" (Ömer verdi), sesin altında kısık; deprem gürültüsü ve sessizlikte susar
def load(path, mono=True):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768
mu = load(os.path.join(B, 'gnossienne1.mp3'))[:N]; mu = np.pad(mu, (0, N - len(mu)))
mu /= np.sqrt(np.mean(mu[:SR * 60] ** 2)) + 1e-9
vo = load(os.path.join(B, 'k1_voice.wav')); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
K = int(0.3 * SR)
c = np.concatenate([[0], np.cumsum(vo ** 2)]); ve = np.sqrt(np.maximum(0, (c[K:] - c[:-K]) / K)); ve = np.pad(ve, (K // 2, N - len(ve) - K // 2))
duck = 1 - 0.45 * np.clip(ve / 0.05, 0, 1)
m = mu * 0.028 * duck * (env(0, tn(44.0), 1.5, 0.6) + env(tn(52.6), k1.DUR, 2.5, 2.5))
# deprem gürültüsü
br = np.cumsum(rng.normal(0, 1, N)); cs = np.concatenate([[0], np.cumsum(br)]); K = 4801; ma = (cs[K:] - cs[:-K]) / K; br = br[K // 2:K // 2 + len(ma)] - ma; br = np.pad(br, (0, N - len(br))); br /= np.abs(br).max()
rum = br * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.1 * t))) * env(tn(43.9), tn(48.2), 0.4, 2.2) * 0.55
m += rum
def scratch(at, g):  # kalemle hızlı üstü çizme: iki kısa, parlak sürtünme
    for k, (st, L) in enumerate([(0, 0.13), (0.16, 0.18)]):
        i = int((at + st) * SR); n = int(L * SR); tt = np.arange(n) / SR
        x = rng.normal(0, 1, n); x = np.diff(np.concatenate([[0], x]))  # tiz gürültü
        x *= np.sin(np.pi * tt / L) ** 0.6 * (0.6 + 0.4 * np.sin(2 * np.pi * 90 * tt))
        m[i:i + n] += x[:len(m) - i] * g * 0.5
def boom(at, g):
    i = int(at * SR); L = int(2.2 * SR); tt = np.arange(L) / SR
    x = np.sin(2 * np.pi * (48 + 60 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 2.6)
    x += rng.normal(0, 1, L) * np.exp(-tt * 30) * 0.3
    m[i:i + L] += x[:len(m) - i] * g
boom(tn(28.9), 0.3); scratch(tn(72.1), 0.35); boom(tn(96.3), 0.55); boom(tn(117.0), 0.2)
def amb(name, at_orig, off, dur, g, fi=0.5, fo=1.0):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(dur), '-i', os.path.join(B, 'klip', name + '.mp4'), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    x = np.frombuffer(r, np.int16).astype(float) / 32768
    if not len(x): return
    e = np.minimum(1, np.minimum(np.arange(len(x)) / (fi * SR), (len(x) - np.arange(len(x))) / (fo * SR)))
    i = int(tn(at_orig) * SR); m[i:i + len(x)] += (x * e * g)[:len(m) - i]
amb('B_gece', 41.0, 1.5, 2.6, 0.35)          # gece sokak sesi
amb('C_enkaz_gece', 48.3, 1.0, 4.1, 0.7)   # SUS: enkaz başında gerçek ses
amb('E_kepce', 52.4, 0, 5.6, 0.12)
m = np.clip(m, -1, 1)
w = wave.open(os.path.join(B, 'k1_fx.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((m * 32767 * 0.9).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(B, 'k1_voice.wav'), '-i', os.path.join(B, 'k1_fx.wav'),
                '-filter_complex', '[1:a]volume=0.9[f];[0:a][f]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]',
                '-map', '[a]', '-ar', str(SR), '-ac', '2', os.path.join(B, 'k1_mix.wav')], check=True)
print('ses ok')
