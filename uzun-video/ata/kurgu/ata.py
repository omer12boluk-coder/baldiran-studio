# Gerçek Sineklerin Tanrısı (Ata adası), ferah tarz. Sahne planı prompter satırlarına bağlı:
# zaman satir.zaman() -> Ömer'in kaydı gelmeden tahmini, gelince zaman.json (whisper hizalaması).
# Kural: ROMAN = 1963 filmi (siyah-beyaz), GERÇEK = renkli fotoğraf/çizim. İkisi karışmaz.
# Kullanım: python3 ata.py a b out.mp4   (saniye aralığı)
import os, sys, subprocess, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(B, '..', '..', 'kotuluk', 'kurgu'))
from ferah import W, H, WHITE, SOFT, FAINT, RED, J, bg, vig, text, tw, hair, diamond, TR
import kinetic as KN
import satir
import ferah as _F
from PIL import ImageFont
# 20 Ara, Ömer: "her yerde aynı font olması asıl problem". Üç katman:
#   büyük sayı/başlık (>=90) Anton (kapakla aynı), orta boy kart/alıntı (60-89) Cardo (serif), alt yazı Lexend.
_FD = os.path.join(B, '..', '..', 'theseus', 'fonts'); _jc = {}; _J0 = _F.J; _K0 = KN.font
def _J(size, w='Light'):
    if size >= 90:
        k = ('ant', size)
        if k not in _jc: _jc[k] = ImageFont.truetype(os.path.join(_FD, 'Anton-Regular.ttf'), int(size * 0.92))
        return _jc[k]
    if size >= 60:
        k = ('car', size)
        if k not in _jc: _jc[k] = ImageFont.truetype(os.path.join(_FD, 'Cardo-Regular.ttf'), int(size * 1.02))
        return _jc[k]
    return _J0(size, w)
def _Kf(style, size):
    if style == 'pm': return _K0(style, size)
    return _J(size if size >= 60 else size, 'Regular' if style == 'b' else 'Light') if size >= 60 else _K0(style, size)
_F.J = _J; J = _J; KN.font = _Kf

GOLD = KN.GOLD; FPS = 24
G = os.path.join(B, 'gorsel'); SH = os.path.join(B, 'film')
Z = satir.zaman(); LINES = {l['id']: l for l in satir.satirlar()}
ORDER = [l['id'] for l in satir.satirlar()]
def L(i): return Z[i][0]
def E(i): return Z[i][1]
DUR = Z['END']

