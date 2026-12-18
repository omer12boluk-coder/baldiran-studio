# Cioran uzun video: çekim planı + render. Nietzsche/Milgram planından türetildi.
# Arşiv: Apocalipsa după Cioran (Liiceanu, 1990) + kod kartları (kartlar.py) + Theseus kod katmanı.
# Zamanlama: voice_map.json varsa Ömer'in kaydından, yoksa tahmini okuma hızından (100 kelime/dk).
#   python3 plan.py info | kontrol
#   python3 plan.py sheet all out/kontak.jpg
#   python3 plan.py kare 12.5 out/k.jpg
#   python3 plan.py render <bas> <son> out/x.mp4 [olcek]
#   python3 plan.py ses out/ses.wav          # sessiz önizleme için orijinal ses anları (O1-O5)
import sys, os, math, re, json, subprocess
import numpy as np
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'theseus'))
import r2
from r2 import *
r2.IMG = os.path.join(KOK, 'img'); r2.BRIGHT = {}
sys.path.insert(0, KOK)
from bloklar import BLOKLAR, ORIJINAL, BOLUMLER
import kartlar
from PIL import Image, ImageDraw, ImageFilter

SRC = {'li': os.environ.get('LIICEANU', '/tmp/claude-0/s/357041788777/scratchpad/cioran/src/liiceanu1990.mp4')}
SRCKUNYE = {'li': 'Apocalipsa după Cioran · Gabriel Liiceanu · 1990'}
META = json.load(open(os.path.join(r2.IMG, 'meta.json')))
def CRED(k): return META.get(k, {}).get('kunye', '')
def sn(x):
    if isinstance(x, (int, float)): return float(x)
    m, s = x.split(':'); return int(m) * 60 + float(s)

# ---------- çekim tipleri ----------
def V(src, at, fx=.5, fy=.5, z0=1.0, z1=1.07, fit=None, ov=(), w=1, son=None, dark=0, hold=None):
    d = dict(hold=hold, vid=src, at=sn(at), fx=fx, fy=fy, z0=z0, z1=z1, fit=True if fit is None else fit, ov=list(ov), w=w, dark=dark)
    if son: d['son'] = son
    return d
def S(im, fx=.5, fy=.5, z0=1.0, z1=1.1, fx1=None, fy1=None, fit=False, dark=0, ov=(), w=1, son=None):
    d = dict(img=im, fx=fx, fy=fy, z0=z0, z1=z1, fit=fit, dark=dark, ov=list(ov), w=w)
    if son: d['son'] = son
    if fx1 is not None: d['fx1'] = fx1
    if fy1 is not None: d['fy1'] = fy1
    return d
def SOZ(metin, bas=None, kim='Emil Cioran', **kw):
    k = K('soz', metin=metin, kim=kim, **kw); k['kw_bas'] = bas; return k
def K(kart, w=1, son=None, ov=(), **kw):
    d = dict(kart=kart, kw=kw, ov=list(ov), w=w)
    if son: d['son'] = son
    return d

def tag(t, x, y, t0=.3, rot=-3, size=54): return ('tag', t, x, y, t0, rot, size)
def stamp(t, x, y, t0=.4, rot=-5, size=96): return ('stamp', t, x, y, t0, rot, size)
def plate(n, s, t0=.15): return ('plate', n, s, t0)
def quote(t, who, x=.5, y=.5, t0=.3, width=900): return ('quote', t, who, x, y, t0, width)
def title(big, sub=None, size=140, t0=0): return ('title', big, sub, size, t0)

