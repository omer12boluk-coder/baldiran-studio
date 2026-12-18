# Cioran — müzik yatağı + efektler + Cioran'ın orijinal sesi + Ömer'in sesi.
#   python3 miks.py out/miks.wav
# Müzik (muzik/, Milgram'da Ömer'in seçtiği parçalar):
#   I-III  : Satie, Gnossienne no. 1 (gece, çocukluk, uykusuzluk)
#   IV     : Agnus Dei Ethereal (karanlık sayfa)
#   V      : Porgi Amor (Paris)
#   VI-VIII: Chopin, Prelüd op. 28 no. 4 (kitaplar, intihar fikri, son)
#   IX     : Satie geri döner (kapanış)
# Efektler: gece kartlarında saat tıkırtısı, bölüm esinde derin nefes, soru kartında vuruş.
import os, sys, glob, json, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import plan

SR = 48000
KOK = os.path.dirname(os.path.abspath(__file__))
MUZ = os.environ.get('MUZIK', os.path.join(KOK, 'muzik'))
rng = np.random.default_rng(7)

def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def db(x): return 10 ** (x / 20)

def ir(sure=2.2, rt=1.6):
    n = int(sure * SR); t = np.arange(n) / SR
    e = rng.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]
    return lp(e.T, 5000).T * 0.02

IR = ir()
def yanki(x, mix=.35):
    w = np.stack([fftconvolve(x, IR[:, 0])[:len(x)], fftconvolve(x, IR[:, 1])[:len(x)]], 1)
    return np.stack([x, x], 1) * (1 - mix) + w * mix * 3

def soru_kartlari():
    return [s['start'] for s in plan.TL if s.get('kart') in ('soru', 'tarih', 'kitap')]

def gece_kartlari():
    return [(s['start'], s['start'] + s['dur']) for s in plan.TL if s.get('kart') == 'gece']

# ---------------- efektler ----------------
def tik():
    n = int(.09 * SR); t = np.arange(n) / SR
    k = rng.standard_normal(n) * np.exp(-t / .004) * .9 + np.sin(2 * np.pi * 2300 * t) * np.exp(-t / .012) * .35
    k += np.sin(2 * np.pi * 900 * t) * np.exp(-t / .02) * .25
    return hp(k, 300)

def carpma(v):
    s = .3 + .9 * v / 450; n = int(s * SR); t = np.arange(n) / SR
    zarf = np.minimum(1, t / .004) * np.exp(-t / (s * .45))
    buzz = np.sign(np.sin(2 * np.pi * (110 + 70 * v / 450) * t)) * .5 + rng.standard_normal(n) * .5
    buzz = bp(buzz, 150, 3000 + 4000 * v / 450) * zarf
    return buzz * (0.25 + 0.75 * v / 450)

def vurus(f0=48, sure=2.6, sert=.5):
    n = int(sure * SR); t = np.arange(n) / SR
    f = f0 + 60 * np.exp(-t / .05); faz = np.cumsum(2 * np.pi * f / SR)
    v = np.sin(faz) * np.exp(-t / (sure * .3)) + lp(rng.standard_normal(n), 900) * np.exp(-t / .08) * sert
    return v

def yerlestir(buf, x, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    if x.ndim == 1: x = np.stack([x, x], 1)
    j0 = max(0, -i); x = x[j0:]; i = max(0, i); m = min(len(x), len(buf) - i)
    buf[i:i + m] += x[:m] * g

# ---------------- kayıtlı müzik ----------------
def yukle(ad):
    fs = sorted(glob.glob(os.path.join(MUZ, ad + '.*')))
    if not fs: return None
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fs[0], '-ac', '2', '-ar', str(SR), '-af', 'loudnorm=I=-20', '-f', 'f32le', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def doseme(buf, x, a, b, fade=3.0, bas_ofs=0.0):
    """x'i a..b aralığına koy; gerekirse döngü; başta/sonda yumuşak geçiş."""
    if x is None: return False
    n = int((b - a) * SR); i0 = int(bas_ofs * SR)
    seg = np.concatenate([x[i0:]] + [x] * (1 + n // max(1, len(x))))[:n]
    t = np.arange(n) / SR; g = np.clip(t / fade, 0, 1) * np.clip((b - a - t) / fade, 0, 1)
    yerlestir(buf, seg * g[:, None], a); return True

def saat_tik():
    n = int(.05 * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n) * np.exp(-t / .003) * .6 + np.sin(2 * np.pi * 3200 * t) * np.exp(-t / .006) * .3, 800)

# ---------------- ana ----------------
def miks(out):
    T = plan.TOTAL + 1; n = int(T * SR); B = plan.BOLBAS
    muz = np.zeros((n, 2), np.float32)
    t4, t5, t6, t9 = B.get(4, 200), B.get(5, 245), B.get(6, 296), B.get(9, 432)
    ok = [doseme(muz, yukle('gnoss1'), 0.0, t4 + 1.0, fade=2.0),
          doseme(muz, yukle('agnus'), t4 + 0.3, t5 + 1.0, fade=2.5),
          doseme(muz, yukle('porgi'), t5 + 0.3, t6 + 1.0, fade=2.5),
          doseme(muz, yukle('chopin4'), t6 + 0.3, t9 + 1.0, fade=2.5),
          doseme(muz, yukle('gnoss1'), t9 + 0.3, T, fade=2.5)]
    t = np.arange(n) / SR; g = np.ones(n, np.float32)
    for o in plan.ORIG:
        a = o['at'] - 0.6; b = o['at'] + (o['b'] - o['a']) + 0.3
        g = np.minimum(g, np.clip(np.maximum((a - t) / .5, (t - b) / 1.5), 0.0, 1.0) * 0.85 + 0.15)
    kg = np.ones(n, np.float32)
    for c in plan.CAPS:
        if c[-1] != 'ses': continue
        kg[int(c[0] * SR):int(c[1] * SR)] = db(-12)
    kg = lp(kg, 2.0, 1).astype(np.float32)
    muz *= (g * kg)[:, None]
    sfx = np.zeros((n, 2), np.float32)
    for a, b in gece_kartlari():
        for k in range(int(b - a)): yerlestir(sfx, saat_tik(), a + 0.5 + k, db(-30))
    for k, ts in B.items(): yerlestir(sfx, yanki(vurus(42, 3.2, .15), .5), ts + .1, db(-22))
    for ts in soru_kartlari(): yerlestir(sfx, yanki(vurus(70, 1.6, .2), .4), ts, db(-21))
    orj = np.zeros((n, 2), np.float32)
    for o in plan.ORIG:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{o['a']}", '-t', f"{o['b'] - o['a']}", '-i', plan.SRC['li'], '-ac', '2',
                              '-ar', str(SR), '-af', 'highpass=f=90,lowpass=f=8000,afftdn=nf=-25,loudnorm=I=-17', '-f', 'f32le', '-'], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); f = int(.08 * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        yerlestir(orj, x, o['at'])
    ses = np.zeros((n, 2), np.float32)
    for v in plan.VOICE:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{v['a']}", '-t', f"{v['b'] - v['a']}", '-i', os.path.join(plan.KOK, v['file']),
                              '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); f = int(.03 * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
        yerlestir(ses, x, v['at'])
    mix = muz * db(-7) + sfx + orj + ses
    tmp = out + '.ham.wav'
    import wave
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out]); os.remove(tmp)
    print('yazıldı', out, f'{len(mix) / SR:.1f} sn', 'müzik', ok)

if __name__ == '__main__':
    miks(sys.argv[1])
