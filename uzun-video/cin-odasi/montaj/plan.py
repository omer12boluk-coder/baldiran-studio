# Çin Odası uzun video: çekim planı + render.
# Görseller gerçek tablo ve fotoğraflar (kamu malı / CC0 / CC BY), üstte Theseus'un kod katmanı (etiket, damga, künye).
# Görsel başına 6-12 sn, yavaş yakınlaşma ve kaydırma. Sık değişen görsel yok (Galileo dersi).
# Zamanlama: voice_map.json varsa Ömer'in kaydından, yoksa tahmini okuma hızından.
#   python3 plan.py info
#   python3 plan.py sheet 0,1,2 out.jpg
#   python3 plan.py render a b out.mp4 [olcek]
import sys, os, math, re, json, subprocess
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'theseus'))
import r2
from r2 import *
r2.IMG = os.environ.get('IMGDIR', os.path.join(KOK, 'img'))
r2.BRIGHT = {}
sys.path.insert(0, KOK)
from bloklar import oku

CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
if not os.path.exists(CJK): CJK = os.environ.get('CJKFONT', CJK)

META = json.load(open(os.path.join(r2.IMG, 'meta.json'))) if os.path.exists(os.path.join(r2.IMG, 'meta.json')) else {}
def CRED(k): return META.get(k, {}).get('kunye', '')

# ---------- çekim tipleri ----------
def S(im, fx=.5, fy=.5, z0=1.0, z1=1.1, fx1=None, fy1=None, fit=False, dark=0, ov=(), w=1, son=None):
    d = dict(img=im, fx=fx, fy=fy, z0=z0, z1=z1, fit=fit, dark=dark, ov=list(ov), w=w)
    if son: d['son'] = son
    if fx1 is not None: d['fx1'] = fx1
    if fy1 is not None: d['fy1'] = fy1
    return d
def SP(a, b, ov=(), w=1, la=None, lb=None): return dict(split=(a, b), ov=list(ov), w=w, la=la, lb=lb)
def CH(roman, ttl, im, fx=.5, fy=.5):
    return dict(img=im, fx=fx, fy=fy, z0=1.05, z1=1.12, dark=.68, ov=[('chapter', roman, ttl)], chapter=True)

def tag(t, x, y, t0=.3, rot=-3, size=54): return ('tag', t, x, y, t0, rot, size)
def stamp(t, x, y, t0=.4, rot=-5, size=96): return ('stamp', t, x, y, t0, rot, size)
def plate(n, s, t0=.15): return ('plate', n, s, t0)
def quote(t, who, x, y, t0=.3, width=760): return ('quote', t, who, x, y, t0, width)
def circ(px, py, rx, ry, t0=.4): return ('circle', px, py, rx, ry, t0)
def count(label, v0, v1, x, y, t0=.2, dur=2.5, fmt='{:,}'): return ('count', label, v0, v1, x, y, t0, dur, fmt)
def title(big, sub=None, size=140): return ('title', big, sub, size)
def hook(big, size=150): return ('hook', big, size)
def chat(items, saat='02:00', x=.5): return ('chat', items, saat, x)     # items: (kim, metin, t0); kim 'sen' | 'o'
def cjk(t0=.2, n=26, seed=1, renk=(222, 178, 92), harf=None): return ('cjk', t0, n, seed, renk, harf)
def num(n, t): return ('num', n, t)
def phone(olaylar, **kw): return ('phone', olaylar, kw)        # sohbet.py: gerçekçi telefon sohbeti
def term(satirlar, t_in=0): return ('term', satirlar, t_in)   # sohbet.py: ELİZA terminali
import sohbet
from PIL import ImageFilter
MSG1 = 'Bugün çok kötü geçti. Kimseye anlatamıyorum…'; AI1 = 'Seni çok iyi anlıyorum.'
GEC = [('gecmis', 'sen', MSG1), ('gecmis', 'o', AI1)]

# ---------- plan ----------
# Bölüm kartları blokların önüne girer. Anahtarlar img/meta.json'daki görseller.
BOLUM = {'C20': ('I', 'Oda', 'kapi', .5, .5),
         'C08y': ('II', 'Makineye sınav', 'mark1', .5, .45),
         'C33': ('III', 'İtirazlar', 'piran', .5, .5),
         'C44': ('IV', 'Telefonundaki oda', 'tel', .5, .5)}