# ---------- plan ----------
def LI(at, z0=1.0, z1=1.08, fx=.5, fy=.5, **kw): return V('li', at, fx, fy, z0, z1, **kw)
L = {
 'C01': [S('fuseli', fx=.45, fy=.45, z0=1.0, z1=1.12, son='bütün'), S('goya', fx=.5, fy=.62, z0=1.05, z1=1.18, son='ama'), LI('20:21', z0=1.0, z1=1.12)],
 'C02': [S('yildiz', fx=.5, fy=.5, z0=1.0, z1=1.12, son='kitaplarında'),
         LI('13:36.4', z0=1.0, z1=1.1, hold=2.5, ov=[tag('DOĞMUŞ OLMANIN SAKINCASI · 1973', .5, .72, .3, -2, 50)], son='intihar'),
         LI('34:00', z0=1.05, z1=1.15, son='ve'),
         K('tarih', ust='1911 – 1995', alt='seksen dört yıl', son='adı'),
         LI('5:22', z0=1.0, z1=1.1, dark=.35, ov=[title('EMIL CIORAN', 'Romanya, 1911 · Paris, 1995', 150)])],
 'C03': [S('melankoli', fx=.4, fy=.5, z0=1.0, z1=1.1, dark=.45, ov=[title('DÜNYANIN EN KARAMSAR ADAMI', 'neden yaşamaya devam etti?', 110)])],
 'C04': [LI('21:50', ov=[tag('RĂȘINARI · 1911', .5, .82, .3, -2)], son='babası'),
         LI('31:22', z0=1.0, z1=1.1, ov=[plate('EMILIAN CIORAN', 'Babası · köyün papazı')], son='evleri'),
         LI('26:01', z0=1.0, z1=1.12)],
 'C05': [LI('25:21', son='küçük'), LI('25:41', son='ölüm'), LI('24:01', z0=1.0, z1=1.1)],
 'O2a': [LI('26:26.5')], 'O2b': [LI('26:44')],
 'C06': [LI('23:01', son='yaşında-0.4'),
         K('tarih', ust='1921', alt='Sibiu · yatılı okul', son='kendi'),
         LI('31:01', z0=1.0, z1=1.1)],
 'O1': [LI('20:41')],
 'C07': [S('kafe', fx=.5, fy=.45, z0=1.0, z1=1.12, son='herkes'), S('yildiz', fx=.72, fy=.4, z0=1.25, z1=1.4)],
 'C08': [LI('37:15', son='bir'), S('goya', fx=.3, fy=.55, z0=1.2, z1=1.35, son='böyle-0.4'),
         SOZ('Böyle olacağını bilseydim, seni doğurmazdım.', bas='böyle', kim='annesi', son='yıkmadı'),
         LI('38:44', son='varlığının'),
         LI('3:41', z0=1.0, z1=1.12, ov=[tag('BİR RASTLANTI', .5, .82, 'olduğunu-0.6', -3, 64)])],
 'O3': [LI('37:59')],
 'C09': [S('fuseli', fx=.7, fy=.4, z0=1.25, z1=1.4, son='uyuyamayan'), SOZ('Uyuyamayan insansa hiçbir şeyi unutmaz. Her şeyle, her saniye yüz yüzedir.', bas='uyuyamayan')],
 'O4': [LI('39:51')],
 'C10': [LI('14:21', z0=1.0, z1=1.1, hold=2.5, ov=[tag('UMUTSUZLUĞUN DORUKLARINDA · 1934', .5, .82, 'umutsuzluğun', -2, 50)])],
 'C11': [LI('52:21', son='yıllarda-0.5'), LI('48:21', son='bir#3'), LI('48:04', z0=1.0, z1=1.12, ov=[tag('BERLİN · 1933–1935', .5, .84, .3, -2)])],
 'C12': [LI('35:21', dark=.2, son='o'),
         LI('54:41', dark=.35, ov=[stamp('DELİLİK', .5, .5, 'delilik', -6, 130)], son='kitaplarının'),
         LI('52:21', z0=1.05, z1=1.15, dark=.3)],
 'C13': [LI('40:41', son='en'), LI('51:41', z0=1.0, z1=1.12, dark=.3)],
 'C14': [K('harita', rota=('Rășinari', 'Sibiu', 'Berlin', 'Paris'), baslik='PARİS · 1937', vurgu='Paris', sure=2.4, son='fransa'),
         LI('19:54', son='ucuz'), LI('3:01')],
 'C15': [LI('20:01', son='yıllarca'), LI('4:21', son='bu'), K('tarih', ust='KIRK YAŞ', alt='öğrenci yemekhanesine son')],
 'C16': [LI('33:01', son='ilk'),
         LI('13:49.2', z0=1.0, z1=1.1, hold=3.0, ov=[tag('DÖRT KEZ', .72, .68, 'kez-0.3', -4, 64)], son='çıkınca'),
         LI('12:41', son='yabancı'),
         LI('4:01', z0=1.0, z1=1.12)],
 'C17': [LI('14:01', son='ve'), LI('33:21')],
 'C18': [LI('13:36.4', z0=1.0, z1=1.1, hold=3.0, ov=[tag('DOĞMUŞ OLMANIN SAKINCASI · 1973', .5, .72, .3, -2, 50)], son='asıl'),
         SOZ('Asıl felaket ölmek değildi. Doğmaktı.', bas='asıl', kim='', son='ölümden'),
         S('toteninsel', fx=.5, fy=.5, z0=1.0, z1=1.12)],
 'C19': [LI('14:41', son='üstelik'), LI('33:21', son='biri'),
         LI('45:01', dark=.35, ov=[tag('BİR OKURUN MEKTUBU', .5, .82, .3, -2)])],
 'C20': [LI('36:41', son='ama'), LI('35:41', z0=1.05, z1=1.15)],
 'C21': [LI('36:01', dark=.2, son='intihar'), SOZ('İntihar düşüncesi olmasaydı, çoktan kendimi öldürmüştüm.', bas='intihar')],
 'C22': [S('monch', fx=.5, fy=.5, z0=1.0, z1=1.12, son='ve'), LI('43:41', z0=1.0, z1=1.1)],
 'C23': [LI('41:21', son='karamsarlığını'), LI('33:11', z0=1.0, z1=1.1)],
 'O5': [LI('8:04')],
 'C24': [LI('19:56.5', z0=1.05, z1=1.15, ov=[tag('PARİS · ÇATI KATI', .5, .82, .3, -2)], son='neredeyse'),
         LI('14:01', z0=1.15, z1=1.25, ov=[stamp('REDDETTİ', .5, .5, 'reddetti', -6, 120)], son='röportajlardan'),
         LI('4:31')],
 'C25': [LI('20:21', z0=1.05, z1=1.15, son='bütün'), LI('56:01', z0=1.0, z1=1.12)],
 'C26': [S('abtei', fx=.5, fy=.5, z0=1.0, z1=1.1, son='hayatının'), S('toteninsel', fx=.55, fy=.5, z0=1.15, z1=1.3)],
 'C27': [K('tarih', ust='20 HAZİRAN 1995', alt='Paris · seksen dört yaşında')],
 'O6': [LI('7:34')],
 'C28': [LI('24:21', son='ama'), S('gezgin', fx=.5, fy=.35, z0=1.0, z1=1.1, dark=.35, ov=[title('YAŞADI. YAZDI.', 'seksen dört yıl boyunca', 130)])],
 'C29': [S('yildiz', fx=.35, fy=.55, z0=1.1, z1=1.25, son='ve'), S('monet', fx=.5, fy=.5, z0=1.0, z1=1.12)],
 'C30': [S('melankoli', fx=.3, fy=.5, z0=1.15, z1=1.28)],
 'C31': [S('yildiz', fx=.5, fy=.5, z0=1.0, z1=1.08, dark=.5, ov=[title('SEN GECE SAAT ÜÇTE', 'en çok neyi düşünüyorsun?', 120)])],
 'SON': [S('monet', fx=.5, fy=.5, z0=1.05, z1=1.12, dark=.5, ov=[title('BALDIRAN', 'felsefe ve tarih, sorgulayarak', 150)])],
}

