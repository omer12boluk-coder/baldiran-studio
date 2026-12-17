# Özgür irade ("Bu videoyu sen mi açtın?") uzun video: çekim planı + render.
# Çeşitli dil: gerçek portreler/tablolar (kamu malı) + noir silüet sahneleri (noir_sahne.py) + 3D sahneler (oda3d.py, önceden çizilir: k3d/)
# + kodla çizilen bilgi kartları (kartlar.py). Zamanlama: voice_map.json varsa kayıttan, yoksa tahmini okuma hızından.
#   python3 plan.py info | zaman | kontrol | sheet all out.jpg | kare <sn> out.jpg | render <bas> <son> out.mp4 [olcek]
import sys, os, math, re, json, subprocess
import numpy as np
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'theseus'))
import r2
from r2 import *
r2.IMG = os.environ.get('IMGDIR', os.path.join(KOK, 'img'))
r2.BRIGHT = {}

# Sıcak palet: isim levhası ve altyazı kutusu lacivert yerine koyu kahve (r2 Theseus'la ortak, ona dokunulmaz)
KAHVE = (30, 20, 12)
def _golgeli(im, yaricap=10, guc=200):
    """RGBA yazının arkasına yumuşak koyu gölge (kutusuz okunurluk)."""
    al = im.split()[3].filter(ImageFilter.GaussianBlur(yaricap)).point(lambda v: min(255, int(v * guc / 100)))
    g = Image.new('RGBA', im.size, (12, 8, 4, 0)); g.putalpha(al)
    return Image.alpha_composite(g, im)

def satirla(text, f, maxw):
    lines = []; cur = ''
    for w_ in text.split():
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > maxw and cur: lines.append(cur); cur = w_
        else: cur = tt
    return lines + [cur]

def yazi_blok(text, f, renk, maxw=1500, lh=None, hiza='mm', pad=40):
    lines = satirla(text, f, maxw); lh = lh or int(f.size * 1.22)
    w = int(max(f.getlength(l) for l in lines)) + 2 * pad; h = lh * len(lines) + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        x = w / 2 if hiza == 'mm' else pad
        d.text((x, pad + k * lh + lh / 2), l, font=f, fill=renk + (255,), anchor='mm' if hiza == 'mm' else 'lm')
    return _golgeli(im)

SOLUK_ALTIN = (214, 178, 112)
def name_plate(name, sub):
    f1 = F(CAR, 62); f2 = F(CARI, 34); pad = 40
    w = int(max(f1.getlength(name), f2.getlength(sub))) + 2 * pad + 30; h = 170
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((pad + 30, pad + 30), name, font=f1, fill=CREAM + (255,), anchor='lm')
    d.text((pad + 32, pad + 92), sub, font=f2, fill=SOLUK_ALTIN + (255,), anchor='lm')
    im = _golgeli(im, 14, 230); ImageDraw.Draw(im).rectangle((pad, pad + 6, pad + 3, pad + 112), fill=GOLD + (255,))
    return im

def cap_img(text):
    f = F(FIR, 40); lines = []; cur = ''
    for w_ in text.split():
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > 1500 and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur)
    lh = 54; w = int(max(f.getlength(l) for l in lines)) + 56; h = lh * len(lines) + 26
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 10, fill=KAHVE + (175,)); y = 12
    for l in lines: d.text(((w - f.getlength(l)) / 2, y), l, font=f, fill=(245, 240, 228)); y += lh
    return im
sys.path.insert(0, KOK)
from bloklar import oku
from noir_sahne import SAHNE as NOIR
from kartlar import KART

META = json.load(open(os.path.join(r2.IMG, 'meta.json')))
def CRED(k): return META.get(k, {}).get('kunye', '').replace(' · ', ', ')
K3D = os.path.join(KOK, 'k3d')

# ---------- çekim tipleri ----------
def S(im, fx=.5, fy=.5, z0=1.0, z1=1.1, fx1=None, fy1=None, fit=False, dark=0, ov=(), w=1, son=None):
    d = dict(img=im, fx=fx, fy=fy, z0=z0, z1=z1, fit=fit, dark=dark, ov=list(ov), w=w)
    if son: d['son'] = son
    if fx1 is not None: d['fx1'] = fx1
    if fy1 is not None: d['fy1'] = fy1
    return d
def _anim(tur, ad, ev, base, ov, w, son, dark=0):
    d = dict(anim=ad, tur=tur, ev=dict(ev or {}), base=base, ov=list(ov), w=w, dark=dark)
    if son: d['son'] = son
    return d
def N(ad, ev=None, base=None, ov=(), w=1, son=None, dark=0):
    """Noir sahnesi (canlı çizilir). base: sahne zamanının başladığı blok (birkaç bloğa yayılan tek sahne için)."""
    return _anim('n', ad, ev, base, ov, w, son, dark)
def K(ad, ev=None, base=None, ov=(), w=1, son=None):
    """Bilgi kartı."""
    return _anim('k', ad, ev, base, ov, w, son)
