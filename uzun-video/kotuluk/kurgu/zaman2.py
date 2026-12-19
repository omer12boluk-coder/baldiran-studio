# Ömer'in Kayıt 2 (ses/y597, Sadizm) ve Kayıt 3 (ses/y600, Empati) kayıtları, 19 Aralık.
# En iyi tekrarları seçer, sessizliği kırpar, cümleleri eski görsel zamanlarına (çapa) yakın dizer.
# Görseller değişmez: k2.py / k3.py yeni zamanı zaman2.json'daki çapalarla eski zamana çevirir.
# Çıktılar: voice_k2.wav, voice_k3.wav (işlenmiş), zaman2.json.
import numpy as np, subprocess, os, json, wave
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
SES = os.path.join(B, '..', 'ses'); HOP = int(0.02 * SR)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768
def rms(x):
    n = len(x) // HOP; return np.sqrt(np.mean(x[:n * HOP].reshape(n, HOP) ** 2, 1) + 1e-12)

# (pencere başı, pencere sonu, [(kaynak saniye, eski görsel saniye), ...])  ilk çift cümlenin başı
# 'CLIP': Alfred klibi eski 57.6-62.6 arası, gerçek hızda (ses yok, klibin kendi sesi çalar)
K2 = [
    (0.8, 3.6, [(0.92, 0.3)]),                      # Ama bilmek de tek başına yetmiyor.
    (4.1, 8.3, [(4.30, 2.8)]),                      # Bir kurt, kuzuyu parçalarken ne yaptığını bilir.
    (8.6, 10.9, [(8.82, 6.1)]),                     # Yine de kimse ona kötü demez.
    (11.1, 13.3, [(11.34, 8.3)]),                   # Kurt açtır, o kadar.
    (48.2, 52.8, [(48.38, 10.4), (50.38, 12.8)]),   # Bizi asıl ürperten, acıyı amaç edinen biri. (5. tekrar)
    (53.9, 55.8, [(54.18, 15.6)]),                  # Kazıklı Voyvoda.
    (55.9, 59.1, [(56.16, 16.6), (58.16, 17.2)]),   # Eflak'ın hükümdarı, Üçüncü Vlad.
    (59.4, 62.7, [(59.62, 19.0), (61.44, 19.8)]),   # Düşmanlarını kazığa oturttuğu için, bu adla anılıyor.
    (64.3, 72.9, [(64.64, 25.0), (65.86, 26.5), (70.04, 29.5)]),  # 1462 ... kazıklardan bir orman buldu.
    (73.0, 74.5, [(73.24, 32.4)]),                  # Binlerce ceset.
    (75.6, 80.25, [(75.84, 34.2)]),                 # Dönemin Alman broşürleri ...
    (90.3, 95.0, [(90.52, 41.2)]),                  # Bu hikâyelerin bir kısmı ... (2. tekrar)
    (95.1, 98.4, [(95.30, 45.6)]),                  # Ama efsane neden bu kadar tuttu?
    (103.6, 111.3, [(103.86, 49.3), (106.64, 51.0), (109.56, 52.0)]),  # Çünkü hepimizin ... zevk alan birini.
    (112.4, 115.9, [(112.64, 54.9)]),               # Kara Şövalye'de Alfred, Joker için şöyle der:
    'CLIP',
    (120.6, 126.0, [(120.86, 62.8), (122.76, 64.0), (124.48, 65.2)]),  # Para istemiyor. Güç istemiyor. Yalnızca kaos.
    (158.75, 170.7, [(159.04, 68.3), (161.12, 69.8), (163.08, 71.0), (165.00, 73.6), (167.6, 76.0), (169.72, 77.0)]),
    (238.9, 245.1, [(239.06, 79.6)]),               # İki bin on üçte ... dört iş önerdi. (son tekrar)
    (245.8, 256.7, [(245.96, 84.1), (248.48, 85.6), (250.56, 87.0), (253.28, 89.7)]),  # dört iş
    (258.7, 263.5, [(258.92, 92.6)]),               # Böcekler aslında hiç zarar görmedi ...
    (264.2, 267.7, [(264.44, 96.5)]),               # Yaklaşık dörtte biri ...
    (268.1, 271.2, [(268.28, 100.0)]),              # Bir kısmı da bundan keyif aldığını söyledi.
    (273.5, 276.45, [(273.74, 103.3), (274.82, 104.0)]),  # Araştırmacılar buna gündelik sadizm dedi.
    (276.7, 280.45, [(276.92, 106.4)]),             # Seri katillerde değil, sıradan insanlarda.
    (280.6, 283.0, [(280.78, 111.3)]),              # Ama tek yüzü bu mu?
]
K3 = [
    (1.4, 5.3, [(1.58, 0.6)]),                      # Joker'in de Voyvoda'nın da ortak bir eksiği var:
    (5.9, 9.2, [(6.04, 3.3)]),                      # Karşısındakinin acısını hissetmiyorlar.
    (9.4, 11.35, [(9.60, 6.5)]),                    # Peki kötülük bu mu?
    (11.9, 13.1, [(12.06, 8.4)]),                   # Empati eksikliği mi?
    (26.7, 29.4, [(26.80, 11.6)]),                  # Psikologlar bu insanlara psikopat diyor. (son tekrar)
    (29.4, 35.9, [(29.50, 16.1), (33.32, 17.4)]),   # Araştırmalara göre ... taşıyor.
    (36.5, 39.5, [(36.68, 19.8)]),                  # Ama işin şaşırtıcı yanı şu:
    (40.0, 42.8, [(40.24, 22.0)]),                  # Bu insanların çoğu kimseye zarar vermiyor.
    (48.7, ('q', 54.95, 55.9), [(48.90, 25.2), (50.82, 27.1), (53.08, 28.4), (54.30, 29.7)]),  # avukat, cerrah, şirket
    (('q', 54.95, 55.9), 58.1, [(55.95, 32.0)]),    # Belki de yan masada oturuyorlar.
    (79.3, 85.2, [(79.50, 35.9), (82.90, 39.0), (83.76, 40.0)]),  # Eğer kötülük ... suçlamamız gerekirdi. (3. tekrar)
    (85.3, 87.8, [(85.52, 42.8)]),                  # Sadece beyni öyle çalıştığı için.
    (90.3, 92.8, [(90.54, 45.5)]),                  # Bu bize haksızlık gibi geliyor.
    (93.2, 96.7, [(93.36, 47.9), (94.70, 48.6), (95.98, 50.8)]),  # Çünkü kötülük için bir eylem arıyoruz. Bir seçim.
    (98.0, 101.15, [(98.16, 53.7), (98.56, 54.4)]), # Üstelik empati sandığımız kadar masum da değil.
    (103.3, 105.25, [(103.40, 58.3)]),              # Psikolog Paul Bloom'a göre
    (105.4, 107.05, [(105.50, 59.0)]),              # empati bir el feneri gibi.
    (107.6, 109.8, [(107.74, 62.2)]),               # Neye tutarsak onu aydınlatıyor.
    (110.4, 117.0, [(110.58, 64.8), (112.98, 68.3), (115.62, 69.8)]),  # Tek bir çocuğun ... sayıya dönüşüyor.
    (117.5, 124.2, [(117.70, 74.4), (118.74, 75.6), (120.30, 77.8), (122.70, 80.2)]),  # Ve el fenerini ...
    (145.3, 149.8, [(145.52, 84.3)]),               # Yani empatisi olmayanlar kötülük yapabiliyor. (son tekrar)
    (149.9, 152.6, [(150.10, 87.8)]),               # Ama empatisi olanlar da.
]
PARTS = {'k2': ('y597', K2, 114.0), 'k3': ('y600', K3, 92.0)}
CLIP = (57.6, 62.6)
CH = 'highpass=f=90,equalizer=f=220:t=q:w=1.0:g=-3,equalizer=f=3200:t=q:w=1.2:g=3,lowpass=f=14000,acompressor=threshold=-22dB:ratio=2:attack=10:release=150:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=11'
OUT = {}
for part, (src, TAKES, OLD_END) in PARTS.items():
    X = load(os.path.join(SES, src + '.m4a')); R = rms(X); FLOOR = np.percentile(R, 15)
    def q(v):
        if not isinstance(v, tuple): return v
        _, a, b = v; r = R[int(a * 50):int(b * 50)]; return a + np.argmin(np.convolve(r, np.ones(6) / 6, 'same')) / 50
    def trim(a, b):
        r = R[int(a * 50):int(b * 50)]; on = np.where(r > max(FLOOR * 5, 10 ** (-42 / 20)))[0]
        if not len(on): raise SystemExit(f'ses yok {src} {a}-{b}')
        thr = max(FLOOR * 5, 10 ** (-42 / 20)); i0 = int(a * 50) + on[0]; i1 = int(a * 50) + on[-1]
        # konuşma pencere kenarına dayanıyorsa sessizliğe kadar dışarı uzat (en çok 0,8 sn): kelime başı/sonu kesilmesin
        k = 0
        while i0 > 0 and R[i0 - 1] > thr * 0.5 and k < 40: i0 -= 1; k += 1
        k = 0
        while i1 + 1 < len(R) and R[i1 + 1] > thr * 0.5 and k < 40: i1 += 1; k += 1
        return i0 / 50 - 0.07, (i1 + 1) / 50 + 0.14
    clips, anchors, t, prev_old_end = [], [(0.0, 0.0)], 0.0, 0.0
    for tk in TAKES:
        if tk == 'CLIP':
            st = t + max(0.4, CLIP[0] - prev_old_end); anchors += [(st, CLIP[0]), (st + CLIP[1] - CLIP[0], CLIP[1])]
            t = st + CLIP[1] - CLIP[0]; prev_old_end = CLIP[1]; continue
        a, b, subs = tk; s, e = trim(q(a), q(b))
        if e > q(b) + 0.15 or s < q(a) - 0.08: print(f'  uzatıldı: {src} {a}-{b} -> {s:.2f}-{e:.2f}')
        old0 = subs[0][1]
        st = old0 if not clips and len(anchors) == 1 else t + max(0.35, old0 - prev_old_end)
        anchors.append((st, old0))
        for src_t, old in subs[1:]: anchors.append((st + (src_t - s), old))
        clips.append((s, e, st)); t = st + (e - s)
        # bu cümlenin bittiği eski zaman: son çapa + kalan süre (eski hızda)
        prev_old_end = subs[-1][1] + (e - subs[-1][0])
    END = max(t + 1.0, anchors[-1][0] + max(0.5, OLD_END - anchors[-1][1]))
    anchors.append((END, OLD_END))
    nw = [x for x, _ in anchors]; od = [y for _, y in anchors]
    assert all(np.diff(nw) > 0) and all(np.diff(od) > 0), (part, anchors)
    v = np.zeros(int(END * SR) + SR)
    for s, e, st in clips:
        x = X[int(s * SR):int(e * SR)].copy(); f = int(0.012 * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3)
        i = int(st * SR); v[i:i + len(x)] += x
    v = v[:int(END * SR)]
    raw = os.path.join(B, f'voice_{part}_raw.wav')
    w = wave.open(raw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', CH + ',apad', '-t', str(END), '-ar', str(SR), '-ac', '1', os.path.join(B, f'voice_{part}.wav')], check=True)
    OUT[part] = {'anchors': anchors, 'END': END}
    print(part, 'yeni süre', round(END, 2), 'eski', OLD_END)
    for (s, e, st) in clips: print(f'  {st:7.2f} +{e - s:4.2f}  [{s:6.2f}]')
json.dump(OUT, open(os.path.join(B, 'zaman2.json'), 'w'), indent=0)
