"""Ömer'in ham kaydından (voice/ses-v1-orijinal.m4a) temiz anlatım çıkarır.
Her blok için seçilen alımlar (ham kayıtta saniye) birleştirilir:
  - kesim noktaları en yakın sessiz ana oturtulur (kelime yarısından kesmez),
  - cümle içindeki uzun duraksamalar kısaltılır,
  - nefesler ve boşluklar oda sesine indirilir (sıfır sessizlik yok),
  - cin blokları (CIN) 'koro' efektiyle ayrı dosyaya işlenir.
Çıktı: voice/ses-<sürüm>-kurgu.wav + voice/kurgu_bloklar_<sürüm>.json (blok -> kurgu dosyasında a,b).
Ham kayıt değiştirilmez.
Kullanım: python3 ses_kurgu.py <v1|v2> <kelimeler.json (faster-whisper, ham kayıt)>"""
import json, os, subprocess, sys, numpy as np

KOK = os.path.dirname(os.path.abspath(__file__))
SR = 48000; HOP = 240                      # 5 ms zarf

# blok -> [(ilk kelimenin başı, son kelimenin başı[, bayrak]), ...]  (ham kayıt saniyeleri, faster-whisper kelime zamanları)
# bayrak: 'a' = başlangıç tam bu saniye (oturtma yok), 'b' = bitiş tam bu saniye (ikinci sayı bitiş anıdır)
SECIM_V1 = {
    'O01': [(6.74, 8.38)],
    'O02': [(14.72, 20.00)],
    'O03': [(20.86, 28.14)],
    'O04': [(28.38, 31.76)],
    'O05': [(32.78, 34.22), (43.08, 47.70)],
    'O06': [(48.94, 52.32), (53.20, 60.18)],
    'O07': [(62.74, 65.14)],
    'O08': [(70.04, 75.48)],
    'O09': [(80.04, 84.60)],
    'O10': [(85.40, 91.08)],
    'O11': [(96.62, 98.34), (99.48, 104.12), (106.92, 109.70), (110.64, 114.16)],
    'O12': [(142.72, 150.82)],
    'O13': [(151.84, 155.00)],
    'O13c': [(176.26, 180.34)],
    'O14': [(181.92, 185.18)],
    'O15': [(186.28, 194.50), (203.08, 205.60), (206.38, 208.50)],
    'O16': [(209.64, 211.54)],
    'O16c': [(212.52, 215.06)],
    'O17': [(216.04, 222.28)],
    'O18': [(224.80, 226.64), (228.14, 231.44)],
    'O19': [(237.04, 244.70)],
    'O20': [(245.64, 249.86)],
    'O21': [(250.80, 251.85, 'ab'), (252.45, 257.62, 'a')],      # 'tam tam' tekrarı çıkarıldı
    'O22': [(292.78, 302.26)],
    'O23': [(335.62, 342.86), (343.64, 349.06)],
    'O24': [(350.10, 354.70), (357.76, 361.50)],
    'O25': [(366.94, 369.12), (370.18, 371.86)],
    'O26': [(391.64, 394.80), (397.42, 403.32)],
    'O27': [(404.58, 408.86)],
    'O28': [(420.68, 428.02)],
    'O29': [(428.96, 435.38)],
    'O30': [(436.78, 447.34)],
    'O31': [(448.62, 451.40)],
    'O32': [(453.06, 456.22)],
    'O33': [(468.08, 469.72), (470.88, 473.40)],
    'O34': [(498.28, 504.60)],
    'O35': [(505.72, 514.44)],
    'O36': [(515.54, 518.68), (532.70, 537.38)],
    'O37': [(538.34, 540.36), (544.10, 549.80, 'a')],             # 'seni kimse zorlamıyorsa' iki kez okunmuş: ikincisi
    'O38': [(551.28, 558.58)],
    'O39': [(565.34, 572.86)],
    'O40': [(596.66, 601.98), (608.00, 611.92)],
    'O41': [(618.86, 624.46)],
    'O42': [(624.84, 627.32), (632.72, 637.94)],
    'O43': [(649.12, 658.58)],
    'O44': [(669.60, 676.80, 'a')],                                # yarım kalan ilk deneme atıldı
    'O45': [(680.95, 687.00, 'a')],                                # yanlış başlangıç atıldı
    'O46': [(732.10, 740.22)],
    'O47': [(740.98, 745.44)],
    'O47c': [(749.22, 750.50)],
}
# 2. kayıt (16 Aralık, Ömer'e daha iyi geldi). Whisper bazı yerleri atladı: oralar 'ab' ile ses adalarından elle verildi.
SECIM_V2 = {
    'O01': [(3.48, 5.72)],
    'O02': [(6.98, 14.16)],
    'O03': [(32.20, 41.56)],
    'O04': [(55.24, 60.58)],
    'O05': [(62.34, 70.72)],
    'O06': [(72.18, 80.62), (99.78, 103.88)],
    'O07': [(112.00, 115.50)],
    'O08': [(125.92, 132.78, 'a')],                               # önceki 'Bu sorunun…' yeniden başlamaları atıldı
    'O09': [(137.78, 143.38)],
    'O10': [(153.96, 160.22)],
    'O11': [(200.50, 201.75, 'ab'), (214.45, 218.98, 'ab'), (219.65, 222.60, 'ab')],
    'O12': [(223.52, 233.16)],
    'O13': [(234.84, 237.90)],
    'O13c': [(239.12, 244.44)],
    'O14': [(245.98, 249.78)],
    'O15': [(251.56, 266.20)],
    'O16': [(267.82, 269.86)],
    'O16c': [(271.06, 274.14)],
    'O17': [(284.04, 289.84)],
    'O18': [(291.86, 300.48)],
    'O19': [(317.38, 320.62), (329.66, 333.40)],
    'O20': [(334.78, 338.94)],
    'O21': [(340.46, 347.00)],
    'O22': [(392.26, 404.52)],
    'O23': [(405.50, 420.86)],
    'O24': [(446.44, 455.10)],
    'O25': [(490.06, 495.24)],
    'O26': [(526.00, 536.66)],
    'O27': [(567.82, 572.38)],
    'O28': [(619.28, 627.16, 'a')],   # 618.3'teki yarım 'Ama bu bi…' denemesi dışarıda
    'O29': [(628.38, 635.96)],
    'O30': [(642.08, 651.46)],
    'O31': [(655.45, 658.78, 'ab')],
    'O32': [(690.10, 693.14)],
    'O33': [(694.16, 699.90)],
    'O34': [(750.86, 758.72)],
    'O35': [(766.76, 775.84)],
    'O36': [(790.54, 799.96)],
    'O37': [(827.60, 837.78)],
    'O38': [(838.52, 846.88)],
    'O39': [(848.70, 856.48)],
    'O40': [(869.40, 872.90, 'ab'), (873.60, 879.16, 'a')],
    'O41': [(884.52, 890.00)],
    'O42': [(892.94, 902.66)],
    'O43': [(905.10, 916.84, 'a')],
    'O44': [(918.72, 925.74)],
    'O45': [(927.45, 933.14, 'a')],
    'O46': [(943.32, 950.36)],
    'O47': [(951.76, 956.28)],
    'O47c': [(957.30, 958.58)],
    'SON': [(959.90, 964.26)],
}
SURUM = {'v1': ('ses-v1-orijinal.m4a', SECIM_V1), 'v2': ('ses-v2-orijinal.m4a', SECIM_V2)}
CIN = {'O13c', 'O16c', 'O47c'}
# Cin sesi. Ömer koroyu beğenmedi (16 Ara); seçenekler (süre hepsinde aynı, değişince yalnız ses yenilenir):
CIN_FILTRE = {
    'koro': 'asplit=3[a][b][c];[b]rubberband=pitch=0.5:formant=preserved,volume=0.45[b2];[c]rubberband=pitch=2.0:formant=preserved,volume=0.18[c2];'
            '[a][b2][c2]amix=inputs=3:normalize=0,aecho=0.8:0.6:60|120|240|400:0.3|0.25|0.18|0.1,highpass=f=70,volume=1.2',
    'dogal': 'highpass=f=80',
    'hafif': 'highpass=f=80,equalizer=f=160:t=q:w=1:g=2,aecho=0.85:0.55:55|110|170:0.22|0.14|0.08',
    'derin': 'highpass=f=70,rubberband=pitch=0.89:formant=preserved,equalizer=f=140:t=q:w=1:g=2,aecho=0.85:0.6:70|140|260|400:0.25|0.18|0.12|0.06',
}
KORO = CIN_FILTRE[os.environ.get('CIN_SES', 'hafif')]
PARCA_ARA = 0.25       # aynı blokta iki alım arası
BLOK_ARA = 1.0         # kurgu dosyasında bloklar arası (plan zaten kendi boşluğunu koyar)
UZUN = 0.55; KISA = 0.32   # cümle içi bundan uzun duraksama bu kadara iner (Ömer: tempo düşük)