ORD = []
_oz = {}
for o in ORIJINAL: _oz.setdefault(o['sonra'], []).append(o['id'])
for b in BLOKLAR:
    ORD.append(b['id']); ORD += _oz.get(b['id'], [])
ORD.append('SON')
BOL = {b['id']: b['bolum'] for b in BLOKLAR}
TXT = {b['id']: ' '.join(s.strip() for s in b['metin'].strip().splitlines() if s.strip()) for b in BLOKLAR}
OR = {o['id']: o for o in ORIJINAL}

WPS = 114 / 60; LEAD = 0.15; GAP = 0.6
# Bölüm kartı yok (Ömer, 17 Ara): bölüm geçişlerinde yalnız farklı uzunlukta bir es. Görüntü bir önceki çekimle sürer,
# müzik o arada nefes alır. Bölüm adları yalnız YouTube açıklamasındaki zaman damgalarında kullanılır.
ES = {2: 1.4, 3: 1.2, 4: 1.6, 5: 1.2, 6: 1.6, 7: 1.8, 8: 2.0, 9: 2.4}
BOLBAS = {}
EK_ARA = {'C01': 0.6, 'C03': 1.2, 'C10': 1.0, 'C21': 1.4, 'C26': 1.2, 'C27': 1.4, 'C29': 1.2, 'C30': 1.0}
SESSIZ = {'SON': 8.0}
VMP = os.environ.get('VOICEMAP', os.path.join(KOK, 'voice_map.json'))
VM = json.load(open(VMP)) if os.path.exists(VMP) else {}
def snap(x): return round(x * FPS) / FPS

