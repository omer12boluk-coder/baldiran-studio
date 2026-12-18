# Kayıttaki yarım kalan/tekrarlanan okumaları keser: ses/omer11-temiz.m4a + w11.json (kelime zamanları kaydırılmış).
import json, subprocess, numpy as np, os
KOK = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(KOK, '..', 'ses')
KES = [(197.4, 210.5), (320.08, 346.98), (428.9, 437.5), (446.2, 450.3), (461.4, 466.46), (470.3, 482.9), (517.0, 521.0), (770.9, 773.7)]
SR = 48000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(S, 'omer01-islenmis.m4a'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.float32); X = 0.012; nX = int(X * SR)
parts = []; t = 0.0
for s, e in KES + [(len(a) / SR, None)]:
    parts.append((t, s)); t = e if e else 0
out = []
for i, (s, e) in enumerate(parts):
    seg = a[int(s * SR):int(e * SR)].copy()
    if i: seg[:nX] *= np.linspace(0, 1, nX)
    if i < len(parts) - 1: seg[-nX:] *= np.linspace(1, 0, nX)
    out.append(seg)
y = np.concatenate(out)
p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', '192k', os.path.join(S, 'omer11-temiz.m4a')], input=y.tobytes())
def kay(x):
    k = 0.0
    for s, e in KES:
        if x >= e: k += e - s
        elif x > s: return None
    return x - k
w = json.load(open(os.path.join(S, 'w01.json'))); w2 = []
for s, e, ww, pr in w:
    s2 = kay(s)
    if s2 is None: continue
    e2 = kay(e)
    if e2 is None: e2 = s2 + 0.3
    w2.append([round(s2, 2), round(e2, 2), ww, pr])
json.dump(w2, open(os.path.join(S, 'w11.json'), 'w'), ensure_ascii=False)
print(round(len(y) / SR, 1), 'sn', len(w2), 'kelime')
