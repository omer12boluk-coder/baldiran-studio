"""Kurgulanmış anlatımı doğal kalacak şekilde temizler (süre değişmez, zamanlama bozulmaz).
  1) nefesler: konuşmadan ayrı, kısa, hışırtılı adalar ~14 dB kısılır (silinmez; nefes tamamen yok olunca ses yapay duyulur)
  2) hafif gürültü azaltma (afftdn, düşük oran), 80 Hz altı kesim
  3) ton: 220 Hz çamur hafif kısılır, 3,5 kHz netlik hafif açılır; ıslık sesleri (s/ş) yumuşatılır
  4) yumuşak sıkıştırma (2.5:1) + YouTube seviyesi (-16 LUFS)
Kullanım: python3 ses_temizle.py voice/ses-v1-kurgu.wav voice/ses-v1-temiz.wav"""
import subprocess, sys, numpy as np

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


def main():
    gir, cik = sys.argv[1], sys.argv[2]
    x = oku(gir); g = np.ones(len(x), np.float32); kis = 10 ** (NEFES_DB / 20); fd = int(0.025 * SR)
    nf = nefesler(x)
    for a, b in nf:
        a0, b0 = max(0, a - fd), min(len(x), b + fd)
        g[a:b] = np.minimum(g[a:b], kis)
        g[a0:a] = np.minimum(g[a0:a], np.linspace(1, kis, a - a0))
        g[b:b0] = np.minimum(g[b:b0], np.linspace(kis, 1, b0 - b))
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
    print('nefes kısıldı:', len(nf), '| süre', round(len(x) / SR, 3), '->', round(len(z) / SR, 3), 'sn')


if __name__ == '__main__':
    main()
