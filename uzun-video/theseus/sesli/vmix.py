# Theseus sesli sürüm miksi: Ömer'in sesi + telifsiz müzik (Satie, kamu malı) + Epidemic efektleri.
# Zamanlar vplan.py'den gelir. Müzik ses varken kısılır (ducking).
import sys, os, json, subprocess, numpy as np
sys.argv = ['x']; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vplan as V
P = V.P; SR = 48000
SFXDIR = os.environ.get('SFXDIR', 'snd_v5/')   # her yeni video için efektler yeniden indirilir
MUS = 'snd_pd/'
def db(x): return 10 ** (x / 20)
def load(path, af=None, ch=2):
    cmd = ['ffmpeg', '-v', 'error', '-i', path] + (['-af', af] if af else []) + ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, ch).copy()
TOT = V.TOTAL; N = int((TOT + 1) * SR)
voice = np.zeros((N, 2), np.float32); music = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32)
def place(buf, a, at, gain_db=0, s0=0.0, dur=None, fin=0.01, fout=0.05):
    i0 = int(s0 * SR); seg = a[i0: i0 + (int(dur * SR) if dur else len(a))].copy(); n = len(seg)
    if n == 0: return
    env = np.ones(n, np.float32)
    k = min(n, int(fin * SR)); env[:k] = np.linspace(0, 1, k)
    k = min(n, int(fout * SR)); env[n - k:] *= np.linspace(1, 0, k)
    seg *= (env * db(gain_db))[:, None]; j = int(at * SR)
    if j < 0: seg = seg[-j:]; j = 0
    m = min(len(seg), len(buf) - j)
    if m > 0: buf[j:j + m] += seg[:m]

# ---- SES ----
VCLEAN = 'highpass=f=80,lowpass=f=14000,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150,loudnorm=I=-16:TP=-2:LRA=9'
vc = {}
for v in V.VOICE:
    if v['file'] not in vc: vc[v['file']] = load(v['file'], VCLEAN)
    place(voice, vc[v['file']], v['at'], 0, v['a'], v['b'] - v['a'], fin=0.02, fout=0.06)

# ---- MÜZİK (kamu malı kayıtlar, Wikimedia Commons) ----
GYM = load(MUS + 'gymno1.ogg', 'volume=5.9dB')    # Satie, Gymnopédie No. 1 (Robin Alciatore)
GNO = load(MUS + 'gnoss1.ogg', 'volume=11.5dB')   # Satie, Gnossienne No. 1 (La Pianista)
st = V.st; END = TOT
place(music, GYM, 0.0, -6, 0, st('c1') + 3.0, fin=1.5, fout=3.0)                    # kanca
place(music, GNO, st('c1') + 0.5, -9, 0, st('c3') + 2.5 - st('c1') - 0.5, fin=3, fout=3)  # I-II
place(music, GYM, st('c3') - 0.5, -9, 0, st('c5') + 2.5 - st('c3') + 0.5, fin=3, fout=3)  # III-IV
place(music, GNO, st('c5') - 0.5, 2, 0, END - st('c5') + 0.5, fin=3, fout=4)              # V + kapanış (sesi yoksa müzik taşır)
# ducking: ses varken müzik -9 dB
act = np.zeros(N, np.float32)
for v in V.VOICE: act[int(v['at'] * SR): int((v['at'] + v['b'] - v['a']) * SR)] = 1
hop = 480; a_ = act[: N // hop * hop].reshape(-1, hop).max(1); g = np.zeros_like(a_); cur = 0.0
ka = 1 - np.exp(-hop / SR / 0.08); kr = 1 - np.exp(-hop / SR / 0.6)
for i, x in enumerate(a_): cur += (x - cur) * (ka if x > cur else kr); g[i] = cur
gain = db(-9 * np.repeat(g, hop)); music[: len(gain)] *= gain[:, None]

# ---- EFEKTLER (Ömer'in kuralı: kalem sesi yalnız çember ve rota çiziminde) ----
SC = {}
def sf(fn):
    if fn not in SC: SC[fn] = load(SFXDIR + fn)
    return SC[fn]
place(sfx, sf('sfx_hull.mp3'), st('c2') + 2.0, -28, 0, st('c3') - st('c2') - 2, fin=3, fout=3)
stamp_i = 0
for s in V.TL:
    T0 = s['start']
    if s.get('chapter'): place(sfx, sf('sfx_whoosh.mp3'), T0 - 0.3, -14, 0, 2.5, fout=0.8)
    if 'split' in s: place(sfx, sf('sfx_card.mp3'), T0 + 0.1, -16)
    for o in s['ov']:
        k = o[0]
        if k == 'stamp': place(sfx, sf('sfx_stamp%d.mp3' % (1 + stamp_i % 2)), T0 + o[4] + 0.12, -8); stamp_i += 1
        elif k == 'plate': place(sfx, sf('sfx_card.mp3'), T0 + o[3], -15)
        elif k == 'string': place(sfx, sf('sfx_rope.mp3'), T0 + o[3], -14)
        elif k in ('circle', 'route'):
            t0 = o[5] if k == 'circle' else o[2]
            place(sfx, sf('sfx_pencil_fast.mp3'), T0 + t0, -18, 0.5, 1.2, fout=0.3)
        elif k == 'planks':
            if o[2] > o[1]: place(sfx, sf('sfx_nail.mp3'), T0 + 0.1, -15, 0, min(3.4, 0.8 + 0.4 * (o[2] - o[1])), fout=0.3)
        elif k == 'count': place(sfx, sf('sfx_clock.mp3'), T0 + o[6], -17, 0, o[7] + 0.3, fin=0.05, fout=0.3)
        elif k == 'title': place(sfx, sf('sfx_whoosh.mp3'), T0 - 0.2, -15, 0, 2.5, fout=0.8)

out = voice + music + sfx
pk = float(np.abs(out).max())
if pk > 0.95: out *= 0.95 / pk
print('peak', round(pk, 3), 'len', round(len(out) / SR, 1))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', 'sesli/mix.wav'], input=out.tobytes())
