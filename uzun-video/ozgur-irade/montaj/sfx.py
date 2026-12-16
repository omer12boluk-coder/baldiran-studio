"""Özgür irade efekt katmanı. Ömer: 'animasyonlarda ses olsun ama hepsi aynı sesler değil'.
Her animasyon olayına kendi sesi: vidIQ'nun ücretsiz kütüphanesinden indirilenler (sfx/, depoya girmez)
ve burada kodla üretilenler (saat tıkırtısı, bilardo, zar, geri sarma, cin parıltısı, sinir çıtırtısı).
Zamanlar plan.py'deki olaylardan gelir; ses değişince kendiliğinden kayar.
Kullanım: import sfx; S = sfx.katman(N, SR)  -> (N, 2) float32"""
import os, subprocess, numpy as np, plan

KOK = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(11)


def db(x): return 10 ** (x / 20)


def oku(ad, sr):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(KOK, 'sfx', ad), '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    return x / (np.abs(x).max() + 1e-9)


def tepe(x): return x / (np.abs(x).max() + 1e-9)


def oda(x, sr, sure=0.9, oran=0.22):
    """Küçük oda yankısı: üstel sönen gürültü ile evrişim (FFT)."""
    n = int(sure * sr); ir = RNG.standard_normal((n, 2)) * np.exp(-np.arange(n) / (sr * sure / 5.5))[:, None]
    ir[:, 0] /= np.abs(ir[:, 0]).sum() ** .5 * 8; ir[:, 1] /= np.abs(ir[:, 1]).sum() ** .5 * 8
    L = len(x) + n; F = 1 << (L - 1).bit_length(); y = np.zeros((L, 2), np.float32)
    for c in range(2):
        y[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], F) * np.fft.rfft(ir[:, c], F), F)[:L]
    out = np.zeros((L, 2), np.float32); out[:len(x)] = x
    return out + y * oran


def rezonans(sr, frekanslar, sonmeler, sure, gurultu=0.002):
    """Vurulan bir cismin tınısı: sönen sinüsler + çok kısa çarpma gürültüsü."""
    t = np.arange(int(sure * sr)) / sr; s = np.zeros_like(t)
    for f, d in zip(frekanslar, sonmeler):
        s += np.sin(2 * np.pi * f * t + RNG.uniform(0, 6)) * np.exp(-t / d)
    k = int(gurultu * sr); s[:k] += RNG.standard_normal(k) * np.linspace(1, 0, k) * 1.5
    return tepe(np.stack([s, s], 1).astype(np.float32))


def tik(sr, f=2400, d=0.012, pan=0.0):
    x = rezonans(sr, [f, f * 1.73], [d, d * 0.6], d * 6, 0.0015)
    x[:, 0] *= 1 - max(0, pan); x[:, 1] *= 1 + min(0, pan); return x


def bilardo_vurus(sr):      # istekanın topa vuruşu: tok, kısa
    return rezonans(sr, [820, 1900, 3600], [0.03, 0.018, 0.01], 0.25, 0.003)


def top_topa(sr):           # iki fildişi top: parlak, kısa 'tak'
    return rezonans(sr, [2950, 4700, 6900], [0.025, 0.014, 0.008], 0.2, 0.0015)


def zar_sekme(sr, f0):      # ahşap masada kemik zar
    return rezonans(sr, [f0, f0 * 2.31, f0 * 3.9], [0.02, 0.012, 0.007], 0.12, 0.002)


def geri_sar(sr, sure):
    """Kasetin geri sarması: yükselen, titreyen vızıltı (testere dişi, alçak geçirgen) + hışırtı."""
    t = np.arange(int(sure * sr)) / sr; u = t / sure
    f = 140 + 900 * u ** 1.4 + 18 * np.sin(2 * np.pi * 13 * t)
    ph = 2 * np.pi * np.cumsum(f) / sr; s = sum(np.sin(k * ph) / k for k in range(1, 9))
    s += RNG.standard_normal(len(t)) * 0.25
    S = np.fft.rfft(s); fr = np.fft.rfftfreq(len(s), 1 / sr); S *= 1 / (1 + (fr / 2500) ** 4); s = np.fft.irfft(S, len(s))
    env = np.minimum(1, t / 0.08) * np.minimum(1, (sure - t) / 0.12)
    return tepe(np.stack([s * env, s * env], 1).astype(np.float32))


