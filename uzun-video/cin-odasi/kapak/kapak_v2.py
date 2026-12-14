# Çin Odası uzun video, ikinci kapak denemesi (Aralık 14, tıklama oranı düşük kaldı).
# Hedef: telefonda küçük boyutta bir bakışta "yapay zekâ sohbeti" okunsun. Marka logosu yok,
# kamu malı tablolar + tek modern öğe (markasız sohbet ekranı).
#   W1: Rembrandt'ın şaşkın otoportre gravürü (1630) + açık renk sohbet: "Seni çok iyi anlıyorum."
#   W2: La Tour, Mum ışığında Magdalena + büyük soru "SENİ ANLIYOR MU?"
#   python3 kapak_v2.py <kaynak_dizini> <cikis_dizini>
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
FD = '/mnt/project-files/baldiran/galileo/kod/fonts/'
INTER = '/usr/share/fonts/opentype/inter/'
W, H = 1280, 720
KREM, ALTIN = (239, 230, 212), (222, 178, 92)
def F(p, s): return ImageFont.truetype(p, s)

def yildiz(d, cx, cy, r, renk):
    # dört köşeli parıltı (genel bir simge, marka değil)
    pts = []
    for k in range(8):
        a = np.pi / 4 * k - np.pi / 2
        rr = r if k % 2 == 0 else r * .28
        pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    d.polygon(pts, fill=renk)

def yazi_aralikli(d, xy, txt, font, renk, aralik, stroke=0):
    x, y = xy
    for ch in txt:
        d.text((x, y), ch, font=font, fill=renk, stroke_width=stroke, stroke_fill=renk)
        x += d.textlength(ch, font=font) + aralik
    return x

def genislik_aralikli(d, txt, font, aralik):
    return sum(d.textlength(c, font=font) for c in txt) + aralik * (len(txt) - 1)

# ---------- W1: Rembrandt şaşkın yüz + sohbet ----------
def w1():
    KAGIT = (236, 229, 216)
    im = Image.new('RGB', (W, H), KAGIT)
    r = Image.open(SRC + 'rembrandt.jpg').convert('L')
    # yüze yakın kırpım
    w0, h0 = r.size
    cx, cy, cw = int(w0 * .46), int(h0 * .44), int(w0 * .78)
    ch = int(cw * H / 600)
    box = (cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2)
    r = r.crop(box).resize((600, H), Image.LANCZOS)
    a = np.array(r).astype(np.float32) / 255
    a = np.clip((a - .18) / (.86 - .18), 0, 1) ** 1.15  # kontrast
    ink = np.array([46, 30, 20], np.float32); pap = np.array(KAGIT, np.float32)
    rgb = ink + (pap - ink) * a[..., None]
    face = Image.fromarray(rgb.astype(np.uint8))
    im.paste(face, (0, 0))
    # yüzün sağı kağıda yumuşakça karışsın
    m = np.clip((np.arange(600) - 470) / 130, 0, 1)[None, :].repeat(H, 0)
    blend = Image.fromarray((m * 255).astype(np.uint8))
    im.paste(Image.new('RGB', (600, H), KAGIT), (0, 0), blend)

    d = ImageDraw.Draw(im)
    x0, x1 = 610, 1240
    # üst: sohbet başlığı
    yildiz(d, x0 + 26, 70, 24, (60, 60, 60))
    d.text((x0 + 62, 46), 'Yapay Zekâ', font=F(INTER + 'Inter-SemiBold.otf', 40), fill=(40, 40, 40))
    d.line([x0, 120, x1, 120], fill=(205, 197, 184), width=2)
    # kullanıcı balonu (sağda, gri)
    fu = F(INTER + 'Inter-Medium.otf', 40)
    t = 'Kimse beni anlamıyor.'
    tw = d.textlength(t, font=fu)
    d.rounded_rectangle([x1 - tw - 56, 150, x1, 228], radius=39, fill=(214, 206, 192))
    d.text((x1 - tw - 28, 166), t, font=fu, fill=(40, 40, 40))
    # yapay zekâ cevabı: büyük
    fa = F(INTER + 'Inter-Bold.otf', 82)
    yildiz(d, x0 + 26, 298, 22, (40, 40, 40))
    for k, s in enumerate(['Seni çok iyi', 'anlıyorum.']):
        d.text((x0 + 4, 330 + k * 100), s, font=fa, fill=(22, 22, 22))
    # alt: mesaj kutusu
    fi = F(INTER + 'Inter-Regular.otf', 32)
    d.rounded_rectangle([x0, 586, x1, 666], radius=40, fill=(250, 247, 241), outline=(200, 191, 176), width=2)
    d.text((x0 + 34, 607), 'Mesaj yaz…', font=fi, fill=(150, 142, 130))
    d.ellipse([x1 - 70, 594, x1 - 8, 658], fill=(30, 30, 30))
    d.polygon([(x1 - 39, 609), (x1 - 55, 628), (x1 - 23, 628)], fill=(250, 247, 241))
    d.line([x1 - 39, 616, x1 - 39, 644], fill=(250, 247, 241), width=6)
    return im

