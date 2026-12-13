# Çin Odası v2 kurgusu (13 Ara, Ömer'in önizleme notlarıyla): takılmalar temiz alınmış hâlleriyle değişti,
# C32 (abone ol) ve C55 (haftaya görüşürüz) çıktı, cümle sonlarına nefes payı eklendi. Orijinallere dokunmaz.
# Kullanım: python3 ses_kurgu2.py <orijinal_klasör> <transkript_klasör> <çıkış_klasör>
# Parça: (dosya, t0, t1[, bayrak]) saniye, ya da (dosya, seg_a, seg_b) küçük transkript segment aralığı.
# Bayrak 'x' içinde 's' = başı tam kes, 'e' = sonu tam kes: incelt yok, ±0.12 sn içindeki en sessiz kareye oturur.
import json, os, subprocess, sys, numpy as np, wave
ORJ, TR, OUT = sys.argv[1:4]
DOS = {k: f'Yeni Kayit {k}.m4a' for k in ('486', '487', '488', '489')}
SR = 48000; FR = int(.01 * SR)
SIK_ESIK = 0.9; SIK_HEDEF = 0.7      # parça içi: 0.9 sn'den uzun sessizlik 0.7 sn'ye iner (eskisi 0.7 -> 0.45)
CUMLE_ARA = 0.65                     # cümle sonundan sonraki boşluk en az bu kadar (nefes)
PARCA_ARA = 0.45; BLOK_ARA = 1.0

SEC = {
 'C01': [('486', 16.75, 21.65)], 'C02': [('486', 23.59, 34.73)], 'C03': [('486', 35.8, 43.48)], 'C04': [('486', 44.84, 54.6)],
 'C05y': [('486', 70.4, 75.8), ('486', 87.9, 93.7)],                    # akıcı "Bundan tam 46 yıl önce" alımı
 'C06': [('486', 102.36, 104.08)],
 'C20': [('486', 123.41, 131.95)], 'C21': [('486', 165.61, 178.49)],
 'C22': [('486', 179.76, 185.71), ('486', 186.53, 189.69), ('486', 191.3, 195.85, 's')],   # "soruyu anlıyorsun" yok
 'C23': [('486', 219.84, 232.34)], 'C24': [('486', 233.03, 236.4)], 'C28': [('486', 251.97, 263.25)], 'C29': [('486', 273.03, 281.5)],
 'C08y': [('486', 359.64, 368.1), ('486', 395.95, 406.92), ('486', 421.42, 429.6, 's')],
 'C16y': [('486', 455.32, 476.85)], 'C30y': [('486', 494.45, 506.56)], 'C31': [('486', 507.27, 516.42)],
 'C33': [('486', 555.9, 560.4, 's'), ('486', 573.26, 585.75)],          # takılmasız "Searle bu fikrini 1980'de"
 'C34': [('486', 586.94, 590.2), ('486', 598.95, 610.04)],
 'C35': [('486', 616.22, 627.59)], 'C36': [('486', 631.88, 643.57)], 'C37': [('486', 661.73, 677.0)],
 'C38': [('486', 677.89, 685.84), ('486', 735.76, 749.06)],
 'C39': [('486', 759.7, 766.44, 's')],                                   # takılmasız "Bu itiraz bugün çok önemli"
 'C40': [('486', 774.41, 782.03), ('486', 799.2, 808.0, 's')],           # takılmasız "Adam bu sayıların…"
 'C41': [('486', 837.9, 847.74), ('486', 854.06, 857.07)],
 'C42': [('486', 877.6, 879.0), ('486', 880.3, 882.8), ('486', 893.7, 896.3), ('486', 899.9, 902.4, 's'), ('486', 903.6, 909.2)],
 'C43': [('486', 909.48, 912.6), ('486', 913.4, 915.2, 'e'), ('486', 920.74, 923.6, 's')],   # "Bilgisayarda bir yağmur fırtınasını | taklit edebilirsin"
 'C44': [('486', 926.38, 932.13)],
 'C12y': [('486', 948.73, 951.41), ('486', 989.0, 995.19), ('486', 1001.95, 1009.0)],
 'C13': [('486', 1009.73, 1024.62, 's')], 'C14': [('486', 1050.89, 1060.43)],
 'C45': [('486', 1102.97, 1110.72), ('486', 1116.04, 1124.64)],
 'C46': [('486', 1133.49, 1141.32), ('486', 1150.49, 1154.85)],
 'C47': [('486', 1178.51, 1181.06), ('486', 1184.54, 1188.19)],
 'C48': [('486', 1324.62, 1338.8)],
 'C49': [('486', 1339.8, 1349.8)],                                       # ilk akıcı alım ("Asıl rahatsız edici soru şu…")
 'C50': [('486', 1378.9, 1380.3), ('486', 1387.6, 1397.3, 's')],         # öksürüksüz
 'C51': [('486', 1406.71, 1414.38), ('486', 1425.05, 1430.3)],
 'C52': [('486', 1467.2, 1482.3)],                                       # kayıt değişmeden önceki alım (boğuk değil)
 'C53': [('486', 1636.69, 1646.88)],
 'C54-gorus': [('488', 24.6, 35.4), ('487', 29.15, 32.9, 's'), ('487', 50.0, 55.31)],
 'C54': [('489', 38.21, 44.68)],
}