def D(klip, base=None, ov=(), w=1, son=None, dark=0):
    """3D klip (k3d/<klip>/0001.png...). Aynı klip+base birden çok çekime yayılırsa klip o süreye göre yavaşlatılır (hızlandırılmaz)."""
    return _anim('d', klip, None, base, ov, w, son, dark)
def TRI(a, b, c, labels=(), ov=(), w=1, son=None):
    d = dict(tri=(a, b, c), labels=list(labels), ov=list(ov), w=w)
    if son: d['son'] = son
    return d
def CH(roman, ttl, src):
    d = dict(src); d['dark'] = .66; d['ov'] = [('chapter', roman, ttl)]; d['chapter'] = True
    if 'img' in d: d.update(z0=1.05, z1=1.12)
    return d

# Ekran yazısı dili (frontend-design becerisinin "yapay zekâ işi" uyarılarına göre): kâğıt etiket, damga, BÜYÜK HARF etiket,
# "A · B" orta noktası yok. Yazı yalnız bilgi katıyorsa: isim, tarih, gerçek alıntı. Serif (Cardo), cümle düzeni, yumuşak belirme.
# Büyük başlık az (açılış sorusu, cinin adı, suç/övgü, son soru). Tek gösterişli öğe: cinin altın yazısı.
def plate(n, s, t0=.3): return ('plate', n, s, t0)
def soz(t, who, t0=.3): return ('soz', t, who, t0)
def baslik(t, t0=0.3, size=104): return ('baslik', t, t0, size)
def not_(t, x, y, t0=.3, size=46): return ('not', t, x, y, t0, size)
def cin(t, t0=0.1): return ('cin', t, t0)

def var(k): return os.path.exists(os.path.join(r2.IMG, k + '.jpg'))

# ---------- plan ----------
BOLUM = {'O09': ('I', 'Laplace’ın cini', S('orrery', .3, .45)),
         'O18': ('II', 'Üçte bir saniye', N('libet', {}, base='O18')),
         'O25': ('III', 'Zar', D('zar_a')),
         'O32': ('IV', 'Üç cevap', S('atina', .5, .42)),
         'O42': ('V', 'Sen', N('mahkeme', {}, base='O42'))}

LIB = dict(dalga='O21:beyin', bilek='O19:oynatmalarını', isaret='O19:saat', simdi='O19:söylemelerini',
           olc='O20:elektriği', yaz1='O20:ölçtü', yaz2='O21:yaklaşık', simdi2='O21:demeden')
HUME = S('hume', .5, .3, 1.0, 1.14, ov=[plate('David Hume', 'İskoç filozof, 1711–1776')]) if var('hume') else \
       N('tek', {}, ov=[not_('David Hume, İskoç filozof, 1711–1776', .5, .12, .3, 48)])
