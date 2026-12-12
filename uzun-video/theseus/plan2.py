# Theseus v2 çekim planı + render. Her anlatım satırı 3-4 sn'lik çekimlere bölünür.
import sys, os, math, re, subprocess
from r2 import *
from r2 import img as IMGF

CRED = {
 'temeraire': 'J. M. W. Turner · Savaşçı Temeraire · 1839 · National Gallery',
 'socrates': 'Jacques-Louis David · Sokrates’in Ölümü · 1787 · Met',
 'aristotle': 'Rembrandt · Homeros Büstüyle Aristoteles · 1653 · Met',
 'remb_young': 'Rembrandt · Otoportre · 1628 civarı',
 'remb_old': 'Rembrandt · 63 Yaşında Otoportre · 1669',
 'heraclitus': 'Johannes Moreelse · Herakleitos · 1630 civarı · Rijksmuseum',
 'hobbes': 'John Michael Wright · Thomas Hobbes · 1670 civarı',
 'locke': 'Godfrey Kneller · John Locke · 1697 · Ermitaj',
 'athens': 'Rafael · Atina Okulu · 1509–1511',
 'vase': 'Theseus ve Minotor · Attika amforası · MÖ 6. yüzyıl · Louvre',
 'ariadne': 'Angelika Kauffmann · Terk Edilen Ariadne · Dresden',
 'watts': 'G. F. Watts · Minotor · 1885 · Tate',
 'lorrain': 'Claude Lorrain · Saba Melikesinin Yola Çıktığı Liman · 1648',
 'ortelius': 'Abraham Ortelius · Yunanistan haritası · 1584',
 'hooke': 'Robert Hooke · Micrographia · 1665',
 'aegeus': 'Themis ve Aigeus · kırmızı figürlü kâse · MÖ 5. yüzyıl · Berlin',
 'plutarch': 'Delfi Müzesi’nde bir filozof başı · kimliği kesin değil',
 'burnejones': 'Edward Burne-Jones · Labirentte Theseus · 1861',
 'lahyre': 'Laurent de La Hyre · Theseus ve Aithra · 1640 civarı',
 'vandevelde': 'Willem van de Velde II · Durgun denizde gemiler · 1660 civarı',
 'socrates_bust': 'Sokrates büstü · Roma kopyası · Louvre',
 'plato': 'Platon büstü · Roma kopyası · Capitolini Müzeleri',
 'ruisdael': 'Jacob van Ruisdael · Köprülü Ormanlık Nehir Manzarası',
 'delos': 'Jan Struys · Delos adası gravürü · 1746 baskısı',
 'trireme': 'Atina Akropolisi’nden kürekli gemi kabartması (çizim)',
 'vesalius': 'Andreas Vesalius · İnsan Bedeninin Yapısı · 1543',
 'vanitas': 'Adriaen Coorte · Kafatası ve kum saatiyle natürmort',
 'schevening': 'Willem van de Velde I · Terheide Muharebesi · 1657',
}

def S(im, fx=.5, fy=.5, z0=1.0, z1=1.1, fx1=None, fy1=None, fit=False, dark=0, ov=(), w=1):
    d = dict(img=im, fx=fx, fy=fy, z0=z0, z1=z1, fit=fit, dark=dark, ov=list(ov), w=w)
    if fx1 is not None: d['fx1'] = fx1
    if fy1 is not None: d['fy1'] = fy1
    return d
def SP(a, b, ov=(), w=1, la=None, lb=None):
    return dict(split=(a, b), ov=list(ov), w=w, la=la, lb=lb)
def G4(items, ov=(), w=1):
    return dict(grid=items, ov=list(ov), w=w)
def K(klasor, ofs=0.0, ov=(), w=1):
    """Kamera/klip çekimi: klasor = ffmpeg ile FPS'te çıkarılmış kareler (00001.jpg...), ofs = başlangıç sn."""
    return dict(klip=klasor, ofs=ofs, ov=list(ov), w=w)
def N(sahne_id, sahneler_py, ov=(), w=1):
    """Noir animasyon çekimi: <video>/anim/sahneler.py içindeki sahne, çekim süresiyle çizilir."""
    return dict(noir=sahne_id, modul=sahneler_py, ov=list(ov), w=w)
def CH(roman, title, im, fx=.5, fy=.5):
    return dict(img=im, fx=fx, fy=fy, z0=1.05, z1=1.12, dark=.68, ov=[('chapter', roman, title)], chapter=True)

# overlay kısayolları (konumlar ekran oranı; i* olanlar tablo üzerindeki nokta)
def tag(t, x, y, t0=.3, rot=-3, size=54): return ('tag', t, x, y, t0, rot, size)
def stamp(t, x, y, t0=.4, rot=-5, size=96): return ('stamp', t, x, y, t0, rot, size)
def plate(n, s, t0=.15): return ('plate', n, s, t0)
def quote(t, who, x, y, t0=.3, width=760): return ('quote', t, who, x, y, t0, width)
def circ(px, py, rx, ry, t0=.4): return ('circle', px, py, rx, ry, t0)
def route(pts, t0=.5, dur=1.3): return ('route', pts, t0, dur)
def string(p1, p2, t0=.3): return ('string', p1, p2, t0)
def planks(k0, k1, hi=None): return ('planks', k0, k1, hi)
def count(label, v0, v1, x, y, t0=.2, dur=2.5, fmt='{:,}'): return ('count', label, v0, v1, x, y, t0, dur, fmt)
def dot(px, py, label, t0=.2): return ('dot', px, py, label, t0)
def title(big, sub=None, size=140): return ('title', big, sub, size)
def num(n, t): return ('num', n, t)