def yukle(k):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(ORJ, DOS[k]), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768
A = {k: yukle(k) for k in sorted({p[0] for v in SEC.values() for p in v})}
T = {k: json.load(open(os.path.join(TR, f'k{k}.m4a.json'))) for k in A}
W = {k: [w for s in T[k] for w in s['w']] for k in A}
DB = {}; THR = {}
for k, x in A.items():
    n = len(x) // FR; db = 20 * np.log10(np.sqrt((x[:n * FR].reshape(n, FR) ** 2).mean(1)) + 1e-9); DB[k] = db
    floor = np.percentile(db, 10); THR[k] = max(floor + 14, np.percentile(db, 60) - 22)

def tam(k, t):
    i0 = int((t - 0.12) * 100); i1 = int((t + 0.12) * 100)
    return (i0 + int(np.argmin(DB[k][i0:i1]))) / 100 + 0.005

def incelt(k, t0, t1):
    db = DB[k]; sp = db > THR[k]
    prev = max([w[1] for w in W[k] if w[1] <= t0 - 0.05] + [t0 - 0.6]); nxt = min([w[0] for w in W[k] if w[0] >= t1 + 0.05] + [t1 + 0.6])
    lo = int(max(prev, t0 - 0.35) * 100); hi = int(min(nxt, t1 + 0.45) * 100)
    i = int(t0 * 100); j = i
    while j > lo and sp[j - 1]: j -= 1
    if not sp[i]:
        j = i
        while j < i + 60 and not sp[j]: j += 1
    s = j / 100 - 0.07
    e_i = int(t1 * 100)
    while e_i < hi and sp[e_i]: e_i += 1
    e = e_i / 100 + 0.16
    return max(s, prev + 0.02), min(e, nxt - 0.02)

def sikistir(k, s, e):
    sp = DB[k][int(s * 100):int(e * 100)] > THR[k]
    out = []; cur = s; i = 0; n = len(sp); y = SIK_HEDEF / 2
    while i < n:
        if not sp[i]:
            j = i
            while j < n and not sp[j]: j += 1
            if j - i > SIK_ESIK * 100 and i > 0 and j < n:
                out.append((cur, s + i / 100 + y)); cur = s + j / 100 - y
            i = j
        else: i += 1
    out.append((cur, e)); return out

def fade(y, ms=12):
    m = int(SR * ms / 1000); y = y.copy()
    if len(y) > 2 * m: y[:m] *= np.linspace(0, 1, m); y[-m:] *= np.linspace(1, 0, m)
    return y

def nefes(k, u0, u1):
    """Alt parçayı cümle sonlarından böler: [(o0, o1, sonra_eklenecek_sessizlik)]"""
    noktalar = []
    ws = [w for w in W[k] if w[0] >= u0 and w[1] <= u1]
    for a, b in zip(ws, ws[1:]):
        if a[2].strip()[-1:] in '.?!' and b[0] - a[1] < CUMLE_ARA:
            i0 = int(a[1] * 100); i1 = max(i0 + 1, int(b[0] * 100))
            m = (i0 + int(np.argmin(DB[k][i0:i1]))) / 100 + 0.005
            noktalar.append((m, CUMLE_ARA - (b[0] - a[1])))
    out = []; cur = u0
    for m, ek in noktalar:
        out.append((cur, m, ek)); cur = m
    out.append((cur, u1, 0.0)); return out

parcalar = []; meta = {}; t = 0.6
for bid, ps in SEC.items():
    a = t; segs = []
    for pi, p in enumerate(ps):
        k = p[0]; fl = p[3] if len(p) > 3 else ''
        if isinstance(p[1], int): t0, t1 = T[k][p[1]]['w'][0][0], T[k][p[2]]['w'][-1][1]
        else: t0, t1 = p[1], p[2]
        s, e = incelt(k, t0, t1)
        if 's' in fl: s = tam(k, t0)
        if 'e' in fl: e = tam(k, t1)
        if pi: t += PARCA_ARA
        for (u0, u1) in sikistir(k, s, e):
            for (o0, o1, ek) in nefes(k, u0, u1):
                parcalar.append((t, fade(A[k][int(o0 * SR):int(o1 * SR)], 6)))
                segs.append([k, round(o0, 3), round(o1, 3), round(t, 3)]); t += (o1 - o0) + ek
    meta[bid] = dict(a=round(a, 3), b=round(t, 3), parcalar=segs); t += BLOK_ARA
N = int((t + 0.5) * SR); x = np.zeros(N)
for (t0, y) in parcalar: i = int(t0 * SR); x[i:i + len(y)] += y
os.makedirs(OUT, exist_ok=True)
with wave.open(os.path.join(OUT, 'kurgu-ses.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).clip(-32768, 32767).astype(np.int16).tobytes())
json.dump(meta, open(os.path.join(OUT, 'kurgu.json'), 'w'), ensure_ascii=False, indent=1)
print('toplam ses', round(t, 1), 'sn', len(meta), 'blok')
for b, m in meta.items(): print(b, m['a'], m['b'], round(m['b'] - m['a'], 1))