UC = TRI('spinoza', 'hume', 'descartes', labels=('Spinoza', 'Hume', 'Descartes')) if var('hume') else S('atina', .5, .42, 1.12, 1.0)
L = {
 # Açılış: telefon ışığındaki kişi
 # Ömer: 6. saniyede sahne baştan başlıyordu -> O01-O05 tek sahne (aynı zaman tabanı, kamera kesintisiz)
 'O01': [N('telefon', dict(dokun='O01:açmaya'), base='O01', ov=[baslik('Bu videoyu sen mi açtın?', 'sen', 110)])],
 'O02': [N('telefon', dict(dokun='O01:açmaya', dokun2='O02:dokundun'), base='O01')],   # O01'den kesintisiz
 'O03': [N('telefon', dict(dokun='O02:dokundun', sar0='O03:geri', sar1='O03:geri+2.2'), base='O01')],
 'O04': [N('telefon', dict(say0='O04:anı', say1='O05:$'), base='O01')],
 'O05': [N('telefon', dict(say0='O04:anı', say1='O05:$'), base='O01')],
 'O06': [S('hile', .16, .62, 1.55, 1.12, fx1=.55, fy1=.5)],   # gizli kart: o farkı ne yarattı?
 'O07': [S('matta', .42, .5, 1.25, 1.42, fx1=.5, fy1=.47, ov=[baslik('Peki seçen kim?', 'peki', 120)])],
 'O08': [S('orrery', .5, .5, 1.0, 1.12, ov=[baslik('Laplace’ın cini', 'lapla', 120)])],
 # I. Laplace'ın cini
 'O09': [S('laplace', .5, .35, 1.0, 1.12, ov=[plate('Pierre-Simon Laplace', 'Fransız matematikçi ve gökbilimci, 1749–1827')])],
 'O10': [D('gezegen_a')],
 'O11': [D('bilardo_a')],
 'O12': [S('orrery', .62, .5, 1.5, 1.7, dark=.3, ov=[not_('Olasılıklar Üzerine Felsefi Deneme, 1814', .5, .12, '1814', 44)])],
 'O13': [D('evren_b', base='O13')],
 'O13c': [D('evren_b', base='O13', ov=[cin('Benim için hiçbir şey belirsiz değil. Ben geleceği, aynı geçmişi gördüğüm gibi görüyorum.')])],
 'O14': [D('evren_b', base='O13')],
 'O15': [S('anatomi', .4, .66, 1.7, 1.12, fx1=.45, fy1=.5)],   # kas ve tendon: sadece itiliyor
 'O16': [N('telefon', dict(yan='O16c:@'), base='O16')],
 'O16c': [N('telefon', dict(yan='O16c:@'), base='O16', ov=[cin('Bu videoyu bugün açacağını, sen daha doğmadan önce biliyordum.')])],
 'O17': [D('bilardo_dur')],
 # II. Üçte bir saniye
 'O18': [N('libet', LIB, base='O18', ov=[plate('Benjamin Libet', 'Amerikalı sinirbilimci, deney 1983', 'libet')])],
 'O19': [N('libet', LIB, base='O18')],
 'O20': [N('libet', LIB, base='O18')],
 'O21': [N('libet', LIB, base='O18', ov=[not_('beyin hazırlanıyor: yaklaşık 0,55 saniye önce', .3, .1, 'beyin', 42),
                                         not_('“karar verdim”: yaklaşık 0,2 saniye önce', .3, .17, 'şimdi', 42)])],
 'O22': [N('dugme', dict(yan='O22:düğme', tahmin='O22:hangisini', bas='O22:tahmin'), base='O22', ov=[not_('Soon ve ekibi, 2008', .76, .12, '2008', 44)])],   # Ömer: deney gözle görülsün
 'O23': [S('havapompasi', .5, .33, 1.6, 1.1, fx1=.5, fy1=.5)],   # deney: bilim insanları emin değil
 'O24': [N('telefon', {}, ov=[baslik('Karar, sen farkına varmadan verilmiş olabilir mi?', 'karar', 88)])],
 # III. Zar
 'O25': [N('tek', {})],
 'O26': [D('evren_b', base='O26', dark=.3)],
 'O27': [D('evren_b', base='O26', dark=.3)],
 'O28': [D('zar_b', base='O28')],
 'O29': [D('zar_b', base='O28')],
 'O30': [N('tek', dict(duvar='O30:her', sikis='O31:@'), base='O30')],
 'O31': [N('tek', dict(duvar='O30:her', sikis='O31:@'), base='O30')],
 # IV. Üç cevap
 'O32': [S('atina', .5, .42, 1.0, 1.1)],
 'O33': [S('spinoza', .5, .32, 1.0, 1.14, ov=[plate('Baruch Spinoza', 'Hollandalı filozof, 1632–1677')])],
 'O34': [D('tas_a', base='O34')],
 'O35': [D('tas_a', base='O34', son='ne'),
         S('spinoza', .5, .3, 1.3, 1.45, dark=.35, ov=[soz('İnsanlar kendilerini özgür sanır, çünkü yaptıklarının farkındadırlar ama onları belirleyen sebepleri bilmezler.',
                                                          'Spinoza, Etika, II. kısım', 'ne')])],
 'O36': [HUME],
 'O37': [S('salincak', .52, .6, 1.05, 1.16, fx1=.5, fy1=.58)],   # istediğini yapabilmek
 'O38': [S('atina', .5, .55, 1.15, 1.3, dark=.4, ov=[not_('PhilPapers anketi, 2020: felsefecilerin yaklaşık yüzde 59’u', .5, .12, 'ankette', 46)])],
 'O39': [S('descartes', .5, .3, 1.0, 1.14, ov=[plate('René Descartes', 'Fransız filozof, 1596–1650')])],
 'O40': [N('tek', {})],
 'O41': [UC],
 # V. Sen
 'O42': [N('mahkeme', dict(vur='O43:mahk'), base='O42')],
 'O43': [N('mahkeme', dict(vur='O43:mahk'), base='O42', ov=[baslik('Suç kimin? Övgü kimin?', 'suç', 112)])],
 'O44': [S('schopenhauer', .5, .3, 1.0, 1.14, ov=[plate('Arthur Schopenhauer', 'Alman filozof, 1788–1860'),
                                                  soz('İnsan istediğini yapabilir, ama istediğini isteyemez.', 'Schopenhauer, 1839', 'insan')])],
 'O45': [N('telefon', dict(dokun='açtın'), ov=[baslik('O isteği sana kim verdi?', 'peki', 110)])],
 # Kapanış
 'O46': [S('orrery', .5, .5, 1.12, 1.0, dark=.15)],
 'O47': [N('telefon', dict(kapan='O47c:@+0.6'), base='O47')],
 'O47c': [N('telefon', dict(kapan='O47c:@+0.6'), base='O47', ov=[cin('Ya da verdiğini sanacaksın.')])],
 'SON': [N('tek', {}, dark=.55, ov=[('end',)])],
}

