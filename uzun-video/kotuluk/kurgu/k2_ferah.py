# Kayıt 2 · Sadizm, "ferah" tarzda sahne kareleri (animasyonsuz önizleme).
# Kullanım: python3 k2_ferah.py [b1 ...] -> k2-ferah/*.png + hepsi.jpg
import os, sys
from PIL import Image, ImageDraw
from ferah import *

G2 = os.path.join(B, 'gorsel', 'k2'); OUT = os.path.join(B, 'k2-ferah'); os.makedirs(OUT, exist_ok=True)
def I(n): return Image.open(os.path.join(G2, n))

# 1. Kurt: tek başlık kartı
def b1():
    img = bg(I('kurt.jpg'), blur=22, dark=0.5, focus=(0, 300, 1440, 1400)); vig(img)
    text(img, (960, 400), 'Bir kurt, kuzuyu parçalarken ne yaptığını bilir.', 34, SOFT)
    text(img, (960, 520), 'KURT AÇTIR', 130, WHITE, 'Light', 'mm', 14, caps=True)
    divider(img, 960, 615, 260)
    text(img, (960, 680), 'o kadar.', 36, SOFT, 'Light')
    credit(img, 'CANIS LUPUS · WIKIMEDIA COMMONS')
    return img

# 2. Acıyı amaç edinen biri: kaydırıcı (araç -> amaç)
def b2():
    img = bg(I('vlad_1499_gravur.jpg'), blur=40, dark=0.7, sat=0.2); vig(img)
    text(img, (960, 330), 'Bizi asıl ürperten,', 34, SOFT)
    hair(img, 660, 540, 1260, 120)
    for x in range(660, 1261, 60): vhair(img, x, 534, 546, 90)
    diamond(img, 1260, 540, 9, RED, True, 255)
    text(img, (660, 590), 'ARAÇ', 20, FAINT, 'Regular', 'mm', 6)
    text(img, (1260, 590), 'AMAÇ', 20, RED, 'Regular', 'mm', 6)
    text(img, (960, 740), 'ACIYI AMAÇ EDİNEN BİRİ', 72, WHITE, 'Light', 'mm', 10)
    return img

# 3. Vlad: panel + keskin portre
def b3():
    v = I('vlad_ambras.jpg')
    img = bg(v, blur=36, dark=0.55); vig(img)
    panel(img, (240, 150, 1680, 930))
    text(img, (300, 205), 'EFLAK', 20, SOFT, 'Regular', 'lm', 4)
    text(img, (960, 205), 'HÜKÜMDARLAR', 20, FAINT, 'Regular', 'mm', 4)
    text(img, (1620, 205), '1431 – 1476', 20, FAINT, 'Regular', 'rm', 4)
    hair(img, 240, 240, 1680, 50)
    inset(img, v, (1040, 290, 1580, 880))
    divider(img, 640, 380, 300, 'KAZIKLI VOYVODA', 30)
    text(img, (640, 470), 'Üçüncü Vlad', 54, WHITE)
    text(img, (640, 560), 'Düşmanlarını kazığa oturttuğu için', 28, SOFT)
    text(img, (640, 602), 'bu adla anılıyor.', 28, SOFT)
    hair(img, 400, 680, 880, 60)
    diamond(img, 440, 740, 5, RED, True); text(img, (465, 740), 'Ambras Şatosu portresi, 16. yüzyıl', 22, FAINT, 'Regular', 'lm')
    return img

# 4. 1462
def b4():
    img = bg(I('aman_elciler.jpg'), blur=26, dark=0.55); vig(img)
    text(img, (960, 360), 'RİVAYETE GÖRE', 22, SOFT, 'Regular', 'mm', 8)
    text(img, (960, 500), '1462', 190, WHITE, 'ExtraLight', 'mm', 20)
    divider(img, 960, 625, 300)
    text(img, (960, 700), 'Fatih Sultan Mehmet\'in ordusu Eflak\'a girdiğinde,', 32, SOFT)
    text(img, (960, 752), 'karşısında kazıklardan bir orman buldu.', 32, WHITE)
    credit(img, 'THEODOR AMAN · KAZIKLI VOYVODA VE TÜRK ELÇİLERİ · 19. YÜZYIL')
    return img

