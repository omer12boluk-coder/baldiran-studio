# Ömer'in çok denemeli kayıtlarından ses kurar (20 Ara).
#   python3 secim.py            -> kayit/w*.json (whisper kelimeleri) + kayit/r*.wav okur
# Prompter paragraf paragraf (boş satır / SUS / KLİP sınırları) ele alınır. Her paragraf için tüm
# dosyalardaki tüm okunuşlar bulunur, metne en çok benzeyen seçilir; benzerlikte fark küçükse SONRAKİ
# okunuş tercih edilir (Ömer: "genel olarak son söylediğimde daha iyiydim"). Seçilen okunuşun içinde
# satırlar kelime zamanlarıyla bulunur. Paragraf aralarına (ve klip boşluklarına) aynı kaydın oda sesi konur.
# Çıktı: voice.wav, zaman.json, secim.txt (hangi paragraf hangi dosyanın kaçıncı saniyesinden)
import os, re, json, wave, difflib, subprocess, numpy as np
from rapidfuzz import fuzz
import satir
B = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(B, '..', 'kayit'); SR = 48000; OSR = 48000
ORDER = ['765', '766', '767b', '767a', '769', '771', '775']   # 767 iki parça: 767b (kopya) ilk yarı   # kayıt sırası (sonraki = daha yeni)

def norm(w): return re.sub(r"[^a-zçğıöşüâîû0-9]", '', w.replace('İ', 'i').replace('I', 'ı').lower())
def wav(p):   # orijinal m4a, 48 kHz mono
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