_c = {}
def C(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def cl(x): return max(0.0, min(1.0, x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def A(t, a, d=0.6): return ss((t - a) / d)
def I(n): return C('i' + n, lambda: Image.open(os.path.join(G, n)).convert('RGB'))
def BG(n, **k):
    kw = dict(blur=10, dark=0.6, sat=0.75); kw.update(k)
    def mk():
        im = bg(I(n), **kw); vig(im); return im
    return C(('bg', n, tuple(sorted(kw.items()))), mk)
def SHARP(n, dark=0.12, sat=0.95):
    return C(('sh', n, dark, sat), lambda: bg(I(n), blur=0, dark=dark, sat=sat))
def push(base, t, a, b, z0=1.0, z1=1.07, fx=0.5, fy=0.5):
    z = z0 + (z1 - z0) * ss((t - a) / max(0.1, b - a)); cw, ch = W / z, H / z
    x0 = (W - cw) * fx; y0 = (H - ch) * fy
    return base.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA')
def GRAD(img, side='bottom', frac=0.5, k=0.92):
    if side in ('left', 'right'):
        g = Image.linear_gradient('L').rotate(-90 if side == 'left' else 90, expand=True).resize((int(W * frac), H))
        lay = Image.new('RGBA', g.size, (8, 9, 12, 255)); lay.putalpha(g.point(lambda p: int(p * k)))
        img.alpha_composite(lay, (0 if side == 'left' else W - g.width, 0))
    else:
        g = Image.linear_gradient('L').resize((W, int(H * frac)))
        lay = Image.new('RGBA', g.size, (8, 9, 12, 255)); lay.putalpha(g.point(lambda p: int(p * k)))
        img.alpha_composite(lay, (0, H - g.height))
def T(img, t, a, xy, s, size, col=WHITE, w='Light', anchor='mm', track=0, d=0.7, rise=14, alpha=255):
    u = A(t, a, d)
    if u <= 0: return
    text(img, (xy[0], xy[1] + (1 - eo((t - a) / d)) * rise), s, size, col, w, anchor, track, int(alpha * u))
def DIV(img, t, a, cx, y, half=300, label=None, size=26):
    u = eo((t - a) / 0.9)
    if u <= 0: return
    g = tw(label, size, 'Regular', 3) / 2 + 28
    text(img, (cx, y), label, size, WHITE, 'Regular', 'mm', 3, int(255 * A(t, a + 0.2)))
    hair(img, cx - g - (half - g) * u, y, cx - g); hair(img, cx + g, y, cx + g + (half - g) * u)
def FIT(n, sat=0.95):
    """kucuk/dik gorsel: net hali ortada, arkada kendi bulanik hali"""
    im = I(n); base = bg(im, blur=40, dark=0.6, sat=sat * 0.6).convert('RGBA')
    h = H - 80; w = int(im.width * h / im.height)
    if w > W - 80: w = W - 80; h = int(im.height * w / im.width)
    from PIL import ImageEnhance
    fg = ImageEnhance.Color(im.resize((w, h), Image.LANCZOS)).enhance(sat).convert('RGBA')
    base.alpha_composite(fg, ((W - w) // 2, (H - h) // 2)); return base
def credit(img, s): text(img, (W - 48, H - 36), s, 15, FAINT, 'Regular', 'rs', 2, 200)

# ---- vurgu: satır id -> (kelime, renk) ----
EMP = {'1.02': ('dizi', GOLD), '1.08': ('Ateş', GOLD), '1.13': ('iki çocuk ölüyor.', RED), '1.15': ('Nobel', GOLD),
       '1.17': ('cila.', GOLD), '1.18': ('hayvan', RED), '1.20': ('kurallar.', GOLD), '1.23': ('vahşileşir.', RED),
       '1.30': ('roman.', GOLD), '1.35': ('ne olur?', GOLD), '1.36': ('bir kere', GOLD),
       '1.46': ('plan', GOLD), '1.48': ('Kaçacaklar.', GOLD), '1.52': ('Tekne.', GOLD), '1.54': ('çalıyorlar.', RED),
       '1.71': ('denizci değil.', RED), '1.75': ('fırtınanın', RED), '1.80': ('Sekiz gün', GOLD), '1.86': ('Bir ada.', GOLD),
       '2.01': ('Ata.', GOLD), '2.07': ('hep boş değildi.', GOLD), '2.14': ('kapakları kapattı.', RED), '2.16': ('köle', RED),
       '2.21': ('altı çocuk', GOLD), '2.27': ('avlayacaklar.', RED), '2.28': ('öyle mi', GOLD), '2.33': ('kanını', RED),
       '2.41': ('ateş', GOLD), '2.45': ('bir kez bile sönmedi.', GOLD), '2.47': ('nöbet', GOLD), '2.49': ('İkişerli', GOLD),
       '2.54': ('Şarkıyla ve duayla.', GOLD), '2.56': ('Çıktı', RED), '2.60': ('iki ucuna', GOLD), '2.66': ('gitar', GOLD),
       '2.75': ('dağıldı.', RED), '2.81': ('bacağını kırıyor.', RED), '2.88': ('düzgün kaynıyor.', GOLD),
       '2.92': ('ailelerini özlemekti.', GOLD), '3.06': ('yanık lekeler.', GOLD), '3.09': ('Biri olmadıkça.', GOLD),
       '3.18': ('Korsanlar.', RED), '3.19': ('kaçak mahkûmlar.', RED), '3.32': ('cenaze', RED), '3.37': ('tutuklanıyorlar.', RED),
       '3.42': ('tayfa', GOLD), '3.50': ('iki çocuk ölmüştü.', RED), '3.55': ('iyileşmiş.', GOLD),
       '3.59': ('vahşileşmedi.', GOLD), '3.60': ('kendileri', GOLD), '3.67': ('kötü değil.', GOLD), '3.68': ('yanılıyordu.', GOLD),
       '4.06': ('öğretmen.', GOLD), '4.11': ('İkiye ayrılın.', RED),
       '4.16': ('düşman', RED), '4.22': ("Golding'in kendisiydi.", GOLD), '4.23': ('yetişkin yoktu.', GOLD),
       '4.30': ('boş gelmedi.', GOLD), '4.36': ('kilisede', GOLD), '4.40': ('rakip', RED), '4.43': ('kötü mü?', RED),
       '4.45': ('Ona kim, ne öğretiyor?', GOLD), '4.52': ('bir kez bile söndürmediler.', GOLD)}

def parts(i):
    s = LINES[i]['txt']; e = EMP.get(i)
    if not e or e[0] not in s: return [(s, 'n')]
    a, b = s.split(e[0], 1); out = []
    if a.strip(): out.append((a.strip(), 'n'))
    out.append((e[0], 'b', e[1]))
    if b.strip(): out.append((b.strip(), 'n'))
    return out

def size_for(s):
    n = len(s)
    return 92 if n <= 12 else (72 if n <= 20 else (58 if n <= 30 else (48 if n <= 42 else 40)))

# ---- yazı yerleşimleri ----
_SUBSEEN = set()
SUBMODE = os.environ.get('SUBMODE', 'anim')    # anim (eski) | small (animasyonsuz, küçük) | off (altyazısız)
def SUB(img, t, ids, y=950, size=46):
    """film/foto üstünde: o an konuşulan satır, altta, kutusuz."""
    if SUBMODE == 'off':
        # hangi satır hangi aralıkta altyazı olurdu: kaydet (küçük altyazı sonradan ffmpeg ile basılır)
        for i in ids:
            if i in _SUBSEEN: continue
            a, e = L(i), E(i)
            nxt = ids[ids.index(i) + 1] if ids.index(i) + 1 < len(ids) else None
            out = min(e + 0.5, L(nxt) - 0.05) if nxt else e + 1.0
            if a - 0.05 <= t < out:
                _SUBSEEN.add(i)
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'parts', f'sub_{os.getpid()}.tsv'), 'a') as fh:
                    fh.write(f'{i}\t{a - 0.05:.3f}\t{out:.3f}\n')
        return
    if SUBMODE == 'small':
        for i in ids:
            a, e = L(i), E(i)
            nxt = ids[ids.index(i) + 1] if ids.index(i) + 1 < len(ids) else None
            out = min(e + 0.5, L(nxt) - 0.05) if nxt else e + 1.0
            if a - 0.05 <= t < out:
                f = _J(34, 'Regular'); s = LINES[i]['txt']; d = ImageDraw.Draw(img)
                w_ = d.textlength(s, font=f)
                d.text((960 - w_ / 2, 1000), s, font=f, fill=(245, 240, 230, 255), anchor='ls',
                       stroke_width=3, stroke_fill=(0, 0, 0, 200))
        return
    for i in ids:
        a, e = L(i), E(i)
        nxt = ids[ids.index(i) + 1] if ids.index(i) + 1 < len(ids) else None
        out = min(e + 0.6, L(nxt) - 0.45) if nxt else e + 1.2
        if a - 0.05 <= t < out + 0.35:
            KN.K(img, t, a - 0.05, parts(i), (960, y), size, 'rise', 0.07, t_out=out)

def STACK(img, t, ids, cy=540, gap=None, maxn=4, x=960, dim=True):
    """kart: satırlar alt alta birikir; 4'ten fazlaysa sayfa sayfa."""
    pages = [ids[k:k + maxn] for k in range(0, len(ids), maxn)]
    for pi, pg in enumerate(pages):
        a0 = L(pg[0]); a1 = L(pages[pi + 1][0]) if pi + 1 < len(pages) else 1e9
        if not (a0 - 0.1 <= t < a1 + 0.35): continue
        sz = max(50, min(80, min(size_for(LINES[i]['txt']) for i in pg) + 6))
        sizes = [sz for i in pg]
        hs = [s * 1.55 for s in sizes]; tot = sum(hs); y = cy - tot / 2
        for k, i in enumerate(pg):
            yy = y + hs[k] / 2; y += hs[k]
            last = k == len(pg) - 1
            ps = parts(i)
            if dim and not last and t > L(pg[k + 1]):
                ps = [(p[0], p[1], SOFT if len(p) < 3 else p[2]) for p in ps]
            KN.K(img, t, L(i) - 0.05, ps, (x, yy), sizes[k], 'rise', 0.08, t_out=a1 - 0.3 if a1 < 1e8 else None)

def fastbg(f, dark=0.55):
    # bulanık zemin: küçük boyutta bulanıklaştırıp büyüt (tam boy bulanıklıktan ~20 kat hızlı)
    sm = f.convert('L').resize((240, 135), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4))
    im = sm.resize((W, H), Image.BILINEAR).convert('RGB')
    return Image.blend(im, Image.new('RGB', (W, H), (8, 10, 14)), dark).convert('RGBA')

# ---- film (roman, siyah-beyaz) ----
_fr = {}
def film_frame(name, tc, d=None):
    if name not in _fr:
        if len(_fr) > 3: _fr.pop(next(iter(_fr)))
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(d or SH, name + '.mp4'), '-vf', 'scale=720:540',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        n = len(raw) // (720 * 540 * 3)
        _fr[name] = [raw[k * 720 * 540 * 3:(k + 1) * 720 * 540 * 3] for k in range(n)]
    fr = _fr[name]; k = max(0, min(len(fr) - 1, int(tc * FPS)))
    return Image.frombytes('RGB', (720, 540), fr[k])

ST = os.path.join(B, 'stok'); _sf = {}
def stok_frame(name, tc):
    """stok video (Mixkit), 960x540 çözülür, 2x büyütülür; bellek için en fazla 2 klip tutulur."""
    if name not in _sf:
        if len(_sf) > 1: _sf.pop(next(iter(_sf)))
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ST, name + '.mp4'), '-vf', 'scale=960:540',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        n = len(raw) // (960 * 540 * 3); _sf[name] = [raw[k * 960 * 540 * 3:(k + 1) * 960 * 540 * 3] for k in range(n)]
    fr = _sf[name]; k = max(0, min(len(fr) - 1, int(tc * FPS)))
    return Image.frombytes('RGB', (960, 540), fr[k])
def STOK(t, a, b, vids, ids, o):
    n = len(vids); seg = (b - a) / n; k = min(n - 1, int((t - a) / seg)); s0 = a + k * seg
    sp = min(1.0, 11.0 / max(seg, 0.1)) * o.get('speed', 0.9)
    def fr(j, tt):
        f = stok_frame(vids[j], tt * sp + 0.2); z = 1.0 + 0.04 * cl(tt / max(seg, 0.1))
        im = f.resize((int(W * z), int(H * z)), Image.BICUBIC); x0, y0 = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((x0, y0, x0 + W, y0 + H))
        if o.get('dark'): im = Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), o['dark'])
        return im.convert('RGBA')
    img = fr(k, t - s0)
    if k > 0 and t - s0 < 0.3: img = Image.blend(fr(k - 1, seg), img, ss((t - s0) / 0.3))
    GRAD(img, 'bottom', 0.4, 0.88)
    if o.get('big'):
        cur = None
        for (li, sx) in o['big']:
            if t >= L(li) - 0.2: cur = (li, sx)
        if cur: KN.K(img, t, L(cur[0]) - 0.2, [(cur[1], 'b', WHITE)], (960, 470), 150, 'pop', 0.05)
    SUB(img, t, ids); credit(img, o.get('cap', 'TEMSİLİ GÖRÜNTÜ · MIXKIT'))
    return img