def parilti(sr, sure=3.2, f0=880):
    """Cin parıltısı: uyumsuz kısmi tonlu, sıcak, yavaş sönen çan kümesi; korkutucu değil."""
    t = np.arange(int(sure * sr)) / sr; L = np.zeros_like(t); R = np.zeros_like(t)
    for k, (oran, a) in enumerate([(1, 1), (2.0, .5), (2.76, .35), (4.07, .22), (5.4, .14)]):
        for j, gec in enumerate((0.0, 0.11, 0.23, 0.37)):
            f = f0 * oran * (1 + RNG.uniform(-.004, .004)) * (1, 1.5, 1.25, 2)[j]
            e = np.where(t >= gec, np.exp(-(t - gec) / (1.6 / oran ** .5)), 0) * np.minimum(1, np.maximum(0, t - gec) / 0.004)
            s = a * np.sin(2 * np.pi * f * t) * e * (1 + 0.15 * np.sin(2 * np.pi * 5.2 * t))
            p = (j % 2) * 2 - 1
            L += s * (1 - 0.35 * p); R += s * (1 + 0.35 * p)
    return tepe(np.stack([L, R], 1).astype(np.float32))


def cirtirti(sr, sure=2.5, yogun=22):
    """Sinir ağı: seyrek, yumuşak elektrik çıtırtıları (kafa sahneleri)."""
    n = int(sure * sr); x = np.zeros((n, 2), np.float32)
    for _ in range(int(yogun * sure)):
        i = RNG.integers(0, n - 2000); k = tik(sr, RNG.uniform(3000, 6500), RNG.uniform(0.002, 0.005), RNG.uniform(-.7, .7))
        x[i:i + len(k)] += k * RNG.uniform(.2, 1)
    env = np.sin(np.pi * np.arange(n) / n)[:, None]
    return tepe(x * env)


def para_ting(sr):          # başparmakla fırlatılan madeni para: ince, uzun çınlama
    return rezonans(sr, [5200, 8100, 11300], [0.5, 0.3, 0.15], 1.3, 0.0015) * 0.7

def para_dus(sr):           # masaya düşen para: tok tık + kısa çınlama
    return rezonans(sr, [2600, 5400, 8800], [0.06, 0.12, 0.05], 0.5, 0.002)

def kalem(sr, sure=1.5):
    """Kâğıtta kurşun kalem: kısa, kuru hışırtı vuruşları."""
    n = int(sure * sr); rng = np.random.default_rng(7); x = rng.standard_normal(n).astype(np.float32)
    x = np.diff(np.concatenate([[0], x])).astype(np.float32)          # tiz
    t = np.arange(n) / sr; z = np.zeros(n, np.float32); a = 0.0
    while a < sure - 0.15:
        d = rng.uniform(0.08, 0.22); i0, i1 = int(a * sr), int(min(a + d, sure) * sr)
        z[i0:i1] = np.sin(np.linspace(0, np.pi, i1 - i0)) ** 0.6 * rng.uniform(0.5, 1.0); a += d + rng.uniform(0.03, 0.12)
    y = x * z * 0.25
    return np.stack([y * 0.9, y], 1)

def ugultu(sr, sure=2.4, f=55):
    """Beyin dalgası: alttan kabaran yumuşak uğultu."""
    t = np.arange(int(sure * sr)) / sr; env = np.sin(np.pi * t / sure) ** 2
    s = (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.01 * t) + .2 * np.sin(2 * np.pi * f * 3.02 * t)) * env
    return tepe(np.stack([s, s * .96], 1).astype(np.float32))


def koy(Y, x, t, g_db, sr):
    i = int(t * sr)
    if i >= len(Y) or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(Y) - i]; Y[i:i + len(x)] += x * db(g_db)


