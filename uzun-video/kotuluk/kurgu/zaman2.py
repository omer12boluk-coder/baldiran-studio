# Ömer'in Kayıt 2 (ses/y668, Sadizm; 19 Ara yeniden okuma, eskisi y597) ve Kayıt 3 (ses/y600, Empati) kayıtları, 19 Aralık.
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
    # 19 Ara: Ömer'in yeni okuması ses/y668 (eski y597). Çapalar eski kelimelerle eşleştirildi.
    # ('y758', 6.85, 7.65, [(7.05, 0.3)]),  # Örneğin (19 Ara: köprü yeniden okundu, y757 2. okuma), (19 Ara: 'Ama bilmek de...' artık K2'nin başındaki köprü sahnesinde, KOPRU)  [20 Ara: Ömer 'Örneğin'i çıkardı]
    (8.40, 10.3, [(8.45, 0.3)]),  # (ama) bilmek de tek başına yetmiyor (20 Ara: köprüsüz ilk hâl; Ömer 'Ama'yı da çıkardı, eskisi 7.0)
    (21.2, 24.9, [(21.5, 2.8)]),  # bir kurt kuzuyu parçalarken ne yaptığını bilir
    (14.6, 17.2, [(15.04, 6.1)]),  # yine de kimse ona kötü demez
    (17.3, 20.3, [(17.68, 8.3)]),  # kurt açtır hepsi bu kadar (2. okumada 'Kurt' bir önceki cümleye yapışık)
    (127.2, 131.3, [(127.52, 10.4), (128.96, 12.8)]),  # bizi asıl ürperten acıyı amaç edinen biri
    (131.4, 133.1, [(131.84, 15.6)]),  # kazıklı boy vada
    (133.3, 136.3, [(133.62, 16.6), (134.78, 17.2)]),  # eflakın hükümdarı üçüncü vlat düşmanlarını
    (136.4, 140.6, [(137.38, 19.0), (138.52, 19.8)]),  # kazığa oturttuğu için bu atla anılıyor
    (151.3, 159.8, [(151.98, 25.0), (152.9, 26.5), (156.82, 29.5)]),  # 1462de fatih sultan mehmet in ordusu eflaka girdiğinde rivayete göre karşısında kazıklardan bir orman buldu
    (160.1, 161.7, [(160.32, 32.4)]),  # binlerce ceset
    (172.6, 177.8, [(172.5, 34.2)]),  # dönemin alman broşürleri onu kazıkların arasında yemek yerken çizdi
    (178.4, 182.3, [(178.72, 41.2)]),  # bu hikayelerin bir kısmı düşmanlarının propagandasıydı
    (182.35, 185.4, [(182.52, 45.6)]),  # ama efsane neden bu kadar tuttu
    (185.6, 192.4, [(186.1, 49.3), (188.18, 51.0), (191.0, 52.0)]),  # çünkü hepimizin korktuğu şeyi anlatıyor başkasının acısını izlemekten zevk alan birini
    (199.4, 203.0, [(199.68, 54.9)]),  # karaşovalyede alfred joker için şöyle der
    'CLIP',
    (211.3, 214.4, [(211.55, 62.8), (212.9, 64.0)]),  # para istemiyor, güç istemiyor (son, eksiksiz okuma; 207'deki 'istemiyo' diye bitiyordu)
    (215.4, 217.2, [(215.62, 65.2)]),  # yalnızca kaos
    (225.6, 237.2, [(226.18, 68.3), (227.98, 69.8), (229.72, 71.0), (232.64, 73.6), (234.98, 76.0), (236.24, 77.0)]),  # sadizm diyoruz başkasının acısını bile bile ve keyifle istemek kötülüğün en tanıdık yüzü bu ve sandığımız kadar da nadir değil
    (275.2, 281.0, [(275.3, 79.6)]),  # 2013de kanadalı psikologlar gönüllülere laboratuarda dört iş önerdi
    (281.2, 292.0, [(281.78, 84.1), (283.88, 85.6), (285.68, 87.0), (288.56, 89.7)]),  # buzlu suya el sokmak tuvalet temizlemek bir böcek ilaçlayıcısına yardım etmek ya da canlı böcekleri küçük bir öğütme makinesini atmak
    (294.0, 299.1, [(293.92, 92.6)]),  # böcekler aslında hiç zarar görmedi ama gönüllüler bunu bilmiyordu
    (334.8, 338.4, [(334.92, 96.5)]),  # yaklaşık dörtte biri böcekleri öğütmeyi seçti
    (338.5, 341.4, [(338.88, 100.0)]),  # bir kısmı da bundan keyif aldığını söyledi
    (371.0, 375.2, [(372.04, 103.3), (373.24, 104.0)]),  # araştırmacılar buna gündelik sadizm dedi
    (375.3, 379.5, [(375.68, 106.4)]),  # serikatillerde değil sıradan insanlarda
    (379.6, 381.9, [(379.68, 111.3)]),  # ama tek yüzü bu mu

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
    (147.0, 149.8, [(147.30, 84.3)]),               # Yani empatisi olmayanlar kötülük yapabiliyor. (ilk, detone 'yani' 145.2 atıldı)
    (149.9, 152.6, [(150.10, 87.8)]),               # Ama empatisi olanlar da.
]
PARTS = {'k2': ('y668', K2, 114.0), 'k3': ('y600', K3, 92.0)}
CLIP = (57.6, 62.6)
TAIL = {}
# 19 Ara: K1'den K2'ye köprü (Ömer'in kaydı y728): 'Demek ki kötülük için bilerek yapmak gerekiyor. Ama bilmek de tek başına yetmiyor.'
# K2'nin başına kendi sahnesiyle (k2.py kopru_frame) eklenir; K2'nin eski zamanlaması KOPRU saniye kayar.
KOPRU_SRC = ('y728', 1.55, 7.6); KOPRU_ON, KOPRU_SON = 2.4, 0.5; KOPRU_DB = -0.7; KOPRU_SES = True; KOPRU_KULLAN = False   # 20 Ara: köprü denemeleri (y728..y758) tutmadı; köprüsüz ilk hâl
#  # 20 Ara: yazılı (sessiz) denendi; Ömer y730, sonra y728'i bu düzenle istedi
#  # köprü zincirden sonra KOPRU_DB kadar ayarlanır (deprem sonuyla aynı seviye; loudnorm dinamik olduğu için önce değil)   # 20 Ara: son deneme y735 (deprem tarafına eşitli)
_S = {}
SONEQ = {'y758': 'equalizer=f=6000:t=q:w=0.8:g=-4.5,equalizer=f=3000:t=q:w=1:g=1',   # eşitlemeden sonra zincirin ardında kalan fark (ölçülerek)
         'y735': 'equalizer=f=1400:t=q:w=1:g=2,equalizer=f=3000:t=q:w=1:g=-2,equalizer=f=6000:t=q:w=0.8:g=-3.5',
         'y722': 'equalizer=f=3000:t=q:w=1:g=-1.5,equalizer=f=6000:t=q:w=0.8:g=2.5',
         'y728': 'equalizer=f=90:t=q:w=1:g=0.8,equalizer=f=180:t=q:w=1:g=-2,equalizer=f=1400:t=q:w=1:g=1,equalizer=f=6000:t=q:w=0.8:g=2.5,highshelf=f=10000:g=-2,rubberband=pitch=1.065:formant=preserved:pitchq=quality',   # 20 Ara: perde kurta eşit (143 -> 150 Hz)
         'y730': 'equalizer=f=90:t=q:w=1:g=3,equalizer=f=1400:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1:g=-1.5,equalizer=f=6000:t=q:w=0.8:g=2'}
