# Milgram — müzik yatağı + kodla üretilen efektler + orijinal ses anları + (varsa) Ömer'in sesi.
#   python3 miks.py out/miks.wav                 tam video
#   python3 miks.py out/deneme.wav 0:35 228.5:257 412:445   yalnız bu aralıklar (deneme miksi)
#
# Katmanlar
#   I-IV  (0 - Kudüs)   : kendi ürettiğimiz uğultu. Şok cihazı volt yükseltikçe sertleşir, 450'de kesilir.
#   V-VI  (Kudüs - VII) : Chopin, Prelüd op. 28 no. 4 (muzik/chopin4.*, Commons kamu malı kayıt)
#   VII-  (son)         : Satie, Gnossienne no. 1 (muzik/gnoss1.*, Commons kamu malı kayıt)
#   Efektler            : düğme tıkı + elektrik çarpması (volt ile büyür), bölüm kartı vuruşu, soru kartı vuruşu.
#   Orijinal ses anlarından önce müzik çekilir, sonra geri gelir. Konuşma altında müzik kısılır.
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

# ---------------- olaylar ----------------
def panel_olaylari():
    ev = []
    for sh in plan.TL:
        if sh.get('kart') != 'panel': continue
        for a, v in sh.get('kw', {}).get('olaylar', []):
            ev.append((max(sh['start'] + plan.R(sh, a), sh['start'] + .3), v))   # kart görünmeden basılmasın
    return sorted(ev)

def bolum_baslari():
    return {'c' + plan.ROMA[b]: t for b, t in plan.BOLBAS.items()}   # bölüm geçişindeki esin başı

def soru_kartlari():
    return [s['start'] for s in plan.TL if s.get('kart') == 'soru']

# ---------------- uğultu ----------------
def ugultu(T, t_bit, ev, bas):
    """0..t_bit arası uğultu. Yoğunluk I(t): son basılan volta göre, yumuşak geçişli."""
    N = int(T * SR); n = int(t_bit * SR); t = (np.arange(n) / SR).astype(np.float64)
    hedef = np.full(n, 0.22, np.float32)
    hedef[t >= bas.get('cI', 1e9)] = 0.12                    # hafıza deneyi: sakin
    for (te, v) in ev:                                       # her basış yoğunluğu o volta taşır
        if te < t_bit: hedef[t >= te] = 0.25 + 0.75 * v / 450
    for k in ('cII', 'cIII'):                                # yeni bölüm başında biraz geri çekil
        if k in bas: hedef[(t >= bas[k]) & (t < bas[k] + 3)] *= 0.6
    a = 1 - np.exp(-1 / (1.4 * SR)); I = np.empty(n, np.float32); y = hedef[0]
    for i0 in range(0, n, 480):                              # 10 ms adımlı kayma (glide)
        y += (hedef[i0] - y) * (1 - (1 - a) ** 480); I[i0:i0 + 480] = y
    # 1) taban: 55 Hz, beşli, oktav; hafif detune
    base = (np.sin(2 * np.pi * 55 * t) * .5 + np.sin(2 * np.pi * 55.15 * t) * .35 + np.sin(2 * np.pi * 82.4 * t) * .25
            + np.sin(2 * np.pi * 110.3 * t) * .12)
    # 1b) orta katman (telefon hoparlöründe duyulsun): detune testere A2-E3-A3, yoğunlukla küçük ikili (Si bemol) eklenir
    def testere(f): return 2 * ((f * t) % 1) - 1
    ped = (testere(110) + testere(110.4) + .7 * testere(164.8) + .5 * testere(220.3)) * .25
    ped = lp(ped, 700 + 900 * 0.5) + lp(testere(233.1) * .3, 1200) * (np.clip(I - .55, 0, 1) * 2)
    ince = np.sin(2 * np.pi * 2093 * t) * .05 * np.clip(I - .4, 0, 1)        # yüksek, rahatsız edici ince ton
    # 2) elektrik vızıltısı: 60 Hz harmonikleri, yoğunlukla açılır
    hum = sum(np.sin(2 * np.pi * 60 * k * t + k) / k ** 0.8 for k in range(1, 14))
    hum = bp(hum, 90, 2200) * (I ** 1.4) * .9
    # 3) gürültü yatağı
    nz = lp(rng.standard_normal(n).astype(np.float32), 400) * .6
    # 4) titreme (tremolo) hızı yoğunlukla artar
    faz = np.cumsum(2 * np.pi * (0.15 + 3.2 * I ** 2) / SR)
    trem = 1 - 0.35 * I * (0.5 + 0.5 * np.sin(faz))
    x = (base * (0.45 + 0.4 * I) + ped * (0.35 + 0.65 * I) + ince + hum + nz * (0.3 + 0.5 * I)) * trem
    x = lp(x, 4000)
    son = int(3 * SR); x[-son:] *= np.linspace(1, 0, son)
    # 450 V: sert kesilme, 2,5 sn sessizlik, sonra yavaş geri gelir
    for (te, v) in ev:
        if v >= 450:
            tk = te + 2.6 + .35                              # üç basışın sonuncusundan hemen sonra
            g = np.ones(n, np.float32); m = (t >= tk)
            g[m] = np.clip((t[m] - tk - 6.0) / 5, 0, 1); x *= g
    return np.concatenate([x, np.zeros(N - n)]).astype(np.float32), I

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

