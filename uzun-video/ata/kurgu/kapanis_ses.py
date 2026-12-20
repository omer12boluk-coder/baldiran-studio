# Kapanış müziği: videonun sonundaki Gymnopédie 1'in devamı, aynı seviye (-26 dB), 20 sn, giriş 1.5 sn / çıkış 5 sn.
import os, json, subprocess, numpy as np, wave
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000; D = 20.0
KK = os.path.join(B, '..', '..', 'kotuluk', 'kurgu'); Y1 = os.path.join(KK, 'gymnopedie1.mp3')
EQ = 'equalizer=f=2400:t=q:w=1.1:g=-7,equalizer=f=1200:t=q:w=1:g=-3,lowpass=f=5500'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', Y1, '-af', EQ, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
m = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
m /= np.sqrt(np.mean(m[:SR * 60] ** 2)) + 1e-9
z = json.load(open(os.path.join(B, 'zaman.json')))
t441 = z['4.41'][0]
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(B, 'ata_mix.wav')], capture_output=True, text=True).stdout)
off = int((dur - (t441 + 0.3)) * SR) % len(m); n = int(D * SR)
seg = np.concatenate([m, m])[off:off + n] * 10 ** (-26 / 20)
fi, fo = int(1.5 * SR), int(5 * SR)
seg[:fi] *= np.linspace(0, 1, fi)[:, None]; seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
w = wave.open(os.path.join(B, 'kapanis.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); print('kapanis.wav', off / SR)