L = {
 # 13 Aralık düzeni: oda 1. dakikadan önce, Turing ve ELİZA kısa ve sonra
 'C05y': [S('remb', .5, .5, 1.0, 1.1, ov=[plate('JOHN SEARLE', 'Amerikalı filozof · 1980'), tag('BİR ODA, BİR ADAM, BİR KİTAP', .5, .73, 'oda', -2, 50)]),
          S('remb', .36, .62, 1.6, 2.0, fx1=.4, fy1=.6)],
 'C08y': [S('turing', fit=True, z0=1.0, z1=1.05, ov=[plate('ALAN TURING', 'İngiliz matematikçi · 1912–1954'), tag('1950 · İNSAN MI, MAKİNE Mİ?', .7, .73, .9, 2)]),
          S('ibm', .5, .5, 1.0, 1.15, ov=[tag('BİR HAKEM, İKİ EKRAN', .5, .14, .3, -2, 58)]),
          S('serit', .5, .5, 1.05, 1.25, dark=.35, ov=[quote('Ayırt edemiyorsan, makine düşünüyor demektir.', 'Turing’in ölçüsü, özetle', .5, .55, .3, 860)])],
 'C16y': [S('lap', .5, .5, 1.0, 1.12, ov=[tag('BUGÜN · AYNI OYUN', .5, .16, .4, -2, 60)]),
          S('lap', .45, .55, 1.25, 1.4, dark=.5, ov=[count('İNSAN SANILDI', 0, 73, .5, .42, 1.2, 2.0, '%{}'), tag('GPT-4.5 · 2025', .5, .72, 2.0, 2, 52)])],
 'C12y': [S('eliza', fit=True, z0=1.0, z1=1.06, son='sen-0.4', ov=[plate('ELİZA', 'Joseph Weizenbaum · MIT · 1966')]),
          S('eliza', fit=True, ov=[term([('ELIZA  -  MIT  -  1966', -1, -1), ('', -1, -1), ('ELIZA: MERHABA. SORUNUN NEDIR?', -1, -1),
                                       ('> ANNEMLE KAVGA ETTIM', 'annemle', 'ettim>'), ('ELIZA: BANA AILENDEN BIRAZ BAHSEDER MISIN?', 'bana', 'misin>')])])],
 'C01': [S('tel', .5, .5, 1.0, 1.06, dark=.45, ov=[hook('YAPAY ZEKÂ SENİ ANLIYOR MU?')])],
 'C02': [S('tel', .5, .5, 1.0, 1.0, ov=[phone([('yaz', MSG1, 'telefonu', 'yazıyorsun>'), ('akis', AI1, 'seni', 'anlıyorum>')])])],
 'C03': [SP(dict(img='mark1', fx=.5, fy=.4, z0=1.2, z1=1.3), dict(img='tel', fx=.5, fy=.5, z0=1.2, z1=1.3),
            la='MAKİNE O', lb='BENİ BENDEN İYİ ANLIYOR')],
 'C04': [S('tel', .5, .5, 1.0, 1.0, ov=[phone(GEC + [('akis', 'Ne hissettiğini biliyorum.', 'hangisin', 'sorun>'), ('akis', 'Yalnız değilsin.', 'makinenin', 'bak>')]),
                                                 stamp('ELİNDE SADECE CEVAPLAR VAR', .81, .42, 'elinde', -6, 50)])],
 'C05': [S('remb', .5, .5, 1.0, 1.1, ov=[tag('1980 · BİR ADAM, BİR KİTAP, BİR ODA', .5, 0.16, .6, -2, 50)]),
         S('remb', .36, .62, 1.6, 2.0, fx1=.4, fy1=.6)],
 'C06': [S('kapi', .5, .5, 1.0, 1.07, dark=.45, ov=[title('ÇİN ODASI', None, 190)])],
 # I
 'C07': [S('mark1', .5, .4, 1.1, 1.22, ov=[tag('DÜŞÜNDÜĞÜNÜ NASIL ANLARIZ?', .5, 0.73, .4, -2, 60)])],
 'C08': [S('turing', fit=True, z0=1.0, z1=1.05, ov=[plate('ALAN TURING', 'İngiliz matematikçi · 1912–1954'), tag('1950 · TAKLİT OYUNU', .78, 0.73, .9, 2)])],
 'C09': [S('ibm', .5, .5, 1.0, 1.15, ov=[tag('BİR HAKEM, İKİ EKRAN', .5, 0.14, .4, -2, 58)])],
 'C10': [S('serit', .5, .5, 1.05, 1.25, dark=.35, ov=[quote('Ayırt edemiyorsan, makine düşünüyor demektir.', 'Turing’in ölçüsü, özetle', .5, .62, .3, 860)])],
 'C11': [S('ibm', .5, .55, 1.05, 1.25, fy1=.45, dark=.35, ov=[count('ELLİ YIL İÇİNDE', 1950, 2000, .24, .3, .3, 2.6, '{}'),
                                                   count('YAZIŞMA', 0, 5, .5, .3, 3.5, 1.2, '{} DAKİKA'),
                                                   count('DOĞRU BULMA', 0, 70, .76, .3, 6.2, 1.6, '%{}')])],
 'C12': [S('eliza', fit=True, z0=1.0, z1=1.06, ov=[plate('ELİZA', 'Joseph Weizenbaum · MIT · 1966')])],
 'C13': [S('weiz', fit=True, z0=1.0, z1=1.06, ov=[quote('Beni onunla yalnız bırakır mısın?', 'Weizenbaum’un sekreteri', .5, .72, 2.4, 820)])],
 'C14': [S('eliza', fit=True, z0=1.06, z1=1.12, dark=.55, ov=[title('Anlaşıldığını hissetmek', 'kanıt değil.', 120)])],
 'C15': [S('lap', .5, .5, 1.0, 1.12, ov=[tag('BUGÜN · AYNI OYUN', .5, 0.16, .4, -2, 60)])],
 'C16': [S('lap', .45, .55, 1.25, 1.4, dark=.5, ov=[count('İNSAN SANILDI', 0, 73, .5, .42, 2.2, 2.0, '%{}'),
                                                     tag('GPT-4.5 · 2025', .5, 0.72, 1.0, 2, 52)])],
 'C17': [S('ibm', .55, .5, 1.25, 1.35, dark=.45, ov=[stamp('PEKİ DÜŞÜNÜYOR MU?', .5, 0.5, .5, -4, 100)])],
 # II
 'C18': [S('kapi', .5, .5, 1.0, 1.16)],
 'C19': [S('spitz', .5, .3, 1.1, 1.25, ov=[plate('JOHN SEARLE', 'Amerikalı filozof · 1980'),
                                           tag('ZİHİNLER, BEYİNLER VE PROGRAMLAR', .5, 0.73, 1.0, -2, 50)])],
 'C20': [S('kal', .3, .5, 1.3, 1.45, fx1=.7, ov=[tag('TEK KELİME ÇİNCE BİLMİYORSUN', .5, 0.73, .5, -2, 56)])],
 'C21': [S('anton', .5, .5, 1.0, 1.15, ov=[tag('KURAL KİTABI', .76, 0.22, .4, 3, 60)]),
         S('anton', .49, .61, 2.6, 3.0)],
 'C22': [S('kal', .65, .5, 1.6, 1.8, fx1=.55, ov=[cjk(.2, 18, 2)]),
         S('anton', .5, .6, 2.9, 3.2)],
 'C23': [S('kal', .4, .5, 1.1, 1.2, dark=.4, ov=[quote('İçeride Çince bilen biri var.', 'dışarıdaki okur', .5, .5, .3, 760)])],
 'C24': [S('anton', .52, .6, 1.7, 1.8, ov=[circ(.49, .61, 170, 120, .3)])],
 'C25y': [S('diner', .5, .55, 1.0, 1.15, ov=[tag('HAMBURGER', .25, 0.2, .6, -3, 58), tag('KÖMÜR GİBİ YANIK', .5, 0.2, 4.0, 2, 58), tag('ÖDEMEDEN ÇIKTI', .75, 0.2, 8.0, -2, 58)])],
 'C26y': [S('burger', .45, .5, 1.0, 1.12, dark=.45, ov=[quote('Adam hamburgeri yedi mi?', 'soru', .5, .4, .3, 760), stamp('HAYIR.', .5, 0.7, 3.2, -4, 120)])],
 'C27y': [S('anton', .55, .6, 2.0, 2.2, ov=[tag('HAMBURGER NEDİR?', .5, 0.73, .4, -2, 60)])],
 'C28': [S('tel', .5, .5, 1.05, 1.2, son='onun', ov=[stamp('YAPAY ZEKÂ = ODADAKİ ADAM', .5, 0.36, 'telefonundaki', -3, 78), tag('MESAJIN = KÂĞIT', .5, 0.73, 'mesaj', -2, 56)]),
         S('anton', .49, .61, 2.0, 2.3, dark=.3, ov=[tag('KİTAP = MİLYARLARCA CÜMLE', .5, 0.73, .3, 2, 56)])],
 'C28b': [S('kutup', .5, .5, 1.0, 1.12, son='ama', ov=[tag('SIRADAKİ KELİME?', .5, 0.73, 'sırada', 2, 58)]),
          S('anton', .49, .61, 2.0, 2.3, dark=.3, ov=[stamp('NE YAZDIĞINI BİLMİYOR', .5, 0.3, 'yazdığını', -3, 74)])],
 'C29': [S('kal', .5, .5, 1.2, 1.3, dark=.62, ov=[quote('Doğru cevap vermek, anlamak demek değil.', 'John Searle', .5, .5, .3, 900)])],
 # 14 Ara (Ömer: "ELİZA kısmı çok alakasız bir yerde giriyor"): ELİZA görseli yalnız ELİZA anlatılırken (C12y-C14).
 'C30y': [S('lap', .45, .55, 1.4, 1.5, dark=.4, son='çin', ov=[stamp('SINAV GEÇİLDİ', .5, 0.4, 'geçti', -4, 90)]),
          S('kapi', .5, .5, 1.0, 1.08, dark=.4, ov=[stamp('ANLAYAN YOK', .5, 0.6, 'oysa', 3, 90)])],
 'C31': [S('lap', .45, .55, 1.3, 1.45, dark=.5, ov=[count('İNSAN SANILDI', 73, 73, .5, .4, 0, .1, '%{}'), tag('%73 = İYİ BİR KİTAP', .5, 0.7, 'kitabı', -2, 60)])],
 'C32': [S('kapi', .5, .5, 1.04, 1.1, dark=.55, ov=[title('ABONE OL', 'Her hafta bir soru daha', 150)])],
 # III
 'C33': [S('piran', .5, .5, 1.0, 1.15, ov=[count('İTİRAZ', 0, 27, .5, .3, .8, 2.2, '{}')])],
 'C34': [S('cajal1', fit=True, z0=1.0, z1=1.06, ov=[num('1', 'HÜCRELER BİRLİKTE ANLIYOR'), tag('TEK BİR HÜCREN TÜRKÇE BİLMİYOR', .5, 0.73, 3.0, -2, 54)])],
 'C35': [S('anton', .53, .6, 2.2, 1.0, son='yapay', ov=[tag('ADAM VE KİTAP BİRLİKTE?', .5, 0.73, .6, -2, 58)]),
         S('kal', .5, .5, 1.4, 1.6, dark=.45, ov=[cjk(.1, 60, 11, (239, 230, 212), '0123456789'), tag('MİLYARLARCA SAYI BİRLİKTE?', .5, 0.73, .5, 2, 56)])],
 'C36': [S('fried', .5, .35, 1.0, 1.12, fy1=.3, ov=[tag('BÜTÜN KİTAP KAFASINDA', .5, 0.73, .5, -2, 52)])],
 'C37': [S('fried', .5, .3, 1.4, 1.6, son='parçaları', ov=[cjk(.2, 34, 5), stamp('YİNE ANLAMIYOR', .5, 0.3, 'yine', -3, 84)]),
         S('cajal1', fit=True, z0=1.06, z1=1.12, dark=.35, ov=[tag('PARÇALAR BİRLEŞİNCE DE ANLAMIYOR', .5, 0.73, 'kimse', -2, 54)])],
 'C38': [S('robot', .5, .45, 1.0, 1.15, son='bir', ov=[num('2', 'ONA GÖZ VE EL VER')]),
         S('elma', .62, .45, 1.0, 1.25, fx1=.6, fy1=.4, ov=[tag('“ELMA”', .5, 0.2, 'belki', -3, 70)])],
 'C39': [S('robot', .55, .4, 1.4, 1.55, son='fotoğraf-0.3', ov=[tag('BUGÜN: GÖRÜYOR, DUYUYOR', .5, 0.73, .3, -2, 56)]),
         S('elma', .62, .45, 1.1, 1.3, fx1=.62, fy1=.42, ov=[('vizor', .62, .42, .2), ('balon', 'o', 'Bu bir elma.', .72, .2, 1.4)])],
 'C40': [S('elma', .62, .45, 1.3, 1.4, son='adam', ov=[('piksel', .3, 2.6)]),
         S('kal', .5, .5, 1.5, 1.7, dark=.4, ov=[cjk(.1, 60, 9, (239, 230, 212), '0123456789'), tag('ADAM İÇİN DAHA FAZLA İŞ', .5, 0.73, 'sadece', 2, 58)], son='yani'),
         S('elma', .62, .45, 1.0, 1.15, ov=[stamp('GÖRMEK, BİLMEK DEĞİL', .5, 0.3, 'bildiği', -3, 80)])],
 'C41': [S('cajal_r', .5, .5, 1.0, 1.15, ov=[num('3', 'BEYNİ TAKLİT ET')])],
 'C42': [S('pompa', .5, .5, 1.0, 1.18, ov=[tag('HER SİNİR HÜCRESİ BİR MUSLUK', .5, 0.73, .8, -2, 54)]),
         S('pompa', .4, .45, 1.5, 1.7, ov=[stamp('BORULAR ÇİNCE ANLIYOR MU?', .5, 0.5, .6, -3, 78)])],
 'C43': [S('turner', .5, .5, 1.0, 1.15, son='yani', ov=[stamp('KOPYA FIRTINA ISLATMAZ', .5, 0.68, 'kimse', -4, 88)]),
         S('cajal_r', .5, .5, 1.15, 1.3, dark=.35, ov=[tag('BENZETME, BEYİN DEĞİL', .5, 0.73, 'benzetme', -2, 56)])],
 'C43t': [S('anton', .53, .6, 2.2, 1.6, dark=.25, ov=[stamp('İÇERİDE HÂLÂ ANLAYAN YOK', .5, 0.3, 'anlayan', -3, 76)])],
 # IV
 'C44': [S('tel2', .5, .5, 1.0, 1.0, ov=[phone(GEC + [('vurgu', 'seni')], z0=1.0, z1=1.3, odak=(0.35, 0.78))])],
 'C46': [S('anton', .49, .61, 2.2, 2.6, dark=.35, ov=[stamp('BU KİTABI KİMSE YAZMADI', .5, 0.68, 'kimse', -3, 74)])],
 'C47': [S('sehir', .5, .5, 1.3, 1.0, ov=[quote('Bu, odanın daha büyüğü.', 'Searle’ü haklı bulanlar', .5, .5, .6, 760)])],
 'C48': [SP(dict(img='cajal_r', fx=.5, fy=.5, z0=1.2, z1=1.3), dict(img='anton', fx=.49, fy=.61, z0=2.2, z1=2.4),
            la='BEYİN', lb='KİTAP', ov=[stamp('ANLAM NEREDE BAŞLIYOR?', .5, 0.68, 5.0, -3, 74)])],
 'C49': [S('vermeer', .5, .5, 1.0, 1.15, ov=[tag('ONUN DA İÇİNE BAKAMAZSIN', .5, 0.73, 4.0, -2, 54)])],
 'C50': [S('beyin', .5, .5, 1.0, 1.12, ov=[quote('Anlamak, beynin kendisinden doğar.', 'Searle', .5, .78, 'anlamak', 820)])],
 'C51': [S('remb', .4, .6, 1.5, 1.8, dark=.35, ov=[tag('BENCE', .5, 0.2, .3, -3, 64), stamp('KANDIRMAK ≠ ANLAMAK', .5, 0.66, 'kandırmak', -3, 88)])],
 'C52': [S('kapi', .5, .5, 1.1, 1.25, dark=.5, ov=[plate('JOHN SEARLE', '1932–2025'), title('Herkesin cebinde bir Çin Odası', None, 100)])],
 # Kapanış
 'C53': [S('tel', .5, .5, 1.0, 1.0, ov=[phone(GEC + [('vurgu', 'seni')], cx=.32, z0=1.0, z1=1.12),
                                        tag('ANLAYAN BİRİ Mİ?', .74, .38, 'karşında', -3, 60), tag('ÇOK İYİ BİR KİTAP MI?', .74, .58, 'yoksa', 2, 60)])],
 'C54-gorus': [S('tel', .5, .5, 1.0, 1.0, son='işte-0.2', ov=[phone([('yaz', 'Bu planım sence mantıklı mı?', 'ben', 'yazışıyorum>'), ('akis', 'Harika bir plan. Kesinlikle haklısın.', 'bazen+0.6', 'diyorum>'),
                                                                  ('yaz', 'Bence bu plan kötü, değil mi?', 'sonra', 'soruyorum>-0.4'), ('akis', 'Haklısın, bu planın ciddi sorunları var.', 'yine+0.4', 'veriyor#2>')], saat='23:40')]),
               S('remb', .5, .5, 1.0, 1.12)],
 'C54': [S('kapi', .5, .5, 1.08, 1.16, dark=.62, ov=[title('Odadaki adam Çince biliyor mu?', None, 104)])],
 'C55': [S('kapi', .5, .5, 1.0, 1.06, dark=.7, ov=[('end',)])],
}