def FILM(t, a, b, shots, ids, caption=True, dark=0.0):
    n = len(shots); seg = (b - a) / n; k = min(n - 1, int((t - a) / seg)); s0 = a + k * seg
    sp = min(1.0, 6.6 / seg)   # uzun bölümde yavaş oynar
    f = film_frame(shots[k], (t - s0) * sp + 0.15)
    img = fastbg(f)
    z = 1.0 + 0.03 * (t - s0) / seg
    fw, fh = int(1440 * z), int(1080 * z)
    sharp = f.resize((fw, fh), Image.BICUBIC).crop(((fw - 1440) // 2, (fh - 1080) // 2, (fw - 1440) // 2 + 1440, (fh - 1080) // 2 + 1080))
    sharp = ImageEnhance.Contrast(sharp).enhance(1.08)
    if dark: sharp = Image.blend(sharp, Image.new('RGB', sharp.size, (0, 0, 0)), dark)
    img.paste(sharp, (240, 0))
    # film geçişi: kısa beyaz parlama yerine yumuşak geçiş
    if k > 0 and t - s0 < 0.25:
        p = film_frame(shots[k - 1], (s0 - (a + (k - 1) * seg)) * sp + 0.15)
        pi = fastbg(p); pi.paste(p.resize((1440, 1080), Image.BICUBIC), (240, 0))
        img = Image.blend(pi, img, ss((t - s0) / 0.25))
    GRAD(img, 'bottom', 0.36, 0.85)
    text(img, (78, 70), 'ROMAN · 1963 FİLMİ', 16, FAINT, 'Regular', 'lm', 3)
    if caption: SUB(img, t, ids)
    return img

# ---- klipler: film kendi sesiyle konuşur, Türkçe alt yazı ----
KLIP = {'jack': dict(off=0.0, who='JACK · 1963 FİLMİ', subs=[(0.0, 1.6, "Ralph'e katılıyorum."), (1.8, 3.7, 'Kurallarımız olmalı, onlara uymalıyız.'),
                                                               (4.0, 5.7, 'Ne de olsa vahşi değiliz.'), (5.8, 6.95, 'İngiliziz.'), (7.0, 8.9, 'Ve İngilizler her konuda en iyisidir.')]),
        'kural': dict(off=1.9, who='RALPH VE JACK · 1963 FİLMİ', subs=[(2.25, 3.85, 'Kurallar! Kuralları çiğniyorsun!'), (3.9, 4.6, 'Kimin umurunda?'),
                                                               (4.65, 6.9, 'Çünkü elimizdeki tek şey kurallar!'), (7.0, 8.05, 'Kuralların canı cehenneme!'), (8.05, 9.5, 'Biz güçlüyüz. Avlanırız.')]),
        'olum': dict(off=0.0, who='RALPH VE PIGGY · 1963 FİLMİ', subs=[(0.5, 1.4, 'Piggy.'), (2.0, 2.6, 'Ha?'), (3.0, 4.7, 'Bu cinayetti.')]),
        'sopa': dict(off=0.0, who="İKİZLER, RALPH'E · 1963 FİLMİ", subs=[(0.3, 2.6, 'Roger sopasının iki ucunu da sivriltti.'), (3.2, 4.8, 'Yarın sana zarar verecekler.')])}
KD = os.path.join(B, 'klip')
def KLIPF(t, a, name):
    o = KLIP[name]; tc = t - a + o['off']
    f = film_frame('k_' + name, tc, KD) if False else _klipframe(name, tc)
    img = fastbg(f); img.paste(ImageEnhance.Contrast(f.resize((1440, 1080), Image.BICUBIC)).enhance(1.08), (240, 0))
    GRAD(img, 'bottom', 0.3, 0.8)
    text(img, (78, 70), o['who'], 16, FAINT, 'Regular', 'lm', 3)
    for (s0, s1, sub) in o['subs']:
        if s0 <= tc < s1 + 0.15:
            al = int(255 * min(1, (tc - s0) / 0.12, (s1 + 0.15 - tc) / 0.15))
            text(img, (960, 975), sub, 44, WHITE, 'Regular', 'mm', 0, al)
    return img
def _klipframe(name, tc):
    k = 'k_' + name
    if k not in _fr:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(KD, name + '.mp4'), '-vf', 'scale=720:540',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        n = len(raw) // (720 * 540 * 3); _fr[k] = [raw[j * 720 * 540 * 3:(j + 1) * 720 * 540 * 3] for j in range(n)]
    fr = _fr[k]; return Image.frombytes('RGB', (720, 540), fr[max(0, min(len(fr) - 1, int(tc * FPS)))])

# ---- çizimler (ferah) ----
def NAMES(img, t, ids):
    names = ['Sione', 'Stephen', 'Kolo', 'David', 'Luke', 'Mano']
    for k, n in enumerate(names):
        a = L(ids[k]) - 0.05; x = 960 + (k - 2.5) * 250
        u = A(t, a, 0.6)
        if u <= 0: continue
        diamond(img, int(x), 470, 6, GOLD, True, int(220 * u))
        T(img, t, a, (x, 540), n, 46, WHITE, 'Light')
    if t > L(ids[-1]) - 0.1:
        hair(img, 960 - 700 * eo((t - L(ids[-1])) / 0.9), 620, 960 + 700 * eo((t - L(ids[-1])) / 0.9), 70)
        T(img, t, L(ids[-1]), (960, 680), LINES[ids[-1]]['txt'], 34, SOFT, 'Light')

def LIST(img, t, items, y=560, strike=None):
    n = len(items); xs = [960 + (k - (n - 1) / 2) * 420 for k in range(n)]
    for k, (a, s) in enumerate(items):
        T(img, t, a, (xs[k], y), s, 52, WHITE, 'Light')
        if strike and t > a + 0.5:
            u = eo((t - a - 0.5) / 0.4); w = tw(s, 52) / 2 + 16
            hair(img, xs[k] - w, y, xs[k] - w + 2 * w * u, 230, RED, 3)

def SPARKS(img, t, cx=960, cy=760, n=46, k=1.0):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rnd = random.Random(7)
    for j in range(n):
        ph = rnd.random(); sp = 0.35 + rnd.random() * 0.5; x0 = cx + (rnd.random() - 0.5) * 260
        u = (t * sp + ph) % 1.0; x = x0 + math.sin(u * 6 + j) * 30; y = cy - u * 520
        r = 2 + 2.5 * (1 - u); al = int(220 * (1 - u) * k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 170 + int(60 * (1 - u)), 80, al))
    glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse([cx - 380, cy - 200, cx + 380, cy + 260], fill=int(120 * k))
    gl = Image.new('RGBA', (W, H), (255, 140, 60, 255)); gl.putalpha(glow.filter(ImageFilter.GaussianBlur(120)))
    img.alpha_composite(gl); img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1)))

