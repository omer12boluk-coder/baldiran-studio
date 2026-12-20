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
# 3.01: üç okunuşta da "yetmiş altı" okunmuştu; Ömer satırı ayrıca okudu (Yeni Kayıt 768)
F['768'] = dict(ws=[], a=wav(os.path.join(K, 'r768.m4a')))
# elle parça: (dosya, baş, son, {satır: (baş, son)}) — zamanlar kayıttaki mutlak saniye
OVP = {'3.01': [('768', 3.65, 5.75, {'3.01': (3.75, 4.1), '3.02': (4.12, 5.6)})],
       # 4.01-4.06: 775'te art arda okunduğu yer (Ömer: "başka kayıttan gibi"; aynı okunuşun devamı kullanıldı)
       '4.01': [('775', 19.55, 23.2, {'4.01': (19.65, 21.35), '4.02': (21.6, 23.05)})],
       '4.03': [('775', 24.08, 25.5, {'4.03': (24.17, 25.35)}),   # 4.02'nin hemen ardından okunan
                ('775', 30.6, 32.65, {'4.04': (30.7, 32.5)}),
                ('775', 46.0, 50.1, {'4.05': (46.1, 48.3), '4.06': (48.38, 49.95)})]}
OVS = {}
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
RT = {k: roomtone(k) for k in ORDER + ['768']}
def frms(a):
    n = len(a) // 480; e = np.sqrt(np.mean(a[:n * 480].reshape(n, 480) ** 2, 1)); return np.sqrt(np.mean(e[e > 0.02] ** 2))
def srms(k):
    a = F[k]['a']; n = len(a) // 480; e = np.sqrt(np.mean(a[:n * 480].reshape(n, 480) ** 2, 1)); return np.sqrt(np.mean(e[e > 0.02] ** 2))
GAIN = {'768': srms('769') / srms('768')}
def tone(k, sec):
    t = RT[k]; n = int(sec * SR); return np.resize(t, n) if n > 0 else np.zeros(0, np.float32)

# ---- kesim noktaları: whisper'ın kelime zamanı değil, kayıttaki GERÇEK sessizlik ----
ENV = {}
def env(k):
    if k not in ENV:
        a = F[k]['a']; fr = SR // 100; n = len(a) // fr
        ENV[k] = np.sqrt(np.mean(a[:n * fr].reshape(n, fr) ** 2, 1))
    return ENV[k]
def thr(k):
    e = env(k); noise = np.sqrt(np.mean(RT[k] ** 2))
    return max(3.0 * noise, 0.04 * np.percentile(e, 95))
def quiet_runs(k, a, b, mn=0.14):
    """[a,b] arasındaki sessiz aralıklar (sn): en az mn uzunlukta"""
    e = env(k); t = thr(k); i0, i1 = max(0, int(a * 100)), min(len(e), int(b * 100)); out = []; st = None
    for i in range(i0, i1):
        if e[i] < t:
            if st is None: st = i
        else:
            if st is not None and (i - st) >= mn * 100: out.append((st / 100, i / 100))
            st = None
    if st is not None and (i1 - st) >= mn * 100: out.append((st / 100, i1 / 100))
    return out
def snap_start(k, s0):
    # s0 bazen önceki denemenin son hecesine düşer ("dı"): hemen ardından uzun sessizlik varsa onun sonundan başla
    lg = [q for q in quiet_runs(k, s0 - 0.1, s0 + 5.0, mn=0.8) if q[0] <= s0 + 0.45]
    if lg: return lg[0][1] - 0.07
    r = [q for q in quiet_runs(k, s0 - 1.2, s0 + 0.3, mn=0.3) if q[1] <= s0 + 0.3]
    if r: return max(0, r[-1][1] - 0.07)
    e = env(k); i0 = int((s0 - 0.4) * 100); return (i0 + int(np.argmin(e[i0:i0 + 50]))) / 100
def snap_end(k, e0):
    # cümle sonu = en az 0.3 sn sessizlik ("çık-tı" arasındaki kısa kapanma sayılmaz)
    r = [q for q in quiet_runs(k, e0 - 0.1, e0 + 1.5, mn=0.3) if q[0] >= e0 - 0.1]
    if r: return r[0][0] + 0.10
    e = env(k); i0 = int((e0 - 0.1) * 100); return (i0 + int(np.argmin(e[i0:i0 + 60]))) / 100

