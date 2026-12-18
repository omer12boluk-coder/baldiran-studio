# Nietzsche uzun video: çekim planı + render. Milgram planından türetildi (arşiv videosu yok).
# Commons fotoğrafları/tabloları (img/, meta.json) + kod kartları (kartlar.py) + Theseus kod katmanı.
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

SRC = {'ob': os.environ.get('OBEDIENCE', '/tmp/claude-0/s/357041788777/scratchpad/milgram/src/obedience.mp4'),
       'ex': os.environ.get('EXPERIMENTER', '/tmp/claude-0/s/357041788777/scratchpad/milgram/src/experimenter.mp4')}
SRCKUNYE = {'ob': 'Obedience · Stanley Milgram · 1962', 'ex': 'Experimenter · Michael Almereyda · 2015'}
META = json.load(open(os.path.join(r2.IMG, 'meta.json')))
def CRED(k): return META.get(k, {}).get('kunye', '')
def sn(x):
    if isinstance(x, (int, float)): return float(x)
    m, s = x.split(':'); return int(m) * 60 + float(s)

# ---------- çekim tipleri ----------
def V(src, at, fx=.5, fy=.5, z0=1.0, z1=1.07, fit=None, ov=(), w=1, son=None):
    d = dict(vid=src, at=sn(at), fx=fx, fy=fy, z0=z0, z1=z1, fit=(src == 'ob') if fit is None else fit, ov=list(ov), w=w)
    if son: d['son'] = son
    return d
