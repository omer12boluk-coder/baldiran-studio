# Baldıran kapanış ekranı (20 sn): YouTube bitiş ekranı öğeleri için yer (solda video, sağda abone ol).
#   python3 kapanis.py still  -> kapanis.png (önizleme)
#   python3 kapanis.py        -> kapanis.mp4 (20 sn, sesli)
import os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
B = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
W, H, FPS, DUR = 1920, 1080, 24, 20.0
GOLD, CREAM, NAVY = (222, 178, 92), (239, 230, 212), (14, 18, 32)
def F(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FD, name), size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
src = Image.open(os.path.join(B, 'gorsel', 'tonga_5.jpg')).convert('RGB')
def bg(z):
    w, h = src.size; s = max(W / w, H / h) * z; im = src.resize((int(w * s), int(h * s)), Image.BICUBIC)
    x, y = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((x, y, x + W, y + H))
    sm = im.resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
    return Image.blend(sm, Image.new('RGB', (W, H), NAVY), 0.62)
VID = (150, 330, 150 + 880, 330 + 495)        # 16:9 video alanı
SUB = (1440, 578, 150)                         # abone ol dairesi (merkez, yarıçap)
def glass(base, box, r=26, a=0.16):
    x0, y0, x1, y1 = box
    crop = base.crop(box).convert('RGB').filter(ImageFilter.GaussianBlur(18))
    tint = Image.new('RGB', crop.size, (255, 255, 255)); crop = Image.blend(crop, tint, a)
    m = Image.new('L', crop.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, crop.width - 1, crop.height - 1), r, fill=255)
    base.paste(crop.convert('RGBA'), (x0, y0), m)
    ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle(box, r, outline=(255, 255, 255, 70), width=2)
    base.alpha_composite(ov)
def hemlock(d, cx, cy, s, col, w=3):
    """stilize baldıran: sap + şemsiye salkım"""
    d.line((cx, cy + 0.9 * s, cx, cy), fill=col, width=w)
    for k in range(7):
        a = math.radians(-150 + k * 20); ex, ey = cx + math.cos(a) * s, cy + math.sin(a) * s
        d.line((cx, cy, ex, ey), fill=col, width=w)
        for j in range(5):
            b = math.radians(-160 + j * 35); ux, uy = ex + math.cos(b) * s * 0.28, ey + math.sin(b) * s * 0.28
            d.line((ex, ey, ux, uy), fill=col, width=max(1, w - 1)); d.ellipse((ux - 4, uy - 4, ux + 4, uy + 4), fill=col)
def frame(t):
    p = min(1, t / 1.2); e = 1 - (1 - p) ** 3
    im = bg(1.06 + 0.04 * t / DUR).convert('RGBA')
    glass(im, VID); 
    # abone ol dairesi
    cx, cy, r = SUB; box = (cx - r, cy - r, cx + r, cy + r)
    crop = im.crop(box).filter(ImageFilter.GaussianBlur(18)); crop = Image.blend(crop.convert('RGB'), Image.new('RGB', crop.size, (255, 255, 255)), 0.16).convert('RGBA')
    m = Image.new('L', crop.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255); im.paste(crop, box[:2], m)
    im.paste(crop.convert('RGBA'), box[:2], m) if False else None
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); d.ellipse(box, outline=(255, 255, 255, 70), width=2)
    # başlık
    hemlock(d, 960 - 250, 140, 54, GOLD, 3)
    d.text((960 - 175, 150), 'BALDIRAN', font=F('Jost-VF.ttf', 104, 600), fill=GOLD, anchor='lm')
    d.text((960, 238), 'Felsefe ve tarih, sorgulayarak.', font=F('Lexend-VF.ttf', 34, 300), fill=CREAM, anchor='mm')
    # etiketler
    lf = F('Lexend-VF.ttf', 24, 400)
    d.text((VID[0], VID[1] - 22), 'SIRADAKİ VİDEO', font=lf, fill=(239, 230, 212, 190), anchor='ls')
    d.text((cx, cy - r - 22), 'ABONE OL', font=lf, fill=(239, 230, 212, 190), anchor='ms')
    d.line((150, 920, 1770, 920), fill=(255, 255, 255, 40), width=1)
    d.text((960, 965), 'Bir sonraki soruda görüşmek üzere.', font=F('Lexend-VF.ttf', 30, 300), fill=(239, 230, 212, 210), anchor='mm')
    im.alpha_composite(ov)
    out = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, e) if e < 1 else im
    return out.convert('RGB')
if __name__ == '__main__':
    if sys.argv[1:] == ['still']:
        frame(3).save(os.path.join(B, 'kapanis.png')); print('kapanis.png'); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', os.path.join(B, 'kapanis_v.mp4')], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('kapanis_v.mp4')
