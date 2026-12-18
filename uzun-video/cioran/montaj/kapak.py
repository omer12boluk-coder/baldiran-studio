# Cioran kapağı: sıcak tonlu yakın plan (Liiceanu 1990) + kırmızı 03:00 + kısa yazı. python3 kapak.py out/kapak.jpg
import sys, os, subprocess, io
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus'))
from r2 import F, ANT, CARI, FIR
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import plan
W, H = 1280, 720
def kare(t):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', plan.SRC['li'], '-frames:v', '1', '-vf', 'scale=1416:1080:flags=lanczos,unsharp=5:5:0.8', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGB')
im = kare(float(sys.argv[2]) if len(sys.argv) > 2 else 2100)
im = im.crop((int(im.width*.04), int(im.height*.05), int(im.width*.97), int(im.height*.95)))
im = ImageEnhance.Contrast(im).enhance(1.15); im = ImageEnhance.Color(im).enhance(1.1)
fr = Image.new('RGB', (W, H), (10, 8, 8))
yuz = im.resize((int(im.width * H / im.height * 1.0), H))
fr.paste(yuz, (W - yuz.width + 60, 0))
g = Image.new('L', (W, H)); gd = ImageDraw.Draw(g)
for x in range(W): gd.line((x, 0, x, H), fill=int(max(0, min(255, 255 * (1 - (x - 440) / 260)))))
fr = Image.composite(Image.new('RGB', (W, H), (10, 8, 8)), fr, g)
d = ImageDraw.Draw(fr)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).text((60, 70), '03:00', font=F(ANT, 230), fill=(255, 60, 40, 200))
fr.paste(glow.filter(ImageFilter.GaussianBlur(18)), (0, 0), glow.filter(ImageFilter.GaussianBlur(18)))
d.text((60, 70), '03:00', font=F(ANT, 230), fill=(255, 92, 66))
d.text((66, 400), 'UYUYAMAYAN', font=F(ANT, 96), fill=(240, 230, 212))
d.text((66, 505), 'FİLOZOF', font=F(ANT, 96), fill=(222, 178, 92))
fr.save(sys.argv[1], quality=92); print(sys.argv[1])
