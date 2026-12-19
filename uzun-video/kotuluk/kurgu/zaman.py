# Ömer'in yeni kayıtları (19 Aralık): ses/y593 = Kayıt 1A (açılış), ses/y594 = Kayıt 1 (deprem, baştan); 19 Ara yeniden okuma ses/y667.
# En iyi tekrarları seçer, sessizliği enerjiyle kırpar, cümleleri eski görsel zamanlarına (çapa) yakın dizer.
# Çıktılar: voice_ak.wav (açılış + K1 tek ses, işlenmiş), zaman.json (yeni zaman -> eski zaman haritası).
# Eski birleşik zaman: açılış 0-27.9, K1 = 27.9 + eski tn.
import numpy as np, subprocess, os, json, wave
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
SES = os.path.join(B, '..', 'ses')
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768
SRC = {'a': load(os.path.join(SES, 'y593.m4a')), 'b': load(os.path.join(SES, 'y667.m4a'))}
HOP = int(0.02 * SR)
def rms(x):
    n = len(x) // HOP; return np.sqrt(np.mean(x[:n * HOP].reshape(n, HOP) ** 2, 1) + 1e-12)
R = {k: rms(v) for k, v in SRC.items()}
FLOOR = {k: np.percentile(v, 15) for k, v in R.items()}
def quiet_split(k, a, b):
    # a-b arasında en sessiz nokta (cümle arası)
    r = R[k][int(a * 50):int(b * 50)]; sm = np.convolve(r, np.ones(8) / 8, 'same'); return a + np.argmin(sm) / 50
def trim(k, a, b):
    r = R[k][int(a * 50):int(b * 50)]; thr = max(FLOOR[k] * 5, 10 ** (-42 / 20))
    on = np.where(r > thr)[0]
    if not len(on): raise SystemExit(f'ses yok {k} {a}-{b}')
    s = a + on[0] / 50 - 0.07; e = a + (on[-1] + 1) / 50 + 0.14
    return max(a, s), min(b, e)

# (kaynak, pencere başı, pencere sonu, eski birleşik başlangıç, metin)
TAKES = [
    ('a', 0.0, 3.0, 0.8, 'Bu bir şeytan.'),  # 4.0'daki ikinci 'bu bir şeytan' atlanır
    ('a', 5.2, 9.8, 2.8, 'Daha doğrusu, cennetten yeni kovulmuş bir melek.'),
    ('a', 15.8, 22.0, 6.3, 'Fransız ressam Alexandre Cabanel onu 1847\'de resmetti.'),
    ('a', 22.3, 27.2, 10.3, 'Yüzünü kolunun arkasına saklamış. Gözleri öfkeyle bize bakıyor.'),
    ('a', 27.2, 33.2, 14.0, 'Ama yakından bakın. Gözünde bir damla yaş var.'),
    ('a', 48.0, 54.5, 17.8, 'Ağlayan bir şeytan. Bu şeytan kötü mü?'),
    ('a', 55.0, 'S1', 22.3, 'Belki de değil. O zaman soralım:'),
    ('a', 'S1', 62.6, 28.12, 'Birini gerçekten kötü yapan ne?'),
    # 19 Ara: Kayıt 1 Ömer'in yeni okuması ses/y667 (eski y594)
    ('b', 0.7, 3.4, 31.14, 'Önce en zor yerden başlayalım.'),
    ('b', 3.4, 6.2, 34.36, 'Altı Şubat 2023.'),
    ('b', 6.2, 11.0, 36.68, 'Gece dört on yedide Kahramanmaraş\'ta yer sarsıldı.'),
    ('b', 11.0, 15.4, 41.2, 'Elli binden fazla insanımız hayatını kaybetti.'),
    ('b', 23.5, 26.9, 48.0, 'Bundan büyük bir acı düşünmek zor.'),
    ('b', 26.9, 30.0, 50.88, 'Ama kimse depreme kötü demiyor.'),
    ('b', 30.0, 33.9, 53.82, 'Çünkü deprem bizi seçmedi, bize kızmadı,'),
    ('b', 33.9, 36.4, 57.4, 'acı çekmemizi istemedi.'),
    ('b', 36.4, 39.0, 59.36, 'Sadece oldu.'),
    ('b', 42.3, 45.35, 60.34, 'Demek ki kötülük için acı yetmiyor.'),   # 39.8'deki yarım deneme atlanır
    ('b', 45.4, 48.1, 64.46, 'Arkasında bir niyet olmalı.'),
    ('b', 48.1, 50.7, 66.96, 'Birinin bilerek yapması gerekiyor.'),
    ('b', 83.3, 85.4, 69.6, 'Ama bir dakika.'),
    ('b', 85.4, 90.1, 72.26, 'O gece yıkılan binaların bir kısmı kurallara uyulmadan yapılmıştı.'),
    ('b', 90.4, 92.3, 76.9, 'Deprem kötü değil.'),
    ('b', 92.3, 95.8, 78.62, 'Peki o binayı bile bile çürük yapan?'),
    ('b', 104.0, 107.6, 82.9, 'İşte kötülük burada başlıyor.'),
    ('b', 107.6, 109.5, 85.0, 'Aynı enkaz.'),
    ('b', 109.5, 112.4, 86.0, 'Ama bu sefer arkasında bir insan var.'),
    ('b', 112.6, 118.1, 89.2, 'Depremden sonra yüzlerce müteahhit hakkında soruşturma açıldı.'),
    ('b', 118.1, 121.7, 93.2, 'Savunmalarda sık duyulan cümle şuydu:'),
    ('b', 121.7, 123.85, 96.4, 'Ben projeye uygun yaptım.'),
    ('b', 123.85, 126.8, 98.2, 'Denetim de onayladı.'),
    ('b', 135.0, 137.95, 99.9, 'Bu cümleyi aklınızda tutun.'),
    ('b', 137.95, 143.2, 101.96, 'Videonun sonunda çok daha karanlık bir salonda onu tekrar duyacağız.'),
]
SPLIT = {'S1': ('a', 58.5, 59.9)}   # y594'ün bölme noktaları y667'de gerekmedi
SP = {k: quiet_split(*v) for k, v in SPLIT.items()}
OLD_END = 27.9 + 79.0   # eski K1 süresi 79.0