# ---- doğrulama: seçilen parça tek başına yeniden yazıya dökülür (takılma, kesik kelime) ----
os.environ['HF_HUB_OFFLINE'] = '1'
from faster_whisper import WhisperModel
WM = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
VC_P = os.path.join(K, 'dogrulama_cache.json')
VC = json.load(open(VC_P)) if os.path.exists(VC_P) else {}
def verify(k, s, e, tw):
    key = f'{k}:{s:.2f}:{e:.2f}'
    if key not in VC: VC[key] = _verify(k, s, e); json.dump(VC, open(VC_P, 'w'))
    return fuzz.ratio(VC[key], ' '.join(tw)), VC[key]
def _verify(k, s, e):
    x = F[k]['a'][int(s * SR):int(e * SR)][::3].astype(np.float32)    # 16 kHz
    segs, _ = WM.transcribe(x, language='tr', beam_size=3, condition_on_previous_text=False)
    hw = [w for sg in segs for t in sg.text.split() for _, _, w in expand(0, 0, t) if w]
    return ' '.join(hw)

# ---- 1. geçiş: her paragraf için okunuş + kesim ----
plan = []; log = []
for bi, b in enumerate(blocks):
    if not b[0]['txt']: plan.append(('klip', b)); continue
    if b[0]['id'] in OVP: plan.append(('ovp', b)); log.append(f'{b[0]["id"]}-{b[-1]["id"]}  ELLE {OVP[b[0]["id"]]}'); continue
    tw = bwords(b)
    if b[0]['id'] in OVI:
        k0, i0, i1 = OVI[b[0]['id']]; cs = [(100.0, ORDER.index(k0), i0, i1)]
    else:
        cs = candidates(b)
        if not cs: log.append(f'{b[0]["id"]} !!! BULUNAMADI'); continue
        top = max(c[0] for c in cs)
        cs = sorted([c for c in cs if c[0] >= top - 8], key=lambda c: -c[0])[:4]
    tried = []
    for c in cs:
        sc, fi, i0, i1 = c; k = ORDER[fi]; ws = F[k]['ws']
        s, e = snap_start(k, ws[i0][0]), snap_end(k, ws[i1 - 1][1])
        vr, txt = verify(k, s, e, tw)
        tried.append((vr, sc, fi, ws[i0][0], k, i0, i1, s, e, txt))
    bv = max(t[0] for t in tried)
    best = max([t for t in tried if t[0] >= bv - 3], key=lambda t: (t[2], t[3]))   # yakınsa en son okunan
    plan.append(('oku', b, best))
    log.append(f'{b[0]["id"]}-{b[-1]["id"]}  {best[4]} @{best[7]:7.1f}-{best[8]:.1f}s  doğrulama {best[0]:5.1f}  '
               f'(adaylar: {", ".join(f"{t[4]}@{t[3]:.0f}={t[0]:.0f}" for t in tried)})  duyulan: {best[9]}')

# ---- 2. geçiş (20 Ara, Ömer: "tempo çok yavaş, sesli kitap gibi") ----
# Duraklar kısaltıldı (ama hızlandırma yok): paragraf arası ~0.3-0.55 sn, cümle içindeki 0.45 sn+ duraklar 0.38 sn olur.
# en sonda ses %7 hızlanır (perde değişmeden, rubberband). Satır zamanları aynı haritadan geçer.
SPEED = 1.0
MAXP = 0.38
def squeeze(k, s, e):
    """[s,e] kaydı: uzun iç durakları kısaltır -> (ses, [(kayıt_zamanı, çıktı_zamanı)...])"""
    a = F[k]['a']; runs = quiet_runs(k, s + 0.05, e - 0.05, mn=0.45); parts = []; mp = [(s, 0.0)]; cur = s; o = 0.0
    for q0, q1 in runs:
        keep = 0.06
        parts.append(a[int(cur * SR):int((q0 + keep) * SR)]); o += (q0 + keep) - cur; mp.append((q0 + keep, o))
        parts.append(tone(k, MAXP - 2 * keep)); o += MAXP - 2 * keep    # duraklarda nefes/burun sesi kalmasın
        cur = q1 - keep; mp.append((cur, o))
    parts.append(a[int(cur * SR):int(e * SR)]); o += e - cur; mp.append((e, o))
    seg = np.concatenate(parts).copy()
    # birleşim yerlerinde tık olmasın
    return seg, mp
