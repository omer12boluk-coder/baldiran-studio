# Ömer'in fotoğrafından kanal tarzında profil fotoğrafı denemeleri (kodla, kredisiz).
# Kullanım: python3 portre.py <kesilmis.png> <cikis_klasoru>   (kesim: rembg u2net_human_seg)
import sys, pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance, ImageChops
src, out = sys.argv[1], pathlib.Path(sys.argv[2])
# yüz ortası ve baş yüksekliği (fotoğrafa oranla); IMG_1325: 0.39 0.47 0.55 · IMG_1382: 0.47 0.55 0.63
FX, FY, HF = (float(v) for v in sys.argv[3:6]) if len(sys.argv) > 5 else (0.39, 0.47, 0.55)
DEMOR = len(sys.argv) > 6  # yüzdeki mor/pembe ışığı dengele
SIZE = 560 if DEMOR else 470  # IMG_1382 daha uzak çekilmiş: baş daha büyük ölçeklenir
S = 800; NAVY = (14, 18, 32); GOLD = (222, 178, 92); CREAM = (239, 230, 212)

cut = Image.open(src).convert('RGBA')
a = cut.getchannel('A').filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(2))
cut.putalpha(a)
if DEMOR:  # magentayı azalt: yeşili hafif kaldır, maviyi biraz indir
    r, g, b, al = cut.split(); g = g.point(lambda v: min(255, int(v*1.035))); b = b.point(lambda v: int(v*0.98)); cut = Image.merge('RGBA', (r, g, b, al))
# kişiyi yerleştir: yüz ortası ~ (590, 960) -> (400, 400), ölçek
# fotoğraf kenarında kesilen omuzları uzat: kenar sütunlarını iki yana yay (tişört düz siyah)
P = 900; W0, H0 = cut.size; ext = Image.new('RGBA', (W0 + 2*P, H0)); ext.paste(cut, (P, 0))
side = Image.new('RGBA', ext.size)
side.paste(cut.crop((0, 0, 6, H0)).resize((P+40, H0)), (0, 0)); side.paste(cut.crop((W0-6, 0, W0, H0)).resize((P+40, H0)), (P+W0-40, 0))
side = side.filter(ImageFilter.GaussianBlur(40)); side.alpha_composite(ext); ext = side  # yumuşak, çizgisiz omuz
cut = ext
# yüz ortası fotoğrafın ~(%38, %47)'sinde; baş (saç üstü-çene) ~%55 yükseklik -> 800'de ~440 px
sc = SIZE / (HF*H0); cut = cut.resize((round(cut.width*sc), round(cut.height*sc)), Image.LANCZOS)
fx, fy = (P + FX*W0)*sc, FY*H0*sc; off = (round(400-fx), round(420-fy))

def radial(c_in, c_out, cx=.5, cy=.4, r=.75):
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
    R = r*S; d.ellipse([cx*S-R, cy*S-R, cx*S+R, cy*S+R], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(S*.22))
    return Image.composite(Image.new('RGB', (S, S), c_in), Image.new('RGB', (S, S), c_out), m)

def glow(img, xy, r, col, k):
    g = Image.new('RGB', (S, S), (0, 0, 0)); ImageDraw.Draw(g).ellipse([xy[0]-r, xy[1]-r, xy[0]+r, xy[1]+r], fill=col)
    g = g.filter(ImageFilter.GaussianBlur(r*.6))
    return ImageChops.add(img, ImageEnhance.Brightness(g).enhance(k))

def put(bg, person):
    bg = bg.convert('RGBA'); lay = Image.new('RGBA', (S, S)); lay.alpha_composite(person, (max(off[0],0), max(off[1],0)) if False else (0, 0))
    full = Image.new('RGBA', (S, S)); full.paste(person, off, person); bg.alpha_composite(full); return bg

def ring(img, col, alpha=70, diamond=True):
    lay = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(lay)
    d.ellipse([48, 48, S-48, S-48], outline=col+(alpha,), width=3)
    if diamond: d.polygon([(400, 36), (412, 48), (400, 60), (388, 48)], fill=GOLD+(255,))
    img.alpha_composite(lay); return img

