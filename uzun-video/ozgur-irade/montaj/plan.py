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
def name_plate(name, sub):
    f1 = F(ANT, 64); f2 = F(CARI, 34)
    w = max(f1.getlength(name), f2.getlength(sub)) + 70
    im = Image.new('RGBA', (int(w) + 20, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, int(w), 150), fill=KAHVE + (220,)); d.rectangle((0, 0, 9, 150), fill=GOLD + (255,))
    d.text((34, 14), name, font=f1, fill=GOLD); d.text((36, 98), sub, font=f2, fill=CREAM)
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
def CRED(k): return META.get(k, {}).get('kunye', '')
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

def tag(t, x, y, t0=.3, rot=-3, size=54): return ('tag', t, x, y, t0, rot, size)
def stamp(t, x, y, t0=.4, rot=-5, size=96): return ('stamp', t, x, y, t0, rot, size)
def plate(n, s, t0=.15): return ('plate', n, s, t0)
def quote(t, who, x, y, t0=.3, width=760): return ('quote', t, who, x, y, t0, width)
def hook(big, size=130, cik=None, t0=0): return ('hook', big, size, cik, t0)
def cin(t, t0=0.1): return ('cin', t, t0)

# ---------- plan ----------
BOLUM = {'O09': ('I', 'Laplace’ın cini', D('gezegen_a')),
         'O18': ('II', 'Üçte bir saniye', N('libet', {}, base='O18')),
         'O25': ('III', 'Zar', D('zar_a')),
         'O32': ('IV', 'Üç cevap', S('atina', .5, .42)),
         'O42': ('V', 'Sen', N('mahkeme', {}, base='O42'))}