BIR = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz']
ON = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan']
def sayi(n):
    w = []
    if n >= 1000: w += ([] if n // 1000 == 1 else [BIR[n // 1000]]) + ['bin']; n %= 1000
    if n >= 100: w += ([] if n // 100 == 1 else [BIR[n // 100]]) + ['yüz']; n %= 100
    if n >= 10: w.append(ON[n // 10]); n %= 10
    if n: w.append(BIR[n])
    return w or ['sıfır']
def expand(s, e, t):
    """whisper rakam yazar ('1965'de', '15') -> prompter gibi kelimeler, aynı zamanla"""
    m = re.match(r"^\s*(\d+)['’]?(\w*)", t.strip())
    if not m: return [(s, e, norm(t))]
    ws = sayi(int(m.group(1))); ws[-1] += m.group(2).lower()
    return [(s, e, norm(x)) for x in ws]
F = {}
for k in ORDER:
    ws = [x for s, e, t in json.load(open(os.path.join(K, f'w{k}.json'))) for x in expand(s, e, t) if x[2]]
    F[k] = dict(ws=ws, a=wav(os.path.join(K, f'r{k}.m4a')))

# ---- elle düzeltme: whisper'ın uzun dosyada atladığı okunuşlar (parça parça yeniden dökülüp bulundu) ----
OV = {'2.77': ('767a', "Sonra@302.78-303.48 bir@303.48-303.74 gün@303.74-303.86 bir@303.86-303.98 kaza@303.98-304.24 oluyor.@304.24-304.64 "
               "Ateşi@305.82-306.28 yakan@306.28-306.52 çocuk,@306.52-306.86 Stefan.@307.74-308.16 Yamaçtan@309.12-309.66 "
               "düşüyor@309.66-310.08 ve@310.08-310.32 bacağını@310.32-310.72 kırıyor.@310.72-311.08")}
def _ov(k, toks, end):
    toks = toks.split(); out = []
    for j, t in enumerate(toks):
        w, a = t.rsplit('@', 1); b = toks[j + 1].rsplit('@', 1)[1] if j + 1 < len(toks) else end
        out.append(f'{w}@{a}-{b}')
    return (k, ' '.join(out))
# tekrar okunan cümlelerin araya girdiği paragraflar: temiz tek okunuş elle seçildi (parça parça yeniden döküldü)
OV['1.72'] = _ov('766', 'İlk@377.54 gece@378.70 kıyıdan@378.92 biraz@379.48 açılıyorlar,@379.66 ve@380.26 uyuyorlar.@380.90', 381.5)
OV['2.58'] = _ov('767a', 'Ama@111.18 bir@111.24 kuralları@111.40 vardı.@111.90 Kavga@113.12 çıkınca@113.62 iki@114.08 taraf@114.28 '
                 'ayrılıyor,@114.54 adanın@115.76 iki@116.04 ucuna@116.34 gidiyor,@116.68 sakinleşince@117.08 geri@118.48 dönüyordu.@118.86', 119.5)
OV['2.69'] = _ov('767a', 'Bir@216.2 spor@216.6 alanı@216.86 kurdular.@217.12 Ağırlık@218.06 kaldırıyorlar,@218.90 kendi@220.20 '
                 'badminton@220.44 sahalarında@220.94 oynuyorlar.@221.46', 221.95)
# 3.01: üç okunuşta da "yetmiş altı" okunmuş; "altmış" 1.62'nin okunuşundan eklendi (dosya, bas, son)
OVS = {'3.01': [('769', 37.62, 39.10), ('766', 298.90, 299.22), ('769', 39.38, 39.95)]}
OVI = {}
for bid, (k, txt) in OV.items():
    i0 = len(F[k]['ws'])
    for tok in txt.split():
        w, t = tok.rsplit('@', 1); a, b = t.split('-'); F[k]['ws'].append((float(a), float(b), norm(w)))
    OVI[bid] = (k, i0, len(F[k]['ws']))

# ---- paragraflar ----
L = satir.satirlar(); blocks = []; cur = []
for l in L:
    if not l['txt']:
        if cur: blocks.append(cur); cur = []
        blocks.append([l]); continue
    if cur and (l['pre'] > 0 or cur[-1]['sus'] > 0): blocks.append(cur); cur = []
    cur.append(l)
if cur: blocks.append(cur)

def bwords(b): return [norm(w) for l in b for w in l['txt'].split() if norm(w)]

def candidates(b):
    """paragrafın her dosyadaki okunuşları: (skor, dosya sırası, başlangıç idx, bitiş idx)"""
    tw = bwords(b); n = len(tw); tgt = ' '.join(tw); out = []
    for fi, k in enumerate(ORDER):
        hw = [w[2] for w in F[k]['ws']]
        best_here = []
        for i in range(len(hw)):
            if fuzz.ratio(hw[i], tw[0]) < 60 and (i + 1 >= len(hw) or fuzz.ratio(hw[i + 1], tw[min(1, n - 1)]) < 60): continue
            for m in range(max(1, n - 3), n + 6):
                if i + m > len(hw): break
                sc = fuzz.ratio(' '.join(hw[i:i + m]), tgt)
                if sc < 70: continue
                # fazladan kelime (yarım kalmış tekrar) cezası
                sc -= 3 * max(0, abs(m - n) - 1)
                win = hw[i:i + m]; g = [' '.join(win[j:j + 3]) for j in range(len(win) - 2)]
                tg = [' '.join(tw[j:j + 3]) for j in range(n - 2)]
                if any(g.count(x) > max(1, tg.count(x)) for x in set(g)): sc -= 15
                if sc >= 70: best_here.append((sc, fi, i, i + m))
        # aynı yerdeki üst üste pencerelerden en iyisini tut
        best_here.sort(key=lambda x: -x[0]); taken = []
        for c in best_here:
            if all(c[3] <= t[2] or c[2] >= t[3] for t in taken): taken.append(c)
        out += taken
    return out

def pick(cs):
    if not cs: return None
    top = max(c[0] for c in cs)
    ok = [c for c in cs if c[0] >= top - 3]          # en iyiye 4 puan yakın olanlar
    return max(ok, key=lambda c: (c[1], F[ORDER[c[1]]]['ws'][c[2]][0]))  # en son okunan

def line_times(b, k, i0, i1):
    ws = F[k]['ws'][i0:i1]; sw = []; own = []
    for li, l in enumerate(b):
        for w in l['txt'].split():
            if norm(w): sw.append(norm(w)); own.append(li)
    sm = difflib.SequenceMatcher(None, sw, [w[2] for w in ws], autojunk=False); m = {}
    for a, c, n in sm.get_matching_blocks():
        for q in range(n): m[a + q] = c + q
    res = {}
    for li, l in enumerate(b):
        idx = [m[q] for q in range(len(sw)) if own[q] == li and q in m]
        if idx: res[l['id']] = [ws[min(idx)][0], ws[max(idx)][1]]
    ids = [l['id'] for l in b]
    for j, i in enumerate(ids):
        if i not in res:
            pv = next((res[ids[q]][1] for q in range(j - 1, -1, -1) if ids[q] in res), ws[0][0])
            nx = next((res[ids[q]][0] for q in range(j + 1, len(ids)) if ids[q] in res), ws[-1][1])
            res[i] = [pv + 0.05, max(pv + 0.3, nx - 0.05)]
    return res

def roomtone(k):
    a = F[k]['a']; n = SR; best = None
    for s in range(0, len(a) - n, SR // 4):
        r = np.sqrt(np.mean(a[s:s + n] ** 2))
        if r > 1e-5 and (best is None or r < best[0]): best = (r, s)
    return a[best[1]:best[1] + n]
RT = {k: roomtone(k) for k in ORDER}
def tone(k, sec):
    t = RT[k]; n = int(sec * SR); return np.resize(t, n) if n > 0 else np.zeros(0, np.float32)

def bounds(k, i0, i1):
    ws = F[k]['ws']; a = F[k]['a']; own = set(range(i0, i1))
    s0 = ws[i0][0]; e0 = ws[i1 - 1][1]
    pe = max([w[1] for j, w in enumerate(ws) if j not in own and w[1] <= s0 + 0.02] + [0])
    ns = min([w[0] for j, w in enumerate(ws) if j not in own and w[0] >= e0 - 0.02] + [len(a) / SR])
    lo = max(pe + 0.04, s0 - 0.8); hi = min(ns - 0.04, e0 + 0.8)
    fr = int(0.01 * SR)
    def r(t): i = int(t * SR); return np.sqrt(np.mean(a[i:i + fr] ** 2)) if i >= 0 else 0
    noise = np.sqrt(np.mean(RT[k] ** 2))
    pk = np.percentile([r(t) for t in np.arange(s0, e0, 0.01)], 90)
    thr = max(3.5 * noise, 0.06 * pk)
    t = s0 + 0.05
    while t > lo and any(r(t - q) > thr for q in np.arange(0.01, 0.09, 0.01)): t -= 0.01
    s = max(lo, t - 0.06)
    t = e0 - 0.05
    while t < hi and any(r(t + q) > thr for q in np.arange(0, 0.08, 0.01)): t += 0.01
    e = min(hi, t + 0.12)
    return max(0, s), e

voice = []; T = 0.0; Z = {}; log = []; lastk = ORDER[-1]
for bi, b in enumerate(blocks):
    if not b[0]['txt']:   # klip
        d = float(re.search(r'~(\d+)', b[0]['klip']).group(1))
        voice.append(tone(lastk, 0.25)); T += 0.25
        Z[b[0]['id']] = [round(T, 3), round(T + d - 0.1, 3)]
        voice.append(tone(lastk, d + 0.2)); T += d + 0.2; log.append(f'{b[0]["id"]} KLİP {d} sn'); continue
    if b[0]['id'] in OVS:
        parts = []
        for k, a0, a1 in OVS[b[0]['id']]:
            p = F[k]['a'][int(a0 * SR):int(a1 * SR)].copy(); p *= 0.13 / (np.sqrt(np.mean(p ** 2)) + 1e-9)
            f2 = int(0.012 * SR); p[:f2] *= np.linspace(0, 1, f2); p[-f2:] *= np.linspace(1, 0, f2); parts.append(p)
        seg = np.concatenate(parts); lastk = k
        Z[b[0]['id']] = [round(T, 3), round(T + 0.62, 3)]; Z[b[1]['id']] = [round(T + 0.64, 3), round(T + len(seg) / SR, 3)]
        voice.append(seg); T += len(seg) / SR
        gap = 0.35 + min(b[-1]['sus'], 2.5) * 0.8; voice.append(tone(k, gap)); T += gap
        log.append(f'{b[0]["id"]}-{b[-1]["id"]}  ELLE BİRLEŞTİRME {OVS[b[0]["id"]]}'); continue
    if b[0]['id'] in OVI:
        k0, i0, i1 = OVI[b[0]['id']]; c = (100.0, ORDER.index(k0), i0, i1)
    else:
        c = pick(candidates(b))
    if c is None:
        log.append(f'{b[0]["id"]} !!! BULUNAMADI: {" / ".join(l["txt"] for l in b)}'); continue
    sc, fi, i0, i1 = c; k = ORDER[fi]; lastk = k; ws = F[k]['ws']
    # whisper'ın ikiye böldüğü ilk/son kelime ("Golden" + "'e" = Golding'e): komşu parçayı da al
    tw = bwords(b)
    if b[0]['id'] not in OVI:
        while i0 > 0 and 0 <= ws[i0][0] - ws[i0 - 1][1] < 0.12 and \
                fuzz.ratio(ws[i0 - 1][2] + ws[i0][2], tw[0]) > fuzz.ratio(ws[i0][2], tw[0]) + 10: i0 -= 1
        while i1 < len(ws) and 0 <= ws[i1][0] - ws[i1 - 1][1] < 0.12 and \
                fuzz.ratio(ws[i1 - 1][2] + ws[i1][2], tw[-1]) > fuzz.ratio(ws[i1 - 1][2], tw[-1]) + 10: i1 += 1
    s, e = bounds(k, i0, i1)
    seg = F[k]['a'][int(s * SR):int(e * SR)].copy()
    fl = int(0.02 * SR); seg[:fl] *= np.linspace(0, 1, fl); seg[-fl:] *= np.linspace(1, 0, fl)
    lt = line_times(b, k, i0, i1)
    for l in b: Z[l['id']] = [round(T + lt[l['id']][0] - s, 3), round(T + lt[l['id']][1] - s, 3)]
    voice.append(seg); T += len(seg) / SR
    gap = 0.35 + (0.25 if bi + 1 < len(blocks) and blocks[bi + 1][0].get('pre', 0) > 0 else 0) + min(b[-1]['sus'], 2.5) * 0.8
    if bi + 1 < len(blocks) and blocks[bi + 1][0]['k'] != b[0]['k']: gap += 0.6
    voice.append(tone(k, gap)); T += gap
    gp = max([(ws[j + 1][0] - ws[j][1], ws[j][1]) for j in range(i0, i1 - 1)] + [(0, 0)])
    log.append(f'{b[0]["id"]}-{b[-1]["id"]}  {k} @{ws[i0][0]:7.1f}-{ws[i1-1][1]:.1f}s  boşluk {gp[0]:4.1f}@{gp[1]:.1f}  skor {sc:5.1f}  sn/k {(ws[i1-1][1]-ws[i0][0])/len(bwords(b)):.2f} ({len([x for x in candidates(b)]) } okunuş)')
Z['END'] = round(T + 1.5, 3)
v = np.concatenate(voice)
rms = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-9; v = np.clip(v * (0.13 / rms), -1, 1)
v48 = v.astype(np.float32)
w = wave.open(os.path.join(B, 'voice.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(OSR)
w.writeframes(np.repeat((v48 * 32767).astype(np.int16)[:, None], 2, 1).tobytes()); w.close()
json.dump(Z, open(os.path.join(B, 'zaman.json'), 'w'), indent=0)
open(os.path.join(B, 'secim.txt'), 'w').write('\n'.join(log))
print('\n'.join(log)); print('süre', Z['END'])