# 5. 1499 broşürü
def b5():
    p = I('vlad_1499_sayfa.jpg')
    img = bg(I('vlad_1499_gravur.jpg'), blur=30, dark=0.62, sat=0.3); vig(img)
    panel(img, (240, 150, 1680, 930))
    text(img, (300, 205), 'BROŞÜRLER', 20, SOFT, 'Regular', 'lm', 4)
    text(img, (1620, 205), 'NÜRNBERG · 1499', 20, FAINT, 'Regular', 'rm', 4)
    hair(img, 240, 240, 1680, 50)
    inset(img, p, (300, 290, 300 + 445, 290 + 590), sat=1, dark=0.0)
    divider(img, 1240, 400, 330, 'DÖNEMİN ALMAN BROŞÜRLERİ', 26)
    text(img, (1240, 500), 'Onu kazıkların arasında', 44, WHITE)
    text(img, (1240, 560), 'yemek yerken çizdi.', 44, WHITE)
    hair(img, 960, 660, 1520, 60)
    diamond(img, 1000, 720, 5, RED, True); text(img, (1025, 720), 'Markus Ayrer baskısı, kamu malı', 22, FAINT, 'Regular', 'lm')
    return img

# 6. Propaganda
def b6():
    img = bg(I('vlad_bamberg1491.jpg'), blur=36, dark=0.62, sat=0.3); vig(img)
    for n, box in [('vlad_bamberg1491.jpg', (560, 150, 900, 690)), ('vlad_rosenwald.jpg', (1020, 150, 1360, 690))]:
        inset(img, I(n), box, sat=0.8, dark=0.15)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle([700, 752, 1220, 818], outline=RED + (230,), width=2)
    img.alpha_composite(lay)
    text(img, (960, 786), 'PROPAGANDA', 40, RED, 'Regular', 'mm', 14)
    text(img, (960, 880), 'Bu hikâyelerin bir kısmı,', 30, SOFT)
    text(img, (960, 930), 'düşmanlarının propagandasıydı.', 38, WHITE)
    credit(img, 'BAMBERG 1491 · DRACOLE WAJDA, 1500 CİVARI · KAMU MALI')
    return img

# 7. Efsane neden tuttu?
def b7():
    img = bg(I('vlad_1499_gravur.jpg'), blur=14, dark=0.72, sat=0.0); vig(img)
    text(img, (960, 460), 'Ama efsane', 40, SOFT)
    text(img, (960, 560), 'NEDEN BU KADAR TUTTU?', 84, WHITE, 'Light', 'mm', 10)
    divider(img, 960, 660, 220)
    return img

# 8. Klip (gerçek klip: klip/H_alfred.mp4)
def b8():
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    text(img, (960, 520), 'KLİP · KARA ŞÖVALYE (2008)', 24, FAINT, 'Regular', 'mm', 6)
    return img

# 9. Para / güç / kaos: menü listesi
def b9():
    img = bg(I('vlad_1499_gravur.jpg'), blur=50, dark=0.78, sat=0.0); vig(img)
    for s, y in [('PARA', 380), ('GÜÇ', 500)]:
        text(img, (960, y), s, 54, FAINT, 'Light', 'mm', 14, 160)
        hair(img, 960 - tw(s, 54, 'Light', 14) / 2 - 20, y + 2, 960 + tw(s, 54, 'Light', 14) / 2 + 20, 160, FAINT)
        text(img, (960, y + 50), 'istemiyor', 20, FAINT, 'Regular', 'mm', 4, 150)
    hair(img, 760, 600, 1160, 60)
    text(img, (960, 690), 'KAOS', 96, WHITE, 'Light', 'mm', 18)
    diamond(img, 960 - tw('KAOS', 96, 'Light', 18) / 2 - 40, 690, 7, RED, True)
    text(img, (960, 770), 'yalnızca', 26, SOFT)
    return img

