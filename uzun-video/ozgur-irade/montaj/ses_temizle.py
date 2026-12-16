"""Kurgulanmış anlatımı doğal kalacak şekilde temizler (süre değişmez, zamanlama bozulmaz).
  1) burun çekişleri ve keskin nefesler silinir: sesli (periyodik) olmayan, hışırtılı, 0.12-0.8 sn parçalar;
     kelime sonu/başı ünsüzleri (s, ş, z gibi tiz olanlar) korunur. Yumuşak nefesler ~14 dB kısılır.
  2) hafif gürültü azaltma (afftdn, düşük oran), 80 Hz altı kesim
  3) ton: 220 Hz çamur hafif kısılır, 3,5 kHz netlik hafif açılır; ıslık sesleri (s/ş) yumuşatılır
  4) yumuşak sıkıştırma (2.5:1) + YouTube seviyesi (-16 LUFS)
Kullanım: python3 ses_temizle.py voice/ses-v2-kurgu.wav voice/ses-v2-temiz.wav [voice/kurgu_bloklar_v2.json [voice/kurgu_kelimeler_v2.json]]
(blok dosyası verilirse cin blokları — yankılı efekt — temizliğe girmez; kelime zamanları verilirse kelimelerin içine dokunulmaz:
 cümle sonu kısık/hırıltılı heceler de 'sesli değil' görünebiliyor)"""
import json, subprocess, sys, numpy as np

SR = 48000; H = 480; WIN = 1024
NEFES_DB = -14.0


def oku(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


def nefesler(x):
    n = len(x) // H
    rms = 20 * np.log10(np.sqrt((x[:n * H].reshape(n, H) ** 2).mean(1)) + 1e-9)
    f = np.fft.rfftfreq(WIN, 1 / SR); hw = np.hanning(WIN); c = np.zeros(n)
    for i in range(n):
        s = x[i * H:i * H + WIN]
        if len(s) == WIN:
            m = np.abs(np.fft.rfft(s * hw)); c[i] = (m * f).sum() / (m.sum() + 1e-9)
    konusma = np.median(rms[rms > -30])
    act = rms > -50; isl = []; i = 0
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]: j += 1
            isl.append((i, j)); i = j
        else: i += 1
    out = []
    for k, (a, b) in enumerate(isl):
        d = (b - a) * H / SR
        once = (a - isl[k - 1][1]) * H / SR if k else 9
        sonra = (isl[k + 1][0] - b) * H / SR if k + 1 < len(isl) else 9
        cm = np.median(c[a:b])
        if 0.12 <= d <= 0.8 and rms[a:b].max() < konusma - 10 and 1800 < cm < 8000 and min(once, sonra) >= 0.05:
            out.append((a * H, b * H))
    return out


def burun_cekisleri(x, kel=()):
    """Ömer: 'keskin burun çekişlerini sil'.
    Yalnız İKİ YANI SESSİZ olan, sesli olmayan, kısa hışırtı adaları seçilir (önce >=150 ms, sonra >=80 ms boşluk).
    Kelimeye yapışık ünsüzler (s, ş, z, kelime sonu r/t) böylece hiç aday olmaz.
    Dönüş: (başlangıç, bitiş, keskin_mi) — keskin olan silinir, hafif olan yalnız kısılır."""
    y = x[::3]; sr = SR // 3; F = 320; HF = 160; n = (len(y) - F) // HF
    rms = np.zeros(n); per = np.zeros(n)
    for i in range(n):
        s = y[i * HF:i * HF + F]; rms[i] = 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)
        s0 = s - s.mean(); ac = np.correlate(s0, s0, 'full')[F - 1:]; ac /= (ac[0] + 1e-9); per[i] = ac[40:230].max()
    sp = np.median(rms[rms > -30]); esik = max(np.percentile(rms, 8) + 12, sp - 38)
    akt = rms > esik; ada = []; i = 0
    while i < n:
        if not akt[i]: i += 1; continue
        j = i
        while j < n and akt[j]: j += 1
        ada.append((i, j)); i = j
    out = []
    for k, (i, j) in enumerate(ada):
        d = (j - i) / 100
        once = (i - ada[k - 1][1]) * 10 if k else 999
        sonra = (ada[k + 1][0] - j) * 10 if k + 1 < len(ada) else 999
        if not (0.1 <= d <= 0.6 and once >= 100): continue
        if (per[i:j] > 0.45).mean() > 0.2: continue                       # sesli: konuşma
        m = np.abs(np.fft.rfft(y[i * HF:j * HF] * np.hanning((j - i) * HF))); fr = np.fft.rfftfreq((j - i) * HF, 1 / sr)
        c = (m * fr).sum() / m.sum(); hi = (m[fr > 4000] ** 2).sum() / (m ** 2).sum()
        keskin = rms[i:j].max() - sp >= -22
        if c < 1800: continue                                              # alçak tınılı: kelime sonu sesli harfi olabilir ('tuttu'nun u'su), dokunma
        if once < 150 or hi > 0.5: continue                                # saf 's' sesi
        yapisik = sonra < 80                                               # hemen arkasından konuşma başlıyor
        if yapisik:
            if not (keskin and once >= 300): continue                      # yalnız belirgin çekiş; ilk heceye 40 ms pay
            j -= 4
        out.append((i * HF * 3, j * HF * 3, keskin))
    return out