def ISLAND(img, cx=960, cy=560, s=1.0, alpha=150):
    pts = []
    for j in range(64):
        a = j / 64 * 2 * math.pi; r = 300 * s * (1 + 0.12 * math.sin(3 * a + 1) + 0.07 * math.cos(5 * a))
        pts.append((cx + r * math.cos(a) * 1.25, cy + r * math.sin(a) * 0.8))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line(pts + [pts[0]], fill=WHITE + (alpha,), width=2)
    img.alpha_composite(lay)

def DOT(img, x, y, col=WHITE, r=9, alpha=230):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([x - r, y - r, x + r, y + r], fill=col + (alpha,))
    img.alpha_composite(lay)

def PAIRS(img, t, a, labels=('bahçe', 'yemek', 'ateş'), times=None):
    for k, lb in enumerate(labels):
        a1 = times[k] if times else a + k * 0.6
        u = A(t, a1, 0.6)
        if u <= 0: continue
        x = 960 + (k - 1) * 420
        DOT(img, x - 22, 560, GOLD, 11, int(230 * u)); DOT(img, x + 22, 560, GOLD, 11, int(230 * u))
        T(img, t, a1 + 0.2, (x, 630), lb, 36, SOFT, 'Light')

ISL = dict(c=(900, 640), l=(370, 595), r=(1430, 548))
def ENDS(img, t, a, b, c):
    """kavga: iki nokta (gerçek ada fotoğrafı üzerinde) adanın iki ucuna gider, sakinleşince döner."""
    u = eo((t - a) / 1.6) * (1 - eo((t - c) / 1.6))
    (cx, cy), (lx, ly), (rx, ry) = ISL['c'], ISL['l'], ISL['r']
    col = RED if 0.05 < u else GOLD
    DOT(img, cx - 22 + (lx - cx + 22) * u, cy + (ly - cy) * u, col, 12)
    DOT(img, cx + 22 + (rx - cx - 22) * u, cy + (ry - cy) * u, col, 12)

