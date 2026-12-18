# Ömer'in kaydını cümle cümle kurgular: her cümlenin SON temiz okumasını alır, takılmaları/tekrarları/öksürük-nefes
# seslerini dışarıda bırakır, cümle sınırlarını sessizliğe oturtur. Çıktı: ses/omerNN-kurgu.wav + wNN.json + kurgu_rapor.txt
#   python3 kurgu.py ../ses/omer02-islenmis.wav ../ses/w02ham.json ../ses/sessiz02.txt 12
import sys, os, re, json, difflib, subprocess, numpy as np
KOK = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KOK)
from bloklar import BLOKLAR
ones = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz']; tens = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan']
def n2t(n):
    if n == 0: return 'sıfır'
    s = ''
    if n >= 1000: s += ('' if n // 1000 == 1 else n2t(n // 1000)) + 'bin'; n %= 1000
    if n >= 100: s += ('' if n // 100 == 1 else ones[n // 100]) + 'yüz'; n %= 100
    return s + tens[n // 10] + ones[n % 10]
TR = str.maketrans('çğıöşüâîû', 'cgiosuaiu')
def norm(t):   # kayit_ekle.norm ile aynı (oradan içe aktarmak, modülün kendi komut satırı işini çalıştırıyordu)
    t = t.replace('İ', 'i').replace('I', 'ı').lower()
    t = re.sub(r'\d+', lambda m: ' ' + n2t(int(m.group())) + ' ', t)
    t = t.translate(TR); t = re.sub(r"[^a-z ]", ' ', t); return ' '.join(t.split())
src, wj, sj, ad = sys.argv[1:5]
SR = 48000
W = [dict(s=s, e=e, w=w, n=norm(w)) for s, e, w, p in json.load(open(wj)) if norm(w)]
SIL = [tuple(map(float, l.split())) for l in open(sj) if l.strip()]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
A = np.frombuffer(raw, np.float32)
# 10 ms'lik çerçeveler: ses var mı (> -45 dB), sesli mi (ünlü: düşük spektral düzlük)
_H = int(.01 * SR); _N = int(.03 * SR); _nf = (len(A) - _N) // _H; _w = np.hanning(_N)
DB = np.empty(_nf); FL = np.empty(_nf)
for k in range(_nf):
    x = A[k * _H:k * _H + _N]; DB[k] = 20 * np.log10(np.sqrt(np.mean(x * x)) + 1e-9)
    S_ = np.abs(np.fft.rfft(x * _w))[5:] + 1e-9; FL[k] = np.exp(np.mean(np.log(S_))) / np.mean(S_)
SES = DB > -45; SESLI = SES & (FL < .22)
def kirp(a, b):
    """Parçanın başını/sonunu konuşmaya oturtur: ilk ünlüden geriye, sessizliğe kadar (baştaki sessiz harf kalsın);
    sessizlikle ayrılmış önceki/sonraki sesler (nefes, öksürük, ağız sesi) dışarıda kalır."""
    i0, i1 = int(a * 100), min(_nf - 1, int(b * 100))
    v = [k for k in range(i0, i1) if SESLI[k]]
    if not v: return a, b
    k = v[0]; bos = 0
    while k > i0:
        bos = bos + 1 if not SES[k - 1] else 0
        if bos >= 6: k += 5; break
        k -= 1
    j = v[-1]; bos = 0
    while j < i1:
        bos = bos + 1 if not SES[j + 1] else 0
        if bos >= 6: j -= 5; break
        j += 1
    return max(a, k / 100 - .04), min(b, (j + 1) / 100 + .08)
def gurultu(a, b):
    """a..b içinde sessizliğe bitişik, en az 0,2 sn süren ötümsüz bölgeler (nefes, öksürük)."""
    out = []; k = int(a * 100); n = min(_nf, int(b * 100))
    while k < n:
        if SES[k] and not SESLI[k]:
            j = k
            while j < n and SES[j] and not SESLI[j]: j += 1
            yalniz = not SESLI[max(0, k - 4):k].any() and not SESLI[j:j + 4].any()   # ünlüye yapışık değil: sözcüğün sessiz harfi değil
            if (j - k) >= 18 and yalniz and ((k >= 8 and not SES[k - 8:k].any()) or (j + 8 <= _nf and not SES[j:j + 8].any())):
                out.append((k / 100, j / 100))
            k = j
        else: k += 1
    return out
def cumleler(t): return [x.strip() for x in re.split(r'(?<=[.?!:;])\s+', ' '.join(t.split())) if x.strip()]
S = [(b['id'], c) for b in BLOKLAR for c in cumleler(b['metin'])]
PENCERE = 350   # bir cümlenin tekrarları en fazla bu kadar kelime ileride aranır
def eslesmeler(c, pos):
    ct = norm(c).replace(' ', ''); L = len(norm(c).split()); out = []
    for i in range(pos, min(len(W), pos + PENCERE)):
        for j in range(i + max(1, int(L * .7)), min(len(W), i + int(L * 1.35) + 2) + 1):
            r = difflib.SequenceMatcher(None, ct, ''.join(x['n'].replace(' ', '') for x in W[i:j]), autojunk=False).ratio()
            if r >= .72: out.append((r, i, j))
    return out
def sessizlik_once(t):   # t'den önce biten (ya da t'yi kapsayan) son sessizliğin sonu
    c = [e for s, e in SIL if s <= t + .02]
    return c[-1] if c else 0.0
def sessizlik_sonra(t):
    c = [s for s, e in SIL if e >= t - .02]
    return c[0] if c else len(A) / SR
_MODEL = []
def _yazi(x, y):
    if not _MODEL:
        from faster_whisper import WhisperModel; _MODEL.append(WhisperModel('small', compute_type='int8'))
    seg = A[int(x * SR):int(y * SR)]; seg16 = np.interp(np.arange(0, len(seg), 3), np.arange(len(seg)), seg).astype(np.float32)
    ss, _ = _MODEL[0].transcribe(seg16, language='tr', condition_on_previous_text=False, beam_size=5)
    return ' '.join(z.text for z in ss)
def son_okuma(a, b, c):
    """Cümle aralığını 0,3 sn'lik duraklardan adalara böler; cümleyle en iyi örtüşen EN GEÇ başlayan ada dizisini seçer.
    Böylece aralığın içinde saklı kalan yarım okuma/tekrar ('herkes uyurken o... herkes uyurken o') dışarıda kalır."""
    i0, i1 = int(a * 100), min(_nf, int(b * 100)); ad = []; bas = None; bos = 0
    for q in range(i0, i1):
        if SES[q]:
            if bas is None: bas = q
            bos = 0; son = q
        elif bas is not None:
            bos += 1
            if bos >= 30: ad.append((bas / 100, (son + 1) / 100)); bas = None
    if bas is not None: ad.append((bas / 100, (son + 1) / 100))
    if len(ad) < 2: return a, b, ''
    hedef = norm(c).replace(' ', '')
    def benz(x, y): return difflib.SequenceMatcher(None, hedef, norm(_yazi(x, y)).replace(' ', ''), autojunk=False).ratio()
    tum = benz(ad[0][0], ad[-1][1]); en = (tum, 0)
    for k in range(1, len(ad)):
        r = benz(ad[k][0], ad[-1][1])
        if r >= max(.8, en[0] - .03): en = (r, k)
    if en[1] == 0: return a, b, ''
    yeni_a = max(a, ad[en[1]][0] - .12)
    return yeni_a, b, f'{a:.2f} yerine {yeni_a:.2f} (benzerlik {tum:.2f} -> {en[0]:.2f})'
pos = 0; secim = []; rapor = []; RAPOR_G = []
for k, (bid, c) in enumerate(S):
    es = eslesmeler(c, pos)
    if not es: rapor.append(f'{bid} BULUNAMADI: {c}'); continue
    m = max(r for r, _, _ in es)
    iyi = [x for x in es if x[0] >= m - .06]
    # bir sonraki cümlenin ilk iyi eşleşmesinden önce biten EN SON okuma
    ns = None
    if k + 1 < len(S):
        e2 = eslesmeler(S[k + 1][1], pos)
        if e2:
            m2 = max(r for r, _, _ in e2); ns = min(i for r, i, j in e2 if r >= m2 - .06)
    aday = [x for x in iyi if ns is None or x[2] <= ns + 1] or iyi
    # okumaları (take) ayır: başlangıçları birbirine yakın adaylar aynı okumadır; en son okumayı al, onun içinde en iyi eşleşmeyi
    L = len(norm(c).split()); aday.sort(key=lambda x: x[1]); gruplar = [[aday[0]]]
    for x in aday[1:]:
        if x[1] - gruplar[-1][-1][1] <= max(2, L // 2): gruplar[-1].append(x)
        else: gruplar.append([x])
    r, i, j = max(gruplar[-1], key=lambda x: (round(x[0], 2), -(x[2] - x[1])))
    # whisper'ın komşu kelime sınırı şişkin olabilir: arada gerçek sessizlik varsa sessizliğe göre kes, yoksa kelime sınırına
    so, ss = sessizlik_once(W[i]['s']), sessizlik_sonra(W[j - 1]['e'] - .05)
    a = so if (i == 0 or so > W[i - 1]['s'] + .05) else max(so, W[i - 1]['e'])
    b = ss if (j >= len(W) or ss < W[j]['e'] - .05) else min(ss, W[j]['s'])
    a, b, not_ = son_okuma(a, b, c)
    if not_: rapor.append(f'SON OKUMA {bid}: {not_}')
    if secim and secim[-1]['j'] == i and secim[-1]['b'] > a:      # bitişik cümleler: üst üste binmesin
        orta = (W[i - 1]['e'] + W[i]['s']) / 2; secim[-1]['b'] = orta; a = orta
    secim.append(dict(bid=bid, c=c, a=a, b=b, i=i, j=j, r=r)); pos = j
    atlanan = ' '.join(x['w'] for x in W[secim[-2]['j'] if len(secim) > 1 else 0:i])
    if b - a > .55 * L + 1.8: rapor.append(f'UZUN! {bid} {b - a:.1f} sn / {L} kelime: içinde ikinci okuma olabilir')
    rapor.append(f"{bid} {a:7.2f}-{b:7.2f} benz {r:.2f} | {' '.join(x['w'] for x in W[i:j])}" + (f"\n      atlanan: {atlanan}" if atlanan else ''))
# cümle içi temizlik: kelime olmayan ses parçaları (nefes, öksürük) ve 0,7 sn'den uzun duraklar
RAPOR_A = []
def adalar(a, b):
    """a..b içindeki ses adaları: en az 0,12 sn sessizlikle ayrılmış SES çerçeve dizileri (saniye)."""
    out = []; k = int(a * 100); n = min(_nf, int(b * 100)); bas = None; bos = 0
    for q in range(k, n):
        if SES[q]:
            if bas is None: bas = q
            bos = 0; son = q
        elif bas is not None:
            bos += 1
            if bos >= 12: out.append((bas / 100, (son + 1) / 100)); bas = None
    if bas is not None: out.append((bas / 100, (son + 1) / 100))
    return out
def kirinti(a, b):
    """Kelime olmayan kısa ses kırıntıları ('he', kelime kuyruğu, dil şaklaması): kenarda 0,3 sn'den kısa ve
    sessizlikle ayrılmış adalar; içeride 0,22 sn'den kısa ve iki yanı 0,2 sn sessiz adalar."""
    ad = adalar(a, b); at = []
    if len(ad) < 2: return at
    for q, (x, y) in enumerate(ad):
        once = x - ad[q - 1][1] if q else 9; sonra = ad[q + 1][0] - y if q + 1 < len(ad) else 9
        kenar = q == 0 or q == len(ad) - 1
        if (kenar and y - x < .3 and min(once, sonra) >= .12) or (y - x < .22 and once >= .2 and sonra >= .2):
            at.append((x - .01, y + .01))
    return at
def parcala(a, b, i, j):
    a, b = kirp(a, b)
    parca = [[a, b]]
    for g0, g1 in kirinti(a, b):
        parca = [[x, y] for x, y in parca if y <= g0 or x >= g1] + [[x, g0] for x, y in parca if x < g0 < y] + [[g1, y] for x, y in parca if x < g1 < y]
        RAPOR_A.append((round(g0, 2), round(g1, 2)))
    for g0, g1 in gurultu(a, b):                                   # nefes/öksürük: çıkar
        parca = [[x, y] for x, y in parca if y <= g0 or x >= g1] + [[x, g0] for x, y in parca if x < g0 < y] + [[g1, y] for x, y in parca if x < g1 < y]
        RAPOR_G.append((round(g0, 2), round(g1, 2)))
    for s0, e0 in SIL:
        if e0 - s0 > .7 and s0 > a + .1 and e0 < b - .1:          # uzun durağı 0,45 sn'ye indir
            orta = (s0 + e0) / 2; kes = (orta - (e0 - s0) / 2 + .22, orta + (e0 - s0) / 2 - .22)
            parca = [[x, y] for x, y in parca if y <= kes[0] or x >= kes[1]] + [[x, kes[0]] for x, y in parca if x < kes[0] < y] + [[kes[1], y] for x, y in parca if x < kes[1] < y]
    return sorted(genislet(x, y) for x, y in parca if y - x > .05)
def genislet(x, y):
    """Kelimenin başını/kuyruğunu kesmemek için kenarı gerçek sessizliğe (art arda 4 çerçeve -50 dB altı) kadar uzat:
    başta en çok 0,15, sonda en çok 0,35 sn. Kenardaki seviyeden yüksek yeni bir ses (nefes, sonraki kelime) gelirse dur."""
    k = int(x * 100); ust = DB[k:k + 6].max() + 2; n = 0
    while k > 4 and n < 15 and not (DB[k - 4:k] < -50).all() and DB[k - 1] <= ust: k -= 1; n += 1
    j = min(_nf - 5, int(y * 100)); ust = DB[max(0, j - 5):j + 1].max() + 2; n = 0
    while j < _nf - 5 and n < 35 and not (DB[j + 1:j + 5] < -50).all() and DB[j + 1] <= ust: j += 1; n += 1
    return [min(x, k / 100 - .02), max(y, j / 100 + .05)]
BIRLESEN = []
# Aynı okumada art arda (arada gerçek durak olmadan) söylenmiş cümleleri bölme: araya sessizlik koymak tekleme yaratır.
_bir = []
for s_ in secim:
    p_ = _bir[-1] if _bir else None
    if p_ and p_['bid'] == s_['bid'] and -0.05 <= s_['a'] - p_['b'] < 0.25:
        p_['b'] = s_['b']; p_['j'] = s_['j']; p_['c'] += ' ' + s_['c']; BIRLESEN.append(round(s_['a'], 2))
    else: _bir.append(dict(s_))
secim = _bir
out = []; yeni = []; t = 0.0; onceki_blok = None; bloklar = {}
_uz = [(s0, e0) for s0, e0 in SIL if e0 - s0 > 1.0]
_od = min(_uz, key=lambda z: np.sqrt(np.mean(A[int((z[0] + .2) * SR):int((z[1] - .2) * SR)] ** 2))) if _uz else (0, .5)
ODA = A[int((_od[0] + .2) * SR):int((_od[1] - .2) * SR)].copy() if _uz else np.zeros(SR // 2, np.float32)
_oq = [0]
def oda(n):
    r = np.resize(np.roll(ODA, -_oq[0]), n); _oq[0] = (_oq[0] + n) % len(ODA); return r
def ekle(x):
    global t
    out.append(x); t += len(x) / SR
for s in secim:
    if onceki_blok is not None:
        ekle(oda(int((1.4 if s['bid'] != onceki_blok else .38) * SR)))
    bloklar.setdefault(s['bid'], [t, None])
    for x, y in parcala(s['a'], s['b'], s['i'], s['j']):
        seg = A[int(x * SR):int(y * SR)].copy(); f = min(int(.02 * SR), len(seg) // 3); g = min(int(.06 * SR), len(seg) // 3)
        if f: r = np.linspace(0, 1, f); seg[:f] = seg[:f] * r + oda(f) * (1 - r)
        if g: r = np.linspace(1, 0, g); seg[-g:] = seg[-g:] * r + oda(g) * (1 - r)
        for q in range(s['i'], s['j']):
            if W[q]['e'] > x + .02 and W[q]['s'] < y and not any(z[2] is W[q]['w'] and z[4] == q for z in yeni):
                yeni.append([round(t + max(W[q]['s'], x) - x, 2), round(t + min(W[q]['e'], y) - x, 2), W[q]['w'], 1.0, q])
        ekle(seg)
    bloklar[s['bid']][1] = t; onceki_blok = s['bid']
y = np.concatenate(out)
o = os.path.join(os.path.dirname(src), f'omer{ad}-kurgu.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', o], input=y.tobytes())
yeni = [z[:4] for z in yeni]
json.dump(yeni, open(os.path.join(os.path.dirname(src), f'w{ad}.json'), 'w'), ensure_ascii=False)
vm = {bid_: dict(file=os.path.relpath(o, KOK), words=os.path.relpath(os.path.join(os.path.dirname(src), f'w{ad}.json'), KOK), a=round(max(0, a - .05), 3), b=round(b + .05, 3)) for bid_, (a, b) in bloklar.items()}
json.dump(vm, open(os.path.join(KOK, 'voice_map.json'), 'w'), ensure_ascii=False, indent=1)
open(os.path.join(KOK, 'kurgu_rapor.txt'), 'w').write('\n'.join(rapor) + '\nçıkarılan kırıntılar (ham kayıtta): ' + str(RAPOR_A) + '\nbirleştirilen bitişik cümleler (ham kayıtta): ' + str(BIRLESEN) + '\nçıkarılan nefes/gürültü (ham kayıtta): ' + str(RAPOR_G) + '\n')
print('\n'.join(rapor)); print(o, round(len(y) / SR, 1), 'sn,', len(vm), 'blok')
# son süpürme: kurgudan sonra kalan tek tük nefes/ağız seslerini sessize çevir
subprocess.run([sys.executable, os.path.join(KOK, 'nefes.py'), o, o + '.n.wav', '--sil'], check=True, stdout=subprocess.DEVNULL)
os.replace(o + '.n.wav', o)