BL = oku(); TXT = {i: t for i, _, t in BL}
ATLA = {'C32'}                                  # 13 Ara: "abone olabilirsin" bloğu tamamen çıktı (Ömer)
ORDER = [i for i, _, _ in BL if i not in ATLA] + ['C55']; TXT['C55'] = ''   # 15 sn konuşmasız bitiş ekranı
WPS = 2.0; LEAD = 0.15; GAP = 0.75; FIRST_LEAD = 0.0; CHAPTER = 2.6
# 13 Ara: "biraz susmalıyım, dinleyiciye nefes" notu: fikir değişimlerinden sonra ekstra sessizlik (sn)
# Nefes durakları (14 Ara, Ömer: "bazı yerlerde sustur, duraklat, izleyici nefes alsın"): sonuç cümlelerinden
# ("Yani ..."), itiraz/cevap kapanışlarından ve bölüm geçişlerinden sonra 1-2 sn duraklama. Boşluk oda sesiyle dolar;
# müzik susmaz, sesin altındaki seviyede kalır (miks.py; 14 Ara: "bölümün tamamında müziği kapatmak değildi").
EK_ARA = {'C06': 1.2, 'C24': 1.8, 'C28b': 1.0, 'C29': 1.8, 'C16y': 1.0, 'C30y': 1.0, 'C31': 1.5, 'C37': 1.8, 'C40': 1.5,
          'C43': 1.0, 'C43t': 2.0, 'C44': 1.0, 'C13': 1.2, 'C14': 1.8, 'C47': 0.8, 'C49': 1.8, 'C51': 1.5, 'C52': 1.2, 'C53': 1.8}