def MAP(img, t, a, b, mode):
    """Tonga haritası (şematik): Nuku'alofa, Ata (güneyde), Fiji (kuzeybatı), Yeni Zelanda (güney)."""
    P = {'nuku': (1060, 420), 'ata': (1010, 760), 'fiji': (640, 170), 'nz': (520, 1000)}
    u = A(t, a, 0.8)
    for k, (x, y) in enumerate([(1150, 260), (1120, 330), (1090, 380), (1060, 420), (1100, 405)]):
        DOT(img, x, y, WHITE, 6 if (x, y) != P['nuku'] else 10, int(200 * u))
    T(img, t, a + 0.3, (P['nuku'][0] + 30, P['nuku'][1]), "TONGA · Nuku'alofa", 26, WHITE, 'Regular', 'lm', 2)
    T(img, t, a + 0.6, (P['fiji'][0], P['fiji'][1]), 'FİJİ', 24, FAINT, 'Regular', 'mm', 4)
    T(img, t, a + 0.8, (300, 860), 'YENİ ZELANDA ↓', 24, FAINT, 'Regular', 'lm', 4)
    if mode == 'kacis':
        for tgt in ('fiji', 'nz'):
            v = eo((t - a - 1.2) / 1.6); x0, y0 = P['nuku']; x1, y1 = P[tgt]
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            for j in range(int(30 * v)):
                p0 = j / 30; p1 = p0 + 0.017
                d.line([(x0 + (x1 - x0) * p0, y0 + (y1 - y0) * p0), (x0 + (x1 - x0) * p1, y0 + (y1 - y0) * p1)], fill=GOLD + (200,), width=2)
            img.alpha_composite(lay)
    if mode == 'drift':
        v = eo((t - a) / max(1, (b - a) - 1.5))
        path = [(P['nuku'][0] + 20 * math.sin(p * 9) + (P['ata'][0] - P['nuku'][0]) * p + 120 * math.sin(p * 3.1),
                 P['nuku'][1] + (P['ata'][1] - P['nuku'][1]) * p) for p in [j / 80 for j in range(81)]]
        n = int(80 * v); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        if n > 1: d.line(path[:n], fill=GOLD + (210,), width=2)
        img.alpha_composite(lay)
        if n > 1: DOT(img, *path[n - 1], GOLD, 7)
        if v > 0.97:
            DOT(img, *P['ata'], WHITE, 10); T(img, t, a + (b - a) - 1.4, (P['ata'][0] + 30, P['ata'][1]), 'ATA', 30, GOLD, 'Regular', 'lm', 4)
    hair(img, 300, 1040, 520, 60); text(img, (530, 1040), '~ 100 km', 15, FAINT, 'Regular', 'lm', 2)

