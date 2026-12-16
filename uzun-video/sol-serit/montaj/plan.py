# Sol şerit uzun video: çekim planı + render.
# Gerçek tablolar (kamu malı / CC0, Theseus kod katmanıyla) + kuşbakışı animasyon sahneleri (anim.py).
# Zamanlama: voice_map.json varsa kayıttan (şimdilik Ömer'in v4 kaydı, yalnız zaman için; ses videoya girmez), yoksa tahmini okuma hızından.
#   python3 plan.py info | kontrol | sheet 0,1,2 out.jpg | kare <sn> out.jpg | render <bas> <son> out.mp4 [olcek]
import sys, os, math, re, json, subprocess
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'theseus'))
import r2
from r2 import *
r2.IMG = os.environ.get('IMGDIR', os.path.join(KOK, 'img'))
r2.BRIGHT = {}
sys.path.insert(0, KOK)
from bloklar import oku
import anim

META = json.load(open(os.path.join(r2.IMG, 'meta.json')))
def CRED(k): return META.get(k, {}).get('kunye', '')

# ---------- çekim tipleri ----------
def S(im, fx=.5, fy=.5, z0=1.0, z1=1.1, fx1=None, fy1=None, fit=False, dark=0, ov=(), w=1, son=None):
    d = dict(img=im, fx=fx, fy=fy, z0=z0, z1=z1, fit=fit, dark=dark, ov=list(ov), w=w)
    if son: d['son'] = son
    if fx1 is not None: d['fx1'] = fx1
    if fy1 is not None: d['fy1'] = fy1
    return d
def SP(a, b, ov=(), w=1, la=None, lb=None, ta=.3, tb=1.9, son=None):
    d = dict(split=(a, b), ov=list(ov), w=w, la=la, lb=lb, ta=ta, tb=tb)
    if son: d['son'] = son
    return d
def A(ad, ev=None, base=None, ov=(), w=1, son=None):
    """Animasyon çekimi. base: animasyonun zamanının başladığı blok (birkaç bloğa yayılan tek sahne için). ev: çapa adı -> 'kelime' ya da 'BLOK:kelime'."""
    d = dict(anim=ad, ev=dict(ev or {}), base=base, ov=list(ov), w=w)
    if son: d['son'] = son
    return d
def CH(roman, ttl, im, fx=.5, fy=.5):
    return dict(img=im, fx=fx, fy=fy, z0=1.05, z1=1.12, dark=.68, ov=[('chapter', roman, ttl)], chapter=True)

def tag(t, x, y, t0=.3, rot=-3, size=54): return ('tag', t, x, y, t0, rot, size)
def stamp(t, x, y, t0=.4, rot=-5, size=96): return ('stamp', t, x, y, t0, rot, size)
def plate(n, s, t0=.15): return ('plate', n, s, t0)
def quote(t, who, x, y, t0=.3, width=760): return ('quote', t, who, x, y, t0, width)
def hook(big, size=130, cik=None, t0=0): return ('hook', big, size, cik, t0)

# ---------- plan ----------
BOLUM = {'S09': ('I', 'Sol şerit', 'yagmur', .5, .5),
         'S12': ('II', 'Sokrates', 'atina', .5, .4),
         'S15': ('III', 'Merdiven', 'vagon', .5, .5),
         'S21': ('IV', 'Hayalet sıkışıklık', 'turner', .5, .5),
         'S29': ('V', 'Neden', 'olum', .5, .45)}

