# Theseus Short 1: "Sokrates'in ölümünü geciktiren gemi" — uzun videodan dikey kesit, Ömer'in kendi sesi.
import os, sys, json, re, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.environ.setdefault('SFXDIR', 'snd_v6/')
OUT = 'short1/'
SRC = open('sesli/vmix.py').read()
SRC = SRC[:SRC.index('out = voice + music + sfx')]
G = {'__file__': os.path.abspath('sesli/vmix.py')}
exec(compile(SRC, 'vmix', 'exec'), G)
V = G['V']; SR = G['SR']; voice = G['voice']; sfx = G['sfx']; db = G['db']; load = G['load']
# (uzun video zamanı başlangıç, bitiş, altyazı yerine geçecek metin ya da None)
SEGS = [
    (149.08, 153.22, 'Bu gemi, felsefe tarihinin en ünlü ölümünü bir ay geciktirdi.'),
    (36.40, 37.95, None),
    (107.95, 110.95, None),
    (125.38, 135.60, None),
    (135.85, 148.30, None),
    (153.40, 158.20, None),
    (160.85, 166.90, None),
]
END = 3.2
TOT = sum(b - a for a, b, _ in SEGS) + END
print('süre', round(TOT, 2))
# ---- altyazılar
caps = []; u = 0.0
for a, b, over in SEGS:
    if over:
        chunks = [(a, b - 0.25, over)]
    else:
        chunks = [(max(x, a), min(y, b), c) for x, y, c in V.CAPS if x < b - 0.2 and y > a + 0.2]
    for x, y, c in chunks:
        if c.startswith('Plutarkhos’tan dört yüz yıl önce, '):
            c = 'Sokrates’in öğrencisi Platon da bu gemiden söz ediyor.'
        w = c.split(); n = len(w); k = max(1, round(n / 4.5)); size = -(-n // k)
        parts = [' '.join(w[i:i + size]) for i in range(0, n, size)]
        tl = sum(len(p) for p in parts); s = x
        for p in parts:
            d = (y - x) * len(p) / tl
            caps.append((u + s - a, u + s - a + d - 0.03, p)); s += d
    u += b - a
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return '%d:%02d:%05.2f' % (h, m, s)
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', '',
 '[V4+ Styles]',
 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 'Style: Cap,Fira Sans,70,&H00D4E6EF,&H00D4E6EF,&H00120E0E,&H80000000,1,0,0,0,100,100,0,0,1,5,2,8,70,70,1240,1',
 'Style: Brand,Fira Sans,34,&H00D4E6EF,&H00D4E6EF,&H00120E0E,&H00000000,1,0,0,0,100,100,10,0,1,3,0,8,60,60,250,1',
 'Style: Title,Anton,92,&H005CB2DE,&H005CB2DE,&H00120E0E,&H80000000,0,0,0,0,100,100,1,0,1,5,2,8,60,60,310,1',
 '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
body = TOT - END
ass.append('Dialogue: 0,%s,%s,Brand,,0,0,0,,BALDIRAN' % (ts(0), ts(body)))
ass.append('Dialogue: 0,%s,%s,Title,,0,0,0,,SOKRATES’İN ÖLÜMÜNÜ\\NGECİKTİREN GEMİ' % (ts(0), ts(body)))
for x, y, c in caps:
    ass.append('Dialogue: 1,%s,%s,Cap,,0,0,0,,%s' % (ts(x), ts(y), c))
open(OUT + 'caps.ass', 'w').write('\n'.join(ass) + '\n')
json.dump(caps, open(OUT + 'caps.json', 'w'), ensure_ascii=False, indent=0)
# ---- bitiş kartı
from PIL import Image, ImageDraw, ImageFont
F = 'fonts/'
im = Image.new('RGBA', (1080, 1920), (14, 18, 32, 255)); d = ImageDraw.Draw(im)
GOLD = (222, 178, 92); CREAM = (239, 230, 212)
def ctext(y, s, font, fill):
    w = d.textlength(s, font=font); d.text(((1080 - w) / 2, y), s, font=font, fill=fill)
ctext(560, 'Tahtaların hepsi değişince', ImageFont.truetype(F + 'FiraSans-SemiBold.ttf', 58), CREAM)
fa = ImageFont.truetype(F + 'Anton-Regular.ttf', 132)
ctext(660, 'HÂLÂ AYNI', fa, GOLD); ctext(830, 'GEMİ Mİ?', fa, GOLD)
d.line([(390, 1040), (690, 1040)], fill=GOLD, width=4)
ctext(1090, 'Tamamı kanalda:', ImageFont.truetype(F + 'FiraSans-Regular.ttf', 52), CREAM)
ctext(1160, 'Theseus’un Gemisi', ImageFont.truetype(F + 'Cardo-Italic.ttf', 84), CREAM)
fb = ImageFont.truetype(F + 'FiraSans-Bold.ttf', 50); s = 'UZUN VİDEOYU İZLE'
w = d.textlength(s, font=fb); d.rounded_rectangle([(540 - w / 2 - 44, 1320), (540 + w / 2 + 44, 1420)], 50, fill=GOLD)
d.text((540 - w / 2, 1338), s, font=fb, fill=(14, 18, 32))
ctext(1500, 'BALDIRAN', ImageFont.truetype(F + 'FiraSans-Bold.ttf', 36), CREAM)
im.save(OUT + 'end.png')
# ---- ses
VS = voice + sfx
N = int(TOT * SR) + SR; vsh = np.zeros((N, 2), np.float32); act = np.zeros(N, np.float32); j = 0
for a, b, _ in SEGS:
    i0, i1 = int(a * SR), int(b * SR); seg = VS[i0:i1].copy(); n = len(seg)
    k = int(0.03 * SR); env = np.ones(n, np.float32); env[:k] = np.linspace(0, 1, k); env[-k:] *= np.linspace(1, 0, k)
    vsh[j:j + n] += seg * env[:, None]
    for v in V.VOICE:
        s0, s1 = max(v['at'], a), min(v['at'] + v['b'] - v['a'], b)
        if s1 > s0: act[j + int((s0 - a) * SR): j + int((s1 - a) * SR)] = 1
    j += n
GNO = load('snd_pd/gnoss1.ogg', 'volume=11.5dB')
mus = np.zeros((N, 2), np.float32); m = GNO[: N]; mus[: len(m)] = m * db(-7)
hop = 480; a_ = act[: N // hop * hop].reshape(-1, hop).max(1); g = np.zeros_like(a_); cur = 0.0
ka = 1 - np.exp(-hop / SR / 0.08); kr = 1 - np.exp(-hop / SR / 0.6)
for i, x in enumerate(a_): cur += (x - cur) * (ka if x > cur else kr); g[i] = cur
gain = db(-10 * np.repeat(g, hop)); mus[: len(gain)] *= gain[:, None]
fi = int(0.4 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
e = int(TOT * SR); fo = int(2.2 * SR); mus[e - fo:e] *= np.linspace(1, 0, fo)[:, None]; mus[e:] = 0
out = (vsh + mus)[: e]
out *= 0.95 / max(0.95, float(np.abs(out).max()))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', OUT + 'mix.wav'], input=out.tobytes())
# ---- görüntü: kesitler
lst = []
for i, (a, b, _) in enumerate(SEGS):
    f = OUT + 'seg%d.mp4' % i
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(a), '-i', 'sesli/video.mp4', '-t', str(b - a), '-an', '-vf', 'fps=30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', f], check=True)
    lst.append("file 'seg%d.mp4'" % i)
open(OUT + 'list.txt', 'w').write('\n'.join(lst) + '\n')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', OUT + 'list.txt', '-c', 'copy', OUT + 'cut.mp4'], check=True)
json.dump({'TOT': TOT, 'body': body}, open(OUT + 'meta.json', 'w'))
print('ses ve kesitler hazır')
