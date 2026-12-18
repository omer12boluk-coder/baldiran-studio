# Ömer'in kaydını SADECE DURAKLARDAN keserek kurgular (konuşmanın ortasından hiç kesmez).
#   1) Kayıt, en az 0,22 sn'lik sessizliklerden "ifade"lere bölünür.
#   2) Her ifade ayrı ayrı yazıya dökülür (ifadeler.json'a önbelleğe alınır) ve metinde nereye denk geldiği bulunur.
#   3) Aynı yeri yeniden okuyan ifade gelince eski okuma(lar) atılır (yarım başlangıç, tekrar, takılma).
#   4) Metinde karşılığı olmayan ifadeler (ağız sesi, "ı", nefes, öksürük, yorum) atılır.
#   5) Ham kayıtta art arda olan ifadeler arasındaki durak OLDUĞU GİBİ kalır (kesim yok); kesim olan yerde araya
#      kayıttaki oda sesi konur, süresi cümle/blok sonuna göre ayarlanır.
# Çıktı: ses/omerNN-kurgu.wav, ses/wNN.json, montaj/voice_map.json, montaj/kurgu_rapor.txt
#   python3 kurgu2.py ../ses/omer03-islenmis.wav 13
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
def norm(t):
    t = t.replace('İ', 'i').replace('I', 'ı').lower().replace('%', ' yüzde ')
    t = re.sub(r'\d+', lambda m: ' ' + n2t(int(m.group())) + ' ', t)
    t = t.translate(TR); t = re.sub(r"[^a-z ]", ' ', t); return ' '.join(t.split())

src, ad = sys.argv[1], sys.argv[2]
SR = 48000; SES_DIR = os.path.dirname(os.path.abspath(src))
A = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
H = SR // 100; NW = int(.03 * SR); nf = (len(A) - NW) // H
DB = np.array([20 * np.log10(np.sqrt(np.mean(A[k * H:k * H + NW] ** 2)) + 1e-9) for k in range(nf)])

# ---- 1) ifadeler: -42 dB üstü konuşma; en az 22 çerçeve (0,22 sn) sessizlik ayırır
ES, ARA = -42, 22
ifade = []; bas = None; bos = 0; son = 0
for k in range(nf):
    if DB[k] > ES:
        if bas is None: bas = k
        bos = 0; son = k
    elif bas is not None:
        bos += 1
        if bos >= ARA: ifade.append([bas, son + 1]); bas = None
if bas is not None: ifade.append([bas, son + 1])

# ---- 2) yazıya dök (önbellekli)
ONB = os.path.join(SES_DIR, f'ifadeler{ad}.json')
onb = json.load(open(ONB)) if os.path.exists(ONB) else {}
model = None
for q, (x, y) in enumerate(ifade):
    key = f'{x}-{y}'
    if key in onb: continue
    if y - x < 12: onb[key] = dict(t='', w=[]); continue          # 0,12 sn'den kısa: kelime olamaz (tık, "ı")
    if model is None:
        from faster_whisper import WhisperModel; model = WhisperModel('small', compute_type='int8')
    a0 = max(0, x * H - int(.1 * SR)); a1 = min(len(A), y * H + int(.15 * SR))
    seg = A[a0:a1]; seg16 = np.interp(np.arange(0, len(seg), 3), np.arange(len(seg)), seg).astype(np.float32)
    ss, _ = model.transcribe(seg16, language='tr', beam_size=5, condition_on_previous_text=False, word_timestamps=True)
    ws = [[round(a0 / SR + w.start, 2), round(a0 / SR + w.end, 2), w.word.strip()] for s_ in ss for w in s_.words]
    onb[key] = dict(t=' '.join(w[2] for w in ws), w=ws)
    if q % 50 == 0: json.dump(onb, open(ONB, 'w'), ensure_ascii=False); print(q, '/', len(ifade), flush=True)
json.dump(onb, open(ONB, 'w'), ensure_ascii=False)