HIK = dict(tabela='tabela', adam='S02:solda', gec='S02:geçebilir', yuru='S02:yürümek', cevap='S03:cevap', yukari='S03:götürdü', gitti='S03:yoluna', kala='S03:kala')
KUR = dict(uc='üç', cikis='çıkışları', _s10='S10:@', sag='S10:sağa', orta='S10:ortadan', sol='S10:sola', don='S10:ortaya', dongu='S10:döngü')
HAY = dict(ilk='S22:ilk', iki='S22:ikincisi', uc='S22:üçüncüsü', gec='S23:ortaya', tehlike='S23:tehlikeye', ihlal='S23:kuralı',
           orta='S24:ama', gaz='S24:gazdan', sert='S24:sert', dalga='S25:dalga', km='S25:kilometre', dur='S25:durmuş', kaza='S25:kaza',
           hayalet='S25:hayalet', _son='S25:$')
SOK = ('SOKRATES', 'Atinalı filozof · MÖ 470–399')

L = {
 # Açılış: merdiven hikâyesi tek animasyon (S01-S03)
 'S01': [A('merdiven_hikaye', HIK, 'S01', ov=[hook('KİMSE BİLEREK YANLIŞ YAPMAZ MI?', 120, 'gün')])],
 'S02': [A('merdiven_hikaye', HIK, 'S01')],
 'S03': [A('merdiven_hikaye', HIK, 'S01')],
 'S04': [S('yagmur', .5, .55, 1.0, 1.12, dark=.5, ov=[quote('Yürümek istiyorsan normal merdivenden git.', 'merdivendeki adam', .5, .5, .2, 900)])],
 'S05': [S('vagon', fit=True, z0=1.0, z1=1.06, ov=[tag('KURALI BİLİYORDU', .27, .16, 'biliyordu', -3, 50), tag('KENDİNİ HAKLI GÖRÜYORDU', .7, .16, 'haklı', 2, 50),
                                                  stamp('BEN: KABA, KÜSTAH', .5, .8, 'kaba', -4, 80)])],
 'S06': [A('sol90', dict(bos='önü', sira='gibi', selektor='selektör'), ov=[tag('AYNI CÜMLE', .5, .84, 'merdivendeki', -2, 56)])],
 'S07': [S('yagmur', .32, .55, 1.25, 1.4, son='sonra', ov=[tag('KABALIK MI?', .5, .78, .4, -3, 60)]),
         S('olum', .52, .45, 1.0, 1.12, ov=[plate(*SOK), quote('Kimse bilerek yanlış yapmaz.', 'Sokrates', .5, .74, 'kimse', 820)])],
 'S08': [S('ogretmen', .5, .5, 1.0, 1.15, ov=[tag('TABELA OKUMAYI ÖĞRETTİLER', .5, .14, 'okumayı', -2, 54), stamp('NEDENİNİ ANLATAN YOK', .5, .76, 'kimse', -4, 84)])],
 # I. Kural
 'S09': [A('yol_kural', KUR, 'S09')],
 'S10': [A('yol_kural', KUR, 'S09')],
 'S11': [A('kural_ozet', dict(merdiven='merdivenlerde', duranlar='duranlar'))],
 # II. Sokrates
 'S12': [S('atina', .5, .42, 1.0, 1.08, son='kendisi', ov=[tag('2400 YIL ÖNCE · ATİNA', .5, .14, 'atina', -2, 56)]),
         S('atina', .37, .47, 2.9, 3.3, son='platon', ov=[plate(*SOK), tag('TEK SATIR YAZMADI', .5, .78, 'yazmadı', 2, 56)]),
         S('atina', .49, .49, 2.9, 2.4, fx1=.43, fy1=.48, ov=[tag('ONU PLATON’DAN TANIYORUZ', .5, .78, .2, -2, 56), tag('PAZAR YERİNDE SORULAR', .5, .14, 'pazar', 2, 56)])],
 'S13': [S('bust', .5, .38, 1.0, 1.12, son='yanlış#2', ov=[quote('Kimse bilerek yanlış yapmaz.', 'Sokrates', .5, .76, 'kimse', 820)]),
         S('bust', .5, .33, 1.25, 1.4, dark=.3, ov=[quote('Yanlış yapıyorsa, bir yerde bilmiyordur.', 'Sokrates’e göre', .5, .76, .3, 900)])],
 'S14': [S('yagmur', .72, .5, 1.1, 1.25, son='sonra', ov=[tag('İTİRAZ: HERKES BİLİYOR', .5, .14, 'itiraz', -2, 56), tag('TABELALAR HER YERDE', .5, .8, 'tabelalar', 2, 56)]),
         SP(dict(img='ogretmen', fx=.5, fy=.45, z0=1.2, z1=1.3), dict(img='atina', fx=.37, fy=.46, z0=2.6, z1=2.9), la='EZBERLEMEK', lb='NEDENİNİ BİLMEK', ta='ezberlemek', tb='neden')],
 # III. Merdiven
 'S15': [A('merdiven_kural', ov=[tag('“SAĞDA DUR, SOLDAN YÜRÜ”', .5, .1, 'sağda', -2, 56), stamp('PEKİ NEDEN?', .78, .45, 'neden', -4, 90)])],
 'S16': [A('merdiven_yanyana', dict(bos='tarafı'))],
 'S17': [S('vagon', fit=True, z0=1.04, z1=1.1, ov=[stamp('KAZANDIRMAYAN BİR YASAK', .5, .4, 'yasaktan', -4, 80), tag('BEN: KABA BİRİ', .5, .8, 'ben', 2, 58)])],
 'S18': [A('merdiven_acik', ov=[tag('YARISINDAN FAZLASI YÜRÜMEK İSTİYOR', .5, .07, 'yarısından', -1, 46)])],
 'S19': [A('merdiven_kapali', base='S19', ov=[tag('SOL ŞERİT KAPANDI', .5, .07, 'kapanıyor', -1, 50)])],
 'S20': [A('merdiven_kapali', base='S19', son='tabelayı', ov=[tag('* İSTİSNALAR VAR (ÖRNEĞİN LONDRA, HOLBORN İSTASYONU 2015)', .5, .07, 'istisnai', -1, 36)]),
         S('korler', fit=True, z0=1.0, z1=1.06, ov=[tag('NEYİ KOLAYLAŞTIRDIĞINI BİLMİYOR', .5, .12, 'kolaylaştırdığını', -2, 52)])],
 # IV. Hayalet sıkışıklık
 'S21': [S('turner', .5, .5, 1.0, 1.15, son='ama', ov=[tag('TABELA ANLATTI', .3, .16, 'tabela', -3, 56), tag('KURS ANLATTI', .7, .16, 'kurs', 2, 56)]),
         S('turner', .62, .55, 1.4, 1.6, dark=.35, ov=[stamp('TEK ARABA, BÜTÜN YOL', .5, .5, 'tek', -3, 84)])],
 'S22': [A('hayalet', HAY, 'S22')],
 'S23': [A('hayalet', HAY, 'S22', ov=[stamp('SAĞDAN GEÇİŞ = İHLAL', .5, .8, 'kuralı', -3, 72)])],
 'S24': [A('hayalet', HAY, 'S22', ov=[tag('GAZDAN ÇEKİYOR', .25, .76, 'gazdan', -2, 50), tag('BİRAZ SERT', .5, .76, 'biraz', 2, 50), tag('DAHA SERT', .75, .76, 'daha#2', -2, 50)])],
 'S25': [A('hayalet', HAY, 'S22', ov=[tag('KAZA YOK · DARALMA YOK', .5, .2, 'kaza', -2, 60), hook('HAYALET SIKIŞIKLIK', 130, None, 'hayalet')])],
 'S26': [A('ayna', dict(far='farları'), ov=[tag('AYRICALIK MI?', .78, .5, 'ayrıcalık', 3, 60), quote('Hız sınırını aşmıyorum ki, niye çekileyim?', 'sol şeritteki sürücü', .5, .72, 'hız', 900)])],
 'S27': [A('cikis', dict(kala='kala', dalga='dalga'), ov=[tag('SON ANDA ÜÇ ŞERİT', .5, .82, 'şeridi', -2, 56)])],
 'S28': [A('akis', ov=[tag('HIZLI GİDENİ RAHATLATMAK İÇİN DEĞİL', .5, .16, 'hızlı', -2, 52),
                       quote('Herkes, birbirinin ne yapacağını önceden tahmin edebilsin diye.', 'kuralın asıl derdi', .5, .74, 'herkesin', 1000)])],
 # V. Neden
 'S29': [A('hayalet', dict(HAY, _donuk='S25:hayalet'), 'S22', son='kursunda', ov=[tag('TEK BİR ARABA', .5, .14, .2, -2, 60)]),
         S('ogretmen', .5, .5, 1.05, 1.2, ov=[tag('TABELAYI EZBERLİYORUZ', .5, .2, 'tabelayı', -2, 54), tag('SINAVI GEÇİYORUZ', .5, .45, 'sınavı', 2, 54), tag('YOLA ÇIKIYORUZ', .5, .7, 'yola', -2, 54)])],
 'S30': [SP(dict(img='vagon', fx=.5, fy=.5, z0=1.0, z1=1.08), dict(img='turner', fx=.55, fy=.55, z0=1.1, z1=1.2), la='MERDİVENDEKİ ADAM', lb='SOL ŞERİTTEKİ SÜRÜCÜ',
            ta='merdiven', tb='sol', ov=[stamp('KURAL ÖĞRETİLMİŞ, NEDENİ DEĞİL', .5, .45, 'nedeni', -3, 70)])],
 'S31': [S('atina', .37, .47, 2.9, 3.3, ov=[tag('NEDENİ BULANA KADAR SORARDI', .5, .14, 'karşısındaki', -2, 54),
                                           quote('Tabela bilgi verir. Anlamayı eğitim verir.', None, .5, .74, 'tabela', 900)])],
 'S32': [S('olum', .52, .45, 1.0, 1.12, son='ben', ov=[tag('KIZMAZDI. SORARDI.', .5, .14, 'kızmazdı', -2, 58), quote('Merdiven neden ikiye bölünmüş?', 'Sokrates’in sorusu', .5, .74, 'neden', 820)]),
         A('merdiven_son', ov=[tag('O GÜN SORAMADIĞIM SORU', .5, .9, 'soramadığım', -2, 56)])],
 'S33': [A('merdiven_son', ov=[hook('SEN OLSAN O ADAMA NE DERDİN?', 110, 'yorumlara', 'peki'), tag('YORUMLARA YAZ', .5, .72, 'yorumlara', -2, 66)])],
 'S34': [S('olum', .5, .45, 1.0, 1.06, dark=.72, ov=[('end',)])],
}

