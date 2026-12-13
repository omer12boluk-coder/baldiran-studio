# Baldıran · Yanlış Bilinenler #6 · Galileo — gerçek kamu malı tablolar ve belgelerle (Theseus yöntemi).
# Görseller: img/ (Wikimedia Commons PD/CC0 + archive.org Baretti 1757). Kaynak listesi img/KAYNAKLAR.txt.
#   python3 galileo_tablo.py kontak out.jpg
#   python3 galileo_tablo.py video out.mp4 [zaman.json] [ses]
import sys, os, json, subprocess, tempfile, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)

W, H, FPS = 1080, 1920, 24
KOK = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get('IMGDIR', os.path.join(KOK, 'img'))
FD = os.environ.get('FONTDIR', os.path.join(KOK, 'fonts')) + '/'
ANTON, CARDO, CARDOI, FIRAB = FD + 'Anton-Regular.ttf', FD + 'Cardo-Regular.ttf', FD + 'Cardo-Italic.ttf', FD + 'FiraSans-Bold.ttf'
ALTIN, KREM, KIRMIZI = (222, 178, 92), (239, 230, 212), (210, 64, 50)

SATIRLAR = [
    ('L1', 'Galileo bu sözü hiç söylemedi.', 2.3),
    ('L2', '"Yine de dönüyor."', 1.8),
    ('L3', 'Hikâyeyi bilirsin. 1633, Roma. Engizisyon mahkemesi.', 4.2),
    ('L4', "Altmış dokuz yaşındaki Galileo diz çöküyor. Dünya'nın döndüğü fikrinden vazgeçtiğine yemin ediyor.", 5.6),
    ('L5', 'Sonra kalkarken fısıldıyor: "Yine de dönüyor."', 3.4),
    ('L6', 'Güzel hikâye. Ama mahkeme kayıtlarında bu söz yok. Öğrencisinin yazdığı ilk biyografide de yok.', 6.2),
    ('L7', "Söz ilk kez 1757'de, Londra'da çıkan bir kitapta geçiyor. Galileo öldükten 115 yıl sonra.", 6.6),
    ('L8', "Hâkimlerin önünde söyleseydi, büyük ihtimalle canıyla öderdi. Otuz üç yıl önce aynı Roma'da Giordano Bruno, fikirlerinden dönmediği için yakılmıştı.", 8.0),
    ('L9', 'Yani Galileo o gün sustu. O cümleyi ona yıllar sonra biz söylettik.', 4.6),
    ('L10', 'Sen olsan susar mıydın? Yorumlara yaz.', 3.0),
    ('KART', '', 2.2),
]

