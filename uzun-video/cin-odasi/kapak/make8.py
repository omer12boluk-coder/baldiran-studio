# Çin Odası kapakları, 8. tur (13 Ara): Ömer "sıfırdan düşün, telifsiz tablolardan çıkar" dedi.
# M1 "Arkasında kim var?": önde temiz yapay zekâ balonu "Seni çok iyi anlıyorum.", arkada Gerrit Dou'nun
#    mum ışığında kitap başında yorgun adamı (odadaki adam). M2 "Seni anlıyor mu?": La Tour'un Magdalena'sı,
#    mumun yerinde telefon, ekranda yapay zekâ cevabı; ekran ışığı yüzüne vuruyor. Tablolar kamu malı.
import sys, os
SRC, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], SRC, '/tmp/_m4']; os.makedirs('/tmp/_m4', exist_ok=True)
import importlib.util
spec = importlib.util.spec_from_file_location('m4', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make4.py'))
m4 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m4)
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps, ImageChops
W, H = m4.W, m4.H
GRI = (238, 238, 242)

def ust_karart(im, h=215, a=185):
    top = Image.new('L', (W, H), 0); ImageDraw.Draw(top).rectangle((0, 0, W, h), fill=a)
    im.paste((0, 0, 0), (0, 0), top.filter(ImageFilter.GaussianBlur(55))); return im