BL = oku(); TXT = {i: t for i, _, t in BL}
ORDER = [i for i, _, _ in BL] + ['S34']; TXT['S34'] = ''
WPS = 2.1; LEAD = 0.15; GAP = 0.6; FIRST_LEAD = 1.4; CHAPTER = 2.4
EK_ARA = {'S04': 1.0, 'S08': 1.0, 'S11': 0.8, 'S14': 1.0, 'S20': 1.0, 'S25': 1.6, 'S28': 1.5, 'S31': 1.2, 'S32': 0.8}
NEFES = 1.0
SESSIZ = {'S34': 15.0}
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
            for i in range(0, len(ws), k): ch.append(' '.join(ws[i:i + k]))
    return ch

WC = {}
def caps_voiced(txt, v, at):
    if v['words'] not in WC: WC[v['words']] = json.load(open(os.path.join(KOK, v['words'])))
    ws = [w for w in WC[v['words']] if v['a'] - 0.05 <= w[0] <= v['b']]
    ch = chunks_of(txt); tot = sum(len(c.split()) for c in ch); out = []; cum = 0
    for i, c in enumerate(ch):
        n = len(c.split())
        i0 = min(len(ws) - 1, round(cum / tot * len(ws))); i1 = max(i0 + 1, min(len(ws), round((cum + n) / tot * len(ws))))
        x = at + ws[i0][0] - v['a']; y = at + ws[i1 - 1][1] - v['a']
        if i == len(ch) - 1: y = at + (v['b'] - v['a'])
        out.append((x, y + 0.1, c)); cum += n
    for k in range(len(out) - 1): out[k] = (out[k][0], min(out[k][1], out[k + 1][0] - 0.02), out[k][2])
    return out