def chunks_of(txt):
    sents = [x.strip() for x in re.split(r'(?<=[.?!:])\s+', txt) if x.strip()]; ch = []
    for se in sents:
        ws = se.split()
        if len(ws) <= 12: ch.append(se)
        else:
            n = math.ceil(len(ws) / 10); k = math.ceil(len(ws) / n)
            ch += [' '.join(ws[i:i + k]) for i in range(0, len(ws), k)]
    return ch

def caps_est(txt, t0, D):
    ch = chunks_of(txt); tot = sum(len(c.split()) for c in ch); u = t0 + 0.1; out = []
    for c in ch:
        dd = D * len(c.split()) / tot; out.append((u, u + dd - 0.05, c)); u += dd
    return out

WC = {}; WORDS = {}; BSTART = {}
def nrm(w):
    w = w.replace('İ', 'i').replace('I', 'ı').lower()
    return re.sub(r"[^0-9a-zçğıöşüâîû']", '', w).replace("'", '')

def caps_voiced(txt, v, at):
    ws = [w for w in WC[v['words']] if v['a'] - 0.05 <= w[0] <= v['b']]
    ch = chunks_of(txt); tot = sum(len(c.split()) for c in ch); out = []; cum = 0
    for i, c in enumerate(ch):
        n = len(c.split()); i0 = min(len(ws) - 1, round(cum / tot * len(ws))); i1 = max(i0 + 1, min(len(ws), round((cum + n) / tot * len(ws))))
        x = at + ws[i0][0] - v['a']; y = at + ws[i1 - 1][1] - v['a']
        if i == len(ch) - 1: y = at + (v['b'] - v['a'])
        out.append((x, y + 0.1, c)); cum += n
    for k in range(len(out) - 1): out[k] = (out[k][0], min(out[k][1], out[k + 1][0] - 0.02), out[k][2])
    return out

