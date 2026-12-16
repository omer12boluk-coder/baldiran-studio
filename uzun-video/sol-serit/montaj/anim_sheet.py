# anim kontak: python3 anim_sheet.py out.jpg sahne:dur:t1,t2,... [sahne:dur:...]
import sys, time
from PIL import Image, ImageDraw
import anim
out = sys.argv[1]; items = []
for a in sys.argv[2:]:
    ad, dur, ts = a.split(':'); items += [(ad, float(dur), float(x)) for x in ts.split(',')]
tw, th, cols = 640, 360, 3
sh = Image.new('RGB', (tw * cols, th * ((len(items) + cols - 1) // cols)))
for k, (ad, dur, t) in enumerate(items):
    t0 = time.time(); fr = anim.kare(ad, t, dur, {}).resize((tw, th)); dt = time.time() - t0
    ImageDraw.Draw(fr).text((8, 6), f'{ad} t={t} ({dt:.2f}s)', fill=(255, 255, 0))
    sh.paste(fr, ((k % cols) * tw, (k // cols) * th))
sh.save(out, quality=80)
