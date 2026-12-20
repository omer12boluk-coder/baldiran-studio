# Ata Shorts 1 (20 Ara): "Vahşileştiler mi?" — uzun videodan dikey kesit, Ömer'in sesi + tek parça ada müziği.
import os, sys, json, subprocess, wave, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(H, '..', 'kurgu'); sys.path.insert(0, K)
os.chdir(K); import satir
Z = satir.zaman(); TX = {l['id']: l['txt'] for l in satir.satirlar()}
FN = os.path.join(H, '..', '..', 'theseus', 'fonts') + '/'
SR = 48000; PRE, POST = 0.15, 0.35
# (ilk satır, son satır, görüntü kaynağı: None = uzun video, yoksa film klibi)
SEGS = [('1.37', '1.40', 'film/boyalisef.mp4'), ('2.22', '2.27', None), ('2.28', '2.28', None),
        ('2.57', '2.61', None), ('3.51', '3.60', None), ('3.68', '3.68', None)]
END = 3.5
ids = list(TX)
segs = []
for a, b, v in SEGS:
    t0, t1 = Z[a][0] - PRE, Z[b][1] + POST
    lines = [i for i in ids[ids.index(a):ids.index(b) + 1] if i in Z and TX[i].strip()]
    segs.append((t0, t1, v, lines))
BODY = sum(t1 - t0 for t0, t1, _, _ in segs); TOT = BODY + END
print('gövde', round(BODY, 2), 'toplam', round(TOT, 2))
# ---- görüntü: parçaları kes, birleştir
cmd = ['ffmpeg', '-y', '-v', 'error']; fl = []
for k, (t0, t1, v, _) in enumerate(segs):
    src, ss = (v, 0.0) if v else ('ata_altyazisiz_kapanisli.mp4', t0)
    cmd += ['-ss', '%.3f' % ss, '-t', '%.3f' % (t1 - t0), '-i', src]
    fl.append('[%d:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1,setpts=PTS-STARTPTS[v%d]' % (k, k))