# ---- sahneler: (ilk satır, tür, ayarlar) ----
S = [
 ('1.01', 'film', dict(shots=['domuzbasi'], title='SİNEKLERİN TANRISI')),
 ('1.03', 'film', dict(shots=['ucak', 'kanat', 'kumsal'])),
 ('1.06', 'film', dict(shots=['meclis', 'konk'])),
 ('1.07k', 'klip', dict(name='jack')),
 ('1.08', 'film', dict(shots=['odun'])),
 ('1.09', 'film', dict(shots=['koro'])),
 ('1.09k', 'klip', dict(name='kural')),
 ('1.10', 'film', dict(shots=['grupmizrak'])),
 ('1.11', 'film', dict(shots=['boyalisef', 'kovalama'])),
 ('1.13', 'film', dict(shots=['ucurum'], dark=0.25)),
 ('1.13k', 'klip', dict(name='olum')),
 ('1.14', 'golding', {}),
 ('1.16', 'kart', dict(bg='golding_1.jpg', bgk=dict(blur=40, dark=0.7, sat=0.2))),
 ('1.19', 'kart', dict(bg='golding_1.jpg', bgk=dict(blur=40, dark=0.72, sat=0.2), list=['Okul', 'Aile', 'Polis', 'Kanun'])),
 ('1.25', 'film', dict(shots=['okul', 'koro2'])),
 ('1.29', 'foto', dict(img='golding_1963.jpg', cap='WILLIAM GOLDING, 1963', fit=True, sat=0.0)),
 ('1.32', 'foto', dict(img='tonga_2.jpg', cap='PASİFİK · TEMSİLİ', fit=True)),
 ('1.36', 'sayi', dict(bg='tonga_4.jpg', big=[('1.37', '1965'), ('1.39', '6 ÇOCUK'), ('1.40', '15 AY')])),
 ('1.41', 'harita', dict(mode='tonga')),
 ('1.44', 'foto', dict(img='kilise_1.jpg', cap="NUKU'ALOFA, TONGA")),
 ('1.47', 'harita', dict(mode='kacis')),
 ('1.51', 'foto', dict(img='y_neiafu.jpg', cap='NEIAFU LİMANI, TONGA')),
 ('1.55', 'names', dict(bg='tonga_5.jpg')),
 ('1.62', 'foto', dict(img='y_futu.jpg', cap='TONGA, 1967 · FOTOĞRAF: GARTH ROGERS, WENDY POND', fit=True, sat=0.0)),
 ('1.63', 'stok', dict(v=['tekne'])),
 ('1.64', 'stok', dict(v=['muz', 'coco'])),
 ('1.67', 'strike', dict(bg='tonga_3.jpg', items=[('1.68', 'Harita'), ('1.69', 'Pusula')])),
 ('1.72', 'stok', dict(v=['gece'])),
 ('1.74', 'stok', dict(v=['firtina', 'dalga'])),
 ('1.78', 'sayi', dict(bg='firtina_1.jpg', big=[('1.80', '8 GÜN')], sub_ids=True)),
 ('1.81', 'harita', dict(mode='drift')),
 ('1.84', 'stok', dict(v=['ufukada'])),
 ('2.01', 'foto', dict(img='ata_1.jpg', cap="'ATA ADASI · UYDU", label='ATA', z1=1.15)),
 ('2.04', 'stok', dict(v=['kaya'])),
 ('2.06', 'sayi', dict(bg='ata_1.jpg', big=[('2.09', '~350')])),
 ('2.10', 'foto', dict(img='blackb_1.jpg', cap='KÖLE GEMİSİ, 1870\'LER · TEMSİLİ GRAVÜR', label='1863', sat=0.0)),
 ('2.17', 'foto', dict(img='blackb_2.jpg', cap="PASİFİK ADALI İŞÇİLER, 1870'LER · TEMSİLİ", sat=0.0, fit=True)),
 ('2.22', 'film', dict(shots=['meclis', 'grupmizrak', 'kovalama'])),
 ('2.27k', 'klip', dict(name='sopa')),
 ('2.28', 'foto', dict(img='tonga_1.jpg', cap='PASİFİK · TEMSİLİ')),
 ('2.29', 'foto', dict(img='kus_1.jpg', cap='PASİFİK, DENİZ KUŞLARI')),
 ('2.32', 'stok', dict(v=['kus'])),
 ('2.34', 'foto', dict(img='y_eua.jpg', cap="'EUA ADASI, TONGA · TEMSİLİ")),
 ('2.36', 'stok', dict(v=['muz', 'tavuk', 'palmiye'])),
 ('2.39', 'stok', dict(v=['atesk'])),
 ('2.42', 'stok', dict(v=['ates2'], big=[('2.44', '15 AY')], dark=0.3)),
 ('2.48', 'pairs', dict(bg='tonga_4.jpg')),
 ('2.53', 'foto', dict(img='kilise_1.jpg', cap='TONGA KİLİSESİ, NUKU\'ALOFA')),
 ('2.55', 'ends', dict(bg='tonga_1.jpg')),
 ('2.62', 'gitar', dict(bg='tonga_5.jpg')),
 ('2.67', 'stok', dict(v=['gitar'])),
 ('2.69', 'foto', dict(img='y_seascape.jpg', cap='TONGA · TEMSİLİ')),
 ('2.72', 'foto', dict(img='tonga_3.jpg', cap='TONGA · TEMSİLİ', big='1,5 KM')),
 ('2.77', 'foto', dict(img='y_eua.jpg', cap="'EUA ADASI, TONGA · TEMSİLİ", z1=1.2, fx=0.8, fy=0.3)),
 ('2.84', 'foto', dict(img='y_kiyi1.jpg', cap='TONGA · TEMSİLİ')),
 ('2.89', 'foto', dict(img='y_aile.jpg', cap='TONGALI BİR AİLE · BRITISH MUSEUM', fit=True, sat=0.0)),
 ('3.01', 'sayi', dict(bg='tonga_4.jpg', big=[('3.02', 'EYLÜL 1966')], div=('3.03', 'PETER WARNER'))),
 ('3.05', 'foto', dict(img='ata_1.jpg', cap="'ATA ADASI · UYDU", z1=1.25, fx=0.55, fy=0.45)),
 ('3.10', 'stok', dict(v=['durbun'])),
 ('3.11', 'foto', dict(img='tonga_5.jpg', cap='PASİFİK · TEMSİLİ', z1=1.2)),
 ('3.17', 'foto', dict(img='y_kano.jpg', cap='TONGA, 1777 · WILLIAM HODGES', fit=True, sat=0.0)),
 ('3.20', 'quote', dict(bg='tonga_5.jpg')),
 ('3.26', 'foto', dict(img='y_niua69.jpg', cap='TONGA, 1969 · FOTOĞRAF: GARTH ROGERS', fy=0.35)),
 ('3.33', 'foto', dict(img='y_cocuk.jpg', cap="NUKU'ALOFA, TONGA", fit=True, sat=0.0)),
 ('3.43', 'film', dict(shots=['kumsal', 'meclis', 'boyalisef', 'domuzbasi2', 'ucurum'])),
 ('3.51', 'sayi', dict(bg='ata_1.jpg', big=[('3.52', 'GERÇEKTE')])),
 ('3.56', 'versus', dict(bg='tonga_1.jpg')),
 ('3.61', 'kart', dict(bg='tonga_4.jpg', div=('3.63', 'RUTGER BREGMAN · İNSANLIK · 2020'))),
 ('3.69', 'foto', dict(img='y_kava.jpg', cap='TONGA · TEMSİLİ', fy=0.4)),
 ('4.03', 'foto', dict(img='golding_1.jpg', cap='WILLIAM GOLDING, 1983', fit=True, sat=0.0)),   # 4.01-4.02 çıkarıldı
 ('4.05', 'foto', dict(img='golding_plak.jpg', cap="BISHOP WORDSWORTH'S SCHOOL, SALISBURY", fx=0.5, fy=0.4)),
 ('4.07', 'foto', dict(img='figs_dtm.jpg', cap='FIGSBURY RING · DEMİR ÇAĞI TEPE KALESİ · ARAZİ MODELİ', label='FIGSBURY RING')),
 ('4.10', 'kale', dict(bg='figs_3.jpg')),
 ('4.14', 'foto', dict(img='figs_1.jpg', cap='FIGSBURY RING, SALISBURY')),
 ('4.20', 'kart', dict(bg='golding_1.jpg', bgk=dict(blur=40, dark=0.7, sat=0.2), inset='golding_1.jpg')),
 ('4.23', 'ends2', dict(bg='tonga_1.jpg')),
 ('4.28', 'foto', dict(img='kilise_1.jpg', cap='TONGA KİLİSESİ, NUKU\'ALOFA', z1=1.15, list3=[('4.34', 'evde'), ('4.35', 'köyde'), ('4.36', 'kilisede')])),
 ('4.38', 'foto', dict(img='figs_3.jpg', cap='FIGSBURY RING, SALISBURY')),
 ('4.41', 'kart', dict(bg='tonga_4.jpg', bgk=dict(blur=48, dark=0.76, sat=0.3))),
 ('4.46', 'film', dict(shots=['yananada'])),
 ('4.48', 'final', dict(bg='ata_1.jpg')),
 ('4.50', 'stok', dict(v=['ates3'], speed=0.7)),
]

def ids_between(a, b):
    i0 = ORDER.index(a); i1 = ORDER.index(b) if b else len(ORDER)
    return [i for i in ORDER[i0:i1] if LINES[i]['txt']]
KLIPAT = {L(i): i for i in ORDER if not LINES[i]['txt']}

SC = []
for k, (i, kind, o) in enumerate(S):
    nxt = S[k + 1][0] if k + 1 < len(S) else None
    a = 0.0 if k == 0 else L(i) - 0.35
    b = (L(nxt) - 0.35) if nxt else DUR
    SC.append((a, b, kind, o, ids_between(i, nxt)))
# önceki sahnenin bitişini bu sahnenin başına eşitle
SC = [(SC[k][0], SC[k + 1][0] if k + 1 < len(SC) else DUR) + SC[k][2:] for k in range(len(SC))]

def BGX(o, default='tonga_1.jpg'):
    n = o.get('bg', default)
    if n == 'ates':
        return C('atesbg', lambda: Image.new('RGBA', (W, H), (12, 9, 8, 255)))
    return BG(n, **o.get('bgk', {}))