def anc_abs(bid, spec):
    """'kelime' | 'kelime#2' | 'kelime>' (bitişi) ; +0.3 / -0.2 eklenebilir. Mutlak saniye."""
    m = re.match(r"^([^#>+\-]+)(?:#(\d+))?(>)?([+\-][0-9.]+)?$", spec)
    ww, nth, son, off = nrm(m.group(1)), int(m.group(2) or 1), bool(m.group(3)), float(m.group(4) or 0)
    if bid in WORDS:
        hits = [x for x in WORDS[bid] if x[2].startswith(ww)]
        if len(hits) >= nth: x = hits[nth - 1]; return (x[1] if son else x[0]) + off
        print('UYARI çapa bulunamadı', bid, spec, file=sys.stderr)
    ws = [nrm(x) for x in TXT.get(bid, '').split()]; idx = [i for i, x in enumerate(ws) if x.startswith(ww)]
    if len(idx) < nth: print('UYARI çapa yok', bid, spec, file=sys.stderr)
    i = idx[nth - 1] if len(idx) >= nth else 0
    return BSTART.get(bid, 0) + LEAD + (i + (1 if son else 0)) / WPS + off

def R(sh, x): return x if isinstance(x, (int, float)) else anc_abs(sh['sid'], x) - sh['start']

def build():
    tl = []; caps = []; voice = []; orig = []; t = 0.0; bol = 1
    for bid in ORD:
        if bid in BOL and BOL[bid] != bol:
            bol = BOL[bid]; es = ES.get(bol, 1.4); BOLBAS[bol] = t
            if tl: tl[-1]['dur'] += es                     # önceki çekim es boyunca sürer
            t = snap(t + es)
        shots = L[bid]
        if bid in OR:
            o = OR[bid]; d0 = sn(o['bas']); d1 = sn(o['son']); D = snap(0.25 + (d1 - d0) + 0.6)
            orig.append(dict(sid=bid, at=t + 0.25, a=d0, b=d1)); caps.append((t + 0.25, t + 0.25 + d1 - d0 + 0.3, o['altyazi'], 'orij'))
            s2 = dict(shots[0]); s2['at'] = d0 - 0.25; s2.update(start=t, dur=D, sid=bid, orij=True); tl.append(s2); t = snap(t + D); continue
        txt = TXT.get(bid, '')
        if bid in SESSIZ: D = SESSIZ[bid]
        elif bid in VM:
            v = VM[bid]
            if v['words'] not in WC: WC[v['words']] = json.load(open(os.path.join(KOK, v['words'])))
            D = LEAD + (v['b'] - v['a']) + GAP + EK_ARA.get(bid, 0)
            voice.append(dict(sid=bid, file=v['file'], a=v['a'], b=v['b'], at=t + LEAD))
            caps += [c + ('ses',) for c in caps_voiced(txt, v, t + LEAD)]
            WORDS[bid] = [(t + LEAD + w[0] - v['a'], t + LEAD + w[1] - v['a'], nrm(w[2])) for w in WC[v['words']] if v['a'] - 0.05 <= w[0] <= v['b']]
        else:
            sure = len(txt.split()) / WPS
            D = LEAD + sure + GAP + EK_ARA.get(bid, 0); caps += [c + ('ses',) for c in caps_est(txt, t + LEAD, sure)]
        D = snap(D); BSTART[bid] = t
        # 'son' çapası olan çekimler sınır koyar; aradaki çekimler kalan süreyi ağırlıklarına göre paylaşır
        sinir = [(i, anc_abs(bid, s['son'])) for i, s in enumerate(shots) if 'son' in s and i < len(shots) - 1] + [(len(shots) - 1, t + D)]
        u = t; i0 = 0
        for (ib, tb) in sinir:
            grup = shots[i0:ib + 1]; tw = sum(s.get('w', 1) for s in grup); span = max(0.8 * len(grup), tb - u)
            for s in grup:
                d = span * s.get('w', 1) / tw
                s2 = dict(s); s2['start'] = u; s2['dur'] = d; s2['sid'] = bid; tl.append(s2); u += d
            i0 = ib + 1
        t = snap(max(t + D, u))
    return tl, caps, voice, orig, t

TL, CAPS, VOICE, ORIG, TOTAL = build()