# ---- 3) metin kelimeleri
S = []   # (norm kelime, blok, cümle sonu mu, blok sonu mu)
for d in BLOKLAR:
    cs = [c.strip() for c in d['metin'].split('\n') if c.strip()]
    for ci, c in enumerate(cs):
        ws = norm(c).split()
        for wi, w in enumerate(ws):
            S.append((w, d['id'], wi == len(ws) - 1, ci == len(cs) - 1 and wi == len(ws) - 1))
SW = [s[0] for s in S]

def eslestir(ws, p):
    """İfade kelimelerinin metinde en iyi oturduğu başlangıç (p'ye yakın pencerede). -> (benzerlik, baş, son)"""
    hedef = ''.join(ws); L = len(ws); en = (0, 0, 0)
    for s in range(max(0, p - 80), min(len(SW), p + 120)):
        for LL in (L - 1, L, L + 1, L + 2):
            if LL < 1 or s + LL > len(SW): continue
            r = difflib.SequenceMatcher(None, hedef, ''.join(SW[s:s + LL]), autojunk=False).ratio()
            r -= .002 * abs(s - p)                      # eşitlikte metindeki sıraya yakın olanı seç
            if r > en[0]: en = (r, s, s + LL)
    return en

# ---- elle düzeltmeler (QA raporu, 18 Ara)
ATLA = {183345, 183797}               # 13:02 "seçenin" okumaları: daha temiz 1825.14 okuması kalsın
EK = {98863: ('ek576.m4a', 0.95, 3.95),   # "yüzde yetmiş beşi" -> Ömer'in yeniden okuması "yüzde yetmişi"
      167764: ('ek578b.m4a', 0.78, 2.48)}   # M29 "Milattan önce dört yüz dört": Ömer'in yeniden okuması (18 Ara)