def bottom_fade(img, col, start=.78):
    m = Image.linear_gradient('L').resize((S, S)).point(lambda p: 0 if p < start*255 else int((p-start*255)/(1-start)))
    img.alpha_composite(Image.composite(Image.new('RGBA', (S, S), col+(255,)), Image.new('RGBA', (S, S), (0,0,0,0)), m)); return img

def grade(p, sat=1.0, bright=1.0, contrast=1.0, warm=0):
    rgb = p.convert('RGB'); rgb = ImageEnhance.Color(rgb).enhance(sat); rgb = ImageEnhance.Brightness(rgb).enhance(bright)
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    if warm:
        r, g, b = rgb.split(); r = r.point(lambda v: min(255, int(v*(1+warm)))); b = b.point(lambda v: int(v*(1-warm))); rgb = Image.merge('RGB', (r, g, b))
    rgb.putalpha(p.getchannel('A')); return rgb

# P1 — Lacivert gece: kendi renkleri (hafif sıcak), arkada altın ışık, ince halka
bg = radial((40, 52, 84), NAVY); bg = glow(bg, (260, 260), 230, GOLD, .35)
p1 = put(bg, grade(cut, sat=.85, bright=1.0, contrast=1.08, warm=.04)); p1 = bottom_fade(p1, NAVY, .82); p1 = ring(p1, CREAM)

# P2 — Ferah açık: krem zemin, yumuşak renkler, altın halka
bg = radial((250, 246, 238), (222, 212, 192), cy=.35); bg = glow(bg, (560, 250), 200, GOLD, .12)
p2 = put(bg, grade(cut, sat=.75, bright=1.04, contrast=1.05, warm=.03)); p2 = bottom_fade(p2, (226, 216, 198), .84); p2 = ring(p2, NAVY, 60)

# P3 — Siyah-beyaz, altın kenar: düşük anahtar, tek ışık
bw = ImageOps.grayscale(cut.convert('RGB')); bw = ImageEnhance.Contrast(bw).enhance(1.25)
bwc = ImageOps.colorize(bw, black=(6, 8, 14), white=(246, 238, 222), mid=(120, 112, 100)); bwc.putalpha(cut.getchannel('A'))
bg = radial((34, 38, 50), (8, 10, 16)); bg = glow(bg, (250, 300), 220, GOLD, .22)
p3 = put(bg, bwc); p3 = bottom_fade(p3, (8, 10, 16), .8)
lay = Image.new('RGBA', (S, S)); ImageDraw.Draw(lay).ellipse([10, 10, S-10, S-10], outline=GOLD+(255,), width=14); p3.alpha_composite(lay)

for n, im in (('P1-lacivert', p1), ('P2-ferah-acik', p2), ('P3-siyah-beyaz', p3)):
    im.convert('RGB').save(out / f'{n}.png')

# --- Açık sürümler (19 Ara, Ömer: "fazla mı karanlık") ---
# P1b — açık lacivert: daha aydınlık mavi zemin, yüz parlak, alt kararma hafif
bg = radial((92, 112, 158), (44, 58, 92), cy=.35); bg = glow(bg, (270, 250), 240, GOLD, .45)
p = put(bg, grade(cut, sat=.9, bright=1.14, contrast=1.04, warm=.04)); p = bottom_fade(p, (44, 58, 92), .88); p = ring(p, CREAM, 110)
p.convert('RGB').save(out / 'P1b-acik-lacivert.png')
# P3b — açık siyah-beyaz: sıcak gri zemin, yüz aydınlık, altın halka
bw = ImageOps.grayscale(cut.convert('RGB')); bw = ImageEnhance.Brightness(ImageEnhance.Contrast(bw).enhance(1.12)).enhance(1.18)
c = ImageOps.colorize(bw, black=(20, 22, 28), white=(252, 246, 234), mid=(150, 142, 128)); c.putalpha(cut.getchannel('A'))
bg = radial((176, 170, 160), (104, 100, 96), cy=.35); bg = glow(bg, (260, 280), 230, GOLD, .25)
p = put(bg, c); p = bottom_fade(p, (104, 100, 96), .86)
lay = Image.new('RGBA', (S, S)); ImageDraw.Draw(lay).ellipse([10, 10, S-10, S-10], outline=GOLD+(255,), width=14); p.alpha_composite(lay)
p.convert('RGB').save(out / 'P3b-acik-siyah-beyaz.png')