BL = oku(); TXT = {i: t for i, _, t in BL}
ORDER = [i for i, _, _ in BL] + ['SON']; TXT['SON'] = ''
WPS = 2.0; LEAD = 0.15; GAP = 0.3; FIRST_LEAD = 0.5; CHAPTER = 2.2
# Ömer (16 Ara): 'tempo düşük, izleyici sıkılıp kaçacak gibi' -> bloklar arası kısa; yalnız dört büyük soruda nefes payı.
EK_ARA = {'O07': 1.0, 'O13c': 0.5, 'O16c': 0.6, 'O24': 1.2, 'O31': 0.6, 'O43': 1.0, 'O45': 1.2, 'O47': 0.3, 'O47c': 1.2}
SESSIZ = {'SON': 12.0}
CIN = {'O13c', 'O16c', 'O47c'}      # cin sesi (efektli) bloklar: altyazı yerine ekranda cin yazısı
VMP = os.environ.get('VOICEMAP', os.path.join(KOK, 'voice_map.json'))
VM = json.load(open(VMP)) if os.path.exists(VMP) else {}
for _k, _v in VM.items():
    if _v.get('text'): TXT[_k] = _v['text']      # altyazı: kayıtta gerçekten söylenen cümle
def snap(x): return round(x * FPS) / FPS

def chunks_of(txt):
    sents = [x.strip() for x in re.split(r'(?<=[.?!:])\s+', txt) if x.strip()]; ch = []
    for se in sents:
        ws = se.split()
        if len(ws) <= 12: ch.append(se)
        else:
            n = math.ceil(len(ws) / 10); k = math.ceil(len(ws) / n)
            for i in range(0, len(ws), k): ch.append(' '.join(ws[i:i + k]))
    return ch

WC = {}
def caps_voiced(txt, v, at):
    if v['words'] not in WC: WC[v['words']] = json.load(open(os.path.join(KOK, v['words'])))
    ws = [w for w in WC[v['words']] if w[1] > v['a'] + 0.05 and w[0] < v['b']]
    ch = chunks_of(txt); tot = sum(len(c.split()) for c in ch); out = []; cum = 0
    for i, c in enumerate(ch):
        n = len(c.split())
        i0 = min(len(ws) - 1, round(cum / tot * len(ws))); i1 = max(i0 + 1, min(len(ws), round((cum + n) / tot * len(ws))))
        x = at + ws[i0][0] - v['a']; y = at + ws[i1 - 1][1] - v['a']
        if i == len(ch) - 1: y = at + (v['b'] - v['a'])
        out.append((x, y + 0.1, c)); cum += n
    for k in range(len(out) - 1): out[k] = (out[k][0], min(out[k][1], out[k + 1][0] - 0.02), out[k][2])
    return out

def caps_est(txt, t0, D_):
    ch = chunks_of(txt); tot = sum(len(c.split()) for c in ch); u = t0; out = []
    for c in ch:
        dd = D_ * len(c.split()) / tot; out.append((u, u + dd - 0.05, c)); u += dd
    return out

WORDS = {}; BSTART = {}; BEND = {}
def nrm(w):
    w = w.replace('İ', 'i').replace('I', 'ı').lower()
    return re.sub(r"[^0-9a-zçğıöşüâîû]", '', w)

def anc_abs(bid, spec):
    """'kelime' | 'kelime#2' | 'kelime>' (bitişi) | '@' (blok başı) | '$' (blok sonu); sonuna +0.3 / -0.2. Mutlak saniye döner."""
    if ':' in spec: bid, spec = spec.split(':', 1)
    m0 = re.match(r'^([@$])([+\-][0-9.]+)?$', spec)
    if m0: return (BSTART[bid] if m0.group(1) == '@' else BEND[bid]) + float(m0.group(2) or 0)
    m = re.match(r"^([^#>+\-]+)(?:#(\d+))?(>)?([+\-][0-9.]+)?$", spec)
    ww, nth, son, off = m.group(1), int(m.group(2) or 1), bool(m.group(3)), float(m.group(4) or 0)
    ww = nrm(ww)
    if bid in WORDS:
        hits = [x for x in WORDS[bid] if x[2].startswith(ww)]
        if len(hits) >= nth: x = hits[nth - 1]; return (x[1] if son else x[0]) + off
        print('UYARI çapa kayıtta yok (tahmin kullanılıyor)', bid, spec, file=sys.stderr)
    ws = [nrm(x) for x in TXT[bid].split()]; idx = [i for i, x in enumerate(ws) if x.startswith(ww)]
    i = idx[nth - 1] if len(idx) >= nth else 0
    n = max(1, len(ws)); d = BEND.get(bid, BSTART.get(bid, 0) + n / WPS) - BSTART.get(bid, 0) - LEAD
    return BSTART.get(bid, 0) + LEAD + (i + (1 if son else 0)) / n * d + off

def R(sh, x): return x if isinstance(x, (int, float)) else anc_abs(sh['sid'], x) - sh['start']