def tmap(mp, t): return float(np.interp(t, [m[0] for m in mp], [m[1] for m in mp]))

voice = []; T = 0.0; Z = {}; lastk = ORDER[-1]
for pi, p in enumerate(plan):
    b = p[1]
    if p[0] == 'klip':
        d = float(re.search(r'~(\d+)', b[0]['klip']).group(1))
        voice.append(tone(lastk, 0.2)); T += 0.2
        Z[b[0]['id']] = [round(T, 3), round(T + (d - 0.1) * SPEED, 3)]     # hızlanınca gerçek klip süresine döner
        voice.append(tone(lastk, (d + 0.2) * SPEED)); T += (d + 0.2) * SPEED; continue
    if p[0] == 'ovp':
        for pj, (k, a0, a1, lines) in enumerate(OVP[b[0]['id']]):
            q = F[k]['a'][int(a0 * SR):int(a1 * SR)].copy()
            q *= srms(ORDER[-1]) / frms(q)   # parçalar aynı ses seviyesinde
            f2 = int(0.012 * SR); q[:f2] *= np.linspace(0, 1, f2); q[-f2:] *= np.linspace(1, 0, f2)
            for lid, (l0, l1) in lines.items(): Z[lid] = [round(T + l0 - a0, 3), round(T + l1 - a0, 3)]
            voice.append(q); T += len(q) / SR
            if pj + 1 < len(OVP[b[0]['id']]): voice.append(tone(k, 0.4)); T += 0.4
        lastk = k
        gap = 0.3 + (0.2 if pi + 1 < len(plan) and plan[pi + 1][1][0].get('pre', 0) > 0 else 0) + min(b[-1]['sus'], 2.5) * 0.5
        voice.append(tone(k, gap)); T += gap; continue
    if p[0] == 'ovs':
        parts = []
        for k, a0, a1 in OVS[b[0]['id']]:
            q = F[k]['a'][int(a0 * SR):int(a1 * SR)].copy(); q *= 0.13 / (np.sqrt(np.mean(q ** 2)) + 1e-9)
            f2 = int(0.012 * SR); q[:f2] *= np.linspace(0, 1, f2); q[-f2:] *= np.linspace(1, 0, f2); parts.append(q)
        seg = np.concatenate(parts); lastk = ORDER[-3]
        Z[b[0]['id']] = [round(T, 3), round(T + 0.45, 3)]; Z[b[1]['id']] = [round(T + 0.47, 3), round(T + len(seg) / SR, 3)]
        voice.append(seg); T += len(seg) / SR
        gap = 0.25 + min(b[-1]['sus'], 2.5) * 0.35; voice.append(tone(lastk, gap)); T += gap; continue
    vr, sc, fi, _, k, i0, i1, s, e, _ = p[2]; lastk = k
    seg, mp = squeeze(k, s, e)
    fl = int(0.015 * SR); seg[:fl] *= np.linspace(0, 1, fl); seg[-fl:] *= np.linspace(1, 0, fl)
    lt = line_times(b, k, i0, i1)
    for l in b: Z[l['id']] = [round(T + tmap(mp, max(s, lt[l['id']][0])), 3), round(T + tmap(mp, min(e, lt[l['id']][1])), 3)]
    voice.append(seg); T += len(seg) / SR
    gap = 0.3 + (0.2 if pi + 1 < len(plan) and plan[pi + 1][1][0].get('pre', 0) > 0 else 0) + min(b[-1]["sus"], 2.5) * 0.5
    if pi + 1 < len(plan) and plan[pi + 1][1][0]['k'] != b[0]['k']: gap += 0.4
    nx = plan[pi + 1] if pi + 1 < len(plan) else None
    if nx and nx[0] == 'oku' and nx[2][4] == k and 0 < nx[2][7] - e < 1.6 and b[-1]['sus'] == 0:
        g = nx[2][7] - e                       # kayıttaki doğal duruş, en fazla 0.35 sn
        g = min(g, 0.45); voice.append(tone(k, g)); T += g
        continue
    voice.append(tone(k, gap)); T += gap