def olaylar():
    """(zaman, ses_adı, dB) listesi — plan zaman çizelgesinden."""
    E = []
    for sh in plan.TL:                                   # her çekim kendi olaylarını verir; aynı olay bir kez sayılır
        anim, t0 = sh.get('anim'), sh.get('t0')
        if not anim: continue
        ev = sh.get('evr') or {}; hiz = sh.get('hiz', 1.0)
        K = {'zar_b': 4.62 / 2.6}.get(anim, 1.0)          # yeniden çizilen klipte olaylar bu kadar uzatıldı
        c = lambda tt: t0 + tt * K / hiz                 # 3D klip içi zaman -> video zamanı
        if anim == 'telefon':
            if 'dokun' in ev and ev['dokun'] >= 0: E.append((t0 + ev['dokun'], 'dokun', -20))
            if 'sar0' in ev: E.append((t0 + ev['sar0'], ('sar', ev['sar1'] - ev['sar0']), -24))
            if 'say0' in ev:                              # sayaç bine çıkarken hızlanan tıkırtı
                a, b = t0 + ev['say0'], t0 + ev['say1']; t = a; aralik = 0.42
                while t < b: E.append((t, 'say', -33 + 6 * (t - a) / (b - a))); t += aralik; aralik = max(0.045, aralik * 0.93)
            if 'yan' in ev: E.append((t0 + ev['yan'], 'yan', -24))
            if 'kapan' in ev: E.append((t0 + ev['kapan'], 'kapan', -19))
        elif anim == 'kafa':
            E.append((t0 + 0.4, 'cirti', -31))
        elif anim == 'libet':
            son = t0 + ev.get('_son', 30); t = t0 + 0.3; k = 0
            while t < son: E.append((t, 'saat_a' if k % 2 == 0 else 'saat_b', -34)); t += 0.5; k += 1
            if 'isaret' in ev: E.append((t0 + ev['isaret'], 'isaret', -21))
            if 'bilek' in ev: E.append((t0 + ev['bilek'], 'bilek', -25))
            if 'dalga' in ev: E.append((t0 + ev['dalga'], 'dalga', -22))
            for k_ in ('simdi', 'simdi2'):
                if k_ in ev: E.append((t0 + ev[k_], 'dokun', -24))
            for k_ in ('yaz1', 'yaz2'):
                if k_ in ev: E.append((t0 + ev[k_], 'kalem', -27))
            if 'olc' in ev: E.append((t0 + ev['olc'], 'cirti', -29))
        elif anim == 'dugme':
            if 'yan' in ev: E.append((t0 + ev['yan'], 'yan', -25))
            if 'tahmin' in ev: E.append((t0 + ev['tahmin'], 'dalga', -24))
            if 'bas' in ev: E.append((t0 + ev['bas'], 'isaret', -17))
        elif anim == 'tek':
            if 'duvar' in ev: E.append((t0 + ev['duvar'], 'duvar', -21))
            if 'sikis' in ev: E.append((t0 + ev['sikis'] - 0.25, 'sikis', -18))
        elif anim == 'mahkeme':
            if 'vur' in ev: E.append((t0 + ev['vur'] - 0.03, 'tokmak', -15))
        elif anim == 'gezegen_a':                          # dişli saat mekanizması
            t = t0 + 0.2; k = 0
            while t < t0 + ev.get('_son', 6): E.append((t, 'disli', -31 + (k % 3 == 0) * 3)); t += 0.333; k += 1
        elif anim == 'bilardo_a':                          # oda3d: vur=3.4, temas=vur+1.3
            E += [(c(3.4), 'istaka', -17), (c(4.7), 'toptop', -17)]
        elif anim == 'bilardo_dur':
            E += [(c(1.4), 'istaka', -18)]
        elif anim in ('zar_a', 'zar_b'):                              # at=0.8, kalis=2.6: sekmeler gittikçe sıklaşıp söner
            if hiz >= 0.99: continue                       # bölüm kartının altındaki kısa parça: kartın sesi yeter
            # oda3d.zar: yere ilk iniş u=1/3.2, ikinci u=3/3.2, durma u=1 (u = (t-0.8)/2.6); arada yuvarlanma
            for j, (tt, g) in enumerate([(1.61, -15), (1.64, -18), (2.95, -27), (3.08, -26), (3.24, -21), (3.27, -24), (3.34, -29), (3.4, -31)]):
                E.append((c(tt), ('zar', j), g))
            E.append((c(0.8), 'firlat', -26))
        elif anim == 'tas_a':                              # at=3.0, ucus=4.2
            E += [(c(3.0) - 0.2, 'firlat_tas', -21), (c(7.2) - 0.05, 'tas_in', -20)]
        elif anim in ('evren_a', 'evren_b'):
            E.append((t0 + 0.2, 'evren', -30))
    if len(plan.ARA) <= 1: plan.ARA.clear(); plan._ara_kur()
    for a, b, ad, k0, hiz in plan.ARA:                    # stok ara görüntüler
        if ad == 'para1': E += [(a + 0.12, 'ting', -25), (a + 1.72, 'dus', -21)]
        elif ad == 'para4':                                # dönerek yatışan para: hızlanan tıkırtı
            t = a + 0.15; ara_ = 0.16
            while t < b - 0.1: E.append((t, 'dus', -33 + 8 * (t - a) / (b - a))); t += ara_; ara_ = max(0.035, ara_ * 0.82)
    for sh in plan.TL:
        for o in sh.get('ov', ()):
            if o[0] == 'chapter': E.append((sh['start'] + 0.05, 'bolum', -21))
            if o[0] == 'cin': E.append((sh['start'] - 0.15, 'cin', -23))
    tek = {}
    for e in E: tek.setdefault((round(e[0], 3), str(e[1])), e)
    return sorted(tek.values(), key=lambda e: e[0])