def oku(f, extra=()):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *extra, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


def main():
    sv = sys.argv[1]; ham, SECIM = SURUM[sv]
    W = json.load(open(sys.argv[2]))
    x = oku(os.path.join(KOK, 'voice', ham), ('-af', 'highpass=f=75'))
    env = np.sqrt(np.convolve(x ** 2, np.ones(HOP * 4) / (HOP * 4), 'same')[::HOP] + 1e-12)
    edb = 20 * np.log10(env)
    konusma = np.percentile(edb, 90); taban = np.percentile(edb, 8)
    ESIK = max(taban + 8, konusma - 32)          # bunun altı: sessizlik / nefes
    print('seviye: konuşma %.1f dB, taban %.1f dB, eşik %.1f dB' % (konusma, taban, ESIK))

    def son_kelime(t):
        c = min(W, key=lambda w: abs(w[1] - t)); return c[2]

    def sus_kosulari(t0, t1, enaz):
        i0, i1 = max(0, int(t0 * SR / HOP)), int(t1 * SR / HOP); s_ = edb[i0:i1] < ESIK; r = []; i = 0
        while i < len(s_):
            if s_[i]:
                j = i
                while j < len(s_) and s_[j]: j += 1
                if (j - i) * HOP / SR >= enaz: r.append(((i0 + i) * HOP / SR, (i0 + j) * HOP / SR))
                i = j
            else: i += 1
        return r

    def bas_bul(a):
        """a'dan geriye: konuşmadan önceki son sessiz koşunun sonu (whisper başlangıçları kayık olabilir)."""
        r = sus_kosulari(a - 1.0, a + 0.05, 0.06)
        if not r: return a - 0.08
        s0, s1 = r[-1]; return max(s0, s1 - 0.06)

    def son_bul(e):
        r = sus_kosulari(e - 0.08, e + 0.9, 0.08)
        if not r: return e + 0.08
        s0, s1 = r[0]; return min(s1, s0 + 0.07)

    # oda sesi: en sessiz 1.5 sn
    k = int(1.5 * SR / HOP); cs = np.convolve(edb, np.ones(k) / k, 'valid'); j = int(np.argmin(cs[: len(cs) - 10]))
    oda = x[j * HOP: j * HOP + int(1.5 * SR)].copy()

    def oda_sesi(n):
        r = np.tile(oda, n // len(oda) + 2)[:n]; return r * 0.9

    def temizle(a, b):
        """a..b arası: uzun duraksamaları kısalt, sessiz yerleri oda sesine indir."""
        s = x[int(a * SR):int(b * SR)].copy()
        e = edb[int(a * SR / HOP):int(a * SR / HOP) + len(s) // HOP + 1]
        sus = e < ESIK
        # sessiz koşuları bul
        out = []; i = 0; n = len(sus)
        while i < n:
            j = i
            while j < n and sus[j] == sus[i]: j += 1
            out.append((sus[i], i * HOP, min(len(s), j * HOP))); i = j
        parca = []
        for sessiz, p0, p1 in out:
            d = (p1 - p0) / SR
            if sessiz and d > 0.12 and 0 < p0 and p1 < len(s):
                yeni = min(d, KISA) if d > UZUN else d
                m = int(yeni * SR); f = int(0.025 * SR)
                z = oda_sesi(m)
                # kenarları gerçek sesle yumuşak geçiş
                a_ = s[p0:p0 + f].copy(); b_ = s[p1 - f:p1].copy()
                if m > 2 * f:
                    z[:f] = a_ * np.linspace(1, 0, f) + z[:f] * np.linspace(0, 1, f)
                    z[-f:] = b_ * np.linspace(0, 1, f) + z[-f:] * np.linspace(1, 0, f)
                parca.append(z)
            else:
                parca.append(s[p0:p1])
        return np.concatenate(parca) if parca else s

    bloklar = {}; dosya = []; t = 0.0
    def ekle(seg):
        nonlocal t; dosya.append(seg.astype(np.float32)); t += len(seg) / SR

    ekle(oda_sesi(int(0.8 * SR)))
    for bid, parcalar in SECIM.items():
        seg_b = []; onceki_tam = False
        for p in parcalar:
            a, bw = p[0], p[1]; fl = p[2] if len(p) > 2 else ''
            a2 = a if 'a' in fl else bas_bul(a)
            b2 = bw if 'b' in fl else son_bul(son_kelime(bw))
            s = temizle(a2, b2); f = int(0.012 * SR)
            s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
            s = s + 0  # kopya
            if seg_b: seg_b.append(oda_sesi(int((0.10 if onceki_tam else PARCA_ARA) * SR)))
            onceki_tam = 'b' in fl
            # kenarlara oda sesi altlığı
            seg_b.append(s)
        s = np.concatenate(seg_b)
        if bid in CIN:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                                '-filter_complex', '[0]apad=pad_dur=1.0,' + KORO, '-ac', '1', '-f', 'f32le', '-'],
                               input=s.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
            s = np.frombuffer(r, np.float32).copy()
            pk = np.max(np.abs(s)); s = s / max(pk, 1e-6) * 0.7
        a0 = t; ekle(s); bloklar[bid] = dict(a=round(a0, 3), b=round(t, 3), cin=bid in CIN)
        ekle(oda_sesi(int(BLOK_ARA * SR)))

    y = np.concatenate(dosya)
    cik = os.path.join(KOK, 'voice', f'ses-{sv}-kurgu.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    '-af', 'loudnorm=I=-16:TP=-2:LRA=9', '-ar', str(SR), '-c:a', 'pcm_s24le', cik],
                   input=y.tobytes(), check=True)
    json.dump(bloklar, open(os.path.join(KOK, 'voice', f'kurgu_bloklar_{sv}.json'), 'w'), indent=1)
    print('kurgu', cik, round(len(y) / SR, 1), 'sn; konuşma', round(sum(v['b'] - v['a'] for v in bloklar.values()), 1), 'sn')


if __name__ == '__main__':
    main()
