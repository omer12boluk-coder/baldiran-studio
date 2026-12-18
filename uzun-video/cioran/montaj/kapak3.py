# Cioran kapak denemeleri v3: A) Fuseli 'Kâbus' + 03:00  B) siyah-beyaz sert portre + kırmızı  C) Munch 'Melankoli'
#   python3 kapak3.py  -> out/kapak3_A.jpg, _B.jpg, _C.jpg
import sys, os, subprocess, io
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus'))
from r2 import F, ANT
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
import plan
W, H = 1280, 720
def golgeli(fr, xy, s, f, renk, r=10, anchor='la'):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 5, xy[1] + 7), s, font=f, fill=(0, 0, 0, 230), anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(r)); fr.paste(sh, (0, 0), sh); ImageDraw.Draw(fr).text(xy, s, font=f, fill=renk, anchor=anchor)
def kirp(im, fx, fy, z):
    s = max(W / im.width, H / im.height) * z; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * fx); y = int((im.height - H) * fy); return im.crop((x, y, x + W, y + H))
def sol_karart(fr, x0, x1, renk=(8, 6, 6)):
    g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
    for x in range(W): gd.line((x, 0, x, H), fill=int(max(0, min(255, 255 * (1 - (x - x0) / (x1 - x0))))))
    return Image.composite(Image.new('RGB', (W, H), renk), fr, g)
KIR = (235, 52, 40); KRM = (246, 238, 224); ALT = (232, 186, 96)
# A: Fuseli
fr = kirp(Image.open('img/fuseli.jpg').convert('RGB'), .75, .55, 1.25)
fr = ImageEnhance.Contrast(fr).enhance(1.1); fr = sol_karart(fr, 330, 640)
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).text((50, 40), '03:00', font=F(ANT, 250), fill=KIR + (210,))
gl = gl.filter(ImageFilter.GaussianBlur(22)); fr.paste(gl, (0, 0), gl); ImageDraw.Draw(fr).text((50, 40), '03:00', font=F(ANT, 250), fill=(255, 84, 60))
golgeli(fr, (56, 400), 'İNTİHARI ÖVDÜ', F(ANT, 92), KRM); golgeli(fr, (56, 510), '84 YIL YAŞADI', F(ANT, 92), ALT)
fr.save('out/kapak3_A.jpg', quality=93)
# B: siyah-beyaz sert portre
b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '2100', '-i', plan.SRC['li'], '-frames:v', '1', '-vf', 'scale=1416:1080:flags=lanczos,hqdn3d=3:3:4:4', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
yz = ImageOps.grayscale(Image.open(io.BytesIO(b)).convert('RGB')); yz = ImageOps.autocontrast(yz, cutoff=.5)
yz = ImageEnhance.Contrast(yz).enhance(1.15).filter(ImageFilter.UnsharpMask(3, 60, 3)).convert('RGB')
yz = yz.resize((int(yz.width * 720 / 1080 * 1.12), int(720 * 1.12))); fr = Image.new('RGB', (W, H), (6, 6, 6)); fr.paste(yz, (W - yz.width + 120, -40))
fr = sol_karart(fr, 470, 700, (6, 6, 6))
golgeli(fr, (56, 110), 'İNTİHARI', F(ANT, 150), KIR); golgeli(fr, (56, 270), 'ÖVDÜ', F(ANT, 150), KIR)
golgeli(fr, (60, 470), '84 YIL', F(ANT, 110), KRM); golgeli(fr, (60, 590), 'YAŞADI', F(ANT, 80), KRM)
fr.save('out/kapak3_B.jpg', quality=93)
# C: Munch Melankoli (aynalanmış: figür sağda)
fr = Image.open('img/melankoli.jpg').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT)
fr = kirp(fr, .95, .85, 1.0); fr = ImageEnhance.Color(fr).enhance(1.15); fr = sol_karart(fr, 360, 640)
golgeli(fr, (56, 110), 'İNTİHARI ÖVDÜ', F(ANT, 104), KRM)
golgeli(fr, (56, 250), '84 YIL', F(ANT, 170), (255, 84, 60))
golgeli(fr, (56, 460), 'YAŞADI', F(ANT, 104), KRM)
fr.save('out/kapak3_C.jpg', quality=93)
