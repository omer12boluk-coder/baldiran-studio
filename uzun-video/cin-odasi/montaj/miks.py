"""Çin Odası ses mixi: Ömer'in işlenmiş sesi + bölüm müzikleri (sesin altında kısılır) + yapı efektleri.
Kullanım: python3 miks.py <cikis.wav>   (plan.py zaman çizelgesini kullanır)"""
import json, subprocess, sys, numpy as np, plan
SR = 48000; N = int((plan.TOTAL + 0.5) * SR)
def oku(f, ch=2, extra=()):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *extra, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, ch).copy()
def db(x): return 10 ** (x / 20)
def ramp(n, up=True): r = np.linspace(0, 1, n, dtype=np.float32)[:, None]; return r if up else r[::-1]

# 1) ses
V = np.zeros((N, 1), np.float32); src = oku(plan.VOICE[0]['file'], 1); act = np.zeros(N, bool)
for v in plan.VOICE:
    s = src[int(v['a'] * SR):int(v['b'] * SR)].copy(); f = int(0.01 * SR)
    s[:f] *= ramp(f); s[-f:] *= ramp(f, False)
    i = int(v['at'] * SR); s = s[:N - i]; V[i:i + len(s)] += s; act[i:i + len(s)] = True

# 2) müzik: bölüm başına bir parça, -22 LUFS, 2.5 sn geçiş
BOL = [(0.0, 'Komiku_-_08_-_Ambiant_Truth.ogg')] + [(t, f) for (_, t), f in zip(plan.CHAPTERS[1:], [
    'Deliberate_Thought_(ISRC_USUAN1100261).mp3', 'Komiku_-_15_-_Ambiant_Inconvenient_Truth.ogg', 'Odyssey_(ISRC_USUAN1500012).mp3'])]
M = np.zeros((N, 2), np.float32); XF = 2.5
for k, (t0, f) in enumerate(BOL):
    t1 = BOL[k + 1][0] if k + 1 < len(BOL) else plan.TOTAL + 0.5
    m = oku('muz/' + f, 2, ('-af', 'loudnorm=I=-22:TP=-6:LRA=11'))
    a = max(0, int((t0 - XF / 2) * SR)); b = min(N, int((t1 + XF / 2) * SR)); L = b - a
    while len(m) < L: m = np.concatenate([m, m])
    m = m[:L]; f_ = int(XF * SR)
    if k > 0: m[:f_] *= ramp(f_)
    if k + 1 < len(BOL): m[-f_:] *= ramp(f_, False)
    else: fo = int(6 * SR); m[-fo:] *= ramp(fo, False)
    M[a:b] += m
# ducking: ses varken -8 dB, 0.35 sn iniş / 0.9 sn çıkış
g = np.where(act, db(-8), 1.0).astype(np.float32); hop = 480; gg = g[::hop].copy()
for i in range(1, len(gg)):
    c = 0.35 if gg[i] < gg[i - 1] else 0.9; al = 1 - np.exp(-hop / SR / c * 4.6); gg[i] = gg[i - 1] + (gg[i] - gg[i - 1]) * al
M *= np.repeat(gg, hop)[:N, None]

# 3) efektler: vuruş anı o kelimenin başına
S = np.zeros((N, 2), np.float32); cfg = json.load(open('sfx.json')); yer = []
for y in cfg['yerler']:
    d = cfg['dosyalar'][y['ses']]; kel = y['vurgu'].split()[0]
    t = plan.anc_abs(y['blok'], kel) - d['vurus_sn']; s = oku('sfx/' + y['ses'] + '.mp3', 2) * db(y['db'])
    i = max(0, int(t * SR)); s = s[:N - i]; S[i:i + len(s)] += s; yer.append((y['blok'], y['vurgu'], round(t + d['vurus_sn'], 2)))

out = np.repeat(V, 2, 1) * db(-3.01) + M + S   # mono ses iki kanala: -3 dB ile -14 LUFS korunur
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'alimiter=limit=0.89:level=false',
                '-c:a', 'pcm_s24le', sys.argv[1]], input=out.astype(np.float32).tobytes(), check=True)
for x in yer: print('efekt', *x)
