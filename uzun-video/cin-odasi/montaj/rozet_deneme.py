# Shorts'taki sol üst "BALDIRAN" rozetini (Galileo Short: Cardo, harf aralıklı, krem + altın kapsül)
# uzun videonun bir karesine koyan deneme. Videoyu değiştirmez; yalnız tek kare üretir.
#   python3 rozet_deneme.py girdi.jpg cikti.jpg [kapsul_metni]
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = '/mnt/project-files/baldiran/galileo/kod/fonts/'
CARDO, FIRAB = FD + 'Cardo-Regular.ttf', FD + 'FiraSans-Bold.ttf'
ALTIN, KREM = (222, 178, 92), (239, 230, 212)
def rozet(im, kapsul=None, s=1.0):
    im = im.convert('RGBA'); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    # Shorts'ta 1080 genişlikte x=82, taban 248 (üstteki ~240 px telefon arayüzü için). Yatay videoda o pay
    # gerekmiyor: aynı oranla sol üst köşeye, üstten ~%8 aşağı alındı.
    f = ImageFont.truetype(CARDO, int(36 * s)); x = int(64 * s); y = int(86 * s)
    for ch in 'BALDIRAN':
        dr.text((x, y), ch, font=f, fill=KREM + (200,), anchor='ls'); x += dr.textlength(ch, font=f) + 6 * s
    if kapsul:
        fb = ImageFont.truetype(FIRAB, int(28 * s)); tw = dr.textlength(kapsul, font=fb)
        x0, y0 = int(60 * s), int(102 * s)
        dr.rounded_rectangle([x0, y0, x0 + tw + 34 * s, y0 + 46 * s], radius=int(23 * s), fill=(10, 10, 14, 130),
                             outline=ALTIN + (200,), width=2)
        dr.text((x0 + 17 * s, y0 + 23 * s), kapsul, font=fb, fill=ALTIN + (230,), anchor='lm')
    # açık renkli tablolarda okunsun diye yazının arkasına yumuşak koyu gölge
    a = lay.split()[3].filter(ImageFilter.GaussianBlur(int(6 * s)))
    golge = Image.new('RGBA', im.size, (0, 0, 0, 0)); golge.putalpha(a.point(lambda v: int(v * .55)))
    return Image.alpha_composite(Image.alpha_composite(im, golge), lay).convert('RGB')
if __name__ == '__main__':
    im = Image.open(sys.argv[1]); s = im.width / 1920 * 1.15
    rozet(im, sys.argv[3] if len(sys.argv) > 3 else None, s).save(sys.argv[2], quality=90)