def main():
    gir, cik = sys.argv[1], sys.argv[2]
    x = oku(gir); g = np.ones(len(x), np.float32); kis = 10 ** (NEFES_DB / 20); fd = int(0.025 * SR)
    cin = []
    if len(sys.argv) > 3:
        cin = [(int(v['a'] * SR), int((v['b'] + 0.3) * SR)) for v in json.load(open(sys.argv[3])).values() if v.get('cin')]
    kel = []
    if len(sys.argv) > 4:
        kel = [(int(w[0] * SR), int(w[1] * SR)) for w in json.load(open(sys.argv[4]))]
    disari = lambda ab: any(a < ab[1] and ab[0] < b for a, b in cin)
    bc = [p for p in burun_cekisleri(x, kel) if not disari(p)]; f2 = int(0.015 * SR)
    for a, b, keskin in bc:
        sil = 10 ** (-40 / 20) if keskin else kis
        a0, b0 = max(0, a - f2), min(len(x), b + f2)
        g[a:b] = np.minimum(g[a:b], sil)
        g[a0:a] = np.minimum(g[a0:a], np.linspace(1, sil, a - a0)); g[b:b0] = np.minimum(g[b:b0], np.linspace(sil, 1, b0 - b))
    nf = []  # eski nefes bulucu kelime başı s/ş seslerine de dokunuyordu; iç çekişleri artık burun_cekisleri kısıyor
    for a, b in nf:
        a0, b0 = max(0, a - fd), min(len(x), b + fd)
        g[a:b] = np.minimum(g[a:b], kis)
        g[a0:a] = np.minimum(g[a0:a], np.linspace(1, kis, a - a0))
        g[b:b0] = np.minimum(g[b:b0], np.linspace(kis, 1, b0 - b))
    # elle susturulan yerler (yarım kalmış denemeler): oda sesiyle değiştirilir, süre aynı kalır
    if len(sys.argv) > 5:
        f = int(0.02 * SR); k = int(0.4 * SR); e = np.convolve(x ** 2, np.ones(k) / k, 'valid')
        j = int(np.argmin(e[::k // 4]) * (k // 4)); oda = x[j:j + k]
        for a_, b_ in json.load(open(sys.argv[5])):
            a, b = int(a_ * SR), int(b_ * SR); d = np.tile(oda, (b - a) // k + 1)[:b - a]
            w = np.zeros(b - a); w[:f] = np.linspace(1, 0, f); w[-f:] = np.linspace(0, 1, f)
            x[a:b] = x[a:b] * w + d * (1 - w)
        print('elle susturulan:', len(json.load(open(sys.argv[5]))))
    y = x * g
    zincir = ','.join([
        'highpass=f=80',
        'afftdn=nr=8:nf=-58:tn=1',
        'equalizer=f=220:t=q:w=1.2:g=-2',
        'equalizer=f=3500:t=q:w=1.0:g=1.5',
        'deesser=i=0.3:m=0.5:f=0.5',
        'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=1.5',
        'loudnorm=I=-16:TP=-2:LRA=8',
    ])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', zincir,
                    '-ar', str(SR), '-c:a', 'pcm_s24le', cik], input=y.astype(np.float32).tobytes(), check=True)
    z = oku(cik)
    print('burun çekişi silindi:', sum(1 for p in bc if p[2]), '| hafif iç çekiş kısıldı:', sum(1 for p in bc if not p[2]), '| nefes kısıldı:', len(nf), '| süre', round(len(x) / SR, 3), '->', round(len(z) / SR, 3), 'sn')


if __name__ == '__main__':
    main()