def S(im, fx=.5, fy=.5, z0=1.0, z1=1.1, fx1=None, fy1=None, fit=False, dark=0, ov=(), w=1, son=None):
    d = dict(img=im, fx=fx, fy=fy, z0=z0, z1=z1, fit=fit, dark=dark, ov=list(ov), w=w)
    if son: d['son'] = son
    if fx1 is not None: d['fx1'] = fx1
    if fy1 is not None: d['fy1'] = fy1
    return d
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
TOR = 'Torino'
L = {
 'N01': [K('tarih', ust='3 OCAK 1889', alt='Torino, İtalya', son='kırk'),
         S('n1882', .5, .33, 1.3, 1.6, son='meydanda'),
         K('at', faz='kirbac', son='anlatılana'), K('at', faz='sarilma', son='ve'), K('at', faz='yigilma', son='bir'),
         S('olde01', .5, .4, 1.0, 1.1, dark=.25)],
 'N02': [S('n1875', .5, .35, 1.0, 1.12, son='hayatı'),
         K('kitap', baslik='BÖYLE BUYURDU\nZERDÜŞT', yil='1883–1885', alt='Satılan: neredeyse hiç', son='ama'),
         S('n1882b', .5, .4, 1.0, 1.1, son='adı'),
         S('n1882', .5, .35, 1.05, 1.15, dark=.35, ov=[title('FRIEDRICH NIETZSCHE', '1844 – 1900', 150)])],
 'N03': [S('olde_cizim', .5, .45, 1.0, 1.12, fit=True, son='o'),
         K('soru', metin='GERÇEKTEN DELİRDİ Mİ?', son='ve'),
         S('arsiv', .5, .5, 1.0, 1.1, dark=.35, ov=[tag('DELİLİKTEN DAHA KÖTÜSÜ', .5, .8, 'delilikten', -2, 64)])],
 'N04': [S('rocken_ev', .5, .5, 1.0, 1.1, ov=[tag('RÖCKEN · 1844', .5, .82, .3, -2)], son='babası'),
         S('rocken_kilise', .5, .45, 1.0, 1.1, son='nietzsche#2'),
         K('tarih', ust='1849', alt='Babası öldü. Otuz beş yaşındaydı.', son='bu'),
         K('soru', metin='AKLINDA TUT', alt='hikâyenin sonunda geri döneceğiz')],
 'N05': [S('rocken_ev', .3, .5, 1.2, 1.35, dark=.2, son='küçük'),
         S('n1861', .5, .35, 1.0, 1.12, fit=True, ov=[tag('KÜÇÜK PAPAZ', .5, .82, 'papaz', -3, 70)], son='herkes'),
         S('rocken_kilise', .5, .4, 1.15, 1.3, dark=.25)],
 'N06': [S('leipzig', .5, .5, 1.0, 1.1, fit=True, ov=[tag('LEİPZİG · 1865', .5, .86, .3, -2)], son='schopenhauerın'),
         S('schopenhauer', .5, .35, 1.0, 1.1, fit=True, ov=[plate('ARTHUR SCHOPENHAUER', 'Alman filozof · 1788–1860')], son='kendi'),
         K('kitap', baslik='İSTENÇ VE\nTASARIM OLARAK\nDÜNYA', yazar='ARTHUR SCHOPENHAUER', yil=1819, son='o'),
         S('n1864', .5, .35, 1.0, 1.1, fit=True)],
 'N07': [S('basel', .5, .5, 1.0, 1.1, ov=[tag('BASEL · 1869', .5, .82, .3, -2)], son='yirmi'),
         S('n1869', .5, .35, 1.0, 1.12, fit=True, ov=[plate('FRIEDRICH NIETZSCHE', 'Basel Üniversitesi · profesör')], son='üniversitenin'),
         K('tarih', ust='24 YAŞINDA', alt='profesör')],
 'N08': [S('wagner', .5, .35, 1.0, 1.1, fit=True, ov=[plate('RICHARD WAGNER', 'Besteci · 1813–1883', 'wagner')], son='nietzsche#2'),
         S('n1875', .5, .35, 1.1, 1.2, son='ama'),
         S('wagner', .5, .35, 1.15, 1.3, fit=True, dark=.45, son='nietzsche#4'),
         S('n1875', .5, .3, 1.4, 1.6, dark=.3)],
 'N09': [S('n1875', .5, .3, 1.7, 2.0, dark=.35, ov=[tag('BAŞ AĞRISI', .3, .25, 'dayanılmaz', -4), tag('KUSMA', .7, .3, 'kusma', 3), tag('GÖZLER', .5, .75, 'gözler', -2)], son='otuz'),
         K('tarih', ust='1879', alt='Otuz dört yaşında, emekli')],
 'N10': [K('harita', rota=('Basel', 'Sils-Maria', 'Cenova', 'Nice', 'Torino'), son='gözleri', sure=4.0),
         S('sils', .5, .5, 1.0, 1.1, son='bu'),
         S('n1882b', .5, .4, 1.1, 1.2, dark=.2, son='bir'),
         S('kure', .5, .5, 1.0, 1.12, fit=True, ov=[tag('YAZI KÜRESİ · 1882', .5, .86, .3, -2)])],
 'N11': [S('kirbac', .5, .45, 1.0, 1.08, fit=True, son='lou'),
         S('kirbac', .25, .4, 1.5, 1.7, fit=False, ov=[plate('LOU SALOMÉ', 'Yazar · 1861–1937', 'lou')], son='ona'),
         S('kirbac', .5, .45, 1.1, 1.15, fit=True, dark=.3, ov=[stamp('REDDETTİ', .5, .5, 'reddetti', -6, 120)])],
 'N12': [S('wanderer', .5, .4, 1.0, 1.1, son='bunlardan'),
         K('kitap', baslik='ŞEN\nBİLİM', yil=1882, son='tanrı'),
         K('soru', metin='TANRI ÖLDÜ', alt='Şen Bilim · 1882')],
 'N13': [K('soru', metin='ZAFER ÇIĞLIĞI MI?', son='kitapta'),
         K('lamba', son='tanrıyı'),
         K('lamba', soz='Tanrıyı biz öldürdük. Sen ve ben.', son='ve'),
         K('soru', metin='ŞİMDİ NE YAPACAĞIZ?', alt='Şen Bilim · 125. paragraf')],
 'N14': [S('monk', .5, .5, 1.0, 1.1, son='ama'),
         S('monk', .35, .55, 1.3, 1.5, son='onu'),
         S('bocklin', .5, .5, 1.0, 1.12, dark=.15, ov=[tag('ANLAMIN BOŞALDIĞI BİR DÜNYA', .5, .84, 'anlamın', -2, 60)])],
 'N15': [K('soru', metin='DİNAMİT', alt='“Ben insan değilim, dinamitim.” · Ecce Homo', son='ama'),
         K('kopya', t_dolu='kırk')],
 'N16': [K('tarih', ust='1888', alt='Torino · birkaç ayda beş kitap', son='kitapların'),
         S('torino_ev', .5, .5, 1.0, 1.1, son='son'),
         K('liste', baslik='ECCE HOMO · 1888 · BÖLÜM ADLARI', satirlar=['Neden bu kadar bilgeyim', 'Neden bu kadar akıllıyım', 'Neden bu kadar iyi kitaplar yazıyorum'],
           zamanlar=('neden', 'neden#2', 'neden#3'))],
 'N17': [K('at', faz='kirbac', son='meydan'), K('at', faz='sarilma')],
 'N18': [K('soru', metin='DÜRÜST OLALIM', son='ata'),
         K('soru', metin='KAYNAK ZAYIF', alt='hikâye yıllar sonra anlatıldı', son='kesin'),
         S('olde_cizim', .5, .4, 1.0, 1.1, fit=True, son='arkadaşlarına'),
         K('mektup', imza='Dionysos', satirlar=('Torino, Ocak 1889', '', 'Ariadne,', 'seni seviyorum.'), t_imza='dionysos', son='çarmıha'),
         K('mektup', t_imza='çarmıha')],
 'N19': [S('overbeck', .5, .35, 1.0, 1.1, fit=True, ov=[plate('FRANZ OVERBECK', 'Basel · ilahiyatçı, yakın dostu', 'overbeck')], son='onu'),
         S('torino_ev', .5, .5, 1.2, 1.35, dark=.35, ov=[tag('PİYANO · ŞARKI · DANS', .5, .82, 'piyano', -2)], son='ve'),
         K('harita', rota=('Torino', 'Basel', 'Jena'), baslik='AKIL HASTANESİ', vurgu='Jena', sure=2.0)],
 'N20': [K('liste', baslik='DOKTORLARIN TEŞHİSİ · 1889', satirlar=['Frengi'], zamanlar=('frengi',), son='bu'),
         S('olde01', .5, .4, 1.1, 1.2, dark=.2)],
 'N21': [K('liste', baslik='BUGÜN TARTIŞILAN İHTİMALLER', satirlar=['Frengi?', 'Beyinde yavaş büyüyen bir tümör?', 'Kalıtsal bir damar hastalığı?'],
           zamanlar=(0.2, 'tümörden', 'kalıtsal'), alt='Kesin bir cevap yok')],
 'N22': [K('tarih', ust='1849', alt='Babası da otuz beş yaşında, bir beyin hastalığından'), ],
 'N23': [K('soru', metin='ACIMA', alt='Nietzsche’ye göre bir zayıflık', son='ve'),
         K('at', faz='sarilma', yazi='birçok yorumcuya göre')],
 'N24': [S('olde08', .5, .4, 1.0, 1.1, son='önce'),
         S('elis1894', .5, .35, 1.0, 1.1, fit=True, ov=[plate('ELISABETH FÖRSTER-NIETZSCHE', 'Kız kardeşi · 1846–1935', 'elisabeth')])],
 'N25': [S('forster', .5, .35, 1.0, 1.1, fit=True, ov=[plate('BERNHARD FÖRSTER', 'Elisabeth’in kocası', 'elisabeth')], son='kocasıyla'),
         S('paraguay', .5, .5, 1.0, 1.1, ov=[tag('NUEVA GERMANIA · PARAGUAY', .5, .84, .3, -2)], son='nietzsche'),
         S('n1882b', .5, .4, 1.15, 1.3, dark=.35)],
 'N26': [S('arsiv', .5, .5, 1.0, 1.1, ov=[tag('WEIMAR · VILLA SILBERBLICK', .5, .84, .3, -2)], son='beyaz'),
         S('olde01', .5, .4, 1.0, 1.15, son='onun'),
         K('kitap', baslik='GÜÇ\nİSTENCİ', yil=1901, alt='Nietzsche’nin\nhiç yazmadığı kitap', damga='ELISABETH', t_damga='güç', son='mektuplarını'),
         K('soru', metin='SAHTE MEKTUPLAR', alt='bazılarını kendisi yazdı')],
 'N27': [S('mezar', .5, .5, 1.0, 1.1, ov=[tag('1900', .5, .8, .3, -2, 80)], son='otuz'),
         S('elis_munch', .5, .35, 1.0, 1.1, fit=True, son='adolf'),
         S('hitler', .5, .45, 1.0, 1.12, fit=True)],
 'N28': [S('n1882', .5, .4, 1.0, 1.1, son='nazilerin'),
         S('spilliaert', .5, .4, 1.0, 1.1, fit=True, son='tanrı'),
         K('soru', metin='BİR UYARI', alt='bir sevinç değil')],
 'N29': [S('n1882b', .5, .4, 1.1, 1.25, dark=.55, ov=[quote('Bazıları ölümlerinden sonra doğar.', 'Nietzsche · Deccal, önsöz', .5, .5, 'bazıları', 1100)])],
 'N30': [S('wanderer', .5, .4, 1.1, 1.2, son='belki'),
         K('soru', metin='YANLIŞ ANLAŞILMAK', alt='delirmekten daha kötü')],
 'N31': [S('n1882', .5, .35, 1.2, 1.3, dark=.6)],
 'SON': [K('soru', metin='BALDIRAN', alt='felsefe ve tarih, sorgulayarak')],
}

