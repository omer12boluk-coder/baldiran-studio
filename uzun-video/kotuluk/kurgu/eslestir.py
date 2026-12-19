# Bir kaydın konuşma tonunu ve düzeyini başka kayıtlara eşitler (19 Ara: y728 köprüsü y594/y668'den kopuk duruyordu:
# 3 dB kısık, 250-500 Hz fazla, tizler eksik). Konuşma karelerinin ortalama spektrumu karşılaştırılır,
# üçte bir oktavda yumuşatılmış fark (±8 dB sınırlı) doğrusal fazlı FIR olarak uygulanır.
import numpy as np
SR = 48000; F = 4096
def _spec(x):
    fr = np.lib.stride_tricks.sliding_window_view(x, F)[::F // 2] * np.hanning(F)
    S = np.abs(np.fft.rfft(fr, axis=1)) ** 2; e = S.sum(1)
    return S[e > np.percentile(e, 70)].mean(0), np.sqrt(np.percentile(e, 85))
def esle(x, refs):
    fq = np.fft.rfftfreq(F, 1 / SR); P, lv = _spec(x)
    RS = [_spec(r) for r in refs]; Q = np.mean([r[0] / r[1] ** 2 for r in RS], 0); rl = np.mean([r[1] for r in RS])
    d = 10 * np.log10((Q + 1e-20) / (P / lv ** 2 + 1e-20))
    sm = np.zeros_like(d)
    for i, f in enumerate(fq):
        m = (fq >= f / 2 ** (1 / 6)) & (fq <= f * 2 ** (1 / 6)); sm[i] = d[m].mean() if m.any() else 0
    sm = np.clip(sm, -8, 8); sm[fq < 70] = sm[np.argmin(abs(fq - 70))]; sm[fq > 15000] = sm[np.argmin(abs(fq - 15000))]
    h = np.fft.fftshift(np.fft.irfft(10 ** (sm / 20))) * np.hanning(F)
    n = len(x) + F; y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[F // 2:F // 2 + len(x)]
    _, l2 = _spec(y); y = y * (rl / l2)
    a = np.abs(y); k = a > 0.7   # ani tepe (p/b patlaması) yumuşak sınırlanır, kırpılmaz
    y[k] = np.sign(y[k]) * (0.7 + 0.29 * np.tanh((a[k] - 0.7) / 0.29)); return y