# ---------- arşiv video okuyucu ----------
class Okuyucu:
    def __init__(self): self.p = None; self.key = None; self.n = None; self.w = self.h = 0
    def kare(self, src, at, t):
        k = (src, at); f = int(round(t * FPS))
        if self.key == k and self.n == f + 1 and getattr(self, 'son_kare', None) is not None: return self.son_kare
        if self.key != k or self.n != f:
            if self.p: self.p.kill()
            w, h = 1416, 1080
            self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-nostdin', '-ss', f'{at + f / FPS:.3f}', '-i', SRC[src], '-an',
                                       '-vf', f'fps={FPS},scale={w}:{h}:flags=lanczos,unsharp=5:5:0.7', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                      stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.key = k; self.n = f; self.w, self.h = w, h
        b = self.p.stdout.read(self.w * self.h * 3)
        self.n += 1
        if len(b) < self.w * self.h * 3: return Image.new('RGB', (self.w, self.h))
        self.son_kare = Image.frombuffer('RGB', (self.w, self.h), b); return self.son_kare
OKU = Okuyucu()

def render_video(sh, t):
    im = OKU.kare(sh['vid'], sh['at'], min(t, sh['hold']) if sh.get('hold') is not None else t)
    if sh['fit']:
        bg = im.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        fr = Image.blend(bg, Image.new('RGB', (W, H), NAVY), 0.6)
        fr.paste(im, ((W - im.width) // 2, 0))
        d = ImageDraw.Draw(fr); x0 = (W - im.width) // 2
        d.line((x0 - 2, 0, x0 - 2, H), fill=(0, 0, 0), width=4); d.line((x0 + im.width + 1, 0, x0 + im.width + 1, H), fill=(0, 0, 0), width=4)
    else:
        fr = im
    u = t / max(sh['dur'], .01); z = sh['z0'] + (sh['z1'] - sh['z0']) * ease(u)
    cw, ch = W / z, H / z; x0 = min(max(sh['fx'] * W - cw / 2, 0), W - cw); y0 = min(max(sh['fy'] * H - ch / 2, 0), H - ch)
    fr = fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    dk = sh.get('dark', 0)
    if dk: fr = Image.blend(fr, Image.new('RGB', (W, H), (8, 10, 18)), dk)
    return fr

def render_card(sh, t):
    kw = {}
    for k, v in sh['kw'].items():
        if k in ('olaylar', 'gruplar'): v = [(R(sh, a), b) for a, b in v]
        elif k in ('zamanlar',): v = tuple(R(sh, a) for a in v)
        elif k in ('t_ac', 't_ikinci', 't_dolu', 't_buyuk', 't_rota', 'kirmizi', 't_imza', 't_damga'): v = R(sh, v)
        elif k == 'sonuc': v = (R(sh, v[0]), v[1])
        kw[k] = v
    if sh['kart'] == 'soz': kw['zamanlar'] = soz_zaman(sh)
    return kartlar.KARTLAR[sh['kart']](t, sh['dur'], **kw)

def soz_zaman(sh):
    """Sözün kelimelerini Ömer'in kaydındaki kelimelerle sırayla eşleştirir; çekim içi saniye listesi."""
    key = ('sz', sh['sid'], sh['start'])
    if key in _SZ: return _SZ[key]
    ws = [nrm(w) for w in sh['kw']['metin'].split()]
    bas = R(sh, sh['kw_bas']) if sh.get('kw_bas') else 0.0
    kay = [x for x in WORDS.get(sh['sid'], []) if x[0] - sh['start'] >= bas - .3]
    out = []; k = 0
    for w in ws:
        for k2 in range(k, min(k + 4, len(kay))):
            if kay[k2][2][:4] == w[:4] or (len(w) > 3 and w[:3] == kay[k2][2][:3]):
                out.append(kay[k2][0] - sh['start']); k = k2 + 1; break
        else: out.append(None)
    if all(x is None for x in out): r_ = None
    else:
        for i in range(len(out)):                        # eşleşmeyenleri komşulardan doldur
            if out[i] is None:
                p_ = next((out[j] for j in range(i - 1, -1, -1) if out[j] is not None), None)
                n_ = next((out[j] for j in range(i + 1, len(out)) if out[j] is not None), None)
                out[i] = (p_ + .25) if p_ is not None else (n_ - .25)
        r_ = out
    _SZ[key] = r_; return r_
_SZ = {}

def draw_overlays(fr, sh, t):
    for o in sh['ov']:
        k = o[0]
        if k == 'tag':
            _, tx, x, y, t0, rot, size = o; t0 = R(sh, t0)
            im = cached(('tag', tx, size), lambda: paper_tag(tx, size)); paste_pop(fr, im, x * W, y * H, t, t0, rot)
        elif k == 'stamp':
            _, tx, x, y, t0, rot, size = o; t0 = R(sh, t0)
            im = cached(('stamp', tx, size), lambda: stamp_img(tx, size)); paste_pop(fr, im, x * W, y * H, t, t0, rot, kind='slam')
        elif k == 'plate':
            _, n, s_, t0 = o; t0 = R(sh, t0)
            im = cached(('plate', n, s_), lambda: name_plate(n, s_)); dt = t - t0
            if dt >= 0: fr.paste(im, (round(-im.width + (90 + im.width) * eout(dt / 0.35)), 90), im)
        elif k == 'quote':
            _, tx, who, x, y, t0, width = o; t0 = R(sh, t0)
            im = cached(('q', tx, who, width), lambda: lines_card([tx], width, 56, CARI, who)); paste_pop(fr, im, x * W, y * H, t, t0, -1.5)
        elif k == 'title':
            _, big, sub, size, t0 = o
            im = cached(('ti', big, sub, size), lambda: title_img(big, sub, size)); a = ease(min(1, (t - t0) / 0.4))
            if a <= 0: continue
            im2 = im
            if a < 1: im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a)))
            fr.paste(im2, (0, round(H * .47 - im.height / 2 + (1 - a) * 30)), im2)
    return fr