ORD = []
_oz = {o['sonra']: o['id'] for o in ORIJINAL}
for b in BLOKLAR:
    ORD.append(b['id'])
    if b['id'] in _oz: ORD.append(_oz[b['id']])
ORD.append('SON')
BOL = {b['id']: b['bolum'] for b in BLOKLAR}
TXT = {b['id']: ' '.join(s.strip() for s in b['metin'].strip().splitlines() if s.strip()) for b in BLOKLAR}
OR = {o['id']: o for o in ORIJINAL}

WPS = 114 / 60; LEAD = 0.15; GAP = 0.6
# Bölüm kartı yok (Ömer, 17 Ara): bölüm geçişlerinde yalnız farklı uzunlukta bir es. Görüntü bir önceki çekimle sürer,
# müzik o arada nefes alır. Bölüm adları yalnız YouTube açıklamasındaki zaman damgalarında kullanılır.
ES = {2: 1.4, 3: 1.0, 4: 1.6, 5: 1.2, 6: 2.0, 7: 1.6, 8: 2.2, 9: 2.4}
BOLBAS = {}
EK_ARA = {'N01': 1.0, 'N03': 0.8, 'N12': 1.0, 'N15': 1.6, 'N17': 1.4, 'N22': 1.0, 'N27': 1.8, 'N29': 1.8, 'N30': 1.6}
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
        if self.key != k or self.n != f:
            if self.p: self.p.kill()
            w, h = (1440, 1080) if src == 'ob' else (1920, 1080)
            self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-nostdin', '-ss', f'{at + f / FPS:.3f}', '-i', SRC[src], '-an',
                                       '-vf', f'fps={FPS},scale={w}:{h}:flags=lanczos,unsharp=5:5:0.7', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                      stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.key = k; self.n = f; self.w, self.h = w, h
        b = self.p.stdout.read(self.w * self.h * 3)
        self.n += 1
        if len(b) < self.w * self.h * 3: return Image.new('RGB', (self.w, self.h))
        return Image.frombuffer('RGB', (self.w, self.h), b)
OKU = Okuyucu()

def render_video(sh, t):
    im = OKU.kare(sh['vid'], sh['at'], t)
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
    return kartlar.KARTLAR[sh['kart']](t, sh['dur'], **kw)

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
        im = cached(('orj',), lambda: paper_tag('ORİJİNAL KAYIT · 1962', 34)); fr.paste(im, (60, 40), im)
    for a, b, c, tur in CAPS:
        if a <= T < b:
            if tur == 'orij':
                im = cached(('oc', c), lambda: orij_cap(c)); fr.paste(im, (round(W / 2 - im.width / 2), H - 80 - im.height), im)
            elif 'kart' not in sh or sh['kart'] not in ('soru',):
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
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{o['a']}", '-t', f"{o['b'] - o['a']}", '-i', SRC['ob'], '-ac', '2', '-ar', '48000',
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