LIB = dict(dalga='O19:istedikleri+0.6', bilek='O19:oynatmalarını', isaret='O19:saatten')
L = {
 # Açılış: telefon ışığındaki kişi
 'O01': [N('telefon', dict(dokun='açmaya'), ov=[hook('BU VİDEOYU SEN Mİ AÇTIN?', 130, None, 'sen')])],
 'O02': [N('telefon', dict(dokun='dokundun'), ov=[tag('“TABİİ Kİ BEN”', .76, .2, 'tabii', -3, 60), tag('GÖRDÜN · MERAK ETTİN · DOKUNDUN', .5, .86, 'başlığı', 2, 50)])],
 'O03': [N('telefon', dict(dokun=-0.4, sar0='geri', sar1='geri+2.2'),
           ov=[tag('AYNI SEN', .2, .2, 'aynı', -3, 52), tag('AYNI YORGUNLUK', .22, .33, 'aynı#2', 2, 52), tag('AYNI RUH HÂLİ', .2, .46, 'aynı#3', -2, 52),
               tag('AYNI DÜŞÜNCELER', .23, .59, 'düşünce', 3, 52)])],
 'O04': [N('telefon', dict(say0='anı', say1='$'))],
 'O05': [D('paralar_a', ov=[stamp('1000 DENEMEDE 1000 AYNI', .5, .3, 'binde', -4, 88), tag('BAŞKA TÜRLÜSÜ MÜMKÜN DEĞİLDİ', .5, .78, 'mümkün', 2, 52)])],
 'O06': [D('paralar_b', ov=[tag('O FARKI NE YARATTI?', .5, .12, 'farkı', -2, 56), stamp('YAZI TURA?', .5, .4, 'yazı', -5, 110)])],
 'O07': [N('telefon', {}, ov=[hook('PEKİ SEÇEN KİM?', 150, None, 'peki')])],
 'O08': [S('orrery', .5, .48, 1.0, 1.12, ov=[tag('İKİ YÜZ YIL ÖNCE', .5, .12, 'iki', -2, 56), hook('LAPLACE’IN CİNİ', 150, None, 'laplace')])],
 # I. Laplace'ın cini
 'O09': [S('laplace', .5, .35, 1.0, 1.12, ov=[plate('PIERRE-SIMON LAPLACE', 'Fransız matematikçi ve gökbilimci · 1749–1827'),
                                              tag('GEZEGENLERİ YILLAR ÖNCEDEN HESAPLADI', .5, .84, 'gezegenlerin', 2, 50)])],
 'O10': [D('gezegen_a', ov=[tag('GÖKYÜZÜ BİR KURALA UYAR', .5, .12, 'kurala', -2, 56), stamp('NEDEN SADECE GÖKYÜZÜ?', .5, .5, 'neden', -4, 90)])],
 'O11': [D('bilardo_a', ov=[tag('GÜÇ + AÇI = ROTA', .5, .12, 'açıyla', -2, 58), stamp('TOP KARAR VERMEZ', .5, .78, 'karar', -4, 84)])],
 'O12': [S('laplace', .5, .3, 1.3, 1.45, dark=.35, ov=[tag('1814', .5, .12, '1814', -2, 64),
         quote('Evrendeki her parçacığın yerini ve onu iten her kuvveti bilen bir zekâ.', 'Laplace, 1814', .5, .7, 'evrendeki', 1000)])],
 'O13': [D('evren_a', base='O13')],
 'O13c': [D('evren_a', base='O13', ov=[cin('Benim için hiçbir şey belirsiz değil. Geleceği, geçmişi gördüğüm gibi görüyorum.')])],
 'O14': [D('evren_a', base='O13', ov=[hook('LAPLACE’IN CİNİ', 150, None, 'laplace')])],
 'O15': [N('kafa', {}, ov=[tag('ELEKTRİK + KİMYA', .78, .2, 'elektrik', -2, 56), stamp('O DA İTİLİYOR', .78, .62, 'itiliyor', -4, 84)])],
 'O16': [N('telefon', dict(yan='O16c:@'), base='O16')],
 'O16c': [N('telefon', dict(yan='O16c:@'), base='O16', ov=[cin('Bu videoyu bugün açacağını, sen daha doğmadan biliyordum.')])],
 'O17': [D('bilardo_dur', ov=[quote('“Ben seçtim.”', None, .5, .22, 'ben', 600), tag('DIŞARIDAN BAKINCA: YUVARLANAN BİR TOP', .5, .86, 'dışarıdan', 2, 50)])],
 # II. Üçte bir saniye
 'O18': [N('libet', LIB, base='O18', ov=[tag('1983', .2, .14, '1983', -2, 64), plate('BENJAMIN LIBET', 'Amerikalı sinirbilimci · 1916–2007', 'libet')])],
 'O19': [N('libet', LIB, base='O18', ov=[tag('İSTEDİĞİN AN BİLEĞİNİ OYNAT', .3, .14, 'bileklerini', -2, 50), tag('KARAR ANINI SAATTEN OKU', .7, .86, 'saatten', 2, 50)])],
 'O20': [N('libet', LIB, base='O18', ov=[tag('KAFADAKİ ELEKTRİK ÖLÇÜLÜYOR', .7, .86, 'elektriği', 2, 52)])],
 'O21': [D('libet_c', ov=[tag('BEYİN HAZIRLANIYOR', .43, .25, 1.3, -2, 44), tag('“ŞİMDİ KARAR VERDİM”', .67, .16, 2.3, 2, 44), tag('BİLEK OYNAR', .84, .08, 3.3, -2, 40),
                            stamp('ÜÇTE BİR SANİYE', .55, .7, 4.8, -3, 80)])],
 'O22': [D('dugme_a', base='O22', ov=[tag('2008', .14, .12, '2008', -3, 64), tag('10 SANİYEYE KADAR ÖNCE', .5, .12, 'on', 2, 56),
                                      tag('SOL', .19, .78, 0.4, -2, 56), tag('SAĞ', .81, .78, 0.4, 2, 56), tag('TAHMİN', .19, .3, 'tahmin', -3, 52)])],
 'O23': [D('dugme_a', base='O22', ov=[stamp('%60 · YAZI TURADAN BİRAZ İYİ', .5, .4, 'yüzde', -3, 72), tag('YOKSA BEYNİN SÜREKLİ KIPIRTISI MI?', .5, .12, 'kıpırtısı', -2, 50)])],
 'O24': [N('kafa', {}, ov=[stamp('ÖZGÜR İRADE BİTMEDİ', .76, .3, 'bitirmedi', -4, 70), hook('KARAR, SEN FARKINA VARMADAN VERİLMİŞ OLABİLİR Mİ?', 100, None, 'karar')])],
 # III. Zar
 'O25': [N('tek', {}, ov=[tag('BİR ÇIKIŞ YOLU?', .5, .12, 'çıkış', -2, 60)])],
 'O26': [D('evren_b', base='O26', ov=[tag('YİRMİNCİ YÜZYIL FİZİĞİ', .5, .12, 'yirminci', -2, 56), stamp('SADECE İHTİMALLER', .5, .5, 'ihtimalleri', -4, 90)])],
 'O27': [D('evren_b', base='O26', ov=[stamp('CİN BİLE BİLEMEZ', .5, .45, 'cin', -4, 96), tag('GELECEK TAM YAZILI DEĞİL', .5, .84, 'gelecek', 2, 56)])],
 'O28': [D('zar_a', base='O28', ov=[tag('KAFANIN İÇİNDE KÜÇÜK BİR ZAR', .5, .12, 'zar', -2, 54)])],
 'O29': [D('zar_a', base='O28', ov=[quote('“Ben seçtim.”', 'bir zar için kimse demez', .5, .22, 'zarın', 600)])],
 'O30': [D('duvar_a', base='O30', ov=[tag('HER ŞEY SEBEPLİ → SENİN DEĞİL', .25, .12, 'her', -2, 46), tag('HİÇBİR ŞEY SEBEPLİ DEĞİL → YİNE SENİN DEĞİL', .7, .24, 'hiçbir', 2, 46)])],
 'O31': [D('duvar_a', base='O30', ov=[tag('ÖZGÜR İRADE', .5, .14, 0.3, -2, 60), tag('İKİ DUVARIN ARASINDA', .5, .78, 'duvarın', 2, 52)])],
 # IV. Üç cevap
 'O32': [S('atina', .5, .42, 1.0, 1.1, ov=[tag('PEKİ FİLOZOFLAR NE DEDİ?', .5, .12, 'filozoflar', -2, 58), stamp('ÜÇ YOL', .5, .6, 'üç', -4, 110)])],
 'O33': [S('spinoza', .5, .32, 1.0, 1.14, ov=[plate('BARUCH SPINOZA', 'Hollandalı filozof · 1632–1677'), tag('1 · ÖZGÜR İRADE YOK', .5, .86, 'birincisi', 2, 56)])],
 'O34': [D('tas_a', base='O34', ov=[quote('“Ben gitmek istediğim için gidiyorum.”', 'düşünebilen bir taş', .5, .2, 'ben', 900)])],
 'O35': [D('tas_a', base='O34', son='ne', ov=[tag('BİZ DE O TAŞ GİBİYİZ', .5, .86, 'taş', 2, 56)]),
         S('spinoza', .5, .3, 1.3, 1.45, dark=.35, ov=[quote('İsteklerimizin farkındayız, ama onları doğuran sebeplerden habersiziz. Bu yüzden kendimizi özgür sanıyoruz.', 'Spinoza, Etika (özet)', .5, .7, 'ne', 1100)])],
 'O36': [S('hume', .5, .3, 1.0, 1.14, ov=[plate('DAVID HUME', 'İskoç filozof · 1711–1776'), tag('2 · VAR, AMA SANDIĞIMIZ GİBİ DEĞİL', .5, .86, 'ikincisi', 2, 52),
                                          stamp('SEBEPSİZ SEÇMEK DEĞİL', .72, .45, 'sebepsiz', -4, 70)])],
 'O37': [N('telefon', dict(dokun='açmak'), ov=[tag('İSTEDİĞİNİ YAPABİLMEK', .22, .18, 'istediğini', -2, 54), tag('KİMSE ZORLAMIYORSA → SENİN SEÇİMİN', .5, .86, 'kimse', 2, 50)])],
 'O38': [D('yigin_a', ov=[tag('FELSEFECİLERE SORULDU · 2020', .5, .07, 0.3, -2, 50), tag('%59 · HUME’UN YOLU', .24, .2, 1.8, -2, 44),
                            tag('%19 · GERÇEK SEÇİM', .5, .46, 2.3, 2, 44), tag('%11 · ÖZGÜR İRADE YOK', .77, .52, 2.6, -2, 44)])],
 'O39': [S('descartes', .5, .3, 1.0, 1.14, ov=[plate('RENÉ DESCARTES', 'Fransız filozof · 1596–1650'), tag('3 · GERÇEK BİR SEÇİM VAR', .5, .86, 'üçüncüsü', 2, 56),
                                               quote('İrade, Tanrı’ya en çok benzeyen yanımız.', 'Descartes’a göre', .5, .62, 'tanrı', 900)])],
 'O40': [N('tek', {}, ov=[tag('NE BİLARDO TOPU · NE ZAR', .5, .12, 'bilardo', -2, 56), stamp('SENSİN', .74, .45, 'sensin', -4, 120), tag('AMA NASIL?', .5, .9, 'ama', 2, 56)])],
 'O41': [TRI('spinoza', 'hume', 'descartes', labels=('YOK', 'VAR, AMA…', 'GERÇEK SEÇİM'), ov=[stamp('ÜÇÜNÜN DE ZAYIF YERİ VAR', .5, .5, 'zayıf', -3, 76)])],
 # V. Sen
 'O42': [N('mahkeme', dict(vur='O43:mahkûmdu'), base='O42', ov=[quote('“Başka türlü davranabilirdin.”', 'hâkimin varsayımı', .5, .2, 'başka', 760)])],
 'O43': [N('mahkeme', dict(vur='O43:mahkûmdu'), base='O42', ov=[hook('SUÇ KİMİN? ÖVGÜ KİMİN?', 130, None, 'suç')])],
 'O44': [S('schopenhauer', .5, .3, 1.0, 1.14, ov=[plate('ARTHUR SCHOPENHAUER', 'Alman filozof · 1788–1860'),
                                                  quote('İnsan istediğini yapabilir. Ama istediğini isteyemez.', 'Schopenhauer', .5, .72, 'insan', 1000)])],
 'O45': [N('telefon', dict(dokun='açtın'), ov=[tag('BU KADARI SENİNDİ', .22, .2, 'kadarı', -2, 56), hook('O İSTEĞİ SANA KİM VERDİ?', 120, None, 'peki')])],
 # Kapanış
 'O46': [D('gezegen_son', ov=[tag('HÂLÂ BİR DÜŞÜNCE DENEYİ', .5, .12, 'düşünce', -2, 56)])],
 'O47': [N('telefon', dict(kapan='O47c:@+0.6'), base='O47', ov=[tag('KARAR SENDE', .22, .2, 'karar', -2, 60)])],
 'O47c': [N('telefon', dict(kapan='O47c:@+0.6'), base='O47', ov=[cin('Ya da öyle sanacaksın.')])],
 'SON': [N('tek', {}, dark=.55, ov=[('end',)])],
}

