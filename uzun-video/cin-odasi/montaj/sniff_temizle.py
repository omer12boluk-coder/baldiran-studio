# Burun çekme / nefes / ağız sesi temizliği: verilen aralıkları yakındaki oda sesiyle değiştirir.
# Kullanım: python3 sniff_temizle.py giris.m4a olaylar.json kelimeler.json cikis.wav
# olaylar.json: [{"s":..,"e":..,"gap":..}]  (saniye, kaynak zaman çizelgesi). Süre değişmez.
import sys, json, subprocess, numpy as np
SR = 48000
gi, ev, kw, cik = sys.argv[1:5]
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', gi, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, np.float32).copy()
E = json.load(open(ev)); W = json.load(open(kw))
H = SR // 100
nf = len(x) // H
T = 10 * np.log10(np.mean(x[:nf * H].reshape(nf, H) ** 2, 1) + 1e-12)
yasak = np.zeros(nf, bool)
for w in W: yasak[max(0, int(w[0] * 100) - 5):int(w[1] * 100) + 5] = True
spans = []
for e in E:
    if 'gl' in e:  # spektral tarama: olay konuşmadan enerji çukuruyla ayrılmış; whisper'ın uzattığı kelime sonlarına güvenme
        s0 = e['s'] - 0.02; e0 = min(e['e'] + 0.03, e['e'] + e['gr'] - 0.07)
    else:
        pe = max([w[1] for w in W if w[1] <= e['s'] + 0.05], default=0)
        s0 = max(e['s'] - 0.03, pe + 0.04)
        e0 = min(e['e'] + 0.03, e['e'] + e.get('gap', 1) - 0.03)
    spans.append((s0, e0))
    yasak[int(s0 * 100) - 2:int(e0 * 100) + 2] = True
y = x.copy(); rap = []
XF = int(0.02 * SR)
for s0, e0 in spans:
    a, b = int(s0 * SR), int(e0 * SR); L = b - a + 2 * XF
    nl = L // H + 2
    hedef = np.median(np.r_[T[int(s0 * 100) - 12:int(s0 * 100) - 2], T[int(e0 * 100) + 1:int(e0 * 100) + 3]])
    best = None
    for r in range(1, 1200):
        for sg in (-1, 1):
            fi = int(s0 * 100) + sg * r
            if fi < 0 or fi + nl >= nf or yasak[fi:fi + nl].any(): continue
            seg = T[fi:fi + nl]
            if seg.max() > -52: continue
            sc = abs(np.mean(seg) - min(hedef, -56)) + 0.002 * r
            if best is None or sc < best[0]: best = (sc, fi)
        if best and r > 300: break
    fi = best[1]; d = y[fi * H:fi * H + L].copy()
    d *= 1.0
    ramp = np.sin(np.linspace(0, np.pi / 2, XF)) ** 2
    o = y[a - XF:b + XF].copy()
    m = np.ones(L); m[:XF] = 1 - ramp; m[-XF:] = ramp  # m: orijinalin ağırlığı
    m[XF:-XF] = 0
    y[a - XF:b + XF] = o * np.sqrt(m) + d * np.sqrt(1 - m)
    rap.append(dict(s=round(s0, 3), e=round(e0, 3), donor=fi / 100, hedef=round(float(hedef), 1)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', cik],
               input=y.astype(np.float32).tobytes(), check=True)
json.dump(rap, open(cik + '.json', 'w'), indent=1)
print(len(rap), 'aralık temizlendi')