rapor = []; tut = []; p = 0
for q, (x, y) in enumerate(ifade):
    if x in ATLA: rapor.append(f'ATILDI (elle) {x / 100:7.2f}'); continue
    o = onb[f'{x}-{y}']; ws = norm(o['t']).split()
    zaman = f'{x / 100:7.2f}-{y / 100:7.2f}'
    if not ws: rapor.append(f'ATILDI (kelime yok)     {zaman}'); continue
    r, s, e = eslestir(ws, p)
    kisa = len(''.join(ws)) <= 3
    onek = False
    if r < (.75 if kisa else .6):
        # istisna: hemen ardından (<=0.5 sn) gelen ifadenin metinde hemen önündeki 1-3 kelimeyse (ör. "Yılan" = "Yale'in") kalsın
        uydurma = any(k in ''.join(ws) for k in ('altyazi', 'abone', 'izlediginiz', 'tesekkur'))
        if not uydurma and q + 1 < len(ifade) and ifade[q + 1][0] - y <= 50:
            w2 = norm(onb[f'{ifade[q + 1][0]}-{ifade[q + 1][1]}']['t']).split()
            if w2:
                r2, s2, e2 = eslestir(w2, p)
                h = ''.join(ws)
                for k in (1, 2, 3):
                    if r2 < .75 or s2 - k < 0: break
                    m = ''.join(SW[s2 - k:s2])
                    if not (.6 <= len(h) / max(1, len(m)) <= 1.6): continue
                    rk = difflib.SequenceMatcher(None, h, m, autojunk=False).ratio()
                    if rk >= .5: r, s, e, onek = rk, s2 - k, s2, True; break
        if not onek:
            rapor.append(f'ATILDI (metinde yok {r:.2f}) {zaman} | {o["t"]}'); continue
        rapor.append(f'ÖN EK KABUL {zaman} | {o["t"]} <=> {" ".join(SW[s:e])}')
    # geriye düşen kısa/zayıf parça (yanlış eşleşme, kırıntı): iyi okumaları silmesin
    if not onek and s < p - 1 and (len(''.join(ws)) < 9 or r < .8 or s < p - 45):
        # istisna: yeni bir okumanın ilk parçasıysa (sonraki ifade tam bunun bittiği yerden devam ediyor) kalsın
        dev = False
        if r >= .8 and s >= p - 45:
            for q2 in range(q + 1, min(q + 4, len(ifade))):
                w2 = norm(onb[f'{ifade[q2][0]}-{ifade[q2][1]}']['t']).split()
                if not w2: continue
                r2, s2, e2 = eslestir(w2, e)
                dev = r2 >= .75 and abs(s2 - e) <= 1; break
        if not dev:
            rapor.append(f'ATILDI (geriye kısa/zayıf {r:.2f}) {zaman} | {o["t"]}'); continue
    # yeniden okuma: bu ifade, tutulanlardan birinin başladığı yerden (ya da daha önceden) başlıyorsa eskileri at
    while tut and tut[-1]['s'] >= s and tut[-1]['s'] >= p - 60:
        z = tut.pop(); rapor.append(f'ESKİ OKUMA ATILDI      {z["x"] / 100:7.2f}-{z["y"] / 100:7.2f} | {z["t"]}')
    if tut and s < tut[-1]['e'] - 1:
        z = tut[-1]
        zw = norm(z['t']).split()
        # yeni ifade öncekinin içinde geçiyorsa (bir kısmının yeniden okunması) taşma değil, tekrar
        n = len(ws); tekrar = False
        for i in range(max(1, len(zw) - n + 1)):
            if difflib.SequenceMatcher(None, ''.join(zw[i:i + n]), ''.join(ws), autojunk=False).ratio() >= .7:
                tekrar = True; break
        if s > z['s'] and r >= .9 and not tekrar and (e - s) >= 2:
            # önceki ifadenin eşleşmesi taşmış (ör. "ve öğretmen çıkıyor" + "öğrenciyi..."): ikisi de kalır
            z['e'] = s; rapor.append(f'TAŞMA KIRPILDI         {z["x"] / 100:7.2f}-{z["y"] / 100:7.2f} | {z["t"]}')
        elif s <= z['s'] + 1 or (e >= z['e'] and r >= .85 and (e - s) >= .8 * (z['e'] - z['s'])):
            tut.pop(); rapor.append(f'ESKİ OKUMA ATILDI      {z["x"] / 100:7.2f}-{z["y"] / 100:7.2f} | {z["t"]}')
        elif e > z['e'] + 1:
            # kısmen örtüşüyor ama yeni kısım da var: sadece yeni kısma göre eşleştir
            r2 = difflib.SequenceMatcher(None, ''.join(ws), ''.join(SW[s:e]), autojunk=False).ratio()
            if r2 >= .6: s = z['e']
            else: rapor.append(f'ATILDI (zaten okunmuş)  {zaman} | {o["t"]}'); continue
        else:
            rapor.append(f'ATILDI (zaten okunmuş)  {zaman} | {o["t"]}'); continue
    # ifade içinde ardışık tekrar (duraksız düzeltme): bildir
    nw = norm(o['t']).split()
    for n in (3, 2, 1):
        for i in range(len(nw) - 2 * n + 1):
            if nw[i:i + n] == nw[i + n:i + 2 * n] and not (n == 1 and len(nw[i]) <= 2 and nw[i] in ('bir', 'ne', 've')):
                rapor.append(f'DURAKSIZ TEKRAR (kesilemez) {zaman} | {o["t"]}'); break
        else: continue
        break
    tut.append(dict(q=q, x=x, y=y, s=s, e=e, r=r, t=o['t'], w=o['w'], blok=S[s][1])); p = e
    rapor.append(f'TUTULDU {zaman} [{s}-{e} {r:.2f}] {S[s][1]} | {o["t"]}  <=> {" ".join(SW[s:e])}')

# metinde hiç okunmamış kısımlar
kapsanan = set()
for z in tut: kapsanan.update(range(z['s'], z['e']))
eksik = []; i = 0
while i < len(SW):
    if i not in kapsanan:
        j = i
        while j < len(SW) and j not in kapsanan: j += 1
        if j - i >= 2: eksik.append(f'EKSİK? {S[i][1]}: {" ".join(SW[i:j])}')
        i = j
    else: i += 1