BL = oku(); TXT = {i: t for i, _, t in BL}
ORDER = [i for i, _, _ in BL] + ['SON']; TXT['SON'] = ''
WPS = 2.0; LEAD = 0.15; GAP = 0.6; FIRST_LEAD = 1.2; CHAPTER = 2.6
EK_ARA = {'O01': 0.6, 'O04': 1.2, 'O07': 1.0, 'O08': 1.2, 'O13': 0.8, 'O13c': 1.4, 'O14': 1.0, 'O16': 0.6, 'O16c': 1.4, 'O17': 0.8,
          'O21': 1.0, 'O24': 1.2, 'O27': 0.6, 'O29': 0.8, 'O31': 1.2, 'O34': 1.0, 'O35': 0.8, 'O41': 1.0, 'O43': 1.0, 'O44': 1.2, 'O45': 1.2, 'O46': 0.8, 'O47': 0.6, 'O47c': 1.6}
SESSIZ = {'SON': 15.0}
CIN = {'O13c', 'O16c', 'O47c'}      # cin sesi (efektli) bloklar: altyazı yerine ekranda cin yazısı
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
            WORDS[bid] = [(t + lead + w[0] - v['a'], t + lead + w[1] - v['a'], nrm(w[2])) for w in WC[v['words']] if v['a'] - 0.05 <= w[0] <= v['b']]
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
    for i in (1, 2): d.rectangle((i * w3 - 3, 0, i * w3 + 3, H), fill=GOLD)
    for i, lab in enumerate(sh['labels']):
        im = cached(('tag', lab, 50), lambda: paper_tag(lab, 50)); paste_pop(fr, im, w3 * i + w3 / 2, H * 0.86, t, 0.2 + 0.3 * i, (-2, 2, -2)[i])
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
    d = ImageDraw.Draw(fr); f = F(ANT, 64)
    d.rounded_rectangle((1010, 330, 1750, 746), 18, outline=GOLD, width=5)
    d.ellipse((260, 360, 620, 720), outline=GOLD, width=5)
    s = 'SIRADAKİ'; d.text((1380 - f.getlength(s) / 2, 230), s, font=f, fill=GOLD)
    s = 'ABONE OL'; d.text((440 - f.getlength(s) / 2, 230), s, font=f, fill=GOLD)