def caps_est(txt, t0, D):
    ch = chunks_of(txt); tot = sum(len(c.split()) for c in ch); u = t0; out = []
    for c in ch:
        dd = D * len(c.split()) / tot; out.append((u, u + dd - 0.05, c)); u += dd
    return out

WORDS = {}; BSTART = {}; BEND = {}
def nrm(w):
    w = w.replace('İ', 'i').replace('I', 'ı').lower()
    return re.sub(r"[^0-9a-zçğıöşüâîû]", '', w)

def anc_abs(bid, spec):
    """'kelime' | 'kelime#2' | 'kelime>' (bitişi) | '@' (blok başı) | '$' (blok sonu); sonuna +0.3 / -0.2. Mutlak saniye döner."""
    if ':' in spec: bid, spec = spec.split(':', 1)
    if spec == '@': return BSTART[bid]
    if spec == '$': return BEND[bid]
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
            r, ttl, im, fx, fy = BOLUM[bid]
            s = CH(r, ttl, im, fx, fy); s.update(start=t, dur=CHAPTER, sid='c' + r); tl.append(s); chapters.append(('c' + r, t)); t = snap(t + CHAPTER)
        txt = TXT[bid]; shots = L[bid]
        lead = FIRST_LEAD if first else LEAD
        if bid in SESSIZ:
            D = SESSIZ[bid]
        elif bid in VM:
            v = VM[bid]
            D = lead + (v['b'] - v['a']) + GAP + EK_ARA.get(bid, 0)
            voice.append(dict(sid=bid, file=v['file'], a=v['a'], b=v['b'], at=t + lead))
            caps += caps_voiced(txt, v, t + lead)
        else:
            sp = len(txt.split()) / WPS
            D = lead + sp + GAP + EK_ARA.get(bid, 0); caps += caps_est(txt, t + lead, sp)
        first = False; D = snap(D)
        BSTART[bid] = t; BEND[bid] = t + D - GAP - EK_ARA.get(bid, 0)
        if bid in VM and bid not in SESSIZ:
            WORDS[bid] = [(t + lead + w[0] - v['a'], t + lead + w[1] - v['a'], nrm(w[2])) for w in WC[v['words']] if v['a'] - 0.05 <= w[0] <= v['b']]
        tl_b = []
        for s in shots:
            s2 = dict(s); s2['sid'] = bid; tl_b.append(s2)
        tl.append((bid, t, D, tl_b))
        t = snap(t + D)
    # çekim sürelerini çapalar çözülebilir olunca dağıt (tüm blok başları artık belli)
    out = []
    for x in tl:
        if isinstance(x, dict): out.append(x); continue
        bid, t0, D, shots = x
        tw = sum(s.get('w', 1) for s in shots); u = t0
        for i, s in enumerate(shots):
            d = D * s.get('w', 1) / tw if i < len(shots) - 1 else t0 + D - u
            if 'son' in s and i < len(shots) - 1: d = max(0.5, anc_abs(bid, s['son']) - u)
            s['start'] = u; s['dur'] = d; out.append(s); u += d
    return out, caps, voice, t, chapters