def build():
    tl = []; caps = []; voice = []; t = 0.0; first = True; chapters = []
    for bid in ORDER:
        if bid in BOLUM:
            r, ttl, src = BOLUM[bid]
            s = CH(r, ttl, src); s.update(start=t, dur=CHAPTER, sid='c' + r)
            if 'anim' in s: s['base'] = s['base'] or ('c' + r); BSTART['c' + r] = t
            tl.append(s); chapters.append(('c' + r, t)); t = snap(t + CHAPTER)
        txt = TXT[bid]; shots = L[bid]
        lead = FIRST_LEAD if first else LEAD
        if bid in SESSIZ:
            D_ = SESSIZ[bid]
            if bid in VM:          # kapanış kartı üstünde kısa veda (ör. abone çağrısı)
                v = VM[bid]; at = t + 1.0
                voice.append(dict(sid=bid, file=v['file'], a=v['a'], b=v['b'], at=at)); caps += caps_voiced(txt, v, at)
        elif bid in VM:
            v = VM[bid]
            D_ = lead + (v['b'] - v['a']) + GAP + EK_ARA.get(bid, 0)
            voice.append(dict(sid=bid, file=v['file'], a=v['a'], b=v['b'], at=t + lead))
            if bid not in CIN: caps += caps_voiced(txt, v, t + lead)
        else:
            sp = len(txt.split()) / WPS * (1.25 if bid in CIN else 1.0)
            D_ = lead + sp + GAP + EK_ARA.get(bid, 0)
            if bid not in CIN: caps += caps_est(txt, t + lead, sp)
        first = False; D_ = snap(D_)
        BSTART[bid] = t; BEND[bid] = t + D_ - GAP - EK_ARA.get(bid, 0)
        if bid in VM and bid not in SESSIZ:
            WORDS[bid] = [(t + lead + w[0] - v['a'], t + lead + w[1] - v['a'], nrm(w[2])) for w in WC[v['words']] if w[1] > v['a'] + 0.05 and w[0] < v['b']]
        tl.append((bid, t, D_, [dict(s, sid=bid) for s in shots]))
        t = snap(t + D_)
    out = []
    for x in tl:
        if isinstance(x, dict): out.append(x); continue
        bid, t0, D_, shots = x
        tw = sum(s.get('w', 1) for s in shots); u = t0
        for i, s in enumerate(shots):
            d = D_ * s.get('w', 1) / tw if i < len(shots) - 1 else t0 + D_ - u
            if 'son' in s and i < len(shots) - 1: d = max(0.5, anc_abs(bid, s['son']) - u)
            s['start'] = u; s['dur'] = d; out.append(s); u += d
    return out, caps, voice, t, chapters

TL, CAPS, VOICE, TOTAL, CHAPTERS = build()

def klip_n(k):
    p = os.path.join(K3D, k)
    return len([f for f in os.listdir(p) if f.endswith('.png')]) if os.path.isdir(p) else 0

# animasyon çapalarını çöz: sahne zamanı = base bloğun başından
for sh in TL:
    if 'anim' in sh:
        b = sh['base'] or sh['sid']; sh['t0'] = BSTART[b]; ev = {}
        for k, spec in sh['ev'].items():
            if isinstance(spec, (int, float)): ev[k] = spec; continue
            sp = spec if ':' in spec else b + ':' + spec
            ev[k] = anc_abs(None, sp) - sh['t0']
        es = [s for s in TL if s.get('anim') == sh['anim'] and (s.get('base') or s['sid']) == b]
        ev['_son'] = max(s['start'] + s['dur'] for s in es) - sh['t0']
        sh['evr'] = ev
        if sh['tur'] == 'd':
            n = klip_n(sh['anim']); sh['hiz'] = min(1.0, (n / FPS) / max(0.1, ev['_son'])) if n else 1.0

# ---------- çizim ----------
def eksik(ad):
    fr = Image.new('RGB', (W, H), (24, 16, 10)); d = ImageDraw.Draw(fr)
    d.text((W / 2, H / 2), f'[{ad} bekleniyor]', font=F(FIR, 48), fill=GOLD, anchor='mm'); return fr

K3C = {}
def k3d_kare(klip, tt, hiz):
    n = klip_n(klip)
    if not n: return eksik('3D: ' + klip)
    i = min(n, 1 + int(tt * hiz * FPS))
    p = os.path.join(K3D, klip, f'{i:04d}.png')
    if p not in K3C:
        if len(K3C) > 6: K3C.clear()
        K3C[p] = Image.open(p).convert('RGB').resize((W, H), Image.BICUBIC)
    return K3C[p].copy()

def render_tri(sh, t):
    u = t / sh['dur']; fr = Image.new('RGB', (W, H)); w3 = W // 3
    for i, k in enumerate(sh['tri']):
        z = 1.0 + 0.08 * ease(u)
        fr.paste(cover(k, .5, .3, z, w3, H), (i * w3, 0))
    d = ImageDraw.Draw(fr)
    for i in (1, 2): d.rectangle((i * w3 - 1, 0, i * w3 + 1, H), fill=(20, 13, 8))
    for i, lab in enumerate(sh['labels']):
        _belir(fr, cached(('not', lab, 52), lambda: yazi_blok(lab, F(CAR, 52), CREAM)), w3 * i + w3 / 2, H * 0.74, t, 0.3 + 0.3 * i)
    return fr