def balon(img, x, y, satirlar, fs=64, etiket='Yapay zekâ', kuyruk='sol', golge=True):
    f = m4.FI(fs, 'Bold'); f0 = m4.FI(int(fs * .42), 'SemiBold')
    tw = max(f.getlength(s) for s in satirlar); pad = int(fs * .62)
    bw, bh = int(tw + pad * 2), int(len(satirlar) * fs * 1.22 + pad * 1.5)
    b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    if golge:
        s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(s).rounded_rectangle((x + 6, y + 14, x + bw + 6, y + bh + 14), fs * .6, fill=(0, 0, 0, 170))
        b.alpha_composite(s.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle((x, y, x + bw, y + bh), int(fs * .6), fill=GRI + (255,))
    if kuyruk == 'sol': d.polygon([(x + 30, y + bh - 8), (x - 4, y + bh + 30), (x + 90, y + bh - 8)], fill=GRI + (255,))
    for i, s in enumerate(satirlar): d.text((x + pad, y + pad * .75 + i * fs * 1.22), s, font=f, fill=(18, 18, 22))
    if etiket: d.text((x + 10, y - int(fs * .62)), etiket, font=f0, fill=(255, 255, 255))
    img.alpha_composite(b); return bw, bh

# --- M1 ---
d = Image.open(SRC + '/dou.jpg').convert('RGB').crop((120, 1700, 2420, 2994)).resize((W, H), Image.LANCZOS)
d = ImageEnhance.Contrast(d).enhance(1.15); d = ImageEnhance.Brightness(d).enhance(.92)
# sol yarıyı karart ki balon öne çıksın, adam ışıkta kalsın
sol = Image.new('L', (W, H), 0); ImageDraw.Draw(sol).rectangle((0, 0, 560, H), fill=200)
d.paste((0, 0, 0), (0, 0), sol.filter(ImageFilter.GaussianBlur(120)))
d = m4.vignette(d, .45); d = ust_karart(d)
M1 = d.convert('RGBA')
# balonun ekran ışığı gibi hafif parıltısı
gl = Image.new('L', (W, H), 0); ImageDraw.Draw(gl).rounded_rectangle((50, 330, 560, 560), 50, fill=120)
M1.paste((150, 190, 255), (0, 0), gl.filter(ImageFilter.GaussianBlur(60)))
balon(M1, 56, 340, ['Seni çok iyi', 'anlıyorum.'], 66)
M1 = M1.convert('RGB'); m4.krom(M1, 'ARKASINDA KİM VAR?', 110, 150, 8, 1220); M1.save(OUT + '/M1.jpg', quality=92)

# --- M2 ---
m = Image.open(SRC + '/magdalen.jpg').convert('RGB')
m = ImageOps.autocontrast(m, cutoff=1.5)
m = m.crop((60, 20, 1000, 549)).resize((W, H), Image.LANCZOS)
k = W / 940.0
# mum alevini sil: arka planla yumuşakça boya
fx = int((690 - 60) * k); sil = Image.new('L', (W, H), 0); ImageDraw.Draw(sil).rectangle((fx - 60, int((300 - 20) * k), fx + 60, H), fill=255)
arka = m.crop((fx + 120, 300, fx + 240, 420)).resize((W, H)).filter(ImageFilter.GaussianBlur(30))
m.paste(ImageEnhance.Brightness(arka).enhance(.8), (0, 0), sil.filter(ImageFilter.GaussianBlur(25)))
m = ImageEnhance.Brightness(m).enhance(.8)
# telefon
px, py, pw, ph = fx - 80, 372, 176, 360
ekr_isik = Image.new('L', (W, H), 0); ImageDraw.Draw(ekr_isik).ellipse((px - 380, py - 160, px + pw + 120, py + ph + 80), fill=150)
m.paste((150, 195, 255), (0, 0), ImageChops.multiply(ekr_isik.filter(ImageFilter.GaussianBlur(110)), Image.new('L', (W, H), 150)))
m = m4.vignette(m, .5); m = ust_karart(m, 205, 175)
M2 = m.convert('RGBA'); dp = ImageDraw.Draw(M2)
dp.rounded_rectangle((px - 8, py - 8, px + pw + 8, py + ph + 8), 38, fill=(12, 12, 14, 255))
dp.rounded_rectangle((px, py, px + pw, py + ph), 30, fill=(250, 250, 252, 255))
dp.rounded_rectangle((px + pw / 2 - 34, py + 10, px + pw / 2 + 34, py + 30), 10, fill=(12, 12, 14, 255))
fb = m4.FI(22, 'Bold'); fs = m4.FI(17, 'SemiBold')
dp.text((px + pw / 2, py + 58), 'Yapay zekâ', font=fs, fill=(90, 90, 100), anchor='mm')
bx, by = px + 12, py + 84
dp.rounded_rectangle((bx, by, bx + 152, by + 86), 18, fill=(232, 232, 236, 255))
dp.text((bx + 13, by + 13), 'Seni çok iyi', font=fb, fill=(18, 18, 22)); dp.text((bx + 13, by + 46), 'anlıyorum.', font=fb, fill=(18, 18, 22))
fg = m4.FI(19, 'SemiBold'); gw = fg.getlength('Gerçekten?') + 26; bx2, by2 = px + pw - 12 - gw, by + 108
dp.rounded_rectangle((bx2, by2, bx2 + gw, by2 + 40), 16, fill=(10, 132, 255, 255))
dp.text((bx2 + 13, by2 + 9), 'Gerçekten?', font=fg, fill=(255, 255, 255))
M2 = M2.convert('RGB'); m4.krom(M2, 'SENİ ANLIYOR MU?', 108, 156, 8, 1220); M2.save(OUT + '/M2.jpg', quality=92)

sw = 640; sh = int(H * sw / W); fl = m4.FI(36)
sheet = Image.new('RGB', (sw, sh * 2 + 8), (255, 255, 255))
for i, (im, ad) in enumerate([(M1, 'M1'), (M2, 'M2')]):
    y = i * (sh + 8); sheet.paste(im.resize((sw, sh), Image.LANCZOS), (0, y))
    dd = ImageDraw.Draw(sheet); dd.rectangle((0, y + sh - 52, 74, y + sh), fill=(0, 0, 0)); dd.text((10, y + sh - 48), ad, font=fl, fill=(255, 255, 255))
sheet.save(OUT + '/sheet8.jpg', quality=90)