# 10. Sadizm tanımı
def b10():
    img = bg(I('vlad_ambras.jpg'), blur=60, dark=0.75, sat=0.3); vig(img)
    text(img, (960, 420), 'SADİZM', 150, WHITE, 'ExtraLight', 'mm', 24)
    divider(img, 960, 540, 300)
    text(img, (960, 620), 'Başkasının acısını', 38, SOFT)
    text(img, (960, 680), 'bile bile ve keyifle istemek.', 38, WHITE)
    return img

# 11. 2013 deneyi: dört seçenek
def b11():
    img = bg(I('kurt.jpg'), blur=60, dark=0.78, sat=0.1); vig(img)
    panel(img, (240, 150, 1680, 930), 110)
    text(img, (300, 205), 'LABORATUVAR', 20, SOFT, 'Regular', 'lm', 4)
    text(img, (1620, 205), 'KANADA · 2013', 20, FAINT, 'Regular', 'rm', 4)
    hair(img, 240, 240, 1680, 50)
    vhair(img, 860, 290, 880, 60)
    opts = ['Buzlu suya el sokmak', 'Tuvalet temizlemek', 'İlaçlayıcıya yardım etmek', 'Böcekleri öğütmek']
    for i, s in enumerate(opts):
        y = 420 + i * 90; on = i == 3
        text(img, (800, y), s, 30 if on else 28, WHITE if on else FAINT, 'Regular' if on else 'Light', 'rm', 0, 255 if on else 190)
        if on: diamond(img, 830, y, 6, RED, True)
    text(img, (300, 330), 'DÖRT İŞ', 20, FAINT, 'Regular', 'lm', 4)
    divider(img, 1270, 400, 330, 'SONUÇ', 26)
    text(img, (1270, 500), 'Yaklaşık dörtte biri', 46, WHITE)
    text(img, (1270, 560), 'böcekleri öğütmeyi seçti.', 46, WHITE)
    hair(img, 1000, 650, 1540, 60)
    text(img, (1270, 710), 'Böcekler aslında zarar görmedi.', 24, FAINT, 'Regular')
    text(img, (1270, 748), 'Gönüllüler bunu bilmiyordu.', 24, FAINT, 'Regular')
    credit(img, 'BUCKELS, JONES, PAULHUS · PSYCHOLOGICAL SCIENCE · 2013')
    return img

# 12. Gündelik sadizm
def b12():
    img = bg(I('aman_elciler.jpg'), blur=45, dark=0.68, sat=0.25); vig(img)
    text(img, (960, 380), 'ARAŞTIRMACILAR BUNA', 22, SOFT, 'Regular', 'mm', 8)
    text(img, (960, 500), 'GÜNDELİK SADİZM', 110, WHITE, 'Light', 'mm', 14)
    text(img, (960, 595), 'dedi.', 32, SOFT)
    divider(img, 960, 660, 300)
    text(img, (960, 735), 'Seri katillerde değil, sıradan insanlarda.', 34, WHITE)
    return img

ALL = ['b%d' % i for i in range(1, 13)]
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL:
        globals()[n]().convert('RGB').save(os.path.join(OUT, n + '.png')); print(n)
    ims = [Image.open(os.path.join(OUT, n + '.png')).resize((640, 360)) for n in ALL]
    sh = Image.new('RGB', (640 * 3 + 40, 4 * 370 + 10), (30, 30, 30))
    for i, im in enumerate(ims): sh.paste(im, (10 + (i % 3) * 650, 10 + (i // 3) * 370))
    sh.save(os.path.join(OUT, 'hepsi.jpg'), quality=88)
