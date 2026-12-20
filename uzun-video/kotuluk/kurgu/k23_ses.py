# K2 + K3 + K4 ses: Ömer'in kaydı (voice_k2/voice_k3) + tek parça Gnossienne 1 (bölüm arasında kesilmez)
# + Alfred klibinin kendi sesi + Epidemic efektleri (sfx/). Müzik sesin altında kısık (Ömer: müzik çok yüksekti).
# K5 (Caligula) eklendi; Vaas klibinin kendi sesi.
# Çıktı: k2_mix.wav, k3_mix.wav, k4_mix.wav, k5_mix.wav (aynı yatağın parçaları; birleşince dikiş yok)
import numpy as np, subprocess, os, wave
import k2, k3, k4, k5, k6, k7, k8, json
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
N2, N3 = int(round(k2.DUR * 24)) * SR // 24, int(round(k3.DUR * 24)) * SR // 24  # kare sayısıyla aynı uzunluk
N4 = int(round(k4.DUR * 24)) * SR // 24
N5 = int(round(k5.DUR * 24)) * SR // 24
N6 = int(round(k6.DUR * 24)) * SR // 24
N7 = int(round(k7.DUR * 24)) * SR // 24
N8 = int(round(k8.DUR * 24)) * SR // 24
N = N2 + N3 + N4 + N5 + N6 + N7 + N8; t = np.arange(N) / SR
def load(p, off=0, dur=None, af=None):
    a = ['ffmpeg', '-v', 'error'] + (['-ss', str(off)] if off else []) + (['-t', str(dur)] if dur else []) + ['-i', p] + (['-af', af] if af else []) + ['-f', 's16le', '-ac', '1', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.int16).astype(float) / 32768