# ---- 4) birleştir
ZINCIR = ('highpass=f=75,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2,treble=g=1.5:f=9000,deesser=i=0.4,'
          'acompressor=threshold=-24dB:ratio=2.5:attack=8:release=160:makeup=3,alimiter=limit=0.89')
EKW = {98863: [[0.09, 0.77, 'Katılımcıların'], [0.77, 1.63, 'yüzde yetmişi'], [1.63, 1.75, 'o'],
               [1.75, 2.09, 'sınırı'], [2.09, 2.43, 'geçmeye'], [2.43, 2.87, 'hazırdı.']],
       167764: [[0.08, 0.36, 'Milattan'], [0.48, 0.92, 'önce'], [1.06, 1.6, 'dört yüz dört.']]}
_uz = [(ifade[k][1], ifade[k + 1][0]) for k in range(len(ifade) - 1) if ifade[k + 1][0] - ifade[k][1] > 100]
def rms(a, b): return np.sqrt(np.mean(A[a * H:b * H] ** 2)) if b > a else 1
od = min(_uz, key=lambda z: rms(z[0] + 20, z[1] - 20)) if _uz else (0, 50)
ODA = A[(od[0] + 20) * H:(od[1] - 20) * H].copy(); _oq = [0]
def oda(n):
    r = np.resize(np.roll(ODA, -_oq[0]), n); _oq[0] = (_oq[0] + n) % len(ODA); return r.astype(np.float32)

out = []; t = 0.0; kel = []; bloklar = {}
def ekle(x):
    global t
    out.append(x.astype(np.float32)); t += len(x) / SR