Y = 'remb_young'; O = 'remb_old'
L = [
("k1", [S(Y, .5, .5, 1.0, 1.12, ov=[tag('1628 · 22 YAŞINDA', .74, .24)]),
        S(Y, .5, .55, 1.4, 1.58)]),
("k2", [S(O, .42, .27, 1.3, 1.45, ov=[tag('1669 · 63 YAŞINDA', .74, .26, rot=3)]),
        S(O, .42, .27, 1.9, 2.1, ov=[stamp('AMA DUR', .5, .62, .35)])]),
("k3", [S('vesalius', fit=True, z0=1.0, z1=1.06, ov=[tag('DERİ', .26, .3, .3, -4), tag('SAÇ', .74, .42, .9, 3), tag('TIRNAK', .26, .58, 1.5, -2)]),
        S('hooke', .5, .36, 1.25, 1.5, ov=[tag('HÜCRELER · 1665', .76, .26, .3, 3)]),
        SP(dict(img=Y, fx=.5, fy=.55, z0=1.3, z1=1.4), dict(img=O, fx=.42, fy=.27, z0=1.5, z1=1.6), la='1628', lb='1669', ov=[stamp('HEPSİ DEĞİŞTİ', .5, .5, .9)]),
        S('vanitas', .28, .33, 1.4, 1.6, fx1=.45, fy1=.5)]),
("k4", [S('vanitas', .5, .56, 1.7, 2.0),
        S(O, .42, .27, 2.1, 2.4, ov=[stamp('HANGİ PARÇA?', .5, .72, .4, -4, 84)])]),
("k5", [S('trireme', fit=True, z0=1.0, z1=1.08, ov=[tag('MÖ 5. YÜZYIL', .72, .2, .3, -3)]),
        S('lorrain', .45, .45, 1.05, 1.22, fx1=.5),
        S('temeraire', .24, .5, 1.1, 1.28, ov=[tag('2.500 YILLIK SORU', .7, .28, .5, 3)])]),
("k6", [S('temeraire', .3, .5, 1.0, 1.08, dark=.5, ov=[title('THESEUS’UN GEMİSİ', 'Bir paradoksun hikâyesi', 150)], w=1)], 3.6),
("c1", [CH('I', 'Bir gemi, bir canavar', 'vase', .5, .55)]),
("a1", [S('ortelius', .52, .7, 1.7, 1.75, ov=[dot(.475, .635, 'ATİNA', .2), dot(.565, .785, 'GİRİT', .9), route([(.475, .635), (.49, .7), (.53, .75), (.565, .785)], 1.2, 1.5)]),
        S('ortelius', .565, .785, 2.8, 3.1, ov=[stamp('VERGİ: İNSAN', .5, .4, .5)]),
        S('vase', .3, .45, 1.4, 1.5, dark=.35, ov=[count('HER YIL', 0, 7, .32, .45, .3, 1.2, '{} GENÇ ERKEK'), count('HER YIL', 0, 7, .68, .45, .9, 1.2, '{} GENÇ KIZ')])]),
("a2", [S('watts', .34, .3, 1.1, 1.25, ov=[plate('MİNOTOR', 'yarı insan, yarı boğa')]),
        S('burnejones', .55, .4, 1.0, 1.15, ov=[tag('KRAL MİNOS’UN LABİRENTİ', .62, .82, .4, -2, 48)]),
        S('watts', .33, .28, 1.5, 1.7)]),
("a3", [S('lahyre', .32, .45, 1.2, 1.35, ov=[plate('THESEUS', 'Atina kralının oğlu')]),
        S('vase', .45, .4, 1.3, 1.45)]),
("a4", [S('ariadne', .38, .3, 1.2, 1.35, ov=[plate('ARİADNE', 'Girit kralının kızı')]),
        S('burnejones', .25, .45, 1.25, 1.4, ov=[string((.12, .95), (.28, .42), .4), tag('BİR YUMAK İP', .7, .3, .8, 3)]),
        S('vase', .55, .4, 1.4, 1.6, ov=[stamp('MİNOTOR ÖLDÜ', .5, .76, .5, -4, 84)]),
        S('burnejones', .5, .5, 1.0, 1.08, ov=[string((.1, .92), (.25, .45), .2), tag('İPİ TAKİP ET, ÇIK', .72, .7, .6, -3)])]),
("a5", [S('lorrain', .5, .45, 1.15, 1.3),
        S('lorrain', .5, .58, 2.0, 2.25, ov=[circ(.5, .58, 210, 180, .3), tag('İŞTE O GEMİ', .74, .24, .7, 3)])]),
("a5b", [S('aegeus', .72, .3, 1.3, 1.45, ov=[plate('AİGEUS', 'Atina kralı, Theseus’un babası')]),
         S('vandevelde', .25, .6, 1.1, 1.25, ov=[quote('Sağ dönersen beyaz yelken aç.', 'Aigeus', .68, .32, .3, 680)]),
         S('vandevelde', .25, .63, 1.6, 1.8, dark=.55, ov=[tag('KARA YELKEN', .5, .28, .3, -3, 64)]),
         S('aegeus', .72, .23, 1.8, 2.0, dark=.15),
         S('ortelius', .63, .58, 2.3, 2.5, ov=[tag('EGE DENİZİ', .5, .35, .4, -2, 64)]),
         S('lorrain', .55, .62, 1.3, 1.12)]),
("a6", [S('vase', .5, .5, 1.0, 1.1, ov=[stamp('EFSANE', .5, .5, .3, -6, 130)]),
        S('trireme', fit=True, z0=1.0, z1=1.08, ov=[stamp('GEMİ GERÇEKTEN SAKLANDI', .5, .5, .5, -3, 76)]),
        S('temeraire', .2, .5, 1.3, 1.45)]),
("a7", [S('plutarch', .45, .3, 1.2, 1.3, ov=[plate('PLUTARKHOS', 'Theseus’un Hayatı · MS 100 civarı')]),
        S('trireme', fit=True, z0=1.02, z1=1.1, ov=[count('KÜREK', 0, 30, .5, .2, .3, 2.2, '{}')]),
        S('vandevelde', .6, .55, 1.05, 1.2, ov=[tag('YÜZYILLARCA SAKLANDI', .5, .22, .5, -3)])]),
("a8", [S('plato', .5, .42, 1.1, 1.25, ov=[plate('PLATON', 'Sokrates’in öğrencisi')]),
        S('ortelius', .56, .65, 2.1, 2.1, ov=[dot(.475, .635, 'ATİNA', .2), dot(.635, .665, 'DELOS', .6), route([(.475, .635), (.55, .655), (.635, .665)], .8, 1.2)]),
        S('delos', .5, .55, 1.05, 1.2, ov=[tag('DELOS ADASI', .74, .3, .3, 3)]),
        S('lorrain', .5, .5, 1.0, 1.1, dark=.25, ov=[stamp('GEMİ DÖNENE KADAR İDAM YOK', .5, .5, .4, -4, 76)])]),
("a9", [S('socrates', .5, .5, 1.0, 1.1, ov=[plate('SOKRATES', 'idama mahkûm · MÖ 399')]),
        S('socrates', .57, .44, 2.0, 2.2, ov=[count('HAPİSTE', 1, 30, .82, .26, .3, 3.0, '{}. GÜN')]),
        S('socrates_bust', .4, .4, 1.2, 1.35, ov=[tag('KSENOFON’A GÖRE 30 GÜN', .7, .3, .4, 3)])]),
("a10", [S('lorrain', .5, .58, 1.35, 1.55, ov=[tag('GEMİ LİMANDA', .72, .24, .2, -3)]),
         S('socrates', .47, .5, 2.5, 2.8)]),
("a11", [S('socrates', .5, .5, 1.12, 1.0, ov=[stamp('BİR AY GECİKME', .5, .16, .4, -4, 100)]),
         S('temeraire', .3, .5, 1.0, 1.1)]),
("a12", [S('socrates_bust', .4, .4, 1.15, 1.25, dark=.35),
         S('ortelius', .56, .65, 2.1, 2.2, ov=[dot(.475, .635, 'ATİNA', .1), dot(.635, .665, 'DELOS', .3), route([(.475, .635), (.55, .655), (.635, .665)], .4, 1.2), tag('HER YIL', .5, .22, 1.0, -3)])]),
("c2", [CH('II', 'Tahta tahta', 'vandevelde', .3, .5)]),
("b1", [S('vandevelde', .25, .63, 1.4, 1.55, ov=[planks(0, 1)]),
        S('schevening', .3, .62, 1.7, 1.9, ov=[planks(1, 2)]),
        S('temeraire', .2, .45, 1.3, 1.42, ov=[planks(2, 3), tag('BİR DİREK', .5, .22, .5, -3)]),
        S('trireme', fit=True, z0=1.0, z1=1.06, ov=[planks(3, 4), tag('BİR KÜREK', .5, .2, .5, 3)]),
        S('vandevelde', .85, .63, 1.6, 1.8, ov=[planks(4, 6)])]),
("b2", [S('plutarch', .45, .3, 1.2, 1.3, ov=[quote('Çürüyen her parça yenisiyle değiştirildi.', 'Plutarkhos’a göre', .75, .32, .3, 560)]),
        S('athens', .52, .45, 1.2, 1.4, ov=[tag('FİLOZOFLAR TARTIŞIYOR', .5, .16, .3, -2)]),
        S('athens', .35, .62, 2.0, 2.2, ov=[stamp('AYNI GEMİ', .5, .45, .3, -5, 110)]),
        S('athens', .7, .62, 2.0, 2.2, ov=[stamp('DEĞİL', .5, .45, .3, 4, 130)])]),
("b3", [S('vandevelde', .3, .55, 1.2, 1.35, ov=[planks(0, 1, 0)]),
        S('vandevelde', .3, .63, 1.8, 2.0, ov=[planks(1, 1, 0), stamp('AYNI GEMİ', .5, .32, .5, -4, 100)]),
        S('lorrain', .5, .58, 1.6, 1.8, ov=[planks(1, 1)])]),
("b4", [S('schevening', .5, .55, 1.3, 1.42, ov=[planks(1, 10)]),
        S('vandevelde', .85, .63, 1.5, 1.7, ov=[planks(10, 15)])]),
("b5", [S('temeraire', .2, .5, 1.2, 1.32, ov=[planks(15, 15, 15), tag('SINIR NEREDE?', .5, .28, .4, -3, 64)]),
        S('temeraire', .32, .6, 2.0, 2.3, ov=[planks(15, 15, 15)])]),
("b6", [S('vandevelde', .25, .63, 2.0, 2.3, ov=[planks(15, 16, 15)]),
        S('vandevelde', .25, .63, 3.0, 3.4, ov=[planks(16, 16, 15), stamp('BİR ÇİVİ FARKIYLA MI?', .5, .32, .4, -4, 84)])]),
("b7", [S('schevening', .4, .5, 1.1, 1.25, ov=[planks(16, 22)]),
        S('vandevelde', .6, .50, 1.0, 1.1, ov=[planks(22, 28), tag('SINIR HEP KAYIYOR', .5, .24, .4, -2)])]),
("b8", [S('temeraire', .2, .5, 1.4, 1.6, ov=[planks(28, 30)]),
        S('temeraire', .2, .5, 1.6, 1.7, dark=.3, ov=[planks(30, 30), stamp('İLK GÜNDEN KALAN: 0', .5, .38, .3, -4, 90)])]),
("b9", [S('lorrain', .5, .45, 1.0, 1.1, ov=[tag('“BU, THESEUS’UN GEMİSİ”', .5, .24, .3, -2, 58)]),
        S('lorrain', .5, .58, 1.8, 2.0, ov=[stamp('HAKLILAR MI?', .5, .6, .3, -5, 100)])]),
("c3", [CH('III', 'İkinci gemi', 'schevening', .5, .5)]),
("h1", [S('vandevelde', .5, .50, 1.0, 1.1, ov=[quote('Parçalar değişti ama gemi hep oradaydı.', 'çoğumuzun ilk cevabı', .33, .32, .3, 640)]),
        S('temeraire', .25, .5, 1.15, 1.3, ov=[tag('HEP KULLANILDI', .7, .28, .4, 3)]),
        S('vandevelde', .25, .63, 1.5, 1.62, ov=[stamp('O HALDE AYNI GEMİ', .5, .62, .3, -4, 90)])]),
("h2", [S('hobbes', .55, .25, 1.2, 1.35, ov=[plate('THOMAS HOBBES', 'İngiliz filozof · 1588–1679')]),
        S('hobbes', .55, .25, 1.8, 2.0),
        S('hobbes', .55, .25, 1.1, 1.0, ov=[tag('2.000 YIL SONRA', .72, .62, .3, 3)])]),
("h3", [S('lorrain', .78, .86, 2.2, 2.4, ov=[tag('SÖKÜLEN ESKİ TAHTALAR', .5, .24, .3, -3)]),
        S('lorrain', .12, .6, 1.9, 2.0, ov=[tag('TEK TEK BİR DEPOYA', .55, .28, .3, 3)])]),
("h4", [S('lorrain', .85, .8, 2.5, 2.7),
        SP(dict(img='temeraire', fx=.22, fy=.5, z0=1.2, z1=1.3), dict(img='vandevelde', fx=.25, fy=.62, z0=1.3, z1=1.4), la='A', lb='B', ov=[stamp('LİMANDA İKİ GEMİ', .5, .2, .6, -3, 76)])]),
("h5", [SP(dict(img='temeraire', fx=.22, fy=.5, z0=1.3, z1=1.45), dict(img='vandevelde', fx=.25, fy=.62, z0=1.3, z1=1.4), la='A · YENİ TAHTALAR', lb='B · ESKİ TAHTALAR'),
        S('temeraire', .22, .5, 1.6, 1.8, ov=[tag('A · YÜZYILLARDIR ARA VERMEDEN', .5, .24, .3, -2, 50)]),
        S('vandevelde', .25, .63, 1.8, 2.0, ov=[tag('B · HEPSİ ORİJİNAL', .5, .24, .3, 2, 50)])]),
("h6", [SP(dict(img='temeraire', fx=.22, fy=.5, z0=1.45, z1=1.55), dict(img='vandevelde', fx=.25, fy=.62, z0=1.4, z1=1.5), la='A', lb='B', ov=[stamp('HANGİSİ?', .5, .5, .2, -5, 150)])], 3.2),
("h7", [S('hobbes', .55, .25, 1.3, 1.5),
        S('hobbes', .55, .25, 1.0, 1.05, dark=.5, ov=[quote('İkisi birden aynı gemi olamaz.', 'Hobbes, Beden Üzerine (1655), özetle', .5, .5, .3, 820)]),
        SP(dict(img='temeraire', fx=.22, fy=.5, z0=1.2, z1=1.3), dict(img='vandevelde', fx=.25, fy=.62, z0=1.2, z1=1.3), la='A', lb='B', ov=[stamp('AYNI ANDA İKİ YERDE?', .5, .5, .4, -4, 90)]),
        S('vandevelde', .5, .50, 1.0, 1.1)]),
("h8", [SP(dict(img='temeraire', fx=.22, fy=.5, z0=1.3, z1=1.2), dict(img='vandevelde', fx=.25, fy=.62, z0=1.3, z1=1.2), la='A', lb='B', ov=[stamp('SAÇMA', .5, .5, .3, -6, 130)]),
        S('temeraire', .22, .5, 1.5, 1.6, ov=[tag('A İÇİN İYİ BİR SEBEP', .5, .26, .3, -2)]),
        S('vandevelde', .25, .63, 1.5, 1.6, ov=[tag('B İÇİN DE', .5, .26, .3, 3)])]),
("c4", [CH('IV', 'Dört cevap', 'athens', .5, .45)]),
("d1", [S('athens', .5, .5, 1.0, 1.08, dark=.45, ov=[title('4 CEVAP', None, 170)])]),
("d2", [S('vandevelde', .25, .63, 1.8, 2.0, ov=[num('1', 'MALZEME')]),
        S('vandevelde', .25, .62, 3.2, 3.5, ov=[num('1', 'MALZEME'), tag('GEMİ = TAHTALARI', .5, .4, .3, -3, 64)]),
        S('lorrain', .12, .62, 1.9, 2.0, ov=[num('1', 'MALZEME'), stamp('DEPODAKİ GEMİ GERÇEK', .5, .55, .3, -4, 84)])]),
("d3", [S('aristotle', .5, .3, 1.15, 1.28, ov=[num('2', 'BİÇİM'), plate('ARİSTOTELES', 'MÖ 384–322')]),
        S('aristotle', .5, .3, 1.6, 1.8, ov=[num('2', 'BİÇİM')]),
        S('athens', .53, .42, 2.5, 2.8, ov=[num('2', 'BİÇİM'), quote('Bir şeyi o şey yapan biçimidir.', 'Aristoteles’in fikri, özetle', .66, .62, .3, 640)])]),
("d4", [S('heraclitus', .62, .26, 1.2, 1.35, ov=[num('3', 'SÜREKLİLİK'), plate('HERAKLEİTOS', 'MÖ 500 civarı')]),
        S('ruisdael', .5, .85, 1.3, 1.5, fx1=.6, ov=[num('3', 'SÜREKLİLİK')]),
        S('ruisdael', .5, .6, 1.0, 1.1, ov=[num('3', 'SÜREKLİLİK'), quote('Aynı nehirde iki kez yıkanamazsın.', 'Herakleitos', .5, .5, .3, 760)]),
        S('heraclitus', .62, .26, 1.5, 1.7, ov=[num('3', 'SÜREKLİLİK')]),
        S('ruisdael', .7, .82, 2.0, 2.2, ov=[num('3', 'SÜREKLİLİK'), tag('AYNI AD, YENİ SU', .5, .3, .3, -3, 64)])]),
("d4b", [S('ruisdael', .3, .3, 1.2, 1.3, dark=.55, ov=[title('ISE TAPINAĞI', 'Japonya', 150)]),
         S('ruisdael', .3, .35, 1.5, 1.65, ov=[tag('HER 20 YILDA BİR', .5, .3, .3, -3, 64), tag('YANINA AYNISI YAPILIR', .5, .46, .9, 2, 54)]),
         S('ruisdael', .7, .3, 1.5, 1.7, dark=.35, ov=[count('BU DÜZEN', 0, 1300, .5, .45, .3, 2.6, '{:,} YIL')]),
         S('ruisdael', .5, .5, 1.1, 1.2, dark=.4, ov=[count('JAPONLARA GÖRE', 0, 1300, .3, .45, .2, 2.0, '{:,} YAŞINDA'), count('AHŞABA GÖRE', 0, 20, .72, .45, 1.2, 1.2, 'EN FAZLA {}')]),
         S('ruisdael', .3, .4, 2.0, 2.2, ov=[stamp('HANGİSİ DOĞRU?', .5, .5, .4, -4, 96)]),
         S('ruisdael', .6, .7, 1.3, 1.45)]),
("d5", [S('athens', .5, .4, 1.6, 1.8, ov=[num('4', 'KELİME')]),
        S('athens', .3, .72, 1.6, 1.8, ov=[num('4', 'KELİME'), stamp('SIR YOK', .5, .5, .3, -5, 120)]),
        S('athens', .5, .5, 1.0, 1.05, dark=.55, ov=[num('4', 'KELİME'), title('“AYNI”', 'Bu kelimenin sınırını biz çiziyoruz', 170)]),
        S('vandevelde', .5, .50, 1.1, 1.2, ov=[num('4', 'KELİME'), tag('GEMİ DEĞİŞMEDİ, KELİME DEĞİŞTİ', .5, .25, .3, -2, 50)])]),
("d6", [G4([('vandevelde', .25, .62, '1 · MALZEME'), ('aristotle', .5, .3, '2 · BİÇİM'), ('heraclitus', .62, .26, '3 · SÜREKLİLİK'), ('athens', .5, .4, '4 · KELİME')]),
        S('temeraire', .5, .5, 1.0, 1.08, ov=[tag('HİÇBİRİ TAM TATMİN ETMİYOR', .5, .26, .3, -2, 54)])]),
("c5", [CH('V', 'Sen', Y, .5, .52)]),
("e1", [S(Y, .5, .5, 1.0, 1.15, ov=[tag('ON YIL ÖNCEKİ FOTOĞRAF', .72, .22, .3, 3, 50)]),
        S(Y, .5, .56, 1.5, 1.7)]),
("e2", [S('hooke', .5, .4, 1.0, 1.15, ov=[quote('Bütün hücreler yedi yılda bir yenilenir.', 'sık duyulan bilgi', .5, .45, .3, 760)]),
        S('hooke', .5, .4, 1.6, 1.8, ov=[stamp('TAM OLARAK DEĞİL', .5, .5, .3, -5, 110)])]),
("e3", [S('vesalius', fit=True, z0=1.0, z1=1.05, ov=[tag('DERİ · BİRKAÇ HAFTA', .74, .34, .3, 3, 50)]),
        S('hooke', .3, .36, 2.0, 2.25, ov=[tag('KIRMIZI KAN HÜCRESİ · YAKLAŞIK 4 AY', .5, .24, .3, -2, 48)]),
        S(O, .42, .27, 1.8, 2.0, ov=[tag('BEYİN KABUĞUNDAKİ SİNİR HÜCRELERİ · ÖMÜR BOYU', .5, .76, .3, -2, 44)]),
        S(O, .385, .27, 2.8, 3.1, ov=[tag('GÖZ MERCEĞİNİN ORTASI · ÖMÜR BOYU', .5, .76, .3, 2, 48)])]),
("e3b", [S('hooke', .5, .45, 1.2, 1.4, ov=[tag('VİDEO BAŞLAYALI', .5, .26, .2, -3, 54), tag('MİLYONLARCA HÜCRE YENİLENDİ', .5, .42, .9, 2, 54)]),
         S('hooke', .7, .5, 2.2, 2.5)]),
("e4", [SP(dict(img='vandevelde', fx=.25, fy=.62, z0=1.3, z1=1.4), dict(img=O, fx=.42, fy=.27, z0=1.5, z1=1.6), la='GEMİ', lb='SEN', ov=[stamp('YARI YARIYA YENİ', .5, .5, .6, -4, 96)]),
        S(O, .42, .27, 1.3, 1.45, ov=[tag('KİMİ TAHTA HİÇ DEĞİŞMEDİ', .5, .66, .3, -2, 50), tag('KİMİ HER AY DEĞİŞİYOR', .5, .8, .9, 2, 50)])]),
("e5", [S('locke', .4, .35, 1.2, 1.35, ov=[plate('JOHN LOCKE', 'İngiliz filozof · 1632–1704')]),
        S('locke', .4, .32, 2.0, 2.3),
        S('locke', .4, .35, 1.0, 1.05, dark=.5, ov=[quote('Seni sen yapan bedenin değil, hafızan.', 'Locke’un fikri, özetle', .5, .5, .3, 820)]),
        S(Y, .5, .55, 1.3, 1.45, ov=[tag('DÜNÜ HATIRLIYORSAN, DÜNKÜ KİŞİ SENSİN', .5, .78, .3, -2, 46)])]),
("e6", [S(Y, .5, .53, 1.3, 1.45, ov=[tag('BEŞİNCİ YAŞ GÜNÜN', .72, .24, .3, 3)]),
        S(Y, .5, .56, 1.7, 1.9, ov=[stamp('HATIRLAMIYORSUN', .5, .62, .3, -4, 96)])]),
("e7", [S('temeraire', .3, .5, 1.0, 1.1, dark=.35, ov=[title('Gemi bitti.', 'Soru bitmedi.', 130)])], 3.8),
("f1", [S('lorrain', .5, .5, 1.0, 1.12),
        S('vandevelde', .4, .50, 1.05, 1.15),
        S('temeraire', .2, .5, 1.2, 1.35, dark=.3, ov=[quote('Bir şeyi aynı tutan, ona bakmaya devam etmektir.', None, .5, .5, .4, 820)])]),
("f2", [S('temeraire', .75, .55, 1.3, 1.5),
        S('temeraire', .5, .5, 1.0, 1.05, dark=.3, ov=[tag('ADI HÂLÂ BURADA', .5, .3, .5, -2, 64)])]),
("f3", [S(O, .42, .27, 1.3, 1.4, dark=.6, ov=[title('Hangi parçan değişirse artık sen olmazsın?', 'Yorumlara yaz.', 96)])], 7.5),
]

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script_tr import SHOTS
TXT = {sid: txt for sid, ch, txt in SHOTS}
WPS = 1.9