# Çekimler: satır -> [(pay, görsel, kip, (fx0,fy0,z0), (fx1,fy1,z1), ekler)]
# kip 'kb' = tam ekran kırpıp yavaş zoom/pan; 'cer' = bulanık zemin üstünde çerçeveli tablo/belge.
# fx,fy: görseldeki odak (0-1); z: 1 = görsele sığan en büyük dikey kesit.
CEKIM = {
    'L1': [(1, 'sustermans', 'kb', (.5, .24, 1.9), (.5, .22, 2.3), {'damga': ('HİÇ SÖYLEMEDİ', .25, 400)})],
    'L2': [(1, 'prison1837', 'cer', (.5, .5, 1.0), (.5, .5, 1.07), {})],
    'L3': [(.48, 'piranesi', 'kb', (.38, .5, 1.05), (.58, .5, 1.12), {'etiket': ('1633 · ROMA', .2)}),
           (.52, 'fleury', 'kb', (.42, .55, 1.0), (.42, .55, 1.15), {'etiket': ('ENGİZİSYON', .2)})],
    'L4': [(.33, 'jacquand', 'kb', (.23, .47, 1.6), (.22, .44, 1.9), {}),
           (.33, 'trial17', 'kb', (.55, .58, 1.15), (.58, .58, 1.35), {}),
           (.34, 'banti', 'kb', (.33, .45, 1.5), (.33, .42, 1.75), {})],
    'L5': [(.5, 'banti', 'kb', (.79, .33, 1.9), (.79, .3, 2.3), {}),
           (.5, 'epur', 'kb', (.38, .32, 1.6), (.37, .3, 2.0), {})],
    'L6': [(.42, 'fleury', 'kb', (.47, .6, 2.0), (.45, .6, 2.25), {'damga': ('KAYITLARDA YOK', .55)}),
           (.58, 'lessi_viviani', 'cer', (.5, .5, 1.0), (.5, .5, 1.07), {'damga': ('BİYOGRAFİDE YOK', .6)})],
    'L7': [(.3, 'canaletto', 'kb', (.35, .5, 1.0), (.55, .5, 1.08), {'etiket': ('LONDRA · 1757', .15)}),
           (.3, 'baretti_title', 'kb', (.5, .5, 1.05), (.5, .58, 1.3), {}),
           (.4, 'baretti_p52', 'kb', (.55, .55, 1.25), (.7, .6, 1.8), {'vurgu': ([(.75, .583, .975, .607), (.17, .608, .68, .632)], .4), 'etiket': ('115 YIL SONRA', .5)})],
    'L8': [(.3, 'fleury', 'kb', (.65, .53, 1.8), (.66, .5, 2.1), {}),
           (.3, 'bruno_portre', 'cer', (.5, .5, 1.0), (.5, .5, 1.07), {'etiket': ('GIORDANO BRUNO', .1)}),
           (.4, 'bruno_stake', 'kb', (.6, .35, 1.05), (.6, .42, 1.22), {'etiket': ('1600 · ROMA', .1)})],
    'L9': [(.5, 'lessi_milton', 'kb', (.34, .32, 1.25), (.32, .3, 1.5), {}),
           (.5, 'prison1837', 'cer', (.5, .5, 1.05), (.5, .5, 1.12), {})],
    'L10': [(1, 'sustermans', 'kb', (.5, .2, 2.3), (.5, .2, 2.8), {})],
}

# ------------------------------------------------------------ yardımcılar
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def ar(t, a, b): return ease((t - a) / max(b - a, 1e-6))
_F = {}
def font(p, s):
    s = int(s)
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s)
    return _F[(p, s)]

_IM = {}
def gorsel(ad):
    if ad not in _IM:
        for e in ('.jpg', '.png'):
            p = os.path.join(IMG, ad + e)
            if os.path.exists(p): break
        im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
        if ad.startswith('bruno_stake'): im = im[:int(im.shape[0] * .935)]   # alttaki baskı yazısı
        _IM[ad] = im
    return _IM[ad]

def renk(img):
    """Tabloları birbirine bağlayan hafif sıcak ton + vinyet + alt karartma (altyazı için)."""
    f = img.astype(np.float32)
    f = f * np.array([1.03, 1.0, 0.93], np.float32)
    f *= _VIN
    return np.clip(f, 0, 255).astype(np.uint8)

def _vinyet():
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((X - W / 2) / (W * .75)) ** 2 + ((Y - H * .45) / (H * .7)) ** 2)
    v = 1 - .55 * np.clip(d - .45, 0, 1) ** 1.4
    alt = 1 - .5 * np.clip((Y - H * .66) / (H * .34), 0, 1) ** 1.3
    ust = 1 - .35 * np.clip((H * .2 - Y) / (H * .2), 0, 1)
    return (v * alt * ust)[..., None]
_VIN = _vinyet()

def kb_kare(src, fx, fy, z):
    """src'den 9:16 kesit al. Dönüş: (kare, M) M kaynak->çıktı afin."""
    h, w = src.shape[:2]
    ch = min(h, w * 16 / 9) / z
    cw = ch * 9 / 16
    cx = min(max(fx * w, cw / 2), w - cw / 2)
    cy = min(max(fy * h, ch / 2), h - ch / 2)
    s = H / ch
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return out, M