def baslik_img(text, size):
    return yazi_blok(text, F(CAR, size), CREAM, 1500, int(size * 1.15))

def chapter_img(rr, ttl):
    a = yazi_blok(rr, F(CAR, 64), GOLD, pad=10); b = yazi_blok(ttl, F(CAR, 124), CREAM, pad=20)
    im = Image.new('RGBA', (max(a.width, b.width), a.height + b.height), (0, 0, 0, 0))
    im.paste(a, ((im.width - a.width) // 2, 0), a); im.paste(b, ((im.width - b.width) // 2, a.height), b); return im

def cin_img(text):
    """Cinin sözü: altın italik, yumuşak parıltılı."""
    f = F(CARI, 76); lines = []; cur = ''
    for w_ in text.split():
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > 1400 and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur); lh = 100; h = lh * len(lines) + 120
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, ln in enumerate(lines): d.text((W / 2, 60 + k * lh + lh / 2), ln, font=f, fill=GOLD + (255,), anchor='mm')
    glow = im.filter(ImageFilter.GaussianBlur(14)); out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out = Image.alpha_composite(out, glow); out = Image.alpha_composite(out, glow); out = Image.alpha_composite(out, im)
    return out

def end_card(fr, t):
    # 17 Ara: boş daire/çerçeve kaldırıldı (bitiş ekranı öğeleri eklenmeden boş görünüyordu); sahne sade kalır.
    return
    d = ImageDraw.Draw(fr); f = F(CAR, 52)
    d.rounded_rectangle((1010, 330, 1750, 746), 6, outline=SOLUK_ALTIN, width=2)
    d.ellipse((260, 360, 620, 720), outline=SOLUK_ALTIN, width=2)
    d.text((1380, 270), 'Sıradaki video', font=f, fill=CREAM, anchor='mm'); d.text((440, 270), 'Abone ol', font=f, fill=CREAM, anchor='mm')

def _alpha(im, a):
    if a >= 1: return im
    im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a))); return im2

def _belir(fr, im, cx, cy, t, t0, d=0.6, yuksel=14):
    if t < t0: return
    a = ease(min(1.0, (t - t0) / d)); im2 = _alpha(im, a)
    fr.paste(im2, (round(cx - im.width / 2), round(cy - im.height / 2 + (1 - a) * yuksel)), im2)

def _karart(fr, a, guc=120):
    dim = Image.new('RGBA', (W, H), (18, 11, 6, int(guc * a))); fr.paste(dim, (0, 0), dim)

SONDUR = 0.45   # başlık/söz/not/cin yazıları çekim bitmeden yavaşça söner (Ömer 17 Ara: kesmede bir anda kayboluyordu)
def draw_overlays(fr, sh, t):
    fo = ease(min(1.0, max(0.0, (sh['dur'] - t) / SONDUR)))
    yumusak = [o for o in sh['ov'] if o[0] not in ('chapter', 'end')]
    if fo < 1 and yumusak:
        alt = fr.copy(); _draw_overlays(fr, sh, t)
        fr.paste(Image.blend(alt.convert('RGB'), fr.convert('RGB'), fo)); return fr
    return _draw_overlays(fr, sh, t)