def build():
    tl = []; caps = []; t = 0.0
    for item in L:
        sid, shots = item[0], item[1]
        txt = TXT.get(sid, '')
        if sid.startswith('c'):
            D = 2.4
        else:
            D = len(txt.split()) / WPS + 0.5
            if len(item) > 2: D = max(D, item[2])
        tw = sum(s.get('w', 1) for s in shots)
        t0 = t
        for s in shots:
            d = D * s.get('w', 1) / tw
            s2 = dict(s); s2['start'] = t; s2['dur'] = d; s2['sid'] = sid
            tl.append(s2); t += d
        if txt:
            # cümlelere böl, uzunları ~13 kelimelik parçalara
            sents = [x.strip() for x in re.split(r'(?<=[.?!])\s+', txt) if x.strip()]
            chunks = []
            for se in sents:
                ws = se.split()
                if len(ws) <= 15: chunks.append(se)
                else:
                    n = math.ceil(len(ws) / 13); k = math.ceil(len(ws) / n)
                    for i in range(0, len(ws), k): chunks.append(' '.join(ws[i:i + k]))
            tot = sum(len(c.split()) for c in chunks); u = t0 + 0.15
            span = D - 0.3
            for c in chunks:
                dd = span * len(c.split()) / tot
                caps.append((u, u + dd - 0.05, c)); u += dd
    return tl, caps, t