EQ758 = 'equalizer=f=350:t=q:w=1.0:g=-8,equalizer=f=750:t=q:w=1.0:g=6,equalizer=f=1500:t=q:w=1.0:g=-3,equalizer=f=3000:t=q:w=1.0:g=-7,equalizer=f=6000:t=q:w=0.7:g=1.5'
def SRCX(n):
    if n not in _S:
        x = load(os.path.join(SES, n + '.m4a'))
        if n in ('y758', 'y730', 'y728', 'y722', 'y735'):   # 20 Ara (son): köprü KURT cümlelerine eşitlenir; depremle köprü arasına boşluk (yeni bölüm), köprü kurda akar (Ömer)
            from eslestir import esle; y = load(os.path.join(SES, 'y668.m4a'))
            x = esle(x, [y[int(a * SR):int(b * SR)] for a, b in ((14.6, 24.9), (127.2, 131.3))])
            x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', SONEQ[n], '-f', 'f32le', '-'],
                              input=x.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).astype(float)   # zincirden sonra tiz fazla kalıyordu
        r = rms(x); _S[n] = (x, r, np.percentile(r, 15))
    return _S[n]   # 'güç istemiyor' sonu sessizliğe sert düşüyordu: oda sesiyle yumuşak bitir (zamanlama kaymaz)