def _draw_overlays(fr, sh, t):
    for o in sh['ov']:
        k = o[0]
        if k == 'not':
            _, tx, x, y, t0, size = o; t0 = R(sh, t0)
            _belir(fr, cached(('not', tx, size), lambda: yazi_blok(tx, F(CARI, size), CREAM, 1200)), x * W, y * H, t, t0)
        elif k == 'plate':
            _, n, s_, t0 = o; t0 = R(sh, t0)
            im = cached(('plate', n, s_), lambda: name_plate(n, s_))
            if t >= t0:
                a = ease(min(1.0, (t - t0) / 0.7)); im2 = _alpha(im, a); fr.paste(im2, (round(50 - (1 - a) * 20), 820 - im.height // 2 - 60), im2)
        elif k == 'soz':
            _, tx, who, t0 = o; t0 = R(sh, t0)
            if t < t0: continue
            a = ease(min(1.0, (t - t0) / 0.8)); _karart(fr, a, 90)
            q = cached(('soz', tx), lambda: yazi_blok('“' + tx + '”', F(CARI, 58), CREAM, 1300))
            w_ = cached(('sozk', who), lambda: yazi_blok(who, F(CAR, 34), SOLUK_ALTIN, 1300, pad=16))
            _belir(fr, q, W / 2, H * .4, t, t0, 0.8); _belir(fr, w_, W / 2, H * .4 + q.height / 2 + 10, t, t0 + 0.4, 0.8)
        elif k == 'chapter':
            _, rr, ttl = o; im = cached(('ch', rr, ttl), lambda: chapter_img(rr, ttl))
            _belir(fr, im, W / 2, H * .47, t, 0.0, 0.7, 20)
        elif k == 'baslik':
            _, tx, t0, size = o; t0 = R(sh, t0)
            if t < t0: continue
            a = ease(min(1.0, (t - t0) / 0.7)); _karart(fr, a, 130)
            _belir(fr, cached(('bas', tx, size), lambda: baslik_img(tx, size)), W / 2, H * .45, t, t0, 0.7, 18)
        elif k == 'cin':
            _, tx, t0 = o; t0 = R(sh, t0)
            if t < t0: continue
            a = min(1.0, (t - t0) / 0.8); _karart(fr, a, 110)
            im2 = _alpha(cached(('cin', tx), lambda: cin_img(tx)), a)
            fr.paste(im2, (0, round(H * .5 - im2.height / 2 + (1 - a) * 16)), im2)
        elif k == 'end': end_card(fr, t)
    return fr

def kaynak(sh, T):
    t = T - sh['start']
    if 'anim' in sh:
        tt = T - sh['t0']; son = sh['evr']['_son']
        if sh['tur'] == 'n': return Image.fromarray(NOIR[sh['anim']](tt, son, sh['evr']))
        if sh['tur'] == 'k': return KART[sh['anim']](tt, son, sh['evr'])
        return k3d_kare(sh['anim'], tt, sh.get('hiz', 1.0))
    if 'tri' in sh:
        if not all(os.path.exists(os.path.join(r2.IMG, k + '.jpg')) for k in sh['tri']): return eksik('tablolar')
        return render_tri(sh, t)
    if not os.path.exists(os.path.join(r2.IMG, sh['img'] + '.jpg')): return eksik('tablo: ' + sh['img'])
    return render_image(sh, t)[0]

# Uzun noir/3D çekimlerde kurgu kesmeleri (16 Ara, tempo): aynı sahnenin içinde
# altyazı (cümle parçası) sınırlarında ~3,5 sn'de bir yakın/geniş kadraja atlanır.
KESME_AKTIF = False   # Ömer: düz çizimde açı değişmesi rahatsız ediyor (16 Ara); kesmeler kapalı
KESME_MIN = 6.5; KESME_ARALIK = 3.4
# Theseus'un izleyici tutma eğrisi (vidIQ, 16 Ara): izleyicinin yarısı ilk ~40 sn'de gidiyor;
# ilk dakikada kesmeler daha sık.
GIRIS = 55.0; GIRIS_MIN = 3.5; GIRIS_ARALIK = 1.8
KADRAJ = [(1.0, 0.5, 0.5), (1.22, 0.5, 0.42), (1.11, 0.42, 0.48), (1.3, 0.56, 0.44)]
_kesme = {}

def kesmeler(i):
    if i in _kesme: return _kesme[i]
    sh = TL[i]; a, b = sh['start'], sh['start'] + sh['dur']; k = [a]
    if not KESME_AKTIF: _kesme[i] = k; return k
    giris = a < GIRIS
    mn, ar, pay = (GIRIS_MIN, GIRIS_ARALIK, 1.2) if giris else (KESME_MIN, KESME_ARALIK, 2.0)
    if sh.get('tur') in ('n', 'd') and not sh.get('chapter') and sh['dur'] >= mn:
        sinir = sorted({c[0] for c in CAPS if a + pay < c[0] < b - pay})
        for s in sinir:
            if s - k[-1] >= ar: k.append(s)
    _kesme[i] = k; return k

def kadraj(fr, i, T):
    k = kesmeler(i)
    if len(k) < 2: return fr
    n = sum(1 for s in k if s <= T) - 1
    z, cx, cy = KADRAJ[(n + i) % len(KADRAJ)] if n else KADRAJ[0]
    if z == 1.0: return fr
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2, 0), W - w); y0 = min(max(cy * H - h / 2, 0), H - h)
    return fr.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))

# ---- stok ara görüntüler (Pexels, vidIQ ile bulundu; künye açıklamada). Ömer: anlatılan şey bir an gerçekten görünsün.
# (çapa, süre, kare öneki, ilk kare, hız)
HERE = os.path.dirname(os.path.abspath(__file__))
ARA_TANIM = [('O02:gördün', 2.3, 'tel1', 1, 1.0),
             ('O06:yazı', 2.0, 'para1', 8, 2.0),
             ('O23:yazı', 2.0, 'para4', 40, 2.6)]
ARA = []
def _ara_kur():
    for spec, sure, ad, k0, hiz in ARA_TANIM:
        if not os.path.exists(os.path.join(HERE, 'broll', f'{ad}_0001.jpg')): continue
        bid, w = spec.split(':', 1)
        if bid not in BSTART: continue
        a = anc_abs(bid, w) - 0.15
        ARA.append((a, a + sure, ad, k0, hiz))