_CER = {}
def cerceve_kaynak(ad):
    """Bulanık, karartılmış zemin + ortada çerçeveli tablo; 9:16'lık büyük bir kaynak üretir."""
    if ad not in _CER:
        src = gorsel(ad); h, w = src.shape[:2]
        BW, BH = int(W * 1.2), int(H * 1.2)
        s = max(BW / w, BH / h)
        bg = cv2.resize(src, (int(w * s) + 2, int(h * s) + 2), interpolation=cv2.INTER_LINEAR)
        y0, x0 = (bg.shape[0] - BH) // 2, (bg.shape[1] - BW) // 2
        bg = bg[y0:y0 + BH, x0:x0 + BW]
        bg = cv2.GaussianBlur(bg, (0, 0), 38).astype(np.float32) * .38
        fw = BW * .9; fh = fw * h / w
        if fh > BH * .62: fh = BH * .62; fw = fh * w / h
        fg = cv2.resize(src, (int(fw), int(fh)), interpolation=cv2.INTER_AREA if fw < w else cv2.INTER_CUBIC)
        if fw > w * 1.3:   # küçük görsel: hafif keskinleştir
            fg = cv2.addWeighted(fg, 1.5, cv2.GaussianBlur(fg, (0, 0), 2), -.5, 0)
        X0, Y0 = int((BW - fw) / 2), int((BH - fh) / 2 - BH * .03)
        sh = np.zeros((BH, BW), np.float32); sh[Y0 + 24:Y0 + int(fh) + 24, X0 + 10:X0 + int(fw) + 10] = 1
        sh = cv2.GaussianBlur(sh, (0, 0), 22)[..., None]
        bg = bg * (1 - .7 * sh)
        k = 10
        bg[Y0 - k:Y0 + int(fh) + k, X0 - k:X0 + int(fw) + k] = np.array([196, 170, 120], np.float32)
        bg[Y0:Y0 + fg.shape[0], X0:X0 + fg.shape[1]] = fg
        _CER[ad] = np.clip(bg, 0, 255).astype(np.uint8)
    return _CER[ad]

class Yazi:
    def __init__(self, img): self.im = Image.fromarray(img).convert('RGBA')
    def t(self, txt, x, y, f, s, c, alfa=1.0, anchor='mm', golge=8, aci=0):
        if alfa <= .01: return
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); fs = font(f, s)
        if golge:
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).text((x + 3, y + 5), txt, font=fs, fill=(0, 0, 0, int(230 * alfa)), anchor=anchor)
            lay = Image.alpha_composite(lay, g.filter(ImageFilter.GaussianBlur(golge / 2))); d = ImageDraw.Draw(lay)
        d.text((x, y), txt, font=fs, fill=c + (int(255 * alfa),), anchor=anchor)
        if aci: lay = lay.rotate(aci, center=(x, y), resample=Image.BICUBIC)
        self.im = Image.alpha_composite(self.im, lay)
    def damga(self, txt, x, y, s, olcek, alfa=1.0, aci=-7):
        if alfa <= .01: return
        fs = font(ANTON, s * olcek)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        bx = d.textbbox((x, y), txt, font=fs, anchor='mm'); p = 22 * olcek
        c = KIRMIZI + (int(235 * alfa),)
        d.rounded_rectangle([bx[0] - p, bx[1] - p, bx[2] + p, bx[3] + p], radius=int(10 * olcek), outline=c, width=max(4, int(11 * olcek)))
        d.text((x, y), txt, font=fs, fill=c, anchor='mm')
        lay = lay.rotate(aci, center=(x, y), resample=Image.BICUBIC)
        self.im = Image.alpha_composite(self.im, lay)
    def np(self): return np.array(self.im.convert('RGB'))