TL, CAPS, VOICE, TOTAL, CHAPTERS = build()

# animasyon çapalarını çöz: sahne zamanı = base bloğun başından
for sh in TL:
    if 'anim' in sh:
        b = sh['base'] or sh['sid']; sh['t0'] = BSTART[b]; ev = {}
        for k, spec in sh['ev'].items():
            sp = spec if ':' in spec else b + ':' + spec
            ev[k] = anc_abs(None, sp) - sh['t0']
        if '_son' not in ev: ev['_son'] = max(s['start'] + s['dur'] for s in TL if 'anim' in s and s['anim'] == sh['anim'] and (s['base'] or s['sid']) == b) - sh['t0']
        sh['evr'] = ev

# ---------- çizim ----------
def ipt(sh, box, geo, px, py):
    if box is not None: return to_screen(box, px, py, sh['img'])
    if geo is not None:
        x, y, w2, h2 = geo; return (x + px * w2, y + py * h2)
    return (px * W, py * H)

def render_split(sh, t):
    u = t / sh['dur']; fr = Image.new('RGB', (W, H))
    for i, p in enumerate(sh['split']):
        z = p['z0'] + (p['z1'] - p['z0']) * ease(u)
        fr.paste(cover(p['img'], p['fx'], p['fy'], z, W // 2, H), (i * W // 2, 0))
    ImageDraw.Draw(fr).rectangle((W // 2 - 4, 0, W // 2 + 4, H), fill=GOLD)
    return fr

def hook_img(big, size):
    f = F(ANT, size); lines = []; cur = ''
    for w_ in big.split():
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > 1500 and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur); lh = int(size * 1.08); h = lh * len(lines) + 40
    im = Image.new('RGBA', (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 10
    for ln in lines:
        x = (W - f.getlength(ln)) / 2
        for dx, dy in ((5, 7), (-2, 3)): d.text((x + dx, y + dy), ln, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), ln, font=f, fill=CREAM if ln != lines[-1] else GOLD); y += lh
    return im

def end_card(fr, t):
    d = ImageDraw.Draw(fr); f = F(ANT, 64); f2 = F(CARI, 46)
    d.rounded_rectangle((1010, 330, 1750, 746), 18, outline=GOLD, width=5)
    d.ellipse((260, 360, 620, 720), outline=GOLD, width=5)
    s = 'SIRADAKİ'; d.text((1380 - f.getlength(s) / 2, 230), s, font=f, fill=GOLD)
    s = 'ABONE OL'; d.text((440 - f.getlength(s) / 2, 230), s, font=f, fill=GOLD)

def draw_overlays(fr, sh, t, box, geo):
    for o in sh['ov']:
        k = o[0]
        if k == 'tag':
            _, tx, x, y, t0, rot, size = o; t0 = R(sh, t0)
            im = cached(('tag', tx, size), lambda: paper_tag(tx, size)); paste_pop(fr, im, x * W, y * H, t, t0, rot)
        elif k == 'stamp':
            _, tx, x, y, t0, rot, size = o; t0 = R(sh, t0)
            im = cached(('stamp', tx, size), lambda: stamp_img(tx, size)); paste_pop(fr, im, x * W, y * H, t, t0, rot, kind='slam')
        elif k == 'plate':
            _, n, s_, t0 = o
            im = cached(('plate', n, s_), lambda: name_plate(n, s_)); dt = t - t0
            if dt >= 0: fr.paste(im, (round(-im.width + (90 + im.width) * eout(dt / 0.35)), 90), im)
        elif k == 'quote':
            _, tx, who, x, y, t0, width = o; t0 = R(sh, t0)
            im = cached(('q', tx, who, width), lambda: lines_card([tx], width, 50, CARI, who)); paste_pop(fr, im, x * W, y * H, t, t0, -1.5)
        elif k == 'chapter':
            _, rr, ttl = o; im = cached(('ch', rr, ttl), lambda: title_img(rr, ttl, 220))
            a = ease(min(1, t / 0.4)); im2 = im
            if a < 1: im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a)))
            fr.paste(im2, (0, round(H * .47 - im.height / 2 + (1 - a) * 30)), im2)
        elif k == 'hook':
            _, big, size, cik, t0 = o; t0 = R(sh, t0); t1 = R(sh, cik) if cik is not None else 1e9
            if t < t0: continue
            a = min(1.0, (t - t0) / 0.25 if t0 > 0 else 1.0, max(0.0, (t1 + 0.4 - t) / 0.4))
            if a <= 0: continue
            im = cached(('hk', big, size), lambda: hook_img(big, size)); im2 = im
            if a < 1: im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a)))
            dim = Image.new('RGBA', (W, H), (8, 10, 18, int(150 * a))); fr.paste(dim, (0, 0), dim)
            fr.paste(im2, (0, round(H * .45 - im.height / 2)), im2)
        elif k == 'end': end_card(fr, t)
    return fr

