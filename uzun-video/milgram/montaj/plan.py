# Milgram uzun video: çekim planı + render.
# Arşiv (Obedience 1962, Experimenter 2015) + kod kartları (kartlar.py) + Commons görselleri, üstte Theseus kod katmanı.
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
def SOZ(metin, bas=None, kim='', **kw):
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
# Bölüm kartları: bölümün ilk bloğunun önüne girer (1. bölüm hariç; açılış başlığı M03'ün sonunda).
ROMA = {2: 'I', 3: 'II', 4: 'III', 5: 'IV', 6: 'V', 7: 'VI', 8: 'VII'}
BOLUMKARE = {2: ('ob', '0:16'), 3: ('ob', '12:20'), 4: ('ob', '43:05'), 5: ('eichmann',), 6: ('ob', '39:32'), 7: ('david',), 8: ('ob', '3:02')}
ORT = '— Obedience, 1962'

L = {
 'M01': [V('ex', '4:28', fx=.62, fy=.5, z0=1.12, z1=1.22, ov=[tag('BİR YABANCI', .4, .2, 'yabancı', 2)], son='duvarın'),   # öğrenci odada tek
         V('ex', '4:07.5', son='önünde'),                   # deneyci bileğini sandalyeye bağlıyor
         V('ex', '7:47.6', son='var>'),                     # "bir düğme var": düğmeler, el yok
         V('ex', '7:34.75', son='ve'),                      # "her bastığında": basıyor, lamba yanıyor, yüzü
         V('ex', '7:11.6', son='yanında'),                  # cihazın başında basmaya devam
         V('ex', '22:51.5', z0=1.0, z1=1.06, ov=[tag('BEYAZ ÖNLÜK', .25, .2, 'beyaz', -3)], son='sen'),   # deneyci
         V('ex', '7:50.45')],                               # dönüp bakıyor -> deneyci masada
 'O1': [V('ex', '26:49.15', z0=1.0, z1=1.05)],             # filmin orijinal sahnesi: deneyci bir katılımcıya "You have no other choice" diyor
 'M02': [K('soru', metin='BASAR MIYDIN?', alt='Dürüst ol.')],
 'M03': [V('ob', '43:01', son='bin'), V('ob', '0:16', ov=[tag('1961 · YALE ÜNİVERSİTESİ', .5, .82, 'bin', -2)], son='ve'),
         V('ob', '22:16', son='hazırlarken'), V('ob', '34:50'), V('ob', '36:46', son='fark'), V('ob', '28:31', son='videonun'),
         V('ob', '25:46', z0=1.0, z1=1.08, ov=[title('BAŞKA SEÇENEĞİN YOK', 'Milgram deneyi', 150)])],
 'M04': [V('ob', '0:20', son='hafıza'), K('ilan', son='ilanı'), S('milgram', .5, .3, 1.0, 1.06, fit=True, ov=[plate('STANLEY MILGRAM', 'Yale Üniversitesi · psikolog')])],
 'M05': [V('ex', '12:01'), V('ex', '14:01'), V('ex', '18:56.5'), V('ex', '65:52', son='laboratuvara'),   # filmdeki öbür katılımcılar
         V('ex', '0:58.5', ov=[tag('SEN', .7, .14, 'laboratuvara', 3)], son='deneyi'),       # deneyci karşılıyor
         V('ex', '1:46', ov=[tag('DENEYCİ', .2, .16, 'deneyi', -3)], son='yanında'),
         V('ex', '2:00', ov=[tag('ÖBÜR GÖNÜLLÜ', .66, .2, 'yanında', 3)])],
 'M06': [V('ex', '1:26', z0=1.0, z1=1.06, son='öğrenmeye'),   # deneyci öğrenme kuramlarını anlatıyor (geniş)
         V('ex', '1:50', fx=.3, fy=.42, z0=1.3, z1=1.38, son='kurayla'),   # "biriniz öğrenci, biriniz öğretmen" (deneyciye yakın)
         V('ex', '2:07.5', son='sen'),                      # kura: deneyci kâğıtları uzatıyor
         V('ex', '2:11.3', son='öğretmen#2-0.3'),           # "kâğıdını açıyorsun": bizim adam kâğıdı açıp okuyor
         K('kura', t_ac='öğretmen#2', t_ikinci=999, son='yan'),
         V('ex', '2:19.6', son='bir'),                      # öğrenci yan odaya
         V('ex', '2:56', son='bileğine'),                   # sandalyeye bağlanıyor
         V('ex', '4:01')],                                  # elektrot
 'M07': [V('ex', '4:54', son='otuz'), K('panel', son='düğmelerin', odak=False), V('ex', '7:48.3', fx=.5, fy=.86, z0=1.5, z1=1.55, son='hafif'), K('panel', w=3, gruplar=[('hafif', 'HAFİF ŞOK'), ('güçlü', 'GÜÇLÜ ŞOK'), ('tehlike', 'TEHLİKE: AĞIR ŞOK'), ('üç', 'XXX')], odak=False)],
 'M08': [V('ex', '5:57', son='öğrenciye'),                 # cihazın başında
         V('ex', '6:47.2', son='her'),                      # kelime çiftleri listesi
         V('ex', '8:08.85', son='sana'),                    # düğmeye basıyor, lamba yanıyor
         V('ex', '5:14.1', ov=[tag('ÖRNEK ŞOK', .62, .2, 'örnek', 3)], son='kırk'),   # bileğine elektrot
         K('panel', olaylar=[('kırk', 45)])],
 'M09': [K('kura', t_ac=0.2, t_ikinci='kağıtta>', son='kibar'),
         V('ex', '23:11.6', ov=[stamp('OYUNCU', .22, .32, 'oyuncu', -6, 110)], son='gerçek'),
         V('ex', '4:31', fx=.62, fy=.5, z0=1.15, z1=1.2, ov=[tag('47 YAŞINDA MUHASEBECİ', .5, .82, 'muhasebeci', -2)], son='beyaz'),   # öğrenci sandalyede   # öğrenci arka odada gülümsüyor
         V('ex', '22:55.0', z0=1.0, z1=1.06, ov=[tag('LİSE BİYOLOJİ ÖĞRETMENİ', .5, .82, 'biyoloji', -2)], son='ve'),   # deneyci yakın
         K('odalar', vurgu='ogretmen', son='o#3'),
         V('ex', '6:20')],                                  # test edilen tek kişi: sen (listeyi okuyan yüzü)
 'M10': [V('ex', '7:24.5', son='öğrenci'), V('ex', '7:27.9', son='sonra'), V('ex', '7:42.1', son='yetmiş'), K('panel', w=2, olaylar=[('yetmiş', 75), ('yüz', 120), ('yüz#2', 150)]), K('odalar', ses=True)],
 'O2': [V('ex', '10:46.8')],                               # öğrencinin sesi; ekranda öğretmen
 'M11': [V('ex', '10:54.6', son='elinde-0.6'),           # duruyor, dönüp deneyciye bakıyor
         V('ex', '11:16.3'),                                # kapaktaki yakın plan: arkada deneyci
         K('cumleler', w=3, zamanlar=('lütfen', 'deney', 'devam#3', 'başka')),
         V('ex', '11:10.6')],                               # dönüp devam ediyor
 'M12': [V('ob', '23:46'), V('ob', '24:31'), V('ob', '24:46', z0=1.05, z1=1.15)],
 'O3': [V('ob', '25:05.2')],
 'M13': [V('ob', '26:01'), K('panel', w=2, olaylar=[('iki', 270), ('üç', 300)]), V('ex', '16:41')],
 'O4': [V('ob', '18:24.4', z0=1.05, z1=1.12)],
 'M14': [K('panel', olaylar=[('üç', 330), ('sessizliğe', 345)], son='deneyci'), V('ob', '29:01'), V('ob', '31:01')],
 'M15': [V('ob', '41:02', son='tahminleri'), K('oran', ust='PSİKİYATRİSTLERİN TAHMİNİ', alt='1 / 1000', toplam=0)],
 'M16': [K('oran', ust='KIRK KİŞİDEN', alt='26 / 40', dolu=26, t_dolu='kırk', buyuk='%65', t_buyuk='yüzde', son='üçte'),
         V('ob', '33:46', son='deneyci'),
         K('panel', olaylar=[(0, 450)])],
 'M17': [V('ob', '42:46'), V('ob', '43:01'), V('ob', '43:16'), V('ob', '35:16'), V('ob', '11:16')],
 'M18': [S('eichmann', .5, .4, 1.0, 1.12, son='cam'), S('eichmann', .62, .35, 1.4, 1.6, ov=[plate('ADOLF EICHMANN', 'Nazi subayı · Kudüs davası, 1961', 'adolf')]),
         S('eichmann_not', .5, .45, 1.0, 1.1, fit=True)],
 'M19': [K('kitap', baslik='HANNAH\nARENDT', yazar='The New Yorker için', yil='Kudüs · 1961', alt='Alman-Amerikalı\nfilozof', son='canavar',
           ov=[plate('HANNAH ARENDT', 'Alman-Amerikalı filozof · 1906–1975')]),
         S('eichmann', .45, .45, 1.1, 1.25, dark=.2, son='eichmann'),
         S('eichmann_not', .5, .45, 1.0, 1.08, fit=True, son='emir-0.3'),
         SOZ('Emir aldım, emirlere uydum.', bas='emir', kim='Eichmann’ın savunması, özetle')],
 'M20': [K('kitap', baslik='KUDÜS’TE\nEICHMANN', yazar='HANNAH ARENDT', yil=1963, alt='Kötülüğün sıradanlığı\nüzerine bir rapor', son='en'),
         SOZ('En büyük kötülükler, kötü olmaya karar vermiş insanlardan değil; düşünmeyi bırakmış sıradan insanlardan çıkabilir.', bas='en', kim='Hannah Arendt’in fikri, özetle')],
 'M21': [K('oran', ust='YALE · 1961', alt='%65', toplam=0, son='emir'), V('ob', '43:20', son='sonuç'), V('ob', '42:01', son='ama'), K('soru', metin='AMA DİKKATLİ BAKALIM')],
 'M22': [K('cumleler', w=1.4, zamanlar=(0, 0, 0, 0), kirmizi='düpedüz', son='iki'),
         V('ob', '39:31', ov=[tag('TEKRAR · 2009 · JERRY BURGER, SANTA CLARA', .5, .18, .2)], son='sonuç'),   # Experimenter karesi Burger sanılmasın
         K('oran', ust='BURGER · 2009 · 150 VOLTU GEÇMEYE HAZIR', alt='%70', toplam=0, son='ama'),
         K('cumleler', w=1.6, zamanlar=(0, 0, 0, 0), kirmizi=0, sonuc=('hiçbiri', 'HİÇBİRİ DEVAM ETMEDİ'))],
 'M23': [V('ob', '9:31'), V('ob', '10:31')],
 'O5': [V('ob', '10:50.9')],
 'M24': [V('ob', '11:31', son='milgram'), V('ob', '40:01', son='deneyci'), K('cubuklar', zamanlar=(0.2, 'telefondan', 'salaş', 99), son='iki'), V('ob', '39:46', son='yüzde'), K('cubuklar', zamanlar=(0, 0, 0, 'yüzde'))],
 'M25': [V('ex', '16:21', son='psikologlar'),
         K('soru', metin='EMİR DEĞİL, AMAÇ', alt='Haslam ve Reicher · 2014', son='bilimin-0.3',
           ov=[plate('ALEX HASLAM · STEPHEN REICHER', 'Sosyal psikologlar')]),
         V('ob', '42:01', ov=[tag('BİLİM', .5, .62, 'bilimin', -2, 70)], son='bu'),
         K('soru', metin='BİLİM > EMİR', alt='bazı araştırmacılar bu yoruma itiraz ediyor')],
 'M26': [V('ob', '17:31', son='avustralyalı'),
         K('kitap', baslik='ŞOK MAKİNESİNİN\nARKASINDA', yazar='GINA PERRY', yil=2012, son='kayıtları',
           ov=[plate('GINA PERRY', 'Avustralyalı psikolog · yazar')]),
         V('ob', '16:31', son='perryye'),
         K('oran', ust='PERRY’YE GÖRE ŞOKLARA İNANANLAR', alt='~ YARISI', toplam=0)],
 'M27': [V('ob', '23:01', son='bize'), V('ob', '29:16', son='ama'), V('ob', '37:01', son='iyi'),
         V('ob', '22:31', ov=[tag('İYİ NİYET', .5, .66, 'iyi', -2, 80)], son='bilime'), V('ob', '30:31', son='bence#3'), V('ob', '38:01')],
 'M27b': [K('bant', son='yaptığına'), S('eichmann', .62, .35, 1.4, 1.55, dark=.35, ov=[quote('Pişman değilim.', 'Sassen bantlarından, özetle', .5, .6, .2, 700)])],
 'M28': [S('sartre', .5, .3, 1.0, 1.12, ov=[plate('JEAN-PAUL SARTRE', 'Fransız filozof · 1905–1980', 'jean')], son='seçmemek'),
         SOZ('Seçmemek de bir seçimdir.', bas='seçmemek', kim='Jean-Paul Sartre', son='başka#2'),
         S('sartre', .5, .3, 1.15, 1.25, dark=.3, son='sartre#3'),
         K('soru', metin='KÖTÜ NİYET', alt='kendimizi bir çarkın dişlisi gibi göstermek')],
 'M29': [S('atina', .5, .45, 1.0, 1.1, ov=[tag('MİLATTAN ÖNCE 404 · ATİNA', .5, .82, 'milattan', -2)], son='bir'),
         S('sokrates', .5, .4, 1.0, 1.12, fit=True, ov=[plate('SOKRATES', 'Atinalı filozof · Milattan önce 470–399', 'sokrates')], son='salamis'),
         K('harita', t_rota='salamis')],
 'M30': [S('david', .55, .5, 1.0, 1.1, son='platon'),
         S('atina', .46, .4, 2.2, 2.5, ov=[plate('PLATON', 'Sokrates’in öğrencisi', 'platon')], son='yönetim-0.5'),
         SOZ('O yönetim kısa süre sonra yıkılmasaydı, belki bu yüzden öldürülecektim.', bas='yönetim-0.5', kim='Sokrates · Platon, Savunma 32d', son='birkaç'),
         S('david', .44, .52, 1.6, 2.2, ov=[tag('BALDIRAN', .5, .66, 'baldırını', -2, 80)], son='sokrates\'e'),
         K('soru', metin='BİR SEÇENEĞİ VARDI')],
 'M31': [K('panel', olaylar=[], son='basar'), K('soru', metin='BASAR MIYDIN?', son='asıl'), K('soru', metin='EMİR Mİ, AMAÇ MI?')],
 'M32': [V('ob', '42:31', ov=[tag('PATRON', .25, .25, 'patron', -4), tag('ÖĞRETMEN', .7, .3, 'öğretmen', 3), tag('AİLE', .3, .62, 'aile', 2),
                              tag('DAVA', .66, .66, 'dava', -3), tag('KALABALIK', .5, .85, 'kalabalık', -1)], w=2),
         V('ob', '40:16'), V('ob', '1:46', son='başka', ov=[tag('BAŞKA SEÇENEĞİM YOKTU', .5, .82, 'başka', -2)])],
 'M33': [V('ob', '10:46'), V('ob', '11:01', son='ben'), K('soru', metin='BEN Mİ?', alt='yoksa bana söylenen mi?', son='dürüstçe'),
         K('soru', metin='BAŞKA SEÇENEĞİN YOK', alt='diyen kim?')],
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

WPS = 100 / 60; LEAD = 0.15; GAP = 0.6
# Bölüm kartı yok (Ömer, 17 Ara): bölüm geçişlerinde yalnız farklı uzunlukta bir es. Görüntü bir önceki çekimle sürer,
# müzik o arada nefes alır. Bölüm adları yalnız YouTube açıklamasındaki zaman damgalarında kullanılır.
ES = {2: 1.2, 3: 1.8, 4: 1.0, 5: 2.2, 6: 1.4, 7: 2.0, 8: 2.6}
BOLBAS = {}
EK_ARA = {'M02': 1.2, 'M03': 0.8, 'M09': 1.0, 'M14': 1.5, 'M16': 1.5, 'M17': 1.0, 'M21': 1.0, 'M22': 1.2, 'M27': 1.8, 'M30': 1.5, 'M33': 2.0}
SESSIZ = {'SON': 12.0}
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
    ws = [w for w in WC[v['words']] if w[1] > v['a'] + 0.1 and w[0] <= v['b']]
    ch = chunks_of(txt); tot = sum(len(c.split()) for c in ch); out = []; cum = 0
    for i, c in enumerate(ch):
        n = len(c.split()); i0 = min(len(ws) - 1, round(cum / tot * len(ws))); i1 = max(i0 + 1, min(len(ws), round((cum + n) / tot * len(ws))))
        x = at + ws[i0][0] - v['a']; y = at + ws[i1 - 1][1] - v['a']
        if i == len(ch) - 1: y = at + (v['b'] - v['a'])
        out.append((x, y + 0.1, c)); cum += n
    for k in range(len(out) - 1): out[k] = (out[k][0], min(out[k][1], out[k + 1][0] - 0.02), out[k][2])
    return out

_HZ = {}
def hizala(bid, ws):
    """Metin kelimesi -> (baş, son) döküm zamanı; eşleşmeyenler komşulardan doğrusal doldurulur."""
    if bid in _HZ: return _HZ[bid]
    import difflib
    D = WORDS[bid]; dw = [x[2] for x in D]; z = [None] * len(ws)
    sm = difflib.SequenceMatcher(None, ws, dw, autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'equal':
            for q in range(a1 - a0): z[a0 + q] = (D[b0 + q][0], D[b0 + q][1])
        elif op == 'replace' and b1 > b0:
            for q in range(a1 - a0):
                k = b0 + min(b1 - b0 - 1, int(q * (b1 - b0) / (a1 - a0))); z[a0 + q] = (D[k][0], D[k][1])
    for q in range(len(z)):
        if z[q] is None:
            o = next((z[r] for r in range(q - 1, -1, -1) if z[r]), None); n_ = next((z[r] for r in range(q + 1, len(z)) if z[r]), None)
            if o and n_: z[q] = (o[1], n_[0])
            elif o: z[q] = (o[1], o[1] + .3)
            elif n_: z[q] = (max(0, n_[0] - .3), n_[0])
    _HZ[bid] = z; return z

def anc_abs(bid, spec):
    """'kelime' | 'kelime#2' | 'kelime>' (bitişi) ; +0.3 / -0.2 eklenebilir. Mutlak saniye."""
    m = re.match(r"^([^#>+\-]+)(?:#(\d+))?(>)?([+\-][0-9.]+)?$", spec)
    ww, nth, son, off = nrm(m.group(1)), int(m.group(2) or 1), bool(m.group(3)), float(m.group(4) or 0)
    if bid in WORDS:
        # önce metindeki kelimeye göre: metin kelimeleri döküme hizalanır (whisper yazım farkları çapayı bozmasın)
        ws = [nrm(x) for x in TXT.get(bid, '').split()]; idx = [i for i, x in enumerate(ws) if x and x.startswith(ww)]
        if len(idx) >= nth:
            z = hizala(bid, ws)[idx[nth - 1]]
            if z: return (z[1] if son else z[0]) + off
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
            ok = {'obedience': 'ob', 'experimenter': 'ex'}[o.get('kaynak', 'obedience')]
            orig.append(dict(sid=bid, at=t + 0.25, a=d0, b=d1, src=ok)); caps.append((t + 0.25, t + 0.25 + d1 - d0 + 0.3, o['altyazi'], 'orij'))
            s2 = dict(shots[0])
            if s2['vid'] == ok and abs(s2['at'] - d0) < 0.05: s2['at'] = d0 - 0.25   # görüntü sesle aynı yerden; yoksa planın karesi
            s2.update(start=t, dur=D, sid=bid, orij=True); tl.append(s2); t = snap(t + D); continue
        txt = TXT.get(bid, '')
        if bid in SESSIZ: D = SESSIZ[bid]
        elif bid in VM:
            v = VM[bid]
            if v['words'] not in WC: WC[v['words']] = json.load(open(os.path.join(KOK, v['words'])))
            D = LEAD + (v['b'] - v['a']) + GAP + EK_ARA.get(bid, 0)
            voice.append(dict(sid=bid, file=v['file'], a=v['a'], b=v['b'], at=t + LEAD))
            caps += [c + ('ses',) for c in caps_voiced(txt, v, t + LEAD)]
            WORDS[bid] = [(t + LEAD + w[0] - v['a'], t + LEAD + w[1] - v['a'], nrm(w[2])) for w in WC[v['words']] if w[1] > v['a'] + 0.1 and w[0] <= v['b']]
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
        elif k in ('t_ac', 't_ikinci', 't_dolu', 't_buyuk', 't_rota', 'kirmizi'): v = R(sh, v)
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
    else: fr, _, _ = render_image(sh, t)
    draw_overlays(fr, sh, t)
    if not sh.get('chapter'):
        kr = SRCKUNYE.get(sh.get('vid')) or CRED(sh.get('img', ''))
        if kr:
            im = cached(('cr', kr), lambda: credit_img(kr)); fr.paste(im, (W - im.width - 24, 22), im)
    if sh.get('orij') and sh.get('vid') == 'ob':          # filmden gelen anlarda 1962 etiketi yok
        im = cached(('orj',), lambda: paper_tag('ORİJİNAL KAYIT · 1962', 34)); fr.paste(im, (60, 40), im)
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
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{o['a']}", '-t', f"{o['b'] - o['a']}", '-i', SRC[o.get('src', 'ob')], '-ac', '2', '-ar', '48000',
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