fl.append(''.join('[v%d]' % k for k in range(len(segs))) + 'concat=n=%d:v=1:a=0[v]' % len(segs))
subprocess.run(cmd + ['-filter_complex', ';'.join(fl), '-map', '[v]', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-an', os.path.join(H, 'cut.mp4')], check=True)
# ---- ses: Ömer'in sesi parçalar + sürekli ada müziği
def load(p, af=None):
    c = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
V = load('voice.wav'); N = int(TOT * SR); vo = np.zeros((N, 2), np.float32); u = 0
for t0, t1, _, _ in segs:
    s = V[int(t0 * SR):int(t1 * SR)].copy(); n = len(s); k = int(0.04 * SR)
    s[:k] *= np.linspace(0, 1, k)[:, None]; s[-k:] *= np.linspace(1, 0, k)[:, None]
    vo[u:u + n] += s[:N - u]; u += n
m = load('muzik/ada_dune.mp3'); m /= np.sqrt(np.mean(m[:SR * 60] ** 2)) + 1e-9
m = np.concatenate([m] * 2)[int(20 * SR):int(20 * SR) + N]
def mavg(x, w):
    c = np.cumsum(np.concatenate([np.zeros(w // 2 + 1), x, np.zeros(w)])); return (c[w:w + len(x)] - c[:len(x)]) / w
en = np.sqrt(mavg(vo[:, 0].astype(np.float64) ** 2, int(0.05 * SR))); act = np.clip(mavg((en > 0.02).astype(float), int(0.35 * SR)) * 1.5, 0, 1)
g = 10 ** (-24 / 20) * (1 - 0.55 * act); g[int(BODY * SR):] = 10 ** (-20 / 20)
fo = int(3 * SR); g[-fo:] *= np.linspace(1, 0, fo); fi = int(0.5 * SR); g[:fi] *= np.linspace(0.3, 1, fi)
mix = vo + m * g[:, None].astype(np.float32); pk = np.abs(mix).max()
if pk > 0.97: mix *= 0.97 / pk
w = wave.open(os.path.join(H, 'mix.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
# ---- altyazı
def ts(t):
    t = max(0, t); return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)
caps = []; u = 0.0
for t0, t1, _, ls in segs:
    for i in ls:
        x, y = Z[i]; c = TX[i].strip(); wds = c.split(); n = len(wds); k = max(1, round(n / 4)); sz = -(-n // k)
        parts = [' '.join(wds[j:j + sz]) for j in range(0, n, sz)]; tl = sum(len(p) for p in parts); s = x
        for p in parts:
            d = (y - x) * len(p) / tl; caps.append((u + s - t0, u + s - t0 + d - 0.02, p)); s += d
    u += t1 - t0
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', '', '[V4+ Styles]',
 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 'Style: Cap,Fira Sans,72,&H00D4E6EF,&H00D4E6EF,&H00100A0A,&H80000000,1,0,0,0,100,100,0,0,1,5,2,8,60,60,1440,1',
 'Style: Sub,Anton,64,&H00D4E6EF,&H00D4E6EF,&H00100A0A,&H80000000,0,0,0,0,100,100,2,0,1,4,2,8,60,60,250,1',
 'Style: Title,Anton,150,&H002828D6,&H002828D6,&H00100A0A,&H80000000,0,0,0,0,100,100,1,0,1,6,3,8,40,40,330,1',
 '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
ass.append('Dialogue: 0,%s,%s,Sub,,0,0,0,,GERÇEK SİNEKLERİN TANRISI' % (ts(0), ts(BODY)))
ass.append('Dialogue: 0,%s,%s,Title,,0,0,0,,VAHŞİLEŞTİLER Mİ?' % (ts(0), ts(BODY)))
for x, y, c in caps: ass.append('Dialogue: 1,%s,%s,Cap,,0,0,0,,%s' % (ts(x), ts(y), c))
open(os.path.join(H, 'caps.ass'), 'w').write('\n'.join(ass) + '\n')
# ---- bitiş kartı
from PIL import Image, ImageDraw, ImageFont
im = Image.new('RGBA', (1080, 1920), (14, 12, 12, 255)); d = ImageDraw.Draw(im); CR = (239, 230, 212); RD = (214, 40, 40)
def ct(y, s, f, c):
    d.text(((1080 - d.textlength(s, font=f)) / 2, y), s, font=f, fill=c)
ct(600, 'Peki Golding bu romanı', ImageFont.truetype(FN + 'FiraSans-SemiBold.ttf', 60), CR)
ct(680, 'neden yazdı?', ImageFont.truetype(FN + 'FiraSans-SemiBold.ttf', 60), CR)
d.line([(390, 820), (690, 820)], fill=RD, width=5)
ct(870, 'Tamamı kanalda:', ImageFont.truetype(FN + 'FiraSans-Regular.ttf', 52), CR)
ct(945, 'Gerçek Sineklerin Tanrısı', ImageFont.truetype(FN + 'Cardo-Italic.ttf', 78), CR)
fb = ImageFont.truetype(FN + 'FiraSans-Bold.ttf', 50); s = 'UZUN VİDEOYU İZLE'; w_ = d.textlength(s, font=fb)
d.rounded_rectangle([(540 - w_ / 2 - 44, 1110), (540 + w_ / 2 + 44, 1210)], 50, fill=RD); d.text((540 - w_ / 2, 1128), s, font=fb, fill=CR)
ct(1300, 'BALDIRAN', ImageFont.truetype(FN + 'FiraSans-Bold.ttf', 36), CR)
im.save(os.path.join(H, 'end.png'))
json.dump({'TOT': round(TOT, 3), 'body': round(BODY, 3)}, open(os.path.join(H, 'meta.json'), 'w'))
print('ok', len(caps), 'altyazı')