NEFES = 1.0                                       # EK_ARA bundan büyükse o duraklamada müzik yükselmez (miks.py)
SESSIZ = {'C55': 15.0}                          # konuşmasız bitiş ekranı ("Haftaya görüşürüz" silindi)
VMP = os.environ.get('VOICEMAP', os.path.join(KOK, 'voice_map.json'))
VM = json.load(open(VMP)) if os.path.exists(VMP) else {}
CTP = os.environ.get('SOYLENEN', os.path.join(KOK, 'soylenen.json'))     # altyazı: Ömer'in gerçekten söylediği metin (blok -> metin)
CAPTXT = json.load(open(CTP)) if os.path.exists(CTP) else {}
def snap(x): return round(x * FPS) / FPS

def chunks_of(txt):
    sents = [x.strip() for x in re.split(r'(?<=[.?!:])\s+', txt) if x.strip()]; ch = []
    for se in sents:
        ws = se.split()
        if len(ws) <= 14: ch.append(se)
        else:
            n = math.ceil(len(ws) / 12); k = math.ceil(len(ws) / n)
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
    ch = chunks_of(txt); tot = sum(len(c.split()) for c in ch); u = t0 + 0.15; span = D - 0.3; out = []
    for c in ch:
        dd = span * len(c.split()) / tot; out.append((u, u + dd - 0.05, c)); u += dd
    return out