for n, z in enumerate(tut):
    onceki = tut[n - 1] if n else None
    bitisik = onceki is not None and z['q'] == onceki['q'] + 1 and (z['x'] - onceki['y']) <= 80
    if onceki is not None and not bitisik:
        # kesim: önceki ifadenin kuyruğu (sönüm) + oda sesi + bu ifadenin girişi
        cs, bs = S[onceki['e'] - 1][2], S[onceki['e'] - 1][3]
        hedef = 1.3 if bs else (.55 if cs else .28)
        orj = (ifade[onceki['q'] + 1][0] - onceki['y']) / 100 if onceki['q'] + 1 < len(ifade) else hedef
        bosluk = min(hedef, max(.2, orj)) if not bs else hedef
        ekle(oda(int(bosluk * SR)))
    # ifadenin sesi: kenarlar sessizliğe doğru uzatılır (kuyruk/giriş kesilmesin), komşu ifadeye taşmadan
    once_s = ifade[z['q'] - 1][1] if z['q'] else 0
    sonra_s = ifade[z['q'] + 1][0] if z['q'] + 1 < len(ifade) else nf
    if bitisik: a = onceki['_b']
    else: a = max(z['x'] - 8, (once_s + z['x']) // 2)
    sonraki = tut[n + 1] if n + 1 < len(tut) else None
    if sonraki is not None and sonraki['q'] == z['q'] + 1 and (sonraki['x'] - z['y']) <= 80:
        b = sonraki['x'] - min(8, (sonraki['x'] - z['y']) // 2)        # ham duraklama olduğu gibi kalır
    else:
        b = min(z['y'] + 30, (z['y'] + sonra_s) // 2)                   # en çok 0,3 sn sönüm
    z['_b'] = b
    seg = A[a * H:b * H].copy()
    ek_w = None
    if z['x'] in EK:
        dosya, e0, e1 = EK[z['x']]
        zin = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SES_DIR, dosya), '-af', ZINCIR,
                                            '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
        yeni = zin[int(e0 * SR):int(e1 * SR)].copy()
        def kon(v):                                   # konuşma kısmının etkin seviyesi
            fr = v[:len(v) // H * H].reshape(-1, H); r = np.sqrt((fr ** 2).mean(1)); r = r[r > np.percentile(r, 60)]
            return np.sqrt((r ** 2).mean())
        yeni *= kon(seg) / kon(yeni)
        seg = yeni; ek_w = EKW[z['x']]
        rapor.append(f'EK SES {z["x"] / 100:.2f} <- {dosya}')
    if not bitisik:
        f = min(int(.02 * SR), len(seg) // 4); rr = np.linspace(0, 1, f); seg[:f] = seg[:f] * rr + oda(f) * (1 - rr)
    if not (sonraki is not None and sonraki['q'] == z['q'] + 1 and (sonraki['x'] - z['y']) <= 80):
        g = min(int(.06 * SR), len(seg) // 4); rr = np.linspace(1, 0, g); seg[-g:] = seg[-g:] * rr + oda(g) * (1 - rr)
    bloklar.setdefault(z['blok'], [t, t])
    if ek_w is not None:
        for w in ek_w: kel.append([round(t + w[0], 2), round(t + w[1], 2), w[2], 1.0])
    else:
        for w in z['w']:
            if a / 100 <= w[0] < b / 100: kel.append([round(t + w[0] - a / 100, 2), round(t + w[1] - a / 100, 2), w[2], 1.0])
    ekle(seg); bloklar[z['blok']][1] = t

y = np.concatenate(out)

np.save(os.path.join(SES_DIR, f'_temizlik_oncesi{ad}.npy'), y.copy())
# ---- 5) cümle aralarındaki kısa ağız sesi / nefes adacıklarını oda sesine çevir
fr = y[:len(y) // H * H].reshape(-1, H); db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
taban = np.percentile(db, 5); esik = taban + 9
konusma = np.zeros(len(db), bool)
for w in kel: konusma[max(0, int(w[0] * 100) - 4):int(w[1] * 100) + 4] = True
sessiz = db < esik + 5
i = 0; temiz = []
while i < len(db):
    if sessiz[i]: i += 1; continue
    j = i
    while j < len(db):                     # adacık: en az 3 kare (30 ms) sessizlikle ayrılana kadar
        if sessiz[j] and sessiz[j:j + 3].all(): break
        j += 1
    tepe = db[i:j].max(); sure = (j - i) / 100
    if sure <= .5 and tepe < -24 and not konusma[max(0, i - 3):j + 3].any():
        a_, b_ = max(0, i - 2) * H, min(len(db), j + 1) * H
        n_ = b_ - a_; f_ = min(int(.01 * SR), n_ // 4); r_ = np.ones(n_, np.float32)
        r_[:f_] = np.linspace(1, 0, f_); r_[-f_:] = np.linspace(0, 1, f_)
        y[a_:b_] = y[a_:b_] * r_ + oda(n_) * (1 - r_)
        if tepe > -45: temiz.append(f'TEMİZLENDİ {i / 100:7.2f}-{j / 100:7.2f} tepe {tepe:.1f} dB')
    i = j
rapor += temiz
o = os.path.join(SES_DIR, f'omer{ad}-kurgu.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', o], input=y.tobytes())
json.dump(kel, open(os.path.join(SES_DIR, f'w{ad}.json'), 'w'), ensure_ascii=False)
vm = {b_: dict(file=os.path.relpath(o, KOK), words=os.path.relpath(os.path.join(SES_DIR, f'w{ad}.json'), KOK),
                a=round(max(0, a_ - .03), 3), b=round(e_ + .03, 3)) for b_, (a_, e_) in bloklar.items()}
json.dump(vm, open(os.path.join(KOK, 'voice_map.json'), 'w'), ensure_ascii=False, indent=1)
ozet = [f'ifade {len(ifade)}, tutulan {len(tut)}, süre {len(y) / SR:.1f} sn, blok {len(vm)}']
open(os.path.join(KOK, 'kurgu_rapor.txt'), 'w').write('\n'.join(ozet + rapor + eksik) + '\n')
print('\n'.join(ozet + [r for r in rapor if r.startswith(('DURAKSIZ', 'ATILDI (zaten'))] + eksik))