# ---------------- ana ----------------
def miks(out, araliklar=None):
    T = plan.TOTAL + 1; n = int(T * SR)
    bas = bolum_baslari(); ev = panel_olaylari()
    t_kudus = bas.get('cIV', 412.0); t_vii = bas.get('cVI', 739.0)

    muz = np.zeros((n, 2), np.float32)
    ug, I = ugultu(T, t_kudus + 1.5, ev, bas)
    muz += yanki(ug, .25) * db(-12)                        # uğultu artık yalnız doku
    # Ömer'in seçtiği parçalar (muzik/): 17 Ara
    #   agnus  : Agnus Dei Ethereal (Patrick Jordan Patrikios, YouTube Ses Kitaplığı) - deneyin gerildiği III-IV. bölüm.
    #            "Tanrı'nın kuzusu": kurban. 450 V'ta uğultuyla birlikte kesilir.
    #   chopin4: Prelüd op. 28 no. 4 - Kudüs (Eichmann, Arendt)
    #   porgi  : Porgi Amor (half.cool, YouTube Ses Kitaplığı) - "Ama dikkatli bakalım"
    #   gnoss1 : Satie, Gnossienne no. 1 (Commons, kamu malı) - Sokrates ve kapanış
    t_ii = bas.get('cII', 227.0); t_v = bas.get('cV', 497.0)
    kes = [te + 2.6 + .35 for (te, v) in ev if v >= 450]
    t_kes = kes[0] if kes else t_kudus
    tmp = np.zeros((n, 2), np.float32)
    ok_a = doseme(tmp, yukle('agnus'), t_ii + 0.5, t_kes, fade=4.0)
    tmp[int(t_kes * SR):int((t_kes + .08) * SR)] *= np.linspace(1, 0, int(.08 * SR) or 1)[:, None][:len(tmp[int(t_kes * SR):int((t_kes + .08) * SR)])]
    muz += tmp * db(-3)
    ok_c = doseme(muz, yukle('chopin4'), t_kudus + 0.5, t_v + 2.0, fade=2.5)
    porgi = yukle('porgi'); t_pb = min(t_v + 0.5 + (len(porgi) / SR if porgi is not None else 0) - 1, t_vii + 1.5)
    ok_p = doseme(muz, porgi, t_v + 0.5, t_pb, fade=3.0)
    if t_vii + 1.5 - t_pb > 6: doseme(muz, yukle('chopin4'), t_pb - 2.5, t_vii + 1.5, fade=3.0, bas_ofs=40)   # Porgi bitince Chopin'e dön
    ok_s = doseme(muz, yukle('gnoss1'), t_vii + 0.5, T, fade=2.5)
    ok_c = ok_c and ok_p and ok_a

    # orijinal anlardan önce müzik çekilir (0,5 sn içinde), anın sonunda 1,5 sn'de geri gelir
    t = np.arange(n) / SR; g = np.ones(n, np.float32)
    for o in plan.ORIG:
        a = o['at'] - 0.6; b = o['at'] + (o['b'] - o['a']) + 0.3
        g = np.minimum(g, np.clip(np.maximum((a - t) / .5, (t - b) / 1.5), 0.0, 1.0) * 0.92 + 0.08)
    # konuşma altında kısma: gerçek ses varsa -13 dB, yoksa (önizleme) -5 dB
    sesli = bool(plan.VOICE); kis = db(-13 if sesli else -5)
    kg = np.ones(n, np.float32)
    for c in plan.CAPS:
        if c[-1] != 'ses': continue
        a, b = c[0], c[1]; kg[int(a * SR):int(b * SR)] = kis
    kg = lp(kg, 2.0, 1).astype(np.float32)                   # ~0,25 sn yumuşatma
    muz *= (g * kg)[:, None]

    sfx = np.zeros((n, 2), np.float32)
    for (te, v) in ev:
        for k in (range(3) if v >= 450 else range(1)):          # 450 V: deneyci durdurana kadar üç kez
            tt = te + 1.3 * k
            yerlestir(sfx, yanki(tik(), .2), tt - .03, db(-14))
            yerlestir(sfx, yanki(carpma(v), .3), tt + .02, db(-11 + 7 * v / 450))
    for k, ts in bas.items(): yerlestir(sfx, yanki(vurus(42, 3.2, .15), .5), ts + .1, db(-20))   # esin içinde yumuşak, derin bir nefes
    for ts in soru_kartlari(): yerlestir(sfx, yanki(vurus(70, 1.6, .2), .4), ts, db(-17))

    # orijinal ses anları
    orj = np.zeros((n, 2), np.float32)
    for o in plan.ORIG:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{o['a']}", '-t', f"{o['b'] - o['a']}", '-i', plan.SRC[o.get('src', 'ob')], '-ac', '2',
                              '-ar', str(SR), '-af', 'highpass=f=100,lowpass=f=9000,loudnorm=I=-18', '-f', 'f32le', '-'], capture_output=True).stdout
        yerlestir(orj, np.frombuffer(raw, np.float32).reshape(-1, 2), o['at'])
    # Ömer'in sesi (voice_map varsa)
    ses = np.zeros((n, 2), np.float32)
    for v in plan.VOICE:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{v['a']}", '-t', f"{v['b'] - v['a']}", '-i', os.path.join(plan.KOK, v['file']),
                              '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        yerlestir(ses, np.frombuffer(raw, np.float32).reshape(-1, 2), v['at'])

    mix = muz * db(-6) + sfx + orj + ses
    if araliklar:
        parcalar = []
        for (a, b) in araliklar:
            p = mix[int(a * SR):int(b * SR)].copy(); m = len(p); r = np.ones(m, np.float32); f = int(.25 * SR)
            r[:f] = np.linspace(0, 1, f); r[-f:] = np.linspace(1, 0, f); parcalar.append(p * r[:, None])
        mix = np.concatenate(parcalar)
    if araliklar:                                            # deneme: tek başına dinlensin diye -16 LUFS
        import tempfile, wave
        tmp = out + '.ham.wav'
        with wave.open(tmp, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=14', '-ar', str(SR), out]); os.remove(tmp)
        print('yazıldı', out, f'{len(mix) / SR:.1f} sn', 'chopin' if ok_c else 'chopin YOK', 'satie' if ok_s else 'satie YOK'); return
    import wave
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    print('yazıldı', out, f'{len(mix) / SR:.1f} sn', 'chopin' if ok_c else 'chopin YOK', 'satie' if ok_s else 'satie YOK')

if __name__ == '__main__':
    out = sys.argv[1]
    ar = [tuple(float(y) for y in a.split(':')) for a in sys.argv[2:]] or None
    miks(out, ar)