WORDS = {}; BSTART = {}
def nrm(w):
    w = w.replace('İ', 'i').replace('I', 'ı').lower()
    return re.sub(r"[^0-9a-zçğıöşüâîû]", '', w)

def anc_abs(bid, spec):
    """'kelime' | 'kelime#2' (2. geçiş) | 'kelime>' (bitişi) ; sonuna +0.3 / -0.2 eklenebilir. Mutlak saniye döner."""
    m = re.match(r"^([^#>+\-]+)(?:#(\d+))?(>)?([+\-][0-9.]+)?$", spec)
    ww, nth, son, off = m.group(1), int(m.group(2) or 1), bool(m.group(3)), float(m.group(4) or 0)
    ww = nrm(ww)
    if bid in WORDS:
        hits = [x for x in WORDS[bid] if x[2].startswith(ww)]
        if len(hits) >= nth: x = hits[nth - 1]; return (x[1] if son else x[0]) + off
        print('UYARI çapa bulunamadı', bid, spec, file=sys.stderr)
    ws = [nrm(x) for x in TXT[bid].split()]; idx = [i for i, x in enumerate(ws) if x.startswith(ww)]
    i = idx[nth - 1] if len(idx) >= nth else 0
    return BSTART.get(bid, 0) + 0.15 + (i + (1 if son else 0)) / WPS + off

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
            caps += caps_voiced(CAPTXT.get(bid, txt), v, t + lead)
        else:
            # kayıt yokken geçici süre: Ömer'in v2 hızı ~2.0 kelime/sn + aynı nefes araları (kayıt gelince gerçeğiyle değişir)
            D = lead + len(txt.split()) / WPS + GAP + EK_ARA.get(bid, 0); caps += caps_est(txt, t + lead, D - lead - GAP - EK_ARA.get(bid, 0))
        first = False; D = snap(D)
        if bid in VM and bid not in SESSIZ:
            WORDS[bid] = [(t + lead + w[0] - v['a'], t + lead + w[1] - v['a'], nrm(w[2])) for w in WC[v['words']] if v['a'] - 0.05 <= w[0] <= v['b']]
        BSTART[bid] = t
        tw = sum(s.get('w', 1) for s in shots); u = t
        for i, s in enumerate(shots):
            d = D * s.get('w', 1) / tw if i < len(shots) - 1 else t + D - u
            if 'son' in s and i < len(shots) - 1: d = max(0.5, anc_abs(bid, s['son']) - u)
            s2 = dict(s); s2['start'] = u; s2['dur'] = d; s2['sid'] = bid; tl.append(s2); u += d
        t = snap(t + D)
    return tl, caps, voice, t, chapters

TL, CAPS, VOICE, TOTAL, CHAPTERS = build()
FIRST = {}
for s in TL: FIRST.setdefault(s['sid'], s)
def st(sid): return FIRST[sid]['start']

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
        for dx, dy in ((5, 7), (-2, 3)): d.text((x + dx, y + dy), ln, font=f, fill=(0, 0, 0, 190))
        d.text((x, y), ln, font=f, fill=CREAM if ln != lines[-1] else GOLD); y += lh
    return im