clips, anchors, t, prev_old, prev_len = [], [(0.0, 0.0)], 0.0, None, 0.0
for k, a, b, old, txt in TAKES:
    a = SP[a] if isinstance(a, str) else a; b = SP[b] if isinstance(b, str) else b
    s, e = trim(k, a, b); n = e - s
    if prev_old is None: st = old
    else: st = t + max(0.35, old - prev_old - prev_len)
    clips.append((k, s, e, st, txt)); anchors.append((st, old))
    t = st + n; prev_old, prev_len = old, n
END_NEW = max(t + 1.2, anchors[-1][0] + (OLD_END - anchors[-1][1]))
anchors.append((END_NEW, OLD_END))
# açılış (eski 0-27.9) yeni zamanda nerede bitiyor
nw, od = zip(*anchors)
A_NEW = float(np.interp(27.9, od, nw))
N = int(END_NEW * SR) + SR; v = np.zeros(N)
for k, s, e, st, txt in clips:
    x = SRC[k][int(s * SR):int(e * SR)].copy(); L = len(x); f = int(0.012 * SR)
    x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3)
    i = int(st * SR); v[i:i + L] += x
raw = os.path.join(B, 'voice_ak_raw.wav')
w = wave.open(raw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
from ses_zinciri import CH  # ortak zincir (19 Ara: daha az bas, daha kısık)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', CH, '-ar', str(SR), '-ac', '1', os.path.join(B, 'voice_ak.wav')], check=True)
json.dump({'anchors': anchors, 'A_NEW': A_NEW, 'END_NEW': END_NEW,
           'lines': [(st, st + (e - s), txt) for k, s, e, st, txt in clips]}, open(os.path.join(B, 'zaman.json'), 'w'), ensure_ascii=False, indent=0)
for k, s, e, st, txt in clips: print(f'{st:7.2f} +{e - s:4.2f}  [{k} {s:6.2f}]  {txt}')
print('A_NEW', round(A_NEW, 2), 'END_NEW', round(END_NEW, 2))
