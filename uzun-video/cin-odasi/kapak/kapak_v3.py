# Çin Odası uzun video, üçüncü kapak (Aralık 14): büyük felsefe kanallarının ortak düzeni.
# Tek özne (Rembrandt, 1659 otoportre, kamu malı), düz koyu zemin, solda 2 satır büyük sade yazı,
# tek modern öğe olarak markasız bir yapay zekâ sohbet balonu. Kolaj yok, panel yok.
#   python3 kapak_v3.py <kaynak_dizini> <cikis_dizini> [referans_dizini]
import sys, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
REF = sys.argv[3] if len(sys.argv) > 3 else None
INTER = '/usr/share/fonts/opentype/inter/'
W, H = 1280, 720
BG = (16, 12, 9)
def F(n, s): return ImageFont.truetype(INTER + n, s)

def yildiz(d, cx, cy, r, renk):
    pts = []
    for k in range(8):
        a = np.pi / 4 * k - np.pi / 2
        rr = r if k % 2 == 0 else r * .28
        pts.append((cx + rr * np.cos(a), cy + rr * np.sin(a)))
    d.polygon(pts, fill=renk)

def kapak():
    im = Image.new('RGB', (W, H), BG)
    r = Image.open(SRC + 'rembrandt1659.jpg').convert('RGB')
    s = .6
    x0, y0 = 423, 250
    crop = r.crop((x0, y0, x0 + int(760 / s), y0 + int(H / s))).resize((760, H), Image.LANCZOS)
    a = np.array(crop).astype(np.float32)
    # biraz daha kontrast, yüz öne çıksın
    a = np.clip((a - 10) * 1.12, 0, 255)
    X = np.arange(760)[None, :, None]
    m = np.clip((X - 40) / 260, 0, 1) ** 1.4
    bg = np.array(BG, np.float32)
    a = bg + (a - bg) * m
    im.paste(Image.fromarray(a.astype(np.uint8)), (520, 0))
    # hafif vinyet
    a = np.array(im).astype(np.float32); Y = np.arange(H)[:, None, None]
    a *= 1 - .35 * np.clip((Y - 520) / 200, 0, 1)
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    # tek modern öğe: sohbet balonu
    lx = 72
    yildiz(d, lx + 14, 128, 14, (170, 160, 146))
    d.text((lx + 36, 112), 'Yapay Zekâ', font=F('Inter-Medium.otf', 28), fill=(170, 160, 146))
    fb = F('Inter-SemiBold.otf', 38)
    t = 'Seni çok iyi anlıyorum.'
    tw = d.textlength(t, font=fb)
    d.rounded_rectangle([lx, 160, lx + tw + 64, 244], radius=42, fill=(240, 234, 222))
    d.text((lx + 32, 179), t, font=fb, fill=(24, 20, 16))
    # başlık
    ft = F('Inter-Bold.otf', 104)
    d.text((lx - 4, 330), 'Gerçekten', font=ft, fill=(246, 241, 232))
    d.text((lx - 4, 452), 'anlıyor mu?', font=ft, fill=(246, 241, 232))
    return im

def kucuk(im, w): return im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)

if __name__ == '__main__':
    k = kapak(); k.save(OUT + 'X1.jpg', quality=92)
    if REF:
        refs = sorted(glob.glob(REF + '*.jpg'))
        ims = [k] + [Image.open(f).convert('RGB').resize((640, 360)) for f in refs]
        names = ['YENİ'] + [f.split('/')[-1].split('.')[0].split('-', 1)[1] for f in refs]
        # telefon akışı boyutu: 3 sütun, her biri 360 genişlik
        cols, tw_ = 3, 400
        rows = (len(ims) + cols - 1) // cols
        S = Image.new('RGB', (cols * (tw_ + 20) + 20, rows * 290 + 70), (15, 15, 15)); d = ImageDraw.Draw(S)
        d.text((20, 18), 'Telefonda öneriler boyutu: yeni kapak ve referanslar', font=F('Inter-SemiBold.otf', 30), fill=(235, 235, 235))
        for i, (im, ad) in enumerate(zip(ims, names)):
            x = 20 + (i % cols) * (tw_ + 20); y = 70 + (i // cols) * 290
            S.paste(kucuk(im, tw_), (x, y))
            d.text((x, y + 230), ad, font=F('Inter-Medium.otf', 24), fill=(255, 210, 120) if i == 0 else (190, 190, 190))
        S.save(OUT + 'sheet-v3.jpg', quality=88)