def frame_at(T):
    lo, hi_ = 0, len(TL) - 1
    while lo < hi_:
        m = (lo + hi_ + 1) // 2
        if TL[m]['start'] <= T: lo = m
        else: hi_ = m - 1
    sh = TL[lo]; t = T - sh['start']; box = geo = None
    if 'anim' in sh:
        fr = anim.kare(sh['anim'], T - sh['t0'], sh['evr']['_son'], sh['evr'])
    elif 'split' in sh: fr = render_split(sh, t)
    else: fr, box, geo = render_image(sh, t)
    draw_overlays(fr, sh, t, box, geo)
    keys = [sh['img']] if 'img' in sh else [p['img'] for p in sh['split']] if 'split' in sh else []
    if not sh.get('chapter') and keys:
        ctext = '  |  '.join(dict.fromkeys(c for c in (CRED(k) for k in keys) if c))
        if ctext:
            im = cached(('cr', ctext), lambda: credit_img(ctext)); fr.paste(im, (W - im.width - 24, 22), im)
    if 'split' in sh:
        for j, lab in enumerate((sh.get('la'), sh.get('lb'))):
            if lab:
                t0 = R(sh, sh['ta'] if j == 0 else sh['tb'])
                im = cached(('tag', lab, 52), lambda: paper_tag(lab, 52)); paste_pop(fr, im, W / 4 + j * W / 2, H * 0.8, t, t0, (-2 if j == 0 else 2))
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
        print('görseller:', sorted({s['img'] for s in TL if 'img' in s} | {p['img'] for s in TL if 'split' in s for p in s['split']}))
    elif cmd == 'zaman':
        for i, s in enumerate(TL): print(i, s['sid'], round(s['start'], 2), round(s['dur'], 2), s.get('anim') or s.get('img') or 'split', s.get('evr', ''))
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
            if spec in ('@', '$'): return True
            m = re.match(r"^([^#>+\-]+)(?:#(\d+))?(>)?([+\-][0-9.]+)?$", spec); ww = nrm(m.group(1))
            return len([w for w in TXT[b].split() if nrm(w).startswith(ww)]) >= int(m.group(2) or 1)
        kotu = []
        for b in ORDER:
            for sh in L.get(b, []):
                sp = [sh['son']] if 'son' in sh else []
                if 'split' in sh: sp += [x for x in (sh['ta'], sh['tb']) if isinstance(x, str)]
                if 'anim' in sh: sp += [v if ':' in v else (sh['base'] or b) + ':' + v for v in sh['ev'].values()]
                for o in sh['ov']:
                    if o[0] in ('tag', 'stamp'): sp.append(o[4])
                    elif o[0] == 'quote': sp.append(o[5])
                    elif o[0] == 'hook': sp += [x for x in (o[3], o[4]) if x is not None]
                kotu += [(b, x) for x in sp if isinstance(x, str) and not bul(b, x)]
        print('eksik çapa:', kotu or 'yok')
    elif cmd == 'kare':
        frame_at(float(sys.argv[2])).save(sys.argv[3], quality=88)
    elif cmd == 'render':
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], scale=float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