def bubble_img(kim, metin):
    f = F(FIRR, 46); maxw = 760; words = metin.split(); lines = []; cur = ''
    for w_ in words:
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > maxw and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur); lh = 60
    w = int(max(f.getlength(l) for l in lines)) + 64; h = lh * len(lines) + 40
    im = Image.new('RGBA', (w + 12, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, h + 10), 34, fill=(0, 0, 0, 120))
    bg = (222, 178, 92, 255) if kim == 'sen' else (239, 230, 212, 255); fg = NAVY if kim == 'sen' else INK
    d.rounded_rectangle((0, 0, w, h), 34, fill=bg); y = 20
    for l in lines: d.text((32, y), l, font=f, fill=fg); y += lh
    return im

def draw_chat(fr, items, saat, x, t):
    cx = x * W; y = 250
    f = F(FIR, 40); d = ImageDraw.Draw(fr)
    if saat:
        d.text((cx - f.getlength(saat) / 2, 150), saat, font=f, fill=CREAM)
    for kim, metin, t0 in items:
        if t < t0: break
        im = cached(('bub', kim, metin), lambda: bubble_img(kim, metin))
        a = eout((t - t0) / 0.35); xx = cx + (60 if kim == 'sen' else -60) - im.width / 2 + (1 - a) * (40 if kim == 'sen' else -40)
        im2 = im
        if a < 1:
            im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a)))
        fr.paste(im2, (round(xx), round(y + (1 - a) * 24)), im2); y += im.height + 26

_GL = '的一是不了人我在有他这中大来上国个到说们为子和你地出道也时年得就那要下以生会自着去之过家学对可里后小么心多天而能好都然没日于起还发成事只作当想看文无开手十用主行方又如前所本见经头面公同三已老从动两长知民样现分将外但身些与高意进把法此实回二理美点月明其种声全工己话儿者向情部正名定女问力机给等几很业最间新什打便位因重被走电四第门相次东政海口使教西再平真听世气信北少关并内加化由却代军产入先山五太水万市眼体别处总才场师书比住员九笑性通目华报立马命张活难神数件安表原车白应路期叫死常提感金何更反合放做系计或司利受光王果亲界及今京务制解各任至清物台象记边共风战干接它许八特觉望直服毛林题建南度统色字请交爱让认算论百吃义科怎元社术结六功指思非流每青管夫连远资队跟带花快条院变联言权往展该领传近留红治决周保达办运武半候七必城父强步完革深区即求品士转量空甚众技轻程告江语英基派满式李息写呢识极令黄德收脸钱党倒未持取设始版双历越史商千片容研像找友孩站广改议形委早房音火际则首单据导影失拿网香似斯专石若兵弟谁校读志飞观争究包组造落视济买听'
def draw_cjk(fr, t, t0, n, seed, renk, harf=None):
    if t < t0: return
    havuz = harf or _GL
    import random as _r
    R = _r.Random(seed); a = min(1, (t - t0) / 0.8)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        ch = havuz[R.randrange(len(havuz))]; sz = R.choice((60, 80, 110, 140))
        x0 = R.uniform(0, W); y0 = R.uniform(0, H); vx = R.uniform(-30, 30); vy = R.uniform(-40, -10)
        x = (x0 + vx * (t - t0)) % W; y = (y0 + vy * (t - t0)) % H
        al = int(a * R.uniform(90, 200))
        d.text((x, y), ch, font=(ImageFont.truetype(CJK, sz) if not harf else F(FIR, sz)), fill=tuple(renk) + (al,))
    fr.paste(lay, (0, 0), lay)

def draw_vizor(fr, t, c, t0):
    """Telefon kamerası vizörü: köşe çizgileri, kırmızı kayıt noktası, elmaya kapanan odak karesi."""
    if t < t0: return
    d = ImageDraw.Draw(fr); a = eout((t - t0) / 0.5); L_ = 90; m = 70; col = (255, 255, 255)
    for (x, y, sx, sy) in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        d.line((x, y, x + sx * L_ * a, y), fill=col, width=6); d.line((x, y, x, y + sy * L_ * a), fill=col, width=6)
    if int(t * 2) % 2 == 0: d.ellipse((m + 30, m + 30, m + 58, m + 58), fill=(230, 40, 40))
    d.text((m + 72, m + 22), 'KAMERA', font=F(FIR, 36), fill=col)
    u = eout((t - t0 - 0.3) / 0.6); r = 420 - 250 * u; cx, cy = c
    if t > t0 + 0.3:
        renk = (255, 214, 60) if u >= 1 else col
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, y0 = cx + sx * r, cy + sy * r
                d.line((x0, y0, x0 - sx * 50, y0), fill=renk, width=5); d.line((x0, y0, x0, y0 - sy * 50), fill=renk, width=5)

def draw_piksel(fr, t, t0, dur):
    """Elmanın görüntüsü sayı şeritlerine dönüşür: her hücreye o noktanın parlaklık değeri yazılır, satır satır akar."""
    if t < t0: return
    cs = 36; cols, rows = W // cs, H // cs; sm = fr.resize((cols, rows), Image.BILINEAR); px = sm.load()
    a = min(1, (t - t0) / dur); lay = Image.new('RGBA', (W, H), (4, 6, 12, int(235 * min(1, a * 1.6)))); d = ImageDraw.Draw(lay); f = F(FIR, 22)
    for j in range(rows):
        vis = (a * 1.4 * rows) - j
        if vis <= 0: continue
        for i in range(cols):
            r_, g_, b_ = px[i, j]; v = (r_ * 299 + g_ * 587 + b_ * 114) // 1000
            kay = int(((t - t0) * 6 + i * 0.37 + j) % 10)
            v2 = (v + kay * 17) % 256 if vis < 3 else v
            d.text((i * cs + 2, j * cs + 7), f'{v2:03d}', font=f, fill=(min(255, r_ + 40), min(255, g_ + 40), min(255, b_ + 40), int(255 * min(1, vis / 2))))
    fr.paste(lay, (0, 0), lay)

