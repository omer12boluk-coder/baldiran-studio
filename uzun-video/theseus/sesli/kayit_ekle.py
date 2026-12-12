# Yeni kayıt(lar)ı sahnelere eşler ve voice_map.json'a ekler.
# Kullanım: python3 sesli/kayit_ekle.py voice/omer449.m4a [voice/omer450.m4a ...]
# Her kayıt için önce yazıya döker (voice/w449.json), sonra metin bloklarını arar;
# her blok için kayıttaki SON temiz okumayı alır. Zaten eşlenmiş sahnelere dokunmaz (--yeniden ile ezer).
import sys, os, json, re, difflib, subprocess
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HERE = os.path.join(BASE, 'sesli')
args = [a for a in sys.argv[1:] if not a.startswith('--')]; FORCE = '--yeniden' in sys.argv
B = json.load(open(os.path.join(HERE, 'blocks.json')))
VMP = os.path.join(HERE, 'voice_map.json'); VM = json.load(open(VMP))
ones=['','bir','iki','üç','dört','beş','altı','yedi','sekiz','dokuz'];tens=['','on','yirmi','otuz','kırk','elli','altmış','yetmiş','seksen','doksan']
def n2t(n):
    if n==0:return 'sıfır'
    s=''
    if n>=1000: s+=('' if n//1000==1 else n2t(n//1000))+'bin'; n%=1000
    if n>=100: s+=('' if n//100==1 else ones[n//100])+'yüz'; n%=100
    return s+tens[n//10]+ones[n%10]
TR=str.maketrans('çğıöşüâîû','cgiosuaiu')
def norm(t):
    t=t.replace('İ','i').replace('I','ı').lower()
    t=re.sub(r'\d+',lambda m:' '+n2t(int(m.group()))+' ',t)
    t=t.translate(TR); t=re.sub(r"[^a-z ]",' ',t); return ' '.join(t.split())
def transcribe(path, wj):
    if os.path.exists(wj): return
    from faster_whisper import WhisperModel
    m = WhisperModel('small', compute_type='int8')
    segs, _ = m.transcribe(path, language='tr', word_timestamps=True, condition_on_previous_text=False)
    json.dump([[round(w.start,2), round(w.end,2), w.word.strip(), round(w.probability,2)] for s in segs for w in s.words], open(wj,'w'), ensure_ascii=False)
W = []
for k, path in enumerate(args):
    path = os.path.abspath(path); wj = os.path.join(os.path.dirname(path), 'w' + os.path.basename(path).replace('omer','').rsplit('.',1)[0] + '.json')
    transcribe(path, wj)
    for s, e, w, p in json.load(open(wj)):
        n = norm(w)
        if n: W.append(dict(file=path, words=wj, s=s, e=e, w=w, n=n, T=s + k * 100000))
todo = [b for b in B if FORCE or b['sid'] not in VM]
pos = 0
for b in todo:
    bt = norm(b['text']); L = len(bt.split()); best = []
    for i in range(pos, len(W)):
        if W[i]['T'] > W[pos]['T'] + 140: break
        for j in range(i + max(1, int(L*.75)), min(len(W), i + int(L*1.3) + 2)):
            best.append((difflib.SequenceMatcher(None, bt, ' '.join(x['n'] for x in W[i:j]), autojunk=False).ratio(), i, j))
    if not best: continue
    m = max(r for r, _, _ in best)
    if m < 0.7: print(b['t'], b['sid'], 'bulunamadı (%.2f)' % m); continue
    cand = [c for c in best if c[0] >= m - .06]; li = max(c[1] for c in cand)
    r, i, j = max([c for c in cand if W[li]['T'] - 6 <= W[c[1]]['T'] <= W[li]['T'] + 1])
    same = [w for w in W if w['file'] == W[i]['file']]
    a0, b0 = W[i]['s'], W[j-1]['e']
    prev = max([w['e'] for w in same if w['s'] < a0 - 0.01] or [0]); nxt = min([w['s'] for w in same if w['s'] > b0 - 0.01 and w['s'] >= W[j-1]['s'] + 0.01] or [1e9])
    VM[b['sid']] = dict(file=os.path.relpath(W[i]['file'], BASE), words=os.path.relpath(W[i]['words'], BASE), a=round(max(a0 - .08, (prev + a0) / 2), 3), b=round(min(b0 + .15, (b0 + nxt) / 2), 3), t=b['t'])
    print(b['t'], b['sid'], round(a0, 2), round(b0, 2), 'benzerlik %.2f' % r, '|', ' '.join(x['w'] for x in W[i:j]))
    pos = j
json.dump(VM, open(VMP, 'w'), ensure_ascii=False, indent=1)
print('voice_map:', len(VM), 'sahne sesli')