def cekim(spec, t, d):
    pay, ad, kip, a, b, ek = spec
    u = ease(t / max(d, 1e-6)) * .85 + (t / max(d, 1e-6)) * .15
    fx, fy, z = (a[i] + (b[i] - a[i]) * u for i in range(3))
    src = gorsel(ad) if kip == 'kb' else cerceve_kaynak(ad)
    img, M = kb_kare(src, fx, fy, z)
    if 'vurgu' in ek:
        rects, ts = ek['vurgu']; ov = img.copy(); hh, ww = src.shape[:2]; n = len(rects)
        for k, (x0, y0, x1, y1) in enumerate(rects):
            g = ar(t, d * ts + k * .45, d * ts + k * .45 + .45)
            if g <= 0: continue
            p0 = M @ np.array([x0 * ww, y0 * hh, 1]); p1 = M @ np.array([x1 * ww, y1 * hh, 1])
            xe = p0[0] + (p1[0] - p0[0]) * g
            cv2.rectangle(ov, (int(p0[0]), int(p0[1])), (int(xe), int(p1[1])), (240, 196, 50), -1)
        img = cv2.addWeighted(ov, .42, img, .58, 0)
    img = renk(img)
    Y = Yazi(img)
    if 'etiket' in ek:
        s, ts = ek['etiket']; g = ar(t, ts * d, ts * d + .3)
        if g > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(lay); fs = font(ANTON, 92)
            bx = dd_.textbbox((W / 2, 330), s, font=fs, anchor='mm')
            dd_.rounded_rectangle([bx[0] - 34, bx[1] - 26, bx[2] + 34, bx[3] + 26], radius=14, fill=(8, 8, 12, int(150 * g)))
            Y.im = Image.alpha_composite(Y.im, lay)
        Y.t(s, W / 2, 330 + 20 * (1 - g), ANTON, 92, KREM, g)
    if 'alt' in ek:
        Y.t(ek['alt'], W / 2, 1270, CARDOI, 46, KREM, ar(t, .2, .6))
    if 'damga' in ek:
        s, ts = ek['damga'][:2]; t0 = ts * d; dy = ek['damga'][2] if len(ek['damga']) > 2 else (560 if kip == 'kb' else 470)
        if t >= t0:
            g = ease((t - t0) / .16)
            Y.damga(s, W / 2, dy, 96, 1.4 - .4 * g, min(1, (t - t0) / .08))
    return Y.np()

def KART(t, d):
    img, _ = kb_kare(gorsel('sustermans'), .5, .3, 1.2)
    img = (cv2.GaussianBlur(img, (0, 0), 30).astype(np.float32) * .3).astype(np.uint8)
    Y = Yazi(img); g = ar(t, 0, .3)
    Y.t('YANLIŞ', W / 2, 760, ANTON, 160, ALTIN, g); Y.t('BİLİNENLER', W / 2, 920, ANTON, 160, ALTIN, g)
    Y.t('Sıradaki yanlışı kaçırma', W / 2, 1060, CARDOI, 56, KREM, g)
    img = Y.im; b = ar(t, .35, .7)
    if b > 0:
        d_ = ImageDraw.Draw(img); p = 1 + .04 * math.sin(t * 6)
        d_.rounded_rectangle([W / 2 - 230 * p, 1150, W / 2 + 230 * p, 1270], radius=60, fill=ALTIN + (int(255 * b),))
        d_.text((W / 2, 1210), 'ABONE OL', font=font(ANTON, 74), fill=(16, 20, 32, int(255 * b)), anchor='mm')
    return np.array(img.convert('RGB'))

def sahne(sid, t, d):
    if sid == 'KART': return KART(t, d)
    lst = CEKIM[sid]; top = sum(c[0] for c in lst); a = 0.0
    for i, c in enumerate(lst):
        dd = d * c[0] / top
        if t < a + dd or i == len(lst) - 1: return cekim(c, t - a, dd)
        a += dd