def end_card(fr, t):
    d = ImageDraw.Draw(fr); f = F(ANT, 64); f2 = F(CARI, 46)
    # sağda video kutusu, solda abone yuvarlağı için boş alan (YouTube bitiş ekranı öğeleri)
    d.rounded_rectangle((1010, 330, 1750, 746), 18, outline=GOLD, width=5)
    d.ellipse((260, 360, 620, 720), outline=GOLD, width=5)
    s = 'SIRADAKİ'; d.text((1380 - f.getlength(s) / 2, 230), s, font=f, fill=GOLD)
    s = 'Theseus’un Gemisi'; d.text((1380 - f2.getlength(s) / 2, 770), s, font=f2, fill=CREAM)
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
        elif k == 'circle':
            _, px, py, rx, ry, t0 = o
            cx, cy = ipt(sh, box, geo, px, py); draw_circle(fr, cx, cy, rx, ry, t, t0)
        elif k == 'count':
            _, lab, v0, v1, x, y, t0, dur, fmt = o
            if t >= t0:
                v = int(round(v0 + (v1 - v0) * eout((t - t0) / max(dur, .01)))); txt = fmt.format(v)
                im = cached(('c', lab, txt), lambda: count_img(lab, txt)); paste_pop(fr, im, x * W, y * H, t, t0, 0)
        elif k in ('title', 'chapter', 'hook'):
            if k == 'title': _, big, sub, size = o; im = cached(('ti', big, sub, size), lambda: title_img(big, sub, size)); yc = .5
            elif k == 'chapter': _, rr, ttl = o; im = cached(('ch', rr, ttl), lambda: title_img(rr, ttl, 220)); yc = .47
            else: _, big, size = o; im = cached(('hk', big, size), lambda: hook_img(big, size)); yc = .5
            a = 1.0 if k == 'hook' else ease(min(1, t / 0.4)); im2 = im
            if a < 1: im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a)))
            fr.paste(im2, (0, round(H * yc - im.height / 2 + (1 - a) * 30)), im2)
        elif k == 'num':
            _, n, tx = o; im = cached(('num', n, tx), lambda: num_img(n, tx)); fr.paste(im, (round(W / 2 - im.width / 2), 60), im)
        elif k == 'chat': _, items, saat, x = o; draw_chat(fr, items, saat, x, t)
        elif k == 'cjk': _, t0, n, seed, renk, harf = o; draw_cjk(fr, t, t0, n, seed, renk, harf)
        elif k == 'vizor': _, px, py, t0 = o; draw_vizor(fr, t, ipt(sh, box, geo, px, py), t0)
        elif k == 'balon':
            _, kim, metin, x, y, t0 = o; t0 = R(sh, t0)
            if t >= t0:
                im = cached(('bub', kim, metin), lambda: bubble_img(kim, metin)); paste_pop(fr, im, x * W, y * H, t, t0, 0)
        elif k == 'piksel': _, t0, dur = o; draw_piksel(fr, t, t0, dur)
        elif k == 'parca': _, kelime, parcalar, sayilar, t0 = o; draw_parca(fr, t, R(sh, t0), kelime, parcalar, sayilar)
        elif k == 'end': end_card(fr, t)
    return fr

def draw_parca(fr, t, t0, kelime, parcalar, sayilar):
    """Bir kelime küçük parçalara (token) bölünür, her parçanın altında bir sayı belirir, sonda sıradaki parça için '?' kutusu."""
    d = ImageDraw.Draw(fr); f = F(CAR, 150); fs = F(FIR, 40)
    a = ease((t - t0) / 0.9)                     # ayrılma
    gap = 46 * a; ws = [f.getlength(p) for p in parcalar]
    pad = 18; kutu_w = 120
    soru = ease((t - t0 - 3.2) / 0.6)
    top = sum(ws) + gap * (len(ws) - 1) + (soru * (gap + kutu_w))
    x = W / 2 - top / 2; y = H * .42
    for i, (p, w_) in enumerate(zip(parcalar, ws)):
        d.text((x, y), p, font=f, fill=CREAM, anchor='lm')
        if a > 0.05:
            ca = tuple(int(c * a + 20 * (1 - a)) for c in GOLD)
            d.rounded_rectangle((x - pad * a, y - 95, x + w_ + pad * a, y + 80), 14, outline=ca, width=4)
        sa = ease((t - t0 - 1.3 - 0.35 * i) / 0.4)
        if sa > 0:
            sy = str(sayilar[i]); col = tuple(int(c * sa) for c in GOLD)
            d.text((x + w_ / 2, y + 140), sy, font=fs, fill=col, anchor='mm')
        x += w_ + gap
    if soru > 0:
        nab = 0.6 + 0.4 * abs(math.sin((t - t0) * 3))
        col = tuple(int(c * soru * nab) for c in GOLD)
        d.rounded_rectangle((x, y - 95, x + kutu_w, y + 80), 14, outline=col, width=4)
        d.text((x + kutu_w / 2, y), '?', font=f, fill=col, anchor='mm')

