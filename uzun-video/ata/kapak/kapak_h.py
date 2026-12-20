# Kapak H (20 Ara, Ömer): orijinal resim, karartma yok, yazı çocuklara değmeyen boş gökyüzünde (sağ üst).
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
B = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
K = '/tmp/claude-0/s/959654824241/scratchpad/kare'; W, H = 1280, 720
src = ImageOps.grayscale(Image.open(f'{K}/big_grup.png')).convert('RGB')
s = W / src.width; base = src.resize((W, round(src.height * s)), Image.LANCZOS).crop((0, 0, W, H))
base = ImageEnhance.Contrast(base).enhance(1.1)
def font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FD, name), size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
def make(out, f1, f2, col, x=1235, y1=150, y2=275):
    im = base.copy(); t = Image.new('L', (W, H), 0); d = ImageDraw.Draw(t)
    d.text((x, y1), '15 AY', font=f1, fill=255, anchor='rs'); d.text((x, y2), '6 ÇOCUK', font=f2, fill=255, anchor='rs')
    im.paste((0, 0, 0), (0, 0), t.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .55)))
    im.paste(col, (0, 0), t); im.save(os.path.join(B, out), quality=93); print(out)
make('H1.jpg', font('Anton-Regular.ttf', 140), font('Anton-Regular.ttf', 100), (250, 246, 236))
make('H2.jpg', font('Jost-VF.ttf', 130, 700), font('Jost-VF.ttf', 92, 700), (250, 246, 236))
make('H3.jpg', font('PlayfairDisplay-VF.ttf', 128, 800), font('PlayfairDisplay-VF.ttf', 90, 800), (250, 246, 236))