# hızlandırma: zamanlar /SPEED
T /= SPEED
for i in Z: Z[i] = [round(Z[i][0] / SPEED, 3), round(Z[i][1] / SPEED, 3)]
Z['END'] = round(T + 1.5, 3)
v = np.concatenate(voice)
rms = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-9; v = np.clip(v * (0.13 / rms), -1, 1)
# ---- burun çekme / nefes temizliği (Ömer, 20 Ara: "3.38'de burun çekiyorum") ----
# sessizlikle çevrili, perdesiz (gürültü gibi: yüksek düzlük + yüksek sıfır geçişi) kısa sesler sessizleştirilir.
def desniff(v):
    fr = int(0.025 * SR); n = len(v) // fr; X = v[:n * fr].reshape(n, fr)
    r = np.sqrt(np.mean(X ** 2, 1)); zc = np.mean(np.abs(np.diff(np.sign(X), axis=1)), 1) / 2
    S = np.abs(np.fft.rfft(X * np.hanning(fr), axis=1)) + 1e-9; fl = np.exp(np.mean(np.log(S), 1)) / np.mean(S, 1)
    q = r < 0.012; noisy = (fl > 0.25) & (zc > 0.10) & ~q
    hits = []; i = 0
    while i < n:
        if noisy[i]:
            j = i
            while j < n and not q[j] and (noisy[j] or r[j] < 0.03): j += 1      # gürültülü (veya çok kısık) blok
            pre = q[max(0, i - 6):i].all() if i >= 6 else True; post = q[j:j + 6].all() if j + 6 <= n else True
            if pre and post and (j - i) <= 40:
                i = max(0, i - 3)
                while j < n and r[j] < 0.03: j += 1          # kırıntı kalmasın: konuşma başlayana kadar sessiz
                j = max(i + 1, j - 1)
                g = np.zeros((j - i + 2) * fr, np.float32); k = min(fr, len(g) // 2)
                g[:k] = np.linspace(1, 0, k); g[-k:] = np.linspace(0, 1, k)
                a0 = max(0, (i - 1) * fr); seg = v[a0:a0 + len(g)]; v[a0:a0 + len(seg)] = seg * g[:len(seg)]
                hits.append(round(i * fr / SR, 2))
            i = j + 1
        else: i += 1
    return v, hits
v, _hits = desniff(v)
# 2. tur (Ömer, 20 Ara: "9.19-9.21 arası yine burun çekiyorum"): kısık (r<0.012) ama gürültü gibi sesler,
# iki yanı derin sessizlik (oda tonu) ise sessizleştirilir. Ünsüzler buna takılmaz: yanlarında hep konuşma var.
def desniff_soft(v):
    fr = int(0.025 * SR); n = len(v) // fr; X = v[:n * fr].reshape(n, fr)
    r = np.sqrt(np.mean(X ** 2, 1)); zc = np.mean(np.abs(np.diff(np.sign(X), axis=1)), 1) / 2
    S = np.abs(np.fft.rfft(X * np.hanning(fr), axis=1)) + 1e-9; fl = np.exp(np.mean(np.log(S), 1)) / np.mean(S, 1)
    deep = r < 0.0015; soft = (r >= 0.002) & (r < 0.03) & (fl > 0.3) & (zc > 0.15)
    hits = []; i = 0
    while i < n:
        if soft[i]:
            a = i
            while a > 0 and not deep[a - 1] and r[a - 1] < 0.03: a -= 1
            b = i
            while b < n and not deep[b] and r[b] < 0.03: b += 1
            if a >= 6 and b + 6 <= n and deep[a - 6:a].all() and deep[b:b + 6].all() and (b - a) <= 24:
                seg = v[a * fr:b * fr]; g = np.zeros(len(seg), np.float32); v[a * fr:b * fr] = seg * g
                hits.append(round(a * fr / SR, 2))
            i = b + 1
        else: i += 1
    return v, hits
v, _h2 = desniff_soft(v); _hits += _h2
print('temizlenen nefes/burun sesi:', len(_hits), _hits)
v48 = v.astype(np.float32)   # hızlandırma YOK (Ömer: "sesim robot gibi") — ses kayıttaki gibi
w = wave.open(os.path.join(B, 'voice.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(OSR)
w.writeframes(np.repeat((v48 * 32767).astype(np.int16)[:, None], 2, 1).tobytes()); w.close()
json.dump(Z, open(os.path.join(B, 'zaman.json'), 'w'), indent=0)
open(os.path.join(B, 'secim.txt'), 'w').write('\n'.join(log))
print('\n'.join(log)); print('süre', Z['END'])