# ---------- W2: La Tour Magdalena + büyük soru ----------
def w2():
    im = Image.new('RGB', (W, H), (14, 10, 8))
    p = Image.open(SRC + 'latour.jpg').convert('RGB')
    w0, h0 = p.size
    cw = int(w0 * .96); ch = int(cw * H / 720)
    x = int(w0 * .02); y = int(h0 * .03)
    p = p.crop((x, y, x + cw, y + ch)).resize((720, H), Image.LANCZOS)
    im.paste(p, (0, 0))
    a = np.array(im).astype(np.float32); X = np.arange(W)[None, :, None]
    a *= np.clip(1 - (X - 560) / 180, 0.0, 1) * .97 + .03
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    # tek modern öğe: karanlıkta parlayan sohbet balonu
    fb_ = F(INTER + 'Inter-SemiBold.otf', 36)
    t = 'Seni çok iyi anlıyorum.'
    tw = d.textlength(t, font=fb_)
    bx, by = 150, 70
    bw, bh = tw + 110, 84
    glow = Image.new('L', (W, H), 0)
    ImageDraw.Draw(glow).rounded_rectangle([bx - 20, by - 20, bx + bw + 20, by + bh + 20], radius=60, fill=120)
    im.paste(Image.new('RGB', (W, H), (255, 236, 200)), (0, 0), glow.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=42, fill=(244, 238, 226))
    yildiz(d, bx + 42, by + bh / 2, 18, (40, 34, 28))
    d.text((bx + 76, by + 20), t, font=fb_, fill=(30, 26, 22))
    # sağ: aralıklı Cardo
    xc = 990
    fk = F(FD + 'Cardo-Regular.ttf', 46)
    t = 'YAPAY ZEKÂ'
    gw = genislik_aralikli(d, t, fk, 12)
    yazi_aralikli(d, (xc - gw / 2, 130), t, fk, ALTIN, 12, stroke=1)
    fb = F(FD + 'Cardo-Regular.ttf', 112)
    for k, s in enumerate(['SENİ', 'ANLIYOR', 'MU?']):
        gw = genislik_aralikli(d, s, fb, 4)
        yazi_aralikli(d, (xc - gw / 2, 200 + k * 128), s, fb, KREM, 4, stroke=2)
    return im

def kucuk(im, w):
    return im.resize((w, int(w * 9 / 16)), Image.LANCZOS)

if __name__ == '__main__':
    a, b = w1(), w2()
    a.save(OUT + 'W1.jpg', quality=92); b.save(OUT + 'W2.jpg', quality=92)
    eski = Image.open(OUT + 'U3.jpg').convert('RGB')
    # karşılaştırma: üstte büyük ikisi, altta telefon boyutları (eski kapak dahil)
    S = Image.new('RGB', (1300, 940), (24, 24, 24)); d = ImageDraw.Draw(S)
    fl = F(INTER + 'Inter-SemiBold.otf', 28)
    for i, (ad, im) in enumerate([('1', a), ('2', b)]):
        S.paste(kucuk(im, 630), (10 + i * 650, 50)); d.text((10 + i * 650, 10), 'Seçenek ' + ad, font=fl, fill=(230, 230, 230))
    d.text((10, 420), 'Telefonda (ana sayfa / öneriler boyutu)', font=fl, fill=(230, 230, 230))
    for i, (ad, im) in enumerate([('1', a), ('2', b), ('şimdiki', eski)]):
        S.paste(kucuk(im, 360), (10 + i * 430, 470)); d.text((10 + i * 430, 680), ad, font=fl, fill=(200, 200, 200))
        S.paste(kucuk(im, 168), (10 + i * 430, 740))
        S.paste(kucuk(im, 120), (10 + i * 430, 850))
    S.save(OUT + 'sheet-v2.jpg', quality=90)