def ara_kare(T):
    for a, b, ad, k0, hiz in ARA:
        if a <= T < b:
            n = k0 + int((T - a) * FPS * hiz)
            f = os.path.join(HERE, 'broll', f'{ad}_{n:04d}.jpg')
            while not os.path.exists(f) and n > 1: n -= 1; f = os.path.join(HERE, 'broll', f'{ad}_{n:04d}.jpg')
            im = np.asarray(Image.open(f).convert('RGB'))
            import noir_sahne
            im = noir_sahne._sicak((im.astype(np.float32) * 0.92).astype(np.uint8))
            g = min(1.0, (T - a) / 0.12, (b - T) / 0.12)
            return Image.fromarray(im), g
    return None, 0

def frame_at(T):
    lo, hi_ = 0, len(TL) - 1
    while lo < hi_:
        m = (lo + hi_ + 1) // 2
        if TL[m]['start'] <= T: lo = m
        else: hi_ = m - 1
    sh = TL[lo]; t = T - sh['start']
    fr = kadraj(kaynak(sh, T), lo, T)
    if not ARA: _ara_kur(); ARA.append((-9, -9, '', 0, 1))   # gözcü: bir kez kur
    ar, ag = ara_kare(T)
    if ar is not None: fr = Image.blend(fr, ar, ag) if ag < 1 else ar
    if sh.get('dark') and 'img' not in sh:
        fr = Image.blend(fr, Image.new("RGB", (W, H), (16, 10, 6)), sh['dark'])
    draw_overlays(fr, sh, t)
    keys = [sh['img']] if 'img' in sh else list(sh['tri']) if 'tri' in sh else []
    if not sh.get('chapter') and keys and ar is None:
        ctext = '  |  '.join(dict.fromkeys(c for c in (CRED(k) for k in keys) if c))
        if ctext:
            im = cached(('cr', ctext), lambda: credit_img(ctext)); fr.paste(im, (W - im.width - 24, 22), im)
    if os.environ.get('ALTYAZI', '1') == '1':
        for a, b, c in CAPS:
            if a <= T < b:
                im = cached(('cap', c), lambda: cap_img(c)); fr.paste(im, (round(W / 2 - im.width / 2), H - 54 - im.height), im); break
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

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'info'
    if cmd == 'info':
        print(len(TL), 'çekim', round(TOTAL, 1), 'sn', round(TOTAL / 60, 2), 'dk', 'kayıtlı blok', len(VOICE))
        for c in CHAPTERS: print('bölüm', c[0], round(c[1], 1))
        tur = {}
        for s in TL: k = s.get('tur') or ('tablo' if 'img' in s or 'tri' in s else '?'); tur[k] = tur.get(k, 0) + s['dur']
        print('süre dağılımı:', {k: round(v, 1) for k, v in tur.items()})
        print('3D klipler:', {s['anim']: (klip_n(s['anim']), round(s['evr']['_son'], 1)) for s in TL if s.get('tur') == 'd'})
    elif cmd == 'zaman':
        for i, s in enumerate(TL): print(i, s['sid'], round(s['start'], 2), round(s['dur'], 2), s.get('anim') or s.get('img') or 'tri', {k: round(v, 2) for k, v in s.get('evr', {}).items()})
    elif cmd == 'sheet':
        idx = [int(x) for x in sys.argv[2].split(',')] if sys.argv[2] != 'all' else list(range(len(TL)))
        out = sys.argv[3]; tw, th = 480, 270; cols = 4
        sh_ = Image.new('RGB', (tw * cols, th * math.ceil(len(idx) / cols)))
        for j, i in enumerate(idx):
            s = TL[i]; fr = frame_at(s['start'] + s['dur'] * 0.75).resize((tw, th), Image.BILINEAR)
            ImageDraw.Draw(fr).text((6, 4), f"{i} {s['sid']}", font=F(FIR, 20), fill=(255, 255, 0))
            sh_.paste(fr, ((j % cols) * tw, (j // cols) * th))
        sh_.save(out, quality=72)
    elif cmd == 'kontrol':
        def bul(b, spec):
            if ':' in spec: b, spec = spec.split(':', 1)
            if re.match(r'^[@$]', spec): return True
            m = re.match(r"^([^#>+\-]+)(?:#(\d+))?(>)?([+\-][0-9.]+)?$", spec); ww = nrm(m.group(1))
            return len([w for w in TXT[b].split() if nrm(w).startswith(ww)]) >= int(m.group(2) or 1)
        kotu = []
        for b in ORDER:
            for sh in L.get(b, []):
                sp = [sh['son']] if 'son' in sh else []
                if 'anim' in sh: sp += [v if ':' in v else (sh['base'] or b) + ':' + v for v in sh['ev'].values() if isinstance(v, str)]
                for o in sh['ov']:
                    if o[0] == 'not': sp.append(o[4])
                    elif o[0] in ('plate', 'soz'): sp.append(o[3])
                    elif o[0] in ('cin', 'baslik'): sp.append(o[2])
                kotu += [(b, x) for x in sp if isinstance(x, str) and not bul(b, x)]
        print('eksik çapa:', kotu or 'yok')
    elif cmd == 'kare':
        frame_at(float(sys.argv[2])).save(sys.argv[3], quality=88)
    elif cmd == 'render':
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], scale=float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
