# Çin Odası: Ömer'in kayıtlarından blok blok kurgu sesi çıkarır. Orijinallere dokunmaz.
# Kullanım: python3 ses_kurgu.py <orijinal_klasör> <transkript_klasör> <çıkış_klasör>
# Çıkış: kurgu-ses.wav (48k mono, bloklar arası 1 sn sessizlik), kurgu.json (blok -> a,b), kurgu-words.json
# Seçim (SEC): her blok bir ya da birkaç parça. Parça = (dosya, seg_a, seg_b) segment aralığı
# ya da (dosya, t0, t1) saniye. Uçlar enerjiyle inceltilir; parça içindeki 0.7 sn'den uzun
# sessizlikler 0.45 sn'ye kısaltılır; parçalar arasına 0.3 sn boşluk konur.
import json, os, subprocess, sys, numpy as np, wave
ORJ, TR, OUT = sys.argv[1:4]
DOS = {'486': 'Yeni Kayit 486.m4a', '487': 'Yeni Kayit 487.m4a', '488': 'Yeni Kayit 488.m4a', '489': 'Yeni Kayit 489.m4a'}
SR = 48000; FR = int(.01 * SR)

SEC = {
 'C01': [('486', 1, 2)], 'C02': [('486', 3, 6)], 'C03': [('486', 7, 8)], 'C04': [('486', 9, 12)],
 'C05y': [('486', 19, 22)], 'C06': [('486', 26, 26)],
 'C20': [('486', 33, 35)], 'C21': [('486', 48, 52)],
 'C22': [('486', 53, 54), ('486', 186.54, 189.40), ('486', 56, 56)],          # "soruyu anlıyorsun" çıkarıldı
 'C23': [('486', 66, 70)], 'C24': [('486', 71, 71)], 'C28': [('486', 75, 77)], 'C29': [('486', 80, 81)],
 'C08y': [('486', 96, 97), ('486', 107, 109), ('486', 112, 113)],
 'C16y': [('486', 119, 122)], 'C30y': [('486', 128, 130)], 'C31': [('486', 131, 132)], 'C32': [('486', 133, 134)],
 'C33': [('486', 137, 137), ('486', 139, 142)], 'C34': [('486', 143, 143), ('486', 146, 148)],
 'C35': [('486', 151, 154)], 'C36': [('486', 156, 159)], 'C37': [('486', 164, 167)],
 'C38': [('486', 168, 169), ('486', 736.18, 748.80)],               # ikinci "peki programı"dan
 'C39': [('486', 182, 182)], 'C40': [('486', 184, 185), ('486', 187, 188)],
 'C41': [('486', 197, 199), ('486', 202, 202)],
 'C42': [('486', 876.92, 909.20)],
 'C43': [('486', 909.48, 912.60), ('486', 211, 211)],
 'C44': [('486', 212, 212)],
 'C12y': [('486', 217, 217), ('486', 222, 223), ('486', 226, 228)],
 'C13': [('486', 229, 233)], 'C14': [('486', 239, 240)],
 'C45': [('486', 249, 250), ('486', 1116.12, 1121.66), ('486', 254, 254)],
 'C46': [('486', 259, 261), ('486', 263, 263)],
 'C47': [('486', 269, 269), ('486', 271, 272)],
 'C48': [('486', 309, 313)],
 'C49': [('486', 321, 321), ('486', 1365.34, 1377.94)],
 'C50': [('486', 1382.30, 1397.16)],
 'C51': [('486', 331, 334), ('486', 339, 340)],
 'C52': [('486', 365, 367)], 'C53': [('486', 378, 380)],
 'C54-gorus': [('488', 6, 8), ('487', 3, 3), ('487', 6, 6)],
 'C54': [('489', 13, 15)],
 'C55': [('489', 17, 17)],                                         # yalnız "Haftaya görüşürüz"; Theseus kısmı kayıtta yok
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

def aralik(p):
    k, a, b = p
    if isinstance(a, int): return T[k][a]['w'][0][0], T[k][b]['w'][-1][1]
    return a, b

def incelt(k, t0, t1):
    db = DB[k]; sp = db > THR[k]
    prev = max([w[1] for w in W[k] if w[1] <= t0 - 0.05] + [t0 - 0.6]); nxt = min([w[0] for w in W[k] if w[0] >= t1 + 0.05] + [t1 + 0.6])
    lo = int(max(prev, t0 - 0.35) * 100); hi = int(min(nxt, t1 + 0.45) * 100)
    i = int(t0 * 100)
    # başlangıç: t0 civarında konuşmanın başladığı ilk kare (öncesine en fazla 0.35 sn bak)
    j = i
    while j > lo and sp[j - 1]: j -= 1
    if not sp[i]:
        j = i
        while j < int(t0 * 100) + 60 and not sp[j]: j += 1
    s = j / 100 - 0.07
    e_i = int(t1 * 100)
    while e_i < hi and sp[e_i]: e_i += 1
    e = e_i / 100 + 0.16
    return max(s, prev + 0.02), min(e, nxt - 0.02)

def sikistir(k, s, e):
    """[s,e] içindeki uzun sessizlikleri kısaltır; (orijinal_t0, orijinal_t1) alt parçaları döner."""
    sp = DB[k][int(s * 100):int(e * 100)] > THR[k]
    out = []; cur = s; i = 0; n = len(sp)
    while i < n:
        if not sp[i]:
            j = i
            while j < n and not sp[j]: j += 1
            if j - i > 70 and i > 0 and j < n:
                out.append((cur, s + i / 100 + 0.22)); cur = s + j / 100 - 0.22
            i = j
        else: i += 1
    out.append((cur, e)); return out

def fade(y, ms=12):
    m = int(SR * ms / 1000); y = y.copy()
    if len(y) > 2 * m: y[:m] *= np.linspace(0, 1, m); y[-m:] *= np.linspace(1, 0, m)
    return y

parcalar = []; meta = {}; words = []; t = 0.6; BLOK_ARA = 1.0; PARCA_ARA = 0.30
for bid, ps in SEC.items():
    a = t; segs = []
    for pi, p in enumerate(ps):
        k = p[0]; t0, t1 = aralik(p); s, e = incelt(k, t0, t1)
        if pi: t += PARCA_ARA
        for (u0, u1) in sikistir(k, s, e):
            y = fade(A[k][int(u0 * SR):int(u1 * SR)]); parcalar.append((t, y))
            for w in W[k]:
                if w[0] >= u0 - 0.02 and w[1] <= u1 + 0.05 and w[0] >= t0 - 0.05 and w[1] <= t1 + 0.05:
                    words.append([round(t + max(0, w[0] - u0), 3), round(t + min(u1, w[1]) - u0, 3), w[2].strip(), bid])
            segs.append([k, round(u0, 3), round(u1, 3), round(t, 3)]); t += u1 - u0
    meta[bid] = dict(a=round(a, 3), b=round(t, 3), parcalar=segs); t += BLOK_ARA
N = int((t + 0.5) * SR); x = np.zeros(N)
for (t0, y) in parcalar: i = int(t0 * SR); x[i:i + len(y)] += y
os.makedirs(OUT, exist_ok=True)
with wave.open(os.path.join(OUT, 'kurgu-ses.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).clip(-32768, 32767).astype(np.int16).tobytes())
json.dump(meta, open(os.path.join(OUT, 'kurgu.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(words, open(os.path.join(OUT, 'kurgu-words.json'), 'w'), ensure_ascii=False)
print('toplam ses', round(t, 1), 'sn', len(meta), 'blok')
for b, m in meta.items(): print(b, m['a'], m['b'], round(m['b'] - m['a'], 1))