def _alpha(im, a):
    if a >= 1: return im
    im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a))); return im2

def draw_overlays(fr, sh, t):
    for o in sh['ov']:
        k = o[0]
        if k == 'tag':
            _, tx, x, y, t0, rot, size = o; t0 = R(sh, t0); y = min(y, .78)   # altyazının üstünde kalsın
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
            im = cached(('q', tx, who, width), lambda: lines_card([tx], width, 50, CARI, who)); paste_pop(fr, im, x * W, y * H, t, t0, -1.5)
        elif k == 'chapter':
            _, rr, ttl = o; im = cached(('ch', rr, ttl), lambda: title_img(rr, ttl, 220))
            a = ease(min(1, t / 0.4))
            im2 = _alpha(im, a); fr.paste(im2, (0, round(H * .47 - im.height / 2 + (1 - a) * 30)), im2)
        elif k == 'hook':
            _, big, size, cik, t0 = o; t0 = R(sh, t0); t1 = R(sh, cik) if cik is not None else 1e9
            if t < t0: continue
            a = min(1.0, (t - t0) / 0.25 if t0 > 0 else 1.0, max(0.0, (t1 + 0.4 - t) / 0.4))
            if a <= 0: continue
            im2 = _alpha(cached(('hk', big, size), lambda: hook_img(big, size)), a)
            dim = Image.new('RGBA', (W, H), (20, 12, 6, int(150 * a))); fr.paste(dim, (0, 0), dim)
            fr.paste(im2, (0, round(H * .45 - im2.height / 2)), im2)
        elif k == 'cin':
            _, tx, t0 = o; t0 = R(sh, t0)
            if t < t0: continue
            a = min(1.0, (t - t0) / 0.8)
            dim = Image.new('RGBA', (W, H), (16, 10, 5, int(110 * a))); fr.paste(dim, (0, 0), dim)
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