def orij_cap(text):
    f = F(FIR, 44); lines = []
    for part in text.split(' / '):
        cur = ''
        for w_ in part.split():
            tt = (cur + ' ' + w_).strip()
            if f.getlength(tt) > 1400 and cur: lines.append(cur); cur = w_
            else: cur = tt
        lines.append(cur)
    lh = 60; w = int(max(f.getlength(l) for l in lines)) + 70; h = lh * len(lines) + 34
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 10, fill=(8, 10, 18, 200)); d.rectangle((0, 0, 8, h), fill=GOLD + (255,))
    y = 16
    for l in lines: d.text(((w - f.getlength(l)) / 2, y), l, font=f, fill=(255, 228, 160)); y += lh
    return im

def frame_at(T):
    lo, hi_ = 0, len(TL) - 1
    while lo < hi_:
        m = (lo + hi_ + 1) // 2
        if TL[m]['start'] <= T: lo = m
        else: hi_ = m - 1
    sh = TL[lo]; t = T - sh['start']
    if 'vid' in sh: fr = render_video(sh, t)
    elif 'kart' in sh: fr = render_card(sh, t)
    elif not os.path.exists(os.path.join(r2.IMG, sh['img'] + '.jpg')): fr = kartlar.yer_tutucu(t, sh['dur'], sh['img'])
    else: fr, _, _ = render_image(sh, t)
    draw_overlays(fr, sh, t)
    if not sh.get('chapter'):
        kr = SRCKUNYE.get(sh.get('vid')) or CRED(sh.get('img', ''))
        if kr:
            im = cached(('cr', kr), lambda: credit_img(kr)); fr.paste(im, (W - im.width - 24, 22), im)
    if sh.get('orij'):
        im = cached(('orj',), lambda: paper_tag('CIORAN’IN SESİ · 1990', 34)); fr.paste(im, (60, 40), im)
    for a, b, c, tur in CAPS:
        if a <= T < b:
            if tur == 'orij':
                im = cached(('oc', c), lambda: orij_cap(c)); fr.paste(im, (round(W / 2 - im.width / 2), H - 80 - im.height), im)
            elif 'kart' not in sh or sh['kart'] not in ('soru', 'soz'):
                im = cached(('cap', c), lambda: cap_img(c)); fr.paste(im, (round(W / 2 - im.width / 2), H - 70 - im.height), im)
            break
    fr = finish(fr, T)
    if sh.get('chapter'):
        a = min(1, t / 0.3, (sh['dur'] - t) / 0.3)
        if a < 1: fr = Image.blend(Image.new('RGB', (W, H)), fr, max(0, a))
    return fr

