# Theseus sesli sürüm: zaman çizelgesi Ömer'in kayıtlarından kurulur.
# Kayıtların hangi parçası hangi sahneye ait: voice_map.json (elle düzeltilebilir).
# voice_map.json'da olmayan sahne sessiz kalır, tahmini süre + altyazıyla gösterilir (ör. V. bölüm).
import sys, os, json, math, re
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HERE = os.path.join(BASE, 'sesli')
sys.path.insert(0, BASE); os.chdir(BASE)
sys.argv_saved = sys.argv; sys.argv = ['x']
import plan2 as P
sys.argv = sys.argv_saved
FPS = P.FPS
LEAD = 0.15      # kesme, sesten bu kadar önce
GAP = 0.40       # cümle bitince bir sonraki sahneye kadar nefes
FIRST_LEAD = 0.7 # videonun başında ilk sesten önce
CHAPTER = 2.4
VM = json.load(open(os.path.join(HERE, 'voice_map.json')))
def snap(x): return round(x * FPS) / FPS

def chunks_of(txt):
    sents = [x.strip() for x in re.split(r'(?<=[.?!])\s+', txt) if x.strip()]
    chunks = []
    for se in sents:
        ws = se.split()
        if len(ws) <= 15: chunks.append(se)
        else:
            n = math.ceil(len(ws) / 13); k = math.ceil(len(ws) / n)
            for i in range(0, len(ws), k): chunks.append(' '.join(ws[i:i + k]))
    return chunks

WCACHE = {}
def caps_voiced(txt, v, at):
    # altyazı parçaları, kayıttaki kelime zamanlarına oturtulur
    if v['words'] not in WCACHE: WCACHE[v['words']] = json.load(open(v['words']))
    ws = [w for w in WCACHE[v['words']] if v['a'] - 0.05 <= w[0] <= v['b']]
    ch = chunks_of(v.get('text', txt)); tot = sum(len(c.split()) for c in ch); out = []; cum = 0
    for i, c in enumerate(ch):
        n = len(c.split())
        i0 = min(len(ws) - 1, round(cum / tot * len(ws))); i1 = max(i0 + 1, min(len(ws), round((cum + n) / tot * len(ws))))
        x = at + ws[i0][0] - v['a']; y = at + ws[i1 - 1][1] - v['a']
        if i == len(ch) - 1: y = at + (v['b'] - v['a'])
        out.append((x, y + 0.1, c)); cum += n
    for k in range(len(out) - 1):  # boşluk/üst üste binme olmasın
        out[k] = (out[k][0], min(out[k][1], out[k + 1][0] - 0.02), out[k][2])
    return out

def caps_for(txt, t0, D):
    sents = [x.strip() for x in re.split(r'(?<=[.?!])\s+', txt) if x.strip()]
    chunks = []
    for se in sents:
        ws = se.split()
        if len(ws) <= 15: chunks.append(se)
        else:
            n = math.ceil(len(ws) / 13); k = math.ceil(len(ws) / n)
            for i in range(0, len(ws), k): chunks.append(' '.join(ws[i:i + k]))
    tot = sum(len(c.split()) for c in chunks); u = t0 + 0.15; span = D - 0.3; out = []
    for c in chunks:
        dd = span * len(c.split()) / tot; out.append((u, u + dd - 0.05, c)); u += dd
    return out

def build():
    tl = []; caps = []; voice = []; t = 0.0; first = True
    for item in P.L:
        sid, shots = item[0], item[1]
        txt = P.TXT.get(sid, '')
        lead = 0.0
        if sid.startswith('c'):
            D = CHAPTER
        elif sid in VM:
            v = VM[sid]; lead = FIRST_LEAD if first else LEAD
            D = lead + (v['b'] - v['a']) + GAP
            voice.append(dict(sid=sid, file=v['file'], a=v['a'], b=v['b'], at=t + lead))
            caps += caps_voiced(txt, v, t + lead)
        else:
            D = len(txt.split()) / P.WPS + 0.5
            caps += caps_for(txt, t, D)
        if len(item) > 2: D = max(D, item[2])
        first = False
        D = snap(D)
        tw = sum(s.get('w', 1) for s in shots); u = t
        for i, s in enumerate(shots):
            d = D * s.get('w', 1) / tw if i < len(shots) - 1 else t + D - u
            s2 = dict(s); s2['start'] = u; s2['dur'] = d; s2['sid'] = sid
            tl.append(s2); u += d
        t = snap(t + D)
    return tl, caps, voice, t

TL, CAPS, VOICE, TOTAL = build()
P.TL = TL; P.CAPS = CAPS; P.TOTAL = TOTAL
FIRST = {}
for s in TL: FIRST.setdefault(s['sid'], s)
def st(sid): return FIRST[sid]['start']
# bölüm parçaları: her bölüm kartından bir sonrakine kadar ayrı render edilir
SEGS = []
cuts = [0.0] + [st(c) for c in ('c2', 'c3', 'c4', 'c5')] + [TOTAL]
for i in range(len(cuts) - 1): SEGS.append((cuts[i], cuts[i + 1]))

def seg_key(a, b):
    import hashlib
    sl = [dict({k: v for k, v in s.items() if k not in ('start',)}, start=round(s['start'] - a, 4)) for s in TL if a <= s['start'] < b]
    cp = [(round(x - a, 3), round(y - a, 3), c) for x, y, c in CAPS if a <= x < b]
    h = hashlib.sha1(json.dumps([sl, cp, round(b - a, 4), os.path.getmtime(os.path.join(BASE, 'plan2.py')), os.path.getmtime(os.path.join(BASE, 'r2.py'))], ensure_ascii=False, default=str).encode()).hexdigest()[:12]
    return h

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'info'
    if cmd == 'info':
        print('toplam', round(TOTAL, 2), 'sn', 'sesli sahne', len(VOICE), 'sessiz (altyazılı) sahne', len({s['sid'] for s in TL}) - len(VOICE) - 5)
        for i, (a, b) in enumerate(SEGS): print('parça', i, round(a, 2), round(b, 2), seg_key(a, b))
        miss = [it[0] for it in P.L if not it[0].startswith('c') and it[0] not in VM]
        print('sesi olmayan:', ' '.join(miss))
    elif cmd == 'segs':
        for i, (a, b) in enumerate(SEGS): print(i, repr(a), repr(b), seg_key(a, b))
    elif cmd == 'render':
        P.render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
    elif cmd == 'sheet':
        from PIL import Image, ImageDraw
        idx = [int(x) for x in sys.argv[2].split(',')]; out = sys.argv[3]
        tw, th = 480, 270; sh_ = Image.new('RGB', (tw * 4, th * math.ceil(len(idx) / 4)))
        for j, i in enumerate(idx):
            s = TL[i]; fr = P.frame_at(s['start'] + s['dur'] * 0.75).resize((tw, th))
            ImageDraw.Draw(fr).text((6, 4), f"{i} {s['sid']}", fill=(255, 255, 0))
            sh_.paste(fr, ((j % 4) * tw, (j // 4) * th))
        sh_.save(out, quality=72)
