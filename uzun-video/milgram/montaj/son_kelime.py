# Metindeki her cümlenin son kelimesini kontrol dökümüyle karşılaştırır (kırpılan/eksik kelime bulur).
# python3 son_kelime.py bloklar.py kontrol.json
import sys, re, json, difflib, importlib.util
sp = importlib.util.spec_from_file_location('b', sys.argv[1]); b = importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
def nrm(w): return re.sub(r"[^a-zçğıöşü0-9]", '', w.lower().replace('İ', 'i').replace('I', 'ı'))
cumle = []
for d in b.BLOKLAR:
    bid, metin = d['id'], d['metin']
    for c in metin.split('\n'):
        if c.strip(): cumle.append((bid, c.strip()))
M = []; idx = []
for k, (bid, c) in enumerate(cumle):
    ws = [nrm(w) for w in c.split() if nrm(w)]
    for q, w in enumerate(ws): M.append(w); idx.append((k, q == len(ws) - 1))
K = json.load(open(sys.argv[2])); T = [nrm(w[2]) for w in K]
sm = difflib.SequenceMatcher(None, M, T, autojunk=False)
es = {}
for a, b_, n in sm.get_matching_blocks():
    for q in range(n): es[a + q] = b_ + q
for p, (k, son) in enumerate(idx):
    if not son: continue
    if p in es: continue
    # eşleşmeyen son kelime: dökümde en yakın komşuya bak
    on = max([x for x in es if x < p], default=None); t0 = es[on] + 1 if on is not None else 0
    duyulan = ' '.join(w[2] for w in K[t0:t0 + 2]); zaman = K[t0][0] if t0 < len(K) else -1
    print(f'{cumle[k][0]} @{zaman}: metin "{M[p]}" — duyulan "{duyulan}" | {cumle[k][1][-60:]}')
