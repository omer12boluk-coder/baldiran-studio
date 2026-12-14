# Çin Odası Short: uzun videonun temizlenmiş sesinden (v8) parçaları keser, araları Ömer'in oda sesiyle doldurur.
# Kesim noktaları enerjiye göre seçildi (20 ms pencere, oda sesi ~-60 dB); önde ~100 ms, arkada ~150 ms pay.
#   python3 ses_kes.py  ->  OUT/kisa-ses.wav + OUT/kurgu.json
import json, subprocess, numpy as np
SR = 48000
SRC = '/mnt/project-files/baldiran/cin-odasi/ses/kurgu5/kurgu-ses-islenmis-v8.wav'
KEL = '/mnt/project-files/baldiran/cin-odasi/ses/kurgu5/kurgu-words-duz.json'
OUT = '/mnt/project-files/baldiran/cin-odasi-short/ses'
ODA = (509.25, 511.55)        # konuşmasız oda sesi (C14'teki duraklama)
# (id, kaynak başı, kaynak sonu, sonrasındaki boşluk sn, metin)
PARCA = [
    ('P1', 6.80, 17.10, 0.75, 'Gece saat iki. Uyuyamıyorsun. Telefonu alıp derdini yazıyorsun. Cevap hemen geliyor: “Seni çok iyi anlıyorum.”'),
    ('P2', 462.905, 486.92, 0.70, "Bu cümle aslında çok eski bir numara. 1960'larda Joseph Weizenbaum diye biri ELİZA adında basit bir program yazdı. ELİZA aslında hiçbir şey anlamıyordu. Sadece senin cümleni alıp soruya çeviriyordu. Örneğin sen “Annemle kavga ettim” yazıyorsun, ELİZA soruyor: “Bana biraz ailenden bahseder misin?”"),
    ('P3', 487.90, 503.00, 1.00, "Weizenbaum'un sekreteri bu programın nasıl yazıldığını görmüştü. Aslında hiçbir şey anlamadığını o da biliyordu. Ama bir gün Weizenbaum'a dönüp şunu dedi: “Biraz odadan çıkar mısın? ELİZA ile yalnız konuşmak istiyorum.”"),
    ('P4a', 504.40, 509.20, 0.90, 'Yani makinenin anlamadığını bilsek bile anlaşıldığımızı hissediyoruz.'),
    ('P4b', 511.895, 515.84, 1.60, 'O gece ikide “Beni anlıyor” demen bu yüzden bir kanıt değil.'),
]
BAS = 0.30; XF = 0.04
# P2 ve P4b'nin hemen önünde nefes / mırıltı var (462.72-462.90, 511.80-511.89); kesim onlardan sonra,
# ses 15-35 ms sonra başladığı için giriş geçişi kısa tutuluyor ki ilk hece yumuşamasın.
GIRIS = {'P2': 0.012, 'P4b': 0.02}

def oku(f):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, np.float32).copy()
x = oku(SRC)
oda = x[int(ODA[0] * SR):int(ODA[1] * SR)]
def oda_sesi(n, seed):
    """n örneklik oda sesi; kaynak kısaysa çapraz geçişle döngüler."""
    r = np.random.default_rng(seed); out = np.zeros(0, np.float32); xf = int(.05 * SR)
    while len(out) < n + xf:
        a = r.integers(0, len(oda) - int(.6 * SR)); s = oda[a:a + int(.6 * SR)].copy()
        if len(out): 
            w = np.linspace(0, 1, xf, dtype=np.float32); out[-xf:] = out[-xf:] * (1 - w) + s[:xf] * w; out = np.concatenate([out, s[xf:]])
        else: out = s
    return out[:n]
def birles(a, b, xf=XF):
    n = int(xf * SR); w = np.sin(np.linspace(0, np.pi / 2, n, dtype=np.float32)) ** 2
    return np.concatenate([a[:-n], a[-n:] * (1 - w) + b[:n] * w, b[n:]])

y = oda_sesi(int(BAS * SR) + int(XF * SR), 1); t = BAS; K = []
W = json.load(open(KEL))
for i, (pid, a, b, ara, metin) in enumerate(PARCA):
    p = x[int(a * SR):int(b * SR)]
    xf = GIRIS.get(pid, XF)
    d0 = len(y) / SR - xf; y = birles(y, p, xf); t = len(y) / SR
    kel = [[round(w[0] - a + d0, 3), round(w[1] - a + d0, 3), w[2]] for w in W if a - .05 <= w[0] < b]
    K.append({'id': pid, 'kaynak': [a, b], 'bas': round(d0, 3), 'son': round(d0 + b - a, 3), 'metin': metin, 'kelimeler': kel})
    y = birles(y, oda_sesi(int(ara * SR) + 2 * int(XF * SR), 10 + i)); t = len(y) / SR - XF
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', OUT + '/kisa-ses.wav'],
               input=y.astype(np.float32).tobytes(), check=True)
json.dump({'toplam': round(t, 3), 'parcalar': K}, open(OUT + '/kurgu.json', 'w'), ensure_ascii=False, indent=1)
print('toplam', round(t, 2), [(k['id'], k['bas'], k['son']) for k in K])
