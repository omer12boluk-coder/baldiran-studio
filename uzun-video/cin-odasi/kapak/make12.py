# Çin Odası kapakları, 12. tur (13 Ara gece): Ömer P2'yi de beğenmedi, "illa tablo değil başka bir şey" dedi.
# Hepsi kodla çizilir, kredi yok, marka logosu yok. Yazılar aralıklı Cardo (Shorts rozetindeki harfler).
# Q1 Çince "你懂吗？" + "ANLIYOR MU?", Q2 gece 02:00 telefon sohbeti + "GERÇEKTEN Mİ?", Q3 eski terminal (ELIZA) "SENİ ANLIYOR MU?".
import sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts') + '/'
CJK = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
W, H = 1280, 720
GOLD = (222, 178, 92); CREAM = (239, 230, 212)
F = lambda s, n='Cardo-Regular.ttf': ImageFont.truetype(n if n.startswith('/') else FD + n, s)
random.seed(7)

def aralikli(d, xy, txt, size, fill, track, anchor='l', font='Cardo-Regular.ttf'):
    f = F(size, font); w = sum(f.getlength(c) for c in txt) + track * (len(txt) - 1)
    x = xy[0] - (w / 2 if anchor == 'm' else (w if anchor == 'r' else 0))
    for c in txt: d.text((x, xy[1]), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c) + track
    return w