TL, CAPS, TOTAL = build()

# ---------- çizim ----------
def place(fr, im, x, y):
    fr.paste(im, (round(x - im.width / 2), round(y - im.height / 2)), im)

def ipt(sh, box, geo, px, py):
    """tablo noktasını ekrana çevir"""
    if box is not None:
        return to_screen(box, px, py, sh['img'])
    if geo is not None:
        x, y, w2, h2 = geo; return (x + px * w2, y + py * h2)
    return (px * W, py * H)

def render_split(sh, t):
    u = t / sh['dur']; fr = Image.new('RGB', (W, H))
    for i, p in enumerate(sh['split']):
        z = p['z0'] + (p['z1'] - p['z0']) * ease(u)
        half = cover(p['img'], p['fx'], p['fy'], z, W // 2, H)
        fr.paste(half, (i * W // 2, 0))
    d = ImageDraw.Draw(fr); d.rectangle((W // 2 - 4, 0, W // 2 + 4, H), fill=GOLD)
    return fr

def render_grid(sh, t):
    u = t / sh['dur']; fr = Image.new('RGB', (W, H)); z = 1.25 + 0.1 * ease(u)
    for i, (k, fx, fy, lab) in enumerate(sh['grid']):
        q = cover(k, fx, fy, z, W // 2, H // 2)
        fr.paste(q, ((i % 2) * W // 2, (i // 2) * H // 2))
    d = ImageDraw.Draw(fr)
    d.rectangle((W // 2 - 3, 0, W // 2 + 3, H), fill=GOLD); d.rectangle((0, H // 2 - 3, W, H // 2 + 3), fill=GOLD)
    for i, (k, fx, fy, lab) in enumerate(sh['grid']):
        im = cached(('tag', lab, 50), lambda: paper_tag(lab, 50))
        paste_pop(fr, im, (i % 2) * W // 2 + W // 4, (i // 2) * H // 2 + 90, t, 0.2 + i * 0.35, rot=(-2 if i % 2 else 2))
    return fr

def draw_overlays(fr, sh, t, box, geo):
    for o in sh['ov']:
        k = o[0]
        if k == 'tag':
            _, tx, x, y, t0, rot, size = o
            im = cached(('tag', tx, size), lambda: paper_tag(tx, size))
            paste_pop(fr, im, x * W, y * H, t, t0, rot)
        elif k == 'stamp':
            _, tx, x, y, t0, rot, size = o
            im = cached(('stamp', tx, size), lambda: stamp_img(tx, size))
            paste_pop(fr, im, x * W, y * H, t, t0, rot, kind='slam')
        elif k == 'plate':
            _, n, s_, t0 = o
            im = cached(('plate', n, s_), lambda: name_plate(n, s_))
            dt = t - t0
            if dt >= 0:
                x = -im.width + (90 + im.width) * eout(dt / 0.35)
                fr.paste(im, (round(x), 90), im)
        elif k == 'quote':
            _, tx, who, x, y, t0, width = o
            im = cached(('q', tx, who, width), lambda: lines_card([tx], width, 50, CARI, who))
            paste_pop(fr, im, x * W, y * H, t, t0, -1.5)
        elif k == 'circle':
            _, px, py, rx, ry, t0 = o
            cx, cy = ipt(sh, box, geo, px, py); draw_circle(fr, cx, cy, rx, ry, t, t0)
        elif k == 'route':
            _, pts, t0, dur = o
            draw_route(fr, [ipt(sh, box, geo, a, b) for a, b in pts], t, t0, dur)
        elif k == 'string':
            _, p1, p2, t0 = o
            draw_string(fr, ipt(sh, box, geo, *p1), ipt(sh, box, geo, *p2), t, t0, dur=0.9)
        elif k == 'dot':
            _, px, py, lab, t0 = o
            if t >= t0:
                cx, cy = ipt(sh, box, geo, px, py); d = ImageDraw.Draw(fr)
                d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=GOLD, outline=INK, width=4)
                im = cached(('tag', lab, 46), lambda: paper_tag(lab, 46))
                paste_pop(fr, im, cx, cy - 70, t, t0, 0)
        elif k == 'planks':
            _, k0, k1, hi = o
            kk = k0 + (k1 - k0) * ease(min(1, t / max(0.1, sh['dur'] * 0.8)))
            kk = int(round(kk))
            im = cached(('pl', kk, hi), lambda: plank_bar(kk, 30, hi).convert('RGBA'))
            fr.paste(im, (round(W / 2 - im.width / 2), H - 330), im)
        elif k == 'count':
            _, lab, v0, v1, x, y, t0, dur, fmt = o
            if t >= t0:
                v = int(round(v0 + (v1 - v0) * eout((t - t0) / dur)))
                txt = fmt.format(v).replace(',', '.')
                im = cached(('c', lab, txt), lambda: count_img(lab, txt))
                paste_pop(fr, im, x * W, y * H, t, t0, 0)
        elif k == 'title':
            _, big, sub, size = o
            im = cached(('ti', big, sub, size), lambda: title_img(big, sub, size))
            a = ease(min(1, t / 0.4)); im2 = im
            if a < 1:
                im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a)))
            fr.paste(im2, (0, round(H * 0.45 - im.height / 2 + (1 - a) * 30)), im2)
        elif k == 'chapter':
            _, roman, ttl = o
            im = cached(('ch', roman, ttl), lambda: title_img(roman, ttl, 220))
            a = ease(min(1, t / 0.4)); im2 = im
            if a < 1:
                im2 = im.copy(); im2.putalpha(im.split()[3].point(lambda v: int(v * a)))
            fr.paste(im2, (0, round(H * 0.47 - im.height / 2)), im2)
        elif k == 'num':
            _, n, tx = o
            im = cached(('num', n, tx), lambda: num_img(n, tx))
            fr.paste(im, (round(W / 2 - im.width / 2), 60), im)

_NOIR = {}
def render_noir(sh, t):
    import importlib.util
    m = sh['modul']
    if m not in _NOIR:
        spec = importlib.util.spec_from_file_location('sahneler_' + str(len(_NOIR)), m)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); _NOIR[m] = mod
    return Image.fromarray(_NOIR[m].SAHNE[sh['noir']][0](t, sh['dur']))

def render_klip(sh, t):
    n = len([f for f in os.listdir(sh['klip']) if f.endswith('.jpg')])
    i = min(n, max(1, int(round((sh.get('ofs', 0) + t) * FPS)) + 1))
    im = Image.open(os.path.join(sh['klip'], f'{i:05d}.jpg')).convert('RGB')
    sc = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))

def frame_at(T):
    # hangi çekim
    i = 0
    lo, hi_ = 0, len(TL) - 1
    while lo < hi_:
        m = (lo + hi_ + 1) // 2
        if TL[m]['start'] <= T: lo = m
        else: hi_ = m - 1
    sh = TL[lo]; t = T - sh['start']
    box = geo = None
    if 'split' in sh: fr = render_split(sh, t)
    elif 'grid' in sh: fr = render_grid(sh, t)
    elif 'klip' in sh: fr = render_klip(sh, t)
    elif 'noir' in sh: fr = render_noir(sh, t)
    else: fr, box, geo = render_image(sh, t)
    draw_overlays(fr, sh, t, box, geo)
    # kredi
    keys = [sh['img']] if 'img' in sh else ([p['img'] for p in sh['split']] if 'split' in sh else ([g[0] for g in sh['grid']] if 'grid' in sh else []))
    if keys and not sh.get('chapter'):
        ctext = '  |  '.join(dict.fromkeys(CRED[k] for k in keys)) if len(keys) <= 2 else 'Tablolar: kamu malı (Wikimedia Commons)'
        im = cached(('cr', ctext), lambda: credit_img(ctext))
        fr.paste(im, (W - im.width - 24, 22), im)
    if 'split' in sh and (sh.get('la') or sh.get('lb')):
        for j, lab in enumerate((sh.get('la'), sh.get('lb'))):
            if lab:
                im = cached(('tag', lab, 56), lambda: paper_tag(lab, 56))
                paste_pop(fr, im, W / 4 + j * W / 2, H * 0.36 if len(lab) > 3 else H * 0.36, t, 0.15 + j * 0.25, (-2 if j == 0 else 2))
    # altyazı (seslendirme yerine geçici)
    for a, b, c in CAPS:
        if a <= T < b:
            im = cached(('cap', c), lambda: cap_img(c))
            fr.paste(im, (round(W / 2 - im.width / 2), H - 70 - im.height), im)
            break
    fr = finish(fr, T)
    # bölüm kartı geçişi
    if sh.get('chapter'):
        a = min(1, t / 0.3, (sh['dur'] - t) / 0.3)
        if a < 1: fr = Image.blend(Image.new('RGB', (W, H)), fr, max(0, a))
    return fr

def render(a_s, b_s, out, fps=FPS, scale=1.0):
    ow, oh = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    f0 = int(round(a_s * fps)); f1 = int(round(b_s * fps))
    for f in range(f0, f1):
        fr = frame_at(f / fps)
        if scale != 1.0: fr = fr.resize((ow, oh), Image.BILINEAR)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        print(len(TL), 'çekim', round(TOTAL, 1), 'sn', round(TOTAL / 60, 2), 'dk')
        ds = [s['dur'] for s in TL]; print('ort', round(sum(ds) / len(ds), 2), 'min', round(min(ds), 2), 'max', round(max(ds), 2))
        for s in TL:
            if s['dur'] > 4.6: print('uzun', s['sid'], round(s['dur'], 2))
    elif cmd == 'sheet':
        # her çekimin ortasından kare, 4x4 kontak
        idx = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else list(range(len(TL)))
        out = sys.argv[3] if len(sys.argv) > 3 else 'sheet.jpg'
        tw, th = 480, 270; cols = 4
        rows = math.ceil(len(idx) / cols)
        sh_ = Image.new('RGB', (tw * cols, th * rows))
        for j, i in enumerate(idx):
            s = TL[i]; fr = frame_at(s['start'] + s['dur'] * 0.75).resize((tw, th), Image.BILINEAR)
            ImageDraw.Draw(fr).text((6, 4), f"{i} {s['sid']}", font=F(FIR, 20), fill=(255, 255, 0))
            sh_.paste(fr, ((j % cols) * tw, (j // cols) * th))
        sh_.save(out, quality=72)
    elif cmd == 'render':
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], scale=float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
