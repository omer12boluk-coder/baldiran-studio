# Cioran: Ömer'in kayıtlarını (ses/omerNN-islenmis.m4a) bloklara eşler, montaj/voice_map.json'a yazar.
# Kullanım: python3 kayit_ekle.py ../ses/omer01-islenmis.m4a [...] [--yeniden]
# Önce faster-whisper (small, tr) ile kelime zamanlı yazıya döker (ses/wNN.json), sonra her bloğun
# kayıttaki SON temiz okumasını bulur (tekrarlanan cümlelerde sonuncusu alınır). Eşlenmiş bloklara dokunmaz.
import sys, os, json, re, difflib
KOK = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KOK)
from bloklar import BLOKLAR
args = [a for a in sys.argv[1:] if not a.startswith('--')]; FORCE = '--yeniden' in sys.argv
VMP = os.path.join(KOK, 'voice_map.json'); VM = json.load(open(VMP)) if os.path.exists(VMP) else {}
ones = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz']; tens = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan']
def n2t(n):
    if n == 0: return 'sıfır'
    s = ''
    if n >= 1000: s += ('' if n // 1000 == 1 else n2t(n // 1000)) + 'bin'; n %= 1000
    if n >= 100: s += ('' if n // 100 == 1 else ones[n // 100]) + 'yüz'; n %= 100
    return s + tens[n // 10] + ones[n % 10]
TR = str.maketrans('çğıöşüâîû', 'cgiosuaiu')
def norm(t):
    t = t.replace('İ', 'i').replace('I', 'ı').lower()
    t = re.sub(r'\d+', lambda m: ' ' + n2t(int(m.group())) + ' ', t)
    t = t.translate(TR); t = re.sub(r"[^a-z ]", ' ', t); return ' '.join(t.split())
def transcribe(path, wj):
    if os.path.exists(wj): return
    from faster_whisper import WhisperModel
    m = WhisperModel('small', compute_type='int8')
    import subprocess, numpy as np                       # av sürümü uyumsuz: sesi ffmpeg ile 16 kHz diziye çevir
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language='tr', word_timestamps=True, condition_on_previous_text=False)
    json.dump([[round(w.start, 2), round(w.end, 2), w.word.strip(), round(w.probability, 2)] for s in segs for w in s.words], open(wj, 'w'), ensure_ascii=False)
def rakamlari_ac(wj):
    """'1961'de' gibi rakamlı kelimeleri metindeki gibi yazıya çevirir (bin dokuz yüz altmış birde), süreyi kelimelere böler.
    Böylece plan.py'deki çapalar ('bin', 'yüzde' ...) kayıtta da bulunur."""
    ws = json.load(open(wj)); out = []; deg = False
    for s, e, w, p in ws:
        m = re.match(r"^(\d+)(?:'(\w+))?([.,?!]*)$", w) or re.match(r"^%(\d+)(?:'(\w+))?([.,?!]*)$", w)
        if not m: out.append([s, e, w, p]); continue
        sayi = int(m.group(1)); ek = m.group(2) or ''
        if sayi >= 1000 and sayi < 2100: parca = ['bin'] + ([] if sayi % 1000 < 100 else (([] if sayi % 1000 // 100 == 1 else [ones[sayi % 1000 // 100]]) + ['yüz'])) + [x for x in (tens[sayi % 100 // 10], ones[sayi % 10]) if x]
        else: parca = n2t(sayi) and [n2t(sayi)]
        if w.startswith('%'): parca = ['yüzde'] + parca
        if ek: parca[-1] = parca[-1] + ek
        parca[-1] += m.group(3); d = (e - s) / len(parca); deg = True
        out += [[round(s + i * d, 2), round(s + (i + 1) * d, 2), x, p] for i, x in enumerate(parca)]
    if deg: json.dump(out, open(wj, 'w'), ensure_ascii=False)
W = []
for k, path in enumerate(args):
    path = os.path.abspath(path); ad = os.path.basename(path).split('-')[0].rsplit('.', 1)[0].replace('omer', '')
    wj = os.path.join(os.path.dirname(path), 'w' + ad + '.json'); transcribe(path, wj); rakamlari_ac(wj)
    for s, e, w, p in json.load(open(wj)):
        n = norm(w)
        if n: W.append(dict(file=path, words=wj, s=s, e=e, w=w, n=n, T=s + k * 100000))
B = [dict(sid=b['id'], text=' '.join(b['metin'].split())) for b in BLOKLAR]
todo = [b for b in B if FORCE or b['sid'] not in VM]
pos = 0
for b in todo:
    if pos >= len(W): break
    bt = norm(b['text']); L = len(bt.split()); best = []
    for i in range(pos, len(W)):
        if W[i]['T'] > W[pos]['T'] + 140: break
        for j in range(i + max(1, int(L * .75)), min(len(W), i + int(L * 1.3) + 2) + 1):
            best.append((difflib.SequenceMatcher(None, bt, ' '.join(x['n'] for x in W[i:j]), autojunk=False).ratio(), i, j))
    if not best: continue
    m = max(r for r, _, _ in best)
    if m < 0.7: print(b['sid'], 'bulunamadı (%.2f)' % m); continue
    cand = [c for c in best if c[0] >= m - .06]; li = max(c[1] for c in cand)
    r, i, j = max([c for c in cand if W[li]['T'] - 6 <= W[c[1]]['T'] <= W[li]['T'] + 1])
    same = [w for w in W if w['file'] == W[i]['file']]
    a0, b0 = W[i]['s'], W[j - 1]['e']
    prev = max([w['e'] for w in same if w['s'] < a0 - 0.01] or [0]); nxt = min([w['s'] for w in same if w['s'] > b0 - 0.01 and w['s'] >= W[j - 1]['s'] + 0.01] or [1e9])
    VM[b['sid']] = dict(file=os.path.relpath(W[i]['file'], KOK), words=os.path.relpath(W[i]['words'], KOK),
                        a=round(max(a0 - .08, (prev + a0) / 2), 3), b=round(min(b0 + .15, (b0 + nxt) / 2), 3))
    print(b['sid'], round(a0, 2), round(b0, 2), 'benzerlik %.2f' % r, '|', ' '.join(x['w'] for x in W[i:j]))
    pos = j
json.dump(VM, open(VMP, 'w'), ensure_ascii=False, indent=1)
print('voice_map:', len(VM), 'blok sesli')