def vinyet(im, guc=200):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((-W * .25, -H * .35, W * 1.25, H * 1.35), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(160)); siyah = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    return Image.composite(im, Image.alpha_composite(im, Image.new('RGBA', (W, H), (0, 0, 0, guc))), m)
def parilti(im, ciz, r=18, a=1.0):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ciz(ImageDraw.Draw(lay))
    g = lay.filter(ImageFilter.GaussianBlur(r))
    if a != 1.0: g.putalpha(g.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(g); im.alpha_composite(lay); return im
def kaydet(im, ad): im.convert('RGB').save(f'{OUT}/{ad}.jpg', quality=93); return im.convert('RGB')

# Q1: Çince soru
im = Image.new('RGBA', (W, H), (10, 10, 14, 255)); d = ImageDraw.Draw(im); fk = F(30, CJK)
havuz = '的一是不了人我在有他这中大来上国个到说们为子和你地出道也时年得就那要下以生会自着去之过家学对可她里后小么心多天而能好都然没日于起还发成事只作当想看文无开手十用主行方又如前所本见经头面公同三已老从动两长知民样现分将外但身些与高意进把法此实回二理美点月明其种声全工己话儿者向情部正名定女问力机给等几很业最间新什打便位因重被走电四第门相次东政海口使教西再平真听世气信北少关并内加化由却代军产入先山五太水万市眼体别处总才场师书比住员九笑性通目华报立马命张活难神数件安表原车白应路期叫死常提感金何更反合放做系计或司利受光王果亲界及今京务制解各任至清物台象记边共风战干接它许八特觉望直服毛林题建南度统色字请交爱让认算论百吃义科怎元社术结六功指思非流每青管夫连远资队跟带花快条院变联言权往展该领传近留红治决周保达办运武半候七必城父强步完革深区即求品士转量空甚众技轻程告江语英基派满式李息写呢识极令黄德收脸钱党倒未持音'
for _ in range(160):
    x, y = random.randint(0, W), random.randint(0, H)
    if (abs(x - W / 2) < 520 and 90 < y < 650) or (x < 360 and y < 120): continue
    d.text((x, y), random.choice(havuz), font=fk, fill=(150, 140, 120, random.randint(10, 26)), anchor='mm')
im = vinyet(im, 160)
fz = F(250, CJK)
im = parilti(im, lambda dd: dd.text((W / 2, 330), '你懂吗？', font=fz, fill=CREAM + (255,), anchor='mm'), 22, .55)
d = ImageDraw.Draw(im)
d.line((W / 2 - 60, 520, W / 2 + 60, 520), fill=GOLD + (220,), width=2)
aralikli(d, (W / 2, 600), 'ANLIYOR MU?', 66, CREAM + (255,), 8, 'm')
aralikli(d, (48, 74), 'YAPAY ZEKÂ', 32, GOLD + (235,), 7)
Q1 = kaydet(im, 'Q1')

# Q2: gece 02:00 sohbet
im = Image.new('RGBA', (W, H), (8, 9, 14, 255))
px, py, pw, ph = 120, 40, 380, 760   # telefon alttan taşar
tel = Image.new('RGBA', (W, H), (0, 0, 0, 0)); t = ImageDraw.Draw(tel)
t.rounded_rectangle((px, py, px + pw, py + ph), radius=54, fill=(22, 22, 26, 255), outline=(70, 70, 78, 255), width=3)
t.rounded_rectangle((px + 12, py + 12, px + pw - 12, py + ph), radius=44, fill=(14, 14, 17, 255))
fs = F(22, 'FiraSans-SemiBold.ttf'); fb = F(30, 'FiraSans-Regular.ttf'); fbb = F(25, 'FiraSans-SemiBold.ttf')
t.text((px + 48, py + 52), '02:00', font=fs, fill=(235, 235, 240), anchor='ls')
t.rounded_rectangle((px + pw / 2 - 52, py + 26, px + pw / 2 + 52, py + 54), radius=14, fill=(0, 0, 0))
t.rectangle((px + pw - 82, py + 36, px + pw - 52, py + 50), outline=(220, 220, 225), width=2); t.rectangle((px + pw - 80, py + 38, px + pw - 66, py + 48), fill=(220, 220, 225))
t.line((px + 24, py + 120, px + pw - 24, py + 120), fill=(40, 40, 46), width=1)
t.ellipse((px + pw / 2 - 22, py + 66, px + pw / 2 + 22, py + 110), fill=(60, 60, 68))
def balon(y, txt, sag, renk, yazi):
    lines = txt.split('\n'); lw = max(fb.getlength(l) for l in lines); bw, bh = lw + 40, 40 * len(lines) + 24
    x0 = px + pw - 30 - bw if sag else px + 30
    t.rounded_rectangle((x0, y, x0 + bw, y + bh), radius=22, fill=renk)
    for i, l in enumerate(lines): t.text((x0 + 20, y + 14 + 40 * i), l, font=fb, fill=yazi, anchor='la')
    return y + bh + 14
y = py + 160
y = balon(y, 'Uyuyamıyorum.', True, (10, 132, 255), (255, 255, 255))
y = balon(y, 'Kimse beni\nanlamıyor.', True, (10, 132, 255), (255, 255, 255))
y += 20
gelen_y = y
y = balon(y, 'Seni çok iyi\nanlıyorum.', False, (44, 44, 50), (255, 255, 255))
im.alpha_composite(tel)
# ekran ışığı
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((px - 160, py - 40, px + pw + 160, H + 200), fill=(60, 90, 160, 60))
im = vinyet(im, 120); d = ImageDraw.Draw(im)
aralikli(d, (590, 330), 'GERÇEKTEN', 92, CREAM + (255,), 8)
aralikli(d, (590, 450), 'Mİ?', 92, CREAM + (255,), 8)
d.line((594, 500, 714, 500), fill=GOLD + (220,), width=2)
aralikli(d, (594, 560), 'YAPAY ZEKÂ', 32, GOLD + (235,), 7)
Q2 = kaydet(im, 'Q2')

# Q3: eski terminal
im = Image.new('RGBA', (W, H), (4, 12, 6, 255)); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
G = (70, 255, 120, 255); GS = (60, 200, 100, 200); fm = F(30, MONO); fM = F(84, MONO)
satirlar = [('ELIZA', 'MERHABA. NASILSIN?', GS), ('>', 'KİMSE BENİ ANLAMIYOR.', GS), ('ELIZA', 'BUNU BİRAZ AÇAR MISIN?', GS)]
y = 170
for kim, ne, c in satirlar:
    d.text((80, y), f'{kim}: {ne}' if kim != '>' else f'> {ne}', font=fm, fill=c); y += 54
d.text((80, 420), 'SENİ ANLIYOR MU?', font=fM, fill=G)
cx = 80 + fM.getlength('SENİ ANLIYOR MU?') + 16; d.rectangle((cx, 430, cx + 44, 508), fill=G)
g = lay.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(g); im.alpha_composite(g); im.alpha_composite(lay)
sl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s = ImageDraw.Draw(sl)
for yy in range(0, H, 4): s.line((0, yy, W, yy), fill=(0, 0, 0, 70))
im.alpha_composite(sl); im = vinyet(im, 210)
d = ImageDraw.Draw(im); aralikli(d, (80, 90), 'YAPAY ZEKÂ', 30, (150, 220, 160, 220), 7)
Q3 = kaydet(im, 'Q3')

sw = 640; sh = int(H * sw / W); fl = F(34, 'FiraSans-Bold.ttf')
sheet = Image.new('RGB', (sw, sh * 3 + 16), (255, 255, 255))
for i, (x, ad) in enumerate([(Q1, 'Q1'), (Q2, 'Q2'), (Q3, 'Q3')]):
    yy = i * (sh + 8); sheet.paste(x.resize((sw, sh), Image.LANCZOS), (0, yy))
    dd = ImageDraw.Draw(sheet); dd.rectangle((0, yy + sh - 50, 70, yy + sh), fill=(0, 0, 0)); dd.text((10, yy + sh - 46), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet12.jpg', quality=90)
