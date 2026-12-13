"""Kurgu sesinden tekrar/yanlış parçaları keser; blok sınırlarını ve kelime zamanlarını yeni zamana taşır.
Kullanım: python3 ses_kes.py <kurgu-dizini>   (kesim listesi aşağıda, kurgu zamanında saniye)"""
import json, sys, subprocess, numpy as np
KES = [(86.24, 87.30, 'C22 "Anlıyorsun" (anlamı ters)'),
       (150.95, 153.75, 'C08y yarım kalan ilk deneme'),
       (363.95, 370.75, 'C42 tekrar eden cümle'),
       (420.28, 421.35, 'C13 başta kalan parça'),
       (596.65, 597.35, 'C55 başta kalan kelime')]
K = sys.argv[1].rstrip('/') + '/'
SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', K + 'kurgu-ses.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, np.float32).copy()
def yeni(t):
    d = 0.0
    for a, b, _ in KES:
        if t >= b: d += b - a
        elif t > a: d += t - a
    return t - d
parca = []; u = 0
F = int(0.012 * SR)
for a, b, _ in KES:
    seg = x[int(u * SR):int(a * SR)].copy()
    if len(seg) > F: seg[-F:] *= np.linspace(1, 0, F)
    parca.append(seg); u = b
son = x[int(u * SR):].copy()
for i in range(1, len(parca) + 1):
    s = parca[i] if i < len(parca) else son
    if len(s) > F: s[:F] *= np.linspace(0, 1, F)
y = np.concatenate(parca + [son])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', K + 'kurgu-ses-kes.wav'],
               input=y.tobytes(), check=True)
kj = json.load(open(K + 'kurgu.json'))
k2 = {bid: dict(a=round(yeni(v['a']), 3), b=round(yeni(v['b']), 3)) for bid, v in kj.items()}
json.dump(k2, open(K + 'kurgu-kes.json', 'w'), ensure_ascii=False, indent=0)
m = json.load(open(K + 'kurgu-medium.json'))
ws = []
for s in m:
    for w in s['w']:
        if any(a - 0.02 <= w[0] < b for a, b, _ in KES): continue
        ws.append([round(yeni(w[0]), 3), round(yeni(w[1]), 3), w[2].strip()])
json.dump(ws, open(K + 'kurgu-kes-words.json', 'w'), ensure_ascii=False)
print('süre', round(len(y) / SR, 2), 'kelime', len(ws))