# ------------------------------------------------------------ üst katman ve altyazı
def ust_katman(img, T, toplam, obek, kart=False):
    im = Image.fromarray(img).convert('RGBA'); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    dr.rectangle([0, 0, W, 8], fill=(255, 255, 255, 50)); dr.rectangle([0, 0, int(W * min(T / toplam, 1)), 8], fill=ALTIN + (230,))
    if not kart:
        f = font(CARDO, 36); x = 56
        for ch in 'BALDIRAN':
            dr.text((x, 80), ch, font=f, fill=KREM + (190,), anchor='ls'); x += dr.textlength(ch, font=f) + 6
        fb = font(FIRAB, 28); txt = 'YANLIŞ BİLİNENLER #6'; tw = dr.textlength(txt, font=fb)
        dr.rounded_rectangle([52, 96, 52 + tw + 34, 142], radius=23, fill=(10, 10, 14, 120), outline=ALTIN + (200,), width=2)
        dr.text((69, 119), txt, font=fb, fill=ALTIN + (230,), anchor='lm')
        g = [o for o in obek if o['bas'] <= T < o['son'] + .12]
        if g:
            txt = g[-1]['metin']; fc = font(FIRAB, 64)
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((W / 2 + 3, 1505), txt, font=fc, fill=(0, 0, 0, 240), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 240))
            lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(5))); dr = ImageDraw.Draw(lay)
            dr.text((W / 2, 1500), txt, font=fc, fill=(255, 255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(20, 20, 20, 255))
    return np.array(Image.alpha_composite(im, lay).convert('RGB'))

def obekler(zaman):
    out = []; metin = {a: b for a, b, _ in SATIRLAR}
    for s in zaman['satirlar']:
        kel = [k for k in zaman.get('kelimeler', []) if s['bas'] - .05 <= k['bas'] < s['son']]
        if not kel:
            txt = metin[s['id']].split()
            if not txt: continue
            n = len(txt); dur = s['son'] - s['bas']
            kel = [{'w': w, 'bas': s['bas'] + dur * i / n, 'son': s['bas'] + dur * (i + 1) / n} for i, w in enumerate(txt)]
        i = 0
        while i < len(kel):
            j = min(i + 2, len(kel))
            for q in range(i, j):
                if kel[q]['w'].rstrip('"”').endswith(('.', '?', ',', ':')): j = q + 1; break
            g = kel[i:j]; out.append({'metin': ' '.join(x['w'] for x in g), 'bas': g[0]['bas'], 'son': g[-1]['son']}); i = j
    return out

def tahmini_zaman():
    t, sat = 0.0, []
    for sid, _, dur in SATIRLAR: sat.append({'id': sid, 'bas': t, 'son': t + dur}); t += dur
    return {'satirlar': sat, 'kelimeler': [], 'toplam': t}

def kare(z, ob, T):
    sat = z['satirlar']; s = ([x for x in sat if x['bas'] <= T] or sat[:1])[-1]
    i = sat.index(s); son = sat[i + 1]['bas'] if i + 1 < len(sat) else z['toplam']
    return ust_katman(sahne(s['id'], T - s['bas'], son - s['bas']), T, z['toplam'], ob, s['id'] == 'KART')

def video(z, out, ses=None):
    ob = obekler(z); n = int(round(z['toplam'] * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if ses: cmd += ['-i', ses, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-crf', '20', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(kare(z, ob, f / FPS).tobytes())
        if f % 120 == 0: print(f, '/', n, flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'kontak':
        z = tahmini_zaman(); ob = obekler(z); ims = []
        for s in z['satirlar']:
            sid = s['id']; d = s['son'] - s['bas']
            lst = CEKIM.get(sid, [(1,)]); top = sum(c[0] for c in lst); acc = 0
            for c in lst:
                dd = d * c[0] / top
                for f in (.15, .85): ims.append(cv2.resize(kare(z, ob, s['bas'] + acc + dd * f), (216, 384)))
                acc += dd
        while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
        rows = [np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)]
        Image.fromarray(np.vstack(rows)).save(a[1], quality=60)
    elif a[0] == 'kare':
        z = tahmini_zaman(); Image.fromarray(kare(z, obekler(z), float(a[1]))).save(a[2], quality=80)
    elif a[0] == 'video':
        z = json.load(open(a[2])) if len(a) > 2 and a[2] != '-' else tahmini_zaman()
        video(z, a[1], a[3] if len(a) > 3 else None)