def scene(k, t):
    a, b, kind, o, ids = SC[k]
    if kind == 'film':
        img = FILM(t, a, b, o['shots'], ids, dark=o.get('dark', 0))
        if o.get('title'):
            u = A(t, a + 0.4, 1.0) * (1 - A(t, L(ids[1]) + 0.8, 0.6) if len(ids) > 1 else 1)
            if u > 0:
                img = Image.blend(img, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.35 * u)
                text(img, (960, 500), o['title'], 96, WHITE, 'Light', 'mm', 16, int(255 * u), caps=False)
        return img
    if kind == 'stok':
        return STOK(t, a, b, o['v'], ids, o)
    if kind == 'klip':
        return KLIPF(t, a + 0.35, o['name'])
    if kind == 'golding':
        img = BG('golding_1.jpg', blur=40, dark=0.66, sat=0.2).copy()
        from ferah import inset
        u = A(t, a + 0.15, 0.8)
        lay = img.copy(); inset(lay, I('golding_1.jpg').crop((0, 100, 1920, 2400)), (330, 140, 900, 880), sat=0.0, dark=0.05)
        img = Image.blend(img, lay, u) if u < 1 else lay
        DIV(img, t, a + 0.4, 1340, 430, 340, 'WILLIAM GOLDING', 40)
        T(img, t, a + 1.0, (1340, 520), '1911 – 1993', 28, FAINT)
        T(img, t, L(ids[1]), (1340, 640), 'Nobel Edebiyat Ödülü · 1983', 32, GOLD)
        T(img, t, L(ids[1]) + 0.6, (1340, 700), 'Sineklerin Tanrısı · 1954', 30, SOFT)
        credit(img, 'WILLIAM GOLDING, 1983 · FOTOĞRAF: WIKIMEDIA COMMONS')
        return img
    if kind == 'foto':
        if o.get('fit'):
            base = C(('ff', o['img']), lambda: FIT(o['img'], o.get('sat', 0.95)))
        else:
            base = C(('fs', o['img'], o.get('sat', 0.95)), lambda: bg(I(o['img']), blur=0, dark=o.get('dark', 0.15), sat=o.get('sat', 0.95)))
        img = push(base, t, a, b, 1.0, o.get('z1', 1.08), o.get('fx', 0.5), o.get('fy', 0.5))
        GRAD(img, 'bottom', 0.42, 0.9)
        if o.get('div'): DIV(img, t, L(o['div'][0]), 960, 170, 420, o['div'][1], 30)
        if o.get('list3'):
            GRAD(img, 'bottom', 0.7, 0.85)
            for k2, (li, w) in enumerate(o['list3']):
                T(img, t, L(li), (960 + (k2 - 1) * 380, 660), w, 60, GOLD if w == 'kilisede' else WHITE)
        if o.get('label'): DIV(img, t, a + 0.5, 960, 150, 260, o['label'], 34)
        if o.get('big'): T(img, t, a + 0.8, (960, 470), o['big'], 120, WHITE, 'ExtraLight', 'mm', 10)
        SUB(img, t, ids); credit(img, o.get('cap', ''))
        return img
    if kind == 'harita':
        img = C('mapbg', lambda: _mapbg()).copy()
        MAP(img, t, a + 0.2, b, o['mode']); SUB(img, t, ids, y=960, size=42)
        return img
    img = BGX(o).copy()
    if kind == 'kart':
        if o.get('inset'):
            from ferah import inset
            lay = img.copy(); inset(lay, I(o['inset']).crop((0, 100, 1920, 2400)), (160, 200, 620, 820), sat=0.0, dark=0.05)
            u = A(t, a + 0.2, 0.8); img = Image.blend(img, lay, u) if u < 1 else lay
            STACK(img, t, ids, x=1200)
        elif o.get('list'):
            STACK(img, t, ids[:2], cy=360)
            li = ids[2] if len(ids) > 2 else None
            if li:
                its = [(L(li) + k * 0.45, w) for k, w in enumerate(o['list'])]
                if t < L(ids[3]) - 0.3 if len(ids) > 3 else True: LIST(img, t, its, y=560)
            if len(ids) > 3: STACK(img, t, ids[3:], cy=640)
        elif o.get('list3'):
            STACK(img, t, [i for i in ids if i < '4.34'], cy=460)
            if t >= L('4.34') - 0.3:
                pass
            for k2, (li, w) in enumerate(o['list3']):
                T(img, t, L(li), (960 + (k2 - 1) * 380, 760), w, 54, GOLD if w == 'kilisede' else WHITE)
        else:
            STACK(img, t, ids)
        if o.get('div'): DIV(img, t, L(o['div'][0]), 960, 170, 420, o['div'][1], 30)
        return img
    if kind == 'sayi':
        if o.get('fire'): SPARKS(img, t, 960, 900, 40, 0.8)
        cur = None
        for (li, s) in o['big']:
            if t >= L(li) - 0.2: cur = (li, s)
        if cur: KN.K(img, t, L(cur[0]) - 0.2, [(cur[1], 'b', WHITE)], (960, 430), 150, 'pop', 0.05)
        if o.get('div'): DIV(img, t, L(o['div'][0]), 960, 600, 380, o['div'][1], 34)
        SUB(img, t, ids, y=760 if not o.get('div') else 820, size=46)
        return img
    if kind == 'names':
        T(img, t, a + 0.2, (960, 300), 'ALTI ÇOCUK', 26, FAINT, 'Regular', 'mm', 6)
        NAMES(img, t, ids); return img
    if kind == 'strike':
        STACK(img, t, ids[:1], cy=330)
        LIST(img, t, [(L(i), s) for i, s in o['items']], y=540, strike=True)
        STACK(img, t, ids[3:], cy=760); return img
    if kind == 'ates':
        k2 = A(t, L(ids[-1]), 1.2)
        SPARKS(img, t, 960, 900, 50, k2)
        STACK(img, t, ids, cy=420); return img
    if kind == 'pairs':
        STACK(img, t, ids[:2], cy=300)
        PAIRS(img, t, L(ids[2]) if len(ids) > 2 else a, times=[L(i) for i in ids[2:5]] if len(ids) >= 5 else None)
        return img
    if kind == 'ends':
        img = SHARP('tonga_5.jpg', 0.18, 0.9).copy(); GRAD(img, 'bottom', 0.35, 0.85)
        ENDS(img, t, L('2.59'), 0, L('2.61') + 0.3)
        SUB(img, t, ids, y=960, size=44); credit(img, 'PASİFİK · TEMSİLİ'); return img
    if kind == 'ends2':
        img = SHARP('tonga_5.jpg', 0.18, 0.9).copy(); GRAD(img, 'bottom', 0.35, 0.85)
        u = A(t, L('4.25'), 0.6) * (1 - A(t, L('4.26'), 0.4))
        if u > 0:
            for (x, y) in [(700, 520), (930, 470), (1110, 640)]:
                DOT(img, x - 16, y, GOLD, 11, int(230 * u)); DOT(img, x + 16, y, GOLD, 11, int(230 * u))
        if t >= L('4.26'): ENDS(img, t, L('4.26') + 0.2, 0, DUR + 9)
        SUB(img, t, ids, y=960, size=44); credit(img, 'PASİFİK · TEMSİLİ'); return img
    if kind == 'gitar':
        STACK(img, t, ids[:1], cy=260)
        its = [(L('2.63'), 'tahta'), (L('2.64'), 'yarım hindistan cevizi'), (L('2.65'), '6 çelik tel')]
        if t < L('2.66') - 0.3:
            for k2, (aa, s) in enumerate(its): T(img, t, aa, (960 + (k2 - 1) * 560, 540), s, 46, WHITE)
        else:
            KN.K(img, t, L('2.66'), [('= bir', 'n'), ('gitar', 'b', GOLD)], (960, 540), 92, 'pop', 0.08)
        STACK(img, t, ids[5:], cy=800); return img
    if kind == 'quote':
        T(img, t, a + 0.1, (960, 250), LINES['3.20']['txt'] + ' ' + LINES['3.21']['txt'], 30, SOFT)
        T(img, t, L('3.22'), (960, 330), 'İngilizce bağırıyor:', 30, FAINT)
        for k2, i in enumerate(['3.23', '3.24', '3.25']):
            KN.K(img, t, L(i), [('"' + LINES[i]['txt'].rstrip('.') + '."', 'n', WHITE if k2 < 2 else GOLD)], (960, 480 + k2 * 110), 72, 'rise', 0.1)
        return img
    if kind == 'versus':
        hair(img, 960, 300, 960, 300)
        from ferah import vhair
        vhair(img, 960, 280, 820, int(90 * A(t, a, 0.6)))
        T(img, t, L('3.56'), (520, 330), 'GOLDING', 30, FAINT, 'Regular', 'mm', 6)
        T(img, t, L('3.57'), (520, 460), 'kurallar kalkınca', 44, SOFT)
        T(img, t, L('3.57') + 1.2, (520, 540), 'insan vahşileşir', 52, RED)
        T(img, t, L('3.58'), (1400, 330), 'ATA', 30, GOLD, 'Regular', 'mm', 6)
        T(img, t, L('3.58'), (1400, 460), 'yetişkin yok', 44, SOFT)
        T(img, t, L('3.59'), (1400, 540), 'vahşet yok', 52, WHITE)
        KN.K(img, t, L('3.60'), [('Kendi', 'n'), ('kurallarını', 'b', GOLD), ('kendileri koydu.', 'n')], (960, 820), 54, 'rise', 0.1)
        return img
    if kind == 'kale':
        STACK(img, t, ids[:1], cy=220)
        ISLAND(img, 960, 600, 0.6, 140)
        u1 = A(t, L('4.12'), 0.6); u2 = A(t, L('4.13'), 0.6)
        for j in range(4):
            if u1 > 0: DOT(img, 930 + (j % 2) * 60, 570 + (j // 2) * 60, GOLD, 10, int(230 * u1))
            if u2 > 0: DOT(img, 560 - 60 * (1 - eo((t - L('4.13')) / 1.5)) + (j % 2) * 50, 560 + (j // 2) * 60, RED, 10, int(230 * u2))
        T(img, t, L('4.12'), (960, 860), 'SAVUNAN', 28, GOLD, 'Regular', 'mm', 5)
        T(img, t, L('4.13'), (540, 860), 'SALDIRAN', 28, RED, 'Regular', 'mm', 5)
        return img
    if kind == 'final':
        base = SHARP('ata_1.jpg', 0.3, 0.8)
        img = push(base, t, a, b, 1.05, 1.18)
        SPARKS(img, t, 960, 820, 40, A(t, L('4.50'), 1.5))
        GRAD(img, 'bottom', 0.5, 0.9)
        SUB(img, t, ids, y=920, size=48)
        return img
    STACK(img, t, ids); return img

def _mapbg():
    im = Image.new('RGBA', (W, H), (10, 16, 26, 255))
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([300, 0, 1700, 1100], fill=90)
    lit = Image.new('RGBA', (W, H), (24, 44, 66, 255)); lit.putalpha(g.filter(ImageFilter.GaussianBlur(240))); im.alpha_composite(lit)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(0, W, 160): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 14))
    for y in range(0, H, 160): d.line([(0, y), (W, y)], fill=(255, 255, 255, 14))
    im.alpha_composite(lay); vig(im, 0.6); return im

def frame(t):
    k = next((j for j, s in enumerate(SC) if s[0] <= t < s[1]), len(SC) - 1)
    img = scene(k, t)
    a = SC[k][0]
    if k > 0 and t < a + 0.35:
        img = Image.blend(scene(k - 1, t), img, ss((t - a) / 0.35))
    if t < 0.6: img = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), img, ss(t / 0.6))
    if t > DUR - 2.5: img = Image.blend(img, Image.new('RGBA', (W, H), (0, 0, 0, 255)), ss((t - (DUR - 2.5)) / 2.0))
    return img.convert('RGB')

if __name__ == '__main__':
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 0; b = float(sys.argv[2]) if len(sys.argv) > 2 else DUR
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(B, 'ata_video.mp4')
    if len(sys.argv) > 4 and sys.argv[4] == 'png':
        frame(a).save(out); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    import time; t0 = time.time(); r = range(int(round(a * FPS)), int(round(b * FPS)))
    for n, i in enumerate(r):
        p.stdin.write(frame(i / FPS).tobytes())
        if n % 240 == 0: print(f'{n}/{len(r)} {time.time() - t0:.0f}s', flush=True)
    p.stdin.close(); p.wait(); print('ok', out, DUR)