KL = 'loudnorm=I=-18:TP=-2:LRA=11'   # klipler Ömer'in sesine yakın düzeye (Alfred -40, Vaas -28 LUFS'tu)
def fit(x, n): return np.pad(x, (0, max(0, n - len(x))))[:n]
vo = np.concatenate([fit(load(os.path.join(B, 'voice_k2.wav')), N2), fit(load(os.path.join(B, 'voice_k3.wav')), N3), fit(load(os.path.join(B, 'voice_k4.wav')), N4), fit(load(os.path.join(B, 'voice_k5.wav')), N5), fit(load(os.path.join(B, 'voice_k6.wav')), N6), fit(load(os.path.join(B, 'voice_k7.wav')), N7), fit(load(os.path.join(B, 'voice_k8.wav')), N8)])
full = load(os.path.join(B, 'gnossienne1.mp3'), af='equalizer=f=2400:t=q:w=1.1:g=-6,equalizer=f=1200:t=q:w=1:g=-2,lowpass=f=6000');   # 19 Ara: konuşma bandında yarışmasın (Ömer: müzik yoruyor)
full /= np.sqrt(np.mean(full[:SR * 60] ** 2)) + 1e-9
mu = fit(np.tile(full, 4), N)
# sesin altında ek kısma
K = int(0.3 * SR); c = np.concatenate([[0], np.cumsum(vo ** 2)]); ve = np.sqrt(np.maximum(0, (c[K:] - c[:-K]) / K))
ve = np.pad(ve, (K // 2, N - len(ve) - K // 2)); duck = 1 - 0.6 * np.clip(ve / 0.05, 0, 1)
ca, cb = k2.MINV(57.6), k2.MINV(62.6)   # Alfred klibi (yeni zaman)
TOT = N / SR
KP = k2.KOPRU; KON = k2.ZM.get('KOPRU_ON', 0.0)   # 19 Ara: köprü müziksiz (K1'in sonu da sessizliğe iniyor), Gnossienne 'Örneğin' ile girer
g = np.interp(t, [0, max(0.01, KON - 0.3), KON + 0.8, ca - 1.2, ca - 0.2, cb + 0.3, cb + 1.5, TOT - 3, TOT], [0, 0, .016, .016, .004, .004, .016, .016, 0])
if os.path.exists(k4.KLIP):  # Light klibi çalarken müzik kısılır
    _a = (N2 + N3) / SR + k4.L('KLIP') - 0.2; _b = (N2 + N3) / SR + k4.E('KLIP') + 0.2
    g = g * (1 - 0.8 * np.interp(t, [_a - 0.6, _a, _b, _b + 0.6], [0, 1, 1, 0]))
O5 = (N2 + N3 + N4) / SR; _a5 = O5 + k5.L('KLIP') - 0.2; _b5 = O5 + k5.E('KLIP') + 0.2   # Vaas klibi çalarken müzik kısılır
g = g * (1 - 0.85 * np.interp(t, [_a5 - 0.8, _a5, _b5, _b5 + 0.8], [0, 1, 1, 0]))
O8 = (N2 + N3 + N4 + N5 + N6 + N7) / SR; _a8 = O8 + k8.L('KLIP') - 0.2; _b8 = O8 + k8.E('KLIP') + 0.2   # Milgram klibi çalarken müzik kısılır
g = g * (1 - 0.85 * np.interp(t, [_a8 - 0.6, _a8, _b8, _b8 + 0.6], [0, 1, 1, 0]))
m = mu * g * duck
MG = g * duck   # 20 Ara: yeniden sıralama için müzik zarfı ayrı saklanır
if False:   # Gymnopédie devamı denendi, Ömer beğenmedi
    gy = load(os.path.join(B, 'gymnopedie1.mp3')); gy /= np.sqrt(np.mean(gy[:SR * 60] ** 2)) + 1e-9
    nk = int((KP + 0.4) * SR); gy = fit(gy[int(110.67 * SR):], nk); tk = np.arange(nk) / SR   # kotuluk-acilis-kayit1 sonundan devam
    m[:nk] += gy * np.interp(tk, [0, 0.8, KP - 0.6, KP + 0.4], [0, .018, .018, 0]) * duck[:nk]
cl = load(os.path.join(B, 'klip', 'H_alfred.mp4'), af=KL); i = int(ca * SR); m[i:i + len(cl)] += cl[:N - i] * 0.9
def sfx(n, at, gain):
    x = load(os.path.join(B, 'sfx', n + '.mp3')); k = np.arange(len(x))
    x = x * np.minimum(1, np.minimum(k / (0.01 * SR), (len(x) - k) / (0.15 * SR))); j = int(at * SR)
    m[j:j + len(x)] += (x * gain)[:N - j]
S2 = {s[0]: s[1] for s in k2.S}; S3 = {s[0]: s[1] for s in k3.S}
for n, at, gn in [('whoosh', S2['kurt'] + 5.8, .10), ('whoosh', S2['amac'] + 2.6, .10), ('whoosh', S2['y1462'] + 0.6, .12),
                  ('hit', S2['prop'] + 2.4, .18), ('whoosh', S2['efsane'] + 1.0, .10), ('marker', S2['kaos'] + 0.8, .2),
                  ('marker', S2['kaos'] + 2.0, .2), ('hit', S2['kaos'] + 3.0, .2), ('whoosh', S2['sadizm'] + 0.4, .12),
                  ('hit', 96.4, .16), ('whoosh', S2['gundelik'] + 1.0, .12)]:
    sfx(n, k2.MINV(at), gn)
if KP > 0:   # 20 Ara (son): deprem ile köprü arası boşluk: siyahta riser, köprü yazısı gelince hit + Gnossienne (köprü kurtla aynı bölüm)
    sfx('riser', max(0.0, KON - 2.75), .08); sfx('hit', KON - 0.05, .13)
for n, at, gn in [('whoosh', S3['soru'] + 2.2, .10), ('whoosh', 12.0, .10), ('marker', 16.0, .18), ('whoosh', S3['sasirtici'] + 2.4, .10),
                  ('marker', S3['meslek'] + 2.1, .14), ('marker', S3['meslek'] + 3.4, .14), ('marker', S3['meslek'] + 4.7, .14),
                  ('whoosh', S3['suclama'] + 3.4, .10), ('hit', S3['secim'] + 5.6, .16), ('whoosh', S3['masum'] + 1.0, .10),
                  ('whoosh', S3['sayi'] + 1.8, .12), ('whoosh', S3['taraf'] + 0.4, .10), ('hit', S3['son'] + 3.8, .16)]:
    sfx(n, N2 / SR + k3.MINV(at), gn)
# K4: zamanlar k4_zaman.json'dan (yeni zaman), giyotin Epidemic Sound
O4 = (N2 + N3) / SR; S4 = {s[0]: s[1] for s in k4.S}
for n, at, gn in [('whoosh', S4['defter'] + 0.2, .10), ('whoosh', S4['tarih'] + 0.3, .10), ('whoosh', S4['soz'] + 0.2, .08),
                  ('giyotin', k4.L('SUS') + 0.7, .55), ('marker', k4.WT('r8', 158.70), .16), ('whoosh', S4['idam'] + 0.3, .10),
                  ('hit', k4.L('s3'), .16)]:
    sfx(n, O4 + at, gn)
if os.path.exists(k4.KLIP):  # Light klibinin kendi sesi
    ka = O4 + k4.L('KLIP') - 0.2; c4 = load(k4.KLIP, af=KL + ',afade=t=out:st=6.5:d=1.1'); i = int(ka * SR); m[i:i + len(c4)] += c4[:N - i] * 0.9
S5 = {s[0]: s[1] for s in k5.S}
for n, at, gn in [('whoosh', S5['caligula'] + 0.2, .10), ('paper', S5['suet'] + 0.3, .12), ('hit', k5.WT('c4', 14.80), .14),
                  ('whoosh', S5['boyun'] + 0.2, .10), ('hit', k5.WT('c6', 22.50), .16), ('whoosh', S5['simge'] + 0.2, .10),
                  ('whoosh', S5['vaas'] + 0.3, .10), ('hit', k5.L('c16') + 0.6, .16), ('whoosh', S5['saf'] + 0.3, .08)]:
    sfx(n, O5 + at, gn)
c5 = load(k5.KLIP, af=KL); i = int(_a5 * SR); m[i:i + len(c5)] += c5[:N - i] * 0.9   # Vaas klibinin kendi sesi
O6 = (N2 + N3 + N4 + N5) / SR; S6 = {s[0]: s[1] for s in k6.S}   # K6 (İblis, Augustinus, Nietzsche)
for n, at, gn in [('whoosh', S6['secde'] + 0.2, .10), ('hit', k6.L('d5'), .14), ('whoosh', S6['suc'] + 0.3, .08),
                  ('paper', S6['augustinus'] + 0.3, .12), ('whoosh', S6['sorun'] + 0.2, .08), ('hit', k6.L('d20'), .14),
                  ('paper', S6['kolelik'] + 0.3, .10), ('whoosh', S6['fetih'] + 0.2, .10), ('paper', S6['nietzsche'] + 0.3, .12),
                  ('whoosh', k6.L('d28') + 2.85, .12), ('hit', k6.L('d33') + 0.3, .14)]:
    sfx(n, O6 + at, gn)
O7 = O6 + N6 / SR; S7 = {s[0]: s[1] for s in k7.S}   # K7 (Eichmann, Arendt)
for n, at, gn in [('whoosh', S7['kudus'] + 0.2, .10), ('hit', S7['eichmann'] + 0.4, .12), ('whoosh', S7['tren'] + 0.2, .08),
                  ('paper', S7['arendt'] + 0.3, .10), ('hit', k7.L('e12') + 0.1, .12), ('whoosh', k7.L('e13') + 0.9, .10),
                  ('paper', S7['arsiv'] + 0.3, .12), ('whoosh', S7['soru'] + 0.2, .08), ('hit', k7.L('e23') + 0.1, .14),
                  ('hit', k7.L('e25') + 1.3, .12)]:
    sfx(n, O7 + at, gn)
S8 = {s[0]: s[1] for s in k8.S}   # K8 (Milgram ve kapanış)
for n, at, gn in [('paper', S8['ilan'] + 0.3, .12), ('whoosh', S8['panel'] + 0.2, .08), ('hit', k8.L('f5') + 0.1, .16),
                  ('whoosh', S8['sema'] + 0.2, .08), ('hit', k8.L('f11') + 0.1, .16), ('whoosh', S8['az'] + 0.2, .08),
                  ('whoosh', S8['oran'] + 0.2, .08), ('hit', k8.L('f24') + 0.1, .12), ('whoosh', S8['uzak'] + 0.2, .08),
                  ('whoosh', S8['melek'] + 0.3, .10), ('hit', k8.L('f42') + 1.4, .12)]:
    sfx(n, O8 + at, gn)
c8 = load(k8.KLIP, af=KL); i = int((O8 + k8.L('KLIP')) * SR); m[i:i + len(c8)] += c8[:N - i] * 0.9   # Milgram filminin kendi sesi
y = np.clip(m + vo, -1, 1)
np.savez(os.path.join(B, 'parts', 'katman.npz'), fg=(m - mu * MG + vo).astype(np.float32), mg=MG.astype(np.float32), n=np.array([N2, N3, N4, N5, N6, N7, N8]))   # müziksiz ön plan + müzik zarfı
for name, part in [('k2_mix.wav', y[:N2]), ('k3_mix.wav', y[N2:N2 + N3]), ('k4_mix.wav', y[N2 + N3:N2 + N3 + N4]), ('k5_mix.wav', y[N2 + N3 + N4:N2 + N3 + N4 + N5]), ('k6_mix.wav', y[N2 + N3 + N4 + N5:N2 + N3 + N4 + N5 + N6]), ('k7_mix.wav', y[N2 + N3 + N4 + N5 + N6:N2 + N3 + N4 + N5 + N6 + N7]), ('k8_mix.wav', y[N2 + N3 + N4 + N5 + N6 + N7:])]:
    w = wave.open(os.path.join(B, name), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.repeat((part * 32767).astype(np.int16), 2).tobytes()); w.close()
print('k2-k8 ses ok', N2 / SR, N3 / SR, N4 / SR, N5 / SR, N6 / SR, N7 / SR, N8 / SR)
