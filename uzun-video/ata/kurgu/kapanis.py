# Baldıran kapanış ekranı (20 sn). Tablo arka plan + ortada BALDIRAN (krem, sarı değil).
# Alt yarı boş: YouTube bitiş ekranı öğeleri (sıradaki video + abone ol) Studio'da buraya konur.
#   python3 kapanis.py still  -> kapanis.png     python3 kapanis.py -> kapanis_v.mp4
import os, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
B = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(B, '..', '..', 'theseus', 'fonts')
W, H, FPS, DUR = 1920, 1080, 24, 20.0
CREAM = (239, 230, 212)
src = Image.open(os.path.join(B, 'gorsel', 'y_kano.jpg')).convert('RGB')
src = ImageEnhance.Color(src).enhance(0.6)
def bg(z):
    w, h = src.size; s = max(W / w, H / h) * z; im = src.resize((int(w * s), int(h * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((x, y, x + W, y + H))
    a = np.asarray(im).astype(np.float32) / 255
    tint = np.array([0.80, 0.84, 0.95]) ; a = a * tint * 0.42          # karart, hafif lacivert
    yy = np.linspace(-1, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None, :]
    a *= (1 - 0.45 * np.clip(xx**2 * 0.6 + yy**2 * 0.8, 0, 1))[..., None]   # vinyet
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
TF = ImageFont.truetype(os.path.join(FD, 'Anton-Regular.ttf'), 150)
SF = ImageFont.truetype(os.path.join(FD, 'Cardo-Italic.ttf'), 50)
def frame(t):
    im = bg(1.04 + 0.05 * t / DUR)
    p = min(1, t / 1.5); e = 1 - (1 - p) ** 3
    sh = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(sh)
    ds.text((960, 230), 'BALDIRAN', font=TF, fill=200, anchor='mm'); ds.text((960, 330), 'felsefe ve tarih, sorgulayarak', font=SF, fill=200, anchor='mm')
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    im = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), im, sh.point(lambda v: int(v * 0.7 * e)))
    tx = Image.new('L', (W, H), 0); d = ImageDraw.Draw(tx)
    d.text((960, 230 + 12 * (1 - e)), 'BALDIRAN', font=TF, fill=255, anchor='mm')
    d.text((960, 330 + 12 * (1 - e)), 'felsefe ve tarih, sorgulayarak', font=SF, fill=225, anchor='mm')
    im = Image.composite(Image.new('RGB', (W, H), CREAM), im, tx.point(lambda v: int(v * e)))
    if t < 0.8: im = Image.blend(Image.new('RGB', (W, H)), im, t / 0.8)
    return im
if __name__ == '__main__':
    if sys.argv[1:] == ['still']:
        frame(4).save(os.path.join(B, 'kapanis.png')); print('kapanis.png'); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', os.path.join(B, 'kapanis_v.mp4')], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('kapanis_v.mp4')