from ses_zinciri import CH  # ortak zincir (19 Ara: daha az bas, daha kısık)
HARD = {6.85}   # 'Örneğin' penceresi kelime bitince kapanır (arkasındaki nefes girmesin)
GAP = {('k2', 21.2): 0.3}   # 19 Ara: 'Örneğin'den sonra kurt cümlesi geç geliyordu (Ömer)
OUT = {}
for part, (src, TAKES, OLD_END) in PARTS.items():
    X0, R0, F0 = SRCX(src); X, R, FLOOR = X0, R0, F0
    def q(v):
        if not isinstance(v, tuple): return v
        _, a, b = v; r = R[int(a * 50):int(b * 50)]; return a + np.argmin(np.convolve(r, np.ones(6) / 6, 'same')) / 50
    def trim(a, b, hard=False):
        r = R[int(a * 50):int(b * 50)]; on = np.where(r > max(FLOOR * 5, 10 ** (-42 / 20)))[0]
        if not len(on): raise SystemExit(f'ses yok {src} {a}-{b}')
        thr = max(FLOOR * 5, 10 ** (-42 / 20)); i0 = int(a * 50) + on[0]; i1 = int(a * 50) + on[-1]
        # konuşma pencere kenarına dayanıyorsa sessizliğe kadar dışarı uzat (en çok 0,8 sn): kelime başı/sonu kesilmesin
        k = 0
        while i0 > 0 and R[i0 - 1] > thr * 0.5 and k < 40: i0 -= 1; k += 1
        k = 0
        while not hard and i1 + 1 < len(R) and R[i1 + 1] > thr * 0.5 and k < 40: i1 += 1; k += 1
        return i0 / 50 - 0.07, min((i1 + 1) / 50 + 0.14, b) if hard else (i1 + 1) / 50 + 0.14
    SKIP = 2.5 if (part == 'k2' and KOPRU_KULLAN) else 0.0   # 20 Ara: 'Örneğin' çıktı; K2 eski görüntünün 2,5. sn'sinden başlar, kurt köprüden hemen sonra gelir
    clips, anchors, t, prev_old_end = [], [(0.0, SKIP)], 0.0, 0.0
    for tk in TAKES:
        if tk == 'CLIP':
            st = t + max(0.4, CLIP[0] - prev_old_end); anchors += [(st, CLIP[0]), (st + CLIP[1] - CLIP[0], CLIP[1])]
            t = st + CLIP[1] - CLIP[0]; prev_old_end = CLIP[1]; continue
        if isinstance(tk[0], str): X, R, FLOOR = SRCX(tk[0]); tk = tk[1:]
        else: X, R, FLOOR = X0, R0, F0
        a, b, subs = tk; s, e = trim(q(a), q(b), hard=a in HARD)
        if e > q(b) + 0.15 or s < q(a) - 0.08: print(f'  uzatıldı: {src} {a}-{b} -> {s:.2f}-{e:.2f}')
        old0 = subs[0][1]
        st = old0 - SKIP if not clips and len(anchors) == 1 else t + GAP.get((part, a), max(0.35, old0 - prev_old_end))
        anchors.append((st, old0))
        for src_t, old in subs[1:]: anchors.append((st + (src_t - s), old))
        clips.append((s, e + TAIL.get(a, 0), st, int(0.3 * SR) if a in TAIL else 0, X)); t = st + (e - s)
        # bu cümlenin bittiği eski zaman: son çapa + kalan süre (eski hızda)
        prev_old_end = subs[-1][1] + (e - subs[-1][0])
    END = max(t + 1.0, anchors[-1][0] + max(0.5, OLD_END - anchors[-1][1]))
    anchors.append((END, OLD_END))
    nw = [x for x, _ in anchors]; od = [y for _, y in anchors]
    assert all(np.diff(nw) > 0) and all(np.diff(od) > 0), (part, anchors)
    v = np.zeros(int(END * SR) + SR)
    for s, e, st, fo, XX in clips:
        x = XX[int(s * SR):int(e * SR)].copy(); f = int(0.012 * SR); fo = fo or f * 3
        x[:f] *= np.linspace(0, 1, f); x[-fo:] *= np.linspace(1, 0, fo)
        i = int(st * SR); v[i:i + len(x)] += x
    v = v[:int(END * SR)]
    KOPRU = 0.0
    if part == 'k2' and KOPRU_KULLAN:   # köprü cümlesi başa
        X, R, FLOOR = SRCX(KOPRU_SRC[0]); ks, ke = trim(KOPRU_SRC[1], KOPRU_SRC[2]); kx = X[int(ks * SR):int(ke * SR)].copy()
        f = int(0.012 * SR); kx[:f] *= np.linspace(0, 1, f); kx[-f * 3:] *= np.linspace(1, 0, f * 3)
        KOPRU = round((KOPRU_ON + len(kx) / SR + KOPRU_SON) * 24) / 24
        pre = np.zeros(int(KOPRU * SR)); i = int(KOPRU_ON * SR); pre[i:i + len(kx)] += kx * (1 if KOPRU_SES else 0)
        v = np.concatenate([pre, v]); print('köprü', round(KOPRU, 2), 'kaynak', round(ks, 2), round(ke, 2))
    raw = os.path.join(B, f'voice_{part}_raw.wav')
    w = wave.open(raw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', CH + (f",volume={KOPRU_DB}dB:enable='lt(t,{KOPRU})'" if KOPRU else '') + ',apad', '-t', str(END + KOPRU), '-ar', str(SR), '-ac', '1', os.path.join(B, f'voice_{part}.wav')], check=True)
    OUT[part] = {'anchors': anchors, 'END': END, 'KOPRU': KOPRU, 'KOPRU_ON': KOPRU_ON if KOPRU else 0.0}
    print(part, 'yeni süre', round(END, 2), 'eski', OLD_END)
    for (s, e, st, _, _x) in clips: print(f'  {st:7.2f} +{e - s:4.2f}  [{s:6.2f}]')
json.dump(OUT, open(os.path.join(B, 'zaman2.json'), 'w'), indent=0)