def frame_at(T):
    lo, hi_ = 0, len(TL) - 1
    while lo < hi_:
        m = (lo + hi_ + 1) // 2
        if TL[m]['start'] <= T: lo = m
        else: hi_ = m - 1
    sh = TL[lo]; t = T - sh['start']
    fr = kaynak(sh, T)
    if sh.get('dark') and 'img' not in sh:
        fr = Image.blend(fr, Image.new("RGB", (W, H), (16, 10, 6)), sh['dark'])
    draw_overlays(fr, sh, t)
    keys = [sh['img']] if 'img' in sh else list(sh['tri']) if 'tri' in sh else []
    if not sh.get('chapter') and keys:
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
                    if o[0] in ('tag', 'stamp'): sp.append(o[4])
                    elif o[0] == 'quote': sp.append(o[5])
                    elif o[0] == 'plate': sp.append(o[3])
                    elif o[0] == 'cin': sp.append(o[2])
                    elif o[0] == 'hook': sp += [x for x in (o[3], o[4]) if x is not None]
                kotu += [(b, x) for x in sp if isinstance(x, str) and not bul(b, x)]
        print('eksik çapa:', kotu or 'yok')
    elif cmd == 'kare':
        frame_at(float(sys.argv[2])).save(sys.argv[3], quality=88)
    elif cmd == 'render':
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], scale=float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