def katman(N, sr):
    Y = np.zeros((N, 2), np.float32)
    lib = {k: oku(f, sr) for k, f in dict(
        tokmak='stamp-gavel-01.wav', duvar='boom-heavy-drawer-tail-01.wav', sikis='foley-stone-door-slam-02.wav',
        tas_in='boom-soft-impact-heavy-01.wav', w_uzun='whoosh-long-low-01.wav', w_orta='whoosh-med-low-01.wav',
        w_kisa='whoosh-short-low-01.wav', dokun='click-soft-01.wav', yan='click-switch-02.wav', isaret='click-switch-01.wav').items()}
    sikis = lib['sikis'][:int(1.8 * sr)].copy(); f = int(.5 * sr); sikis[-f:] *= np.linspace(1, 0, f)[:, None]
    hazir = dict(
        tokmak=oda(lib['tokmak'], sr, 1.4, .35), duvar=oda(lib['duvar'], sr), sikis=oda(sikis, sr, 1.2, .3),
        tas_in=oda(lib['tas_in'], sr), dokun=oda(lib['dokun'], sr, .4, .15), yan=oda(lib['yan'], sr, .5, .2),
        isaret=oda(lib['isaret'], sr, .6, .2), bilek=lib['w_kisa'], firlat=lib['w_kisa'] * .7, firlat_tas=lib['w_orta'],
        kapan=oda(np.concatenate([lib['yan'], np.zeros((int(.05 * sr), 2), np.float32)]) * .6, sr, 1.6, .5),
        istaka=oda(bilardo_vurus(sr), sr, .7, .25), toptop=oda(top_topa(sr), sr, .7, .25),
        say=tik(sr, 3100, .006), saat_a=oda(tik(sr, 2100, .01, -.3), sr, .5, .3), saat_b=oda(tik(sr, 1650, .012, .3), sr, .5, .3),
        disli=oda(tik(sr, 2600, .008), sr, .5, .3), cirti=oda(cirtirti(sr), sr, .8, .3), dalga=ugultu(sr), kalem=oda(kalem(sr), sr, .4, .12), ting=oda(para_ting(sr), sr, .5, .15), dus=oda(para_dus(sr), sr, .5, .15),
        cin=oda(parilti(sr), sr, 1.8, .4), evren=oda(parilti(sr, 4.5, 440) * .7, sr, 2.0, .5))
    bolumler = [lib['w_uzun'], lib['w_orta'], lib['w_uzun'][::-1].copy(), lib['w_orta'], lib['w_uzun']]
    nb = 0; ozet = {}
    for t, ad, g in olaylar():
        if ad == 'bolum': x = bolumler[nb % len(bolumler)]; nb += 1
        elif isinstance(ad, tuple) and ad[0] == 'sar': x = geri_sar(sr, ad[1]); ad = 'sar'
        elif isinstance(ad, tuple) and ad[0] == 'zar': x = oda(zar_sekme(sr, 1500 + 260 * (ad[1] % 3)), sr, .6, .25); ad = 'zar'
        else: x = hazir[ad]
        koy(Y, x, t, g, sr); ozet[ad] = ozet.get(ad, 0) + 1
    print('efektler:', ozet)
    return Y