def render(a_s, b_s, out, fps=FPS, scale=1.0):
    ow, oh = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(int(round(a_s * fps)), int(round(b_s * fps))):
        fr = frame_at(f / fps)
        if scale != 1.0: fr = fr.resize((ow, oh), Image.BILINEAR)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

def ses_orij(out):
    """Kayıt yokken: yalnız orijinal ses anlarını zaman çizelgesine yerleştiren 48 kHz wav."""
    n = int(TOTAL * 48000) + 48000; buf = np.zeros((n, 2), np.float32)
    for o in ORIG:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{o['a']}", '-t', f"{o['b'] - o['a']}", '-i', SRC['li'], '-ac', '2', '-ar', '48000',
                              '-af', 'highpass=f=100,lowpass=f=9000,loudnorm=I=-18', '-f', 'f32le', '-'], capture_output=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2); i = int(o['at'] * 48000); buf[i:i + len(a)] += a[:n - i]
    import wave
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'info'
    os.makedirs(os.path.join(KOK, 'out'), exist_ok=True)
    if cmd == 'info':
        print(len(TL), 'çekim', round(TOTAL, 1), 'sn', round(TOTAL / 60, 2), 'dk', 'sesli blok', len(VOICE))
        ds = [s['dur'] for s in TL]; print('ort', round(sum(ds) / len(ds), 2), 'min', round(min(ds), 2), 'max', round(max(ds), 2))
        av = sum(s['dur'] for s in TL if 'vid' in s); print('arşiv', round(av, 1), 'sn', f'%{100 * av / TOTAL:.0f}',
              'experimenter', round(sum(s['dur'] for s in TL if s.get('vid') == 'ex'), 1), 'sn')
    elif cmd == 'kontrol':
        eksik = [b for b in ORD if b not in L]; print('planı olmayan blok:', eksik or 'yok')
        print('görseli olmayan:', sorted({s['img'] for s in TL if 'img' in s and not os.path.exists(os.path.join(r2.IMG, s['img'] + '.jpg'))}) or 'yok')
    elif cmd == 'sheet':
        idx = list(range(len(TL))) if sys.argv[2] == 'all' else [int(x) for x in sys.argv[2].split(',')]
        out = sys.argv[3]; tw, th = 384, 216; cols = 6
        sh_ = Image.new('RGB', (tw * cols, th * math.ceil(len(idx) / cols)))
        for j, i in enumerate(idx):
            s = TL[i]; im = frame_at(s['start'] + s['dur'] * 0.6).resize((tw, th))
            ImageDraw.Draw(im).text((6, 4), f"{i} {s['sid']} {s['start']:.0f}s", font=F(FIR, 18), fill=(255, 255, 0))
            sh_.paste(im, ((j % cols) * tw, (j // cols) * th))
        sh_.save(out, quality=75)
    elif cmd == 'kare':
        frame_at(float(sys.argv[2])).save(sys.argv[3], quality=88)
    elif cmd == 'render':
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], scale=float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
    elif cmd == 'ses':
        ses_orij(sys.argv[2])