_RES = {}
def resolved(sh, o):
    key = (id(sh), id(o))
    if key not in _RES:
        if o[0] == 'phone':
            ev = []
            for e in o[1]:
                if e[0] == 'gecmis': ev.append(e)
                elif e[0] in ('yaz', 'akis'): ev.append((e[0], e[1], R(sh, e[2]), R(sh, e[3])))
                elif e[0] == 'vurgu': ev.append((e[0], R(sh, e[1])))
            _RES[key] = ev
        else:
            _RES[key] = ([(m, (R(sh, a) if a != -1 else -1), (R(sh, b) if b != -1 else 0)) for m, a, b in o[1]], R(sh, o[2]))
    return _RES[key]

_BG = {}
def phone_bg(sh):
    k = sh.get('img')
    if k not in _BG:
        b = cover(k, sh.get('fx', .5), sh.get('fy', .5), 1.15, W, H).filter(ImageFilter.GaussianBlur(26))
        _BG[k] = Image.blend(b, Image.new('RGB', (W, H)), 0.55)
    return _BG[k]

def draw_full(fr, sh, t):
    """Tam kareyi değiştiren katmanlar (telefon, terminal). Yeni kare döner."""
    for o in sh['ov']:
        if o[0] == 'phone':
            fr = sohbet.draw_phone(phone_bg(sh), resolved(sh, o), t, sh['dur'], **o[2])
        elif o[0] == 'term':
            sat, t_in = resolved(sh, o); fr = sohbet.draw_terminal(fr, sat, t, t_in)
    return fr

def frame_at(T):
    lo, hi_ = 0, len(TL) - 1
    while lo < hi_:
        m = (lo + hi_ + 1) // 2
        if TL[m]['start'] <= T: lo = m
        else: hi_ = m - 1
    sh = TL[lo]; t = T - sh['start']; box = geo = None
    if 'split' in sh: fr = render_split(sh, t)
    else: fr, box, geo = render_image(sh, t)
    fr = draw_full(fr, sh, t)
    draw_overlays(fr, sh, t, box, geo)
    keys = [sh['img']] if 'img' in sh else [p['img'] for p in sh['split']]
    if not sh.get('chapter') and sh['sid'] not in ('C01',) and not any(o[0] == 'term' for o in sh['ov']):
        ctext = '  |  '.join(dict.fromkeys(c for c in (CRED(k) for k in keys) if c))
        if ctext:
            im = cached(('cr', ctext), lambda: credit_img(ctext)); fr.paste(im, (W - im.width - 24, 22), im)
    if 'split' in sh:
        for j, lab in enumerate((sh.get('la'), sh.get('lb'))):
            if lab:
                im = cached(('tag', lab, 52), lambda: paper_tag(lab, 52)); paste_pop(fr, im, W / 4 + j * W / 2, H * 0.78, t, 0.3 + j * 1.6, (-2 if j == 0 else 2))
    if sh['sid'] != 'C01':
        for a, b, c in CAPS:
            if a <= T < b:
                im = cached(('cap', c), lambda: cap_img(c)); fr.paste(im, (round(W / 2 - im.width / 2), H - 70 - im.height), im); break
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
        print(len(TL), 'çekim', round(TOTAL, 1), 'sn', round(TOTAL / 60, 2), 'dk', 'sesli blok', len(VOICE))
        ds = [s['dur'] for s in TL]; print('ort', round(sum(ds) / len(ds), 2), 'min', round(min(ds), 2), 'max', round(max(ds), 2))
        print('görseller:', sorted({s['img'] for s in TL if 'img' in s} | {p['img'] for s in TL if 'split' in s for p in s['split']}))
    elif cmd == 'sheet':
        idx = [int(x) for x in sys.argv[2].split(',')] if sys.argv[2] != 'all' else list(range(len(TL)))
        out = sys.argv[3]; tw, th = 480, 270; cols = 4
        sh_ = Image.new('RGB', (tw * cols, th * math.ceil(len(idx) / cols)))
        for j, i in enumerate(idx):
            s = TL[i]; fr = frame_at(s['start'] + (0 if s['sid'] == 'C01' else s['dur'] * 0.75)).resize((tw, th), Image.BILINEAR)
            ImageDraw.Draw(fr).text((6, 4), f"{i} {s['sid']}", font=F(FIR, 20), fill=(255, 255, 0))
            sh_.paste(fr, ((j % cols) * tw, (j // cols) * th))
        sh_.save(out, quality=72)
    elif cmd == 'kontrol':   # metindeki çapa kelimeleri (yazı/damga/telefon zamanları) bloğun metninde var mı
        def bul(b, spec):
            m = re.match(r"^([^#>+\-]+)(?:#(\d+))?(>)?([+\-][0-9.]+)?$", spec); ww = nrm(m.group(1))
            return len([w for w in TXT[b].split() if nrm(w).startswith(ww)]) >= int(m.group(2) or 1)
        kotu = []
        for b in ORDER:
            for sh in L.get(b, []):
                sp = [sh['son']] if 'son' in sh else []
                for o in sh['ov']:
                    if o[0] in ('tag', 'stamp'): sp.append(o[4])
                    elif o[0] in ('quote', 'balon'): sp.append(o[5])
                    elif o[0] == 'phone':
                        for e in o[1]:
                            if e[0] in ('yaz', 'akis'): sp += [e[2], e[3]]
                            elif e[0] == 'vurgu': sp.append(e[1])
                    elif o[0] == 'term': sp += [x for _, a_, b_ in o[1] for x in (a_, b_) if isinstance(x, str)]
                kotu += [(b, x) for x in sp if isinstance(x, str) and not bul(b, x)]
        print('eksik çapa:', kotu or 'yok')
    elif cmd == 'kare':
        frame_at(float(sys.argv[2])).save(sys.argv[3], quality=88)
    elif cmd == 'render':
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], scale=float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
