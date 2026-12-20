# Kapak Z (20 Ara, A/B testi için): Y2 tarzı (Bebas, krem, uzun gölge), farklı sözler.
import os
from PIL import Image, ImageDraw, ImageFont
import kapak_y as Y
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1280, 720; FN = Y.FN; d0 = ImageDraw.Draw(Y.base)
def lines_mask(rows):
    # rows: [(metin, hedef_genişlik, satır_tabanı_y, harf_aralığı%)] ; sağa yaslı x=1230
    fs = []
    for r in rows:
        t, tw_, y, tr = r[:4]; sz = r[4] if len(r) > 4 else 340
        while sz > 20:
            f = ImageFont.truetype(FN, sz); trp = tr * sz / 100
            if Y.tw(f, t, trp) <= tw_: break
            sz -= 2
        fs.append((t, f, trp, y))
    def mask(dx=0, dy=0):
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        for t, f, trp, y in fs:
            x = 1230 - Y.tw(f, t, trp)
            for c in t: d.text((x + dx, y + dy), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) + trp
        return m
    return mask
def y2(m, out):
    M0 = m(); im = Y.base.copy()
    for j in range(40, 0, -1): im.paste((0, 0, 0), (0, 0), m(j, j).point(lambda v, j=j: int(v * .5 * (1 - j / 46))))
    im.paste(Y.grad_face(Y.CR_T, Y.CR_B), (0, 0), M0); im.save(os.path.join(B, out), quality=93); return im
# Z1: bilinen isim öne -> GERÇEK / SİNEKLERİN / TANRISI
y2(lines_mask([('GERÇEK', 400, 88, 6, 72), ('SİNEKLERİN', 640, 208, 3, 128), ('TANRISI', 640, 330, 3, 128)]), 'Z1.jpg')
# Z2: süre ve yer -> ISSIZ ADADA / 15 AY
y2(lines_mask([('ISSIZ ADADA', 420, 92, 4), ('15 AY', 520, 300, 3)]), 'Z2.jpg')
# Z3: roman vs gerçek -> ROMANDA VAHŞET / GERÇEKTE?
y2(lines_mask([('ROMANDA VAHŞET', 560, 110, 3), ('GERÇEKTE?', 600, 290, 3)]), 'Z3.jpg')
lf = ImageFont.truetype(os.path.join(B, '..', '..', 'theseus', 'fonts', 'FiraSans-Bold.ttf'), 20)
c = Image.new('RGB', (1280, 720)); d = ImageDraw.Draw(c)
for i, n in enumerate(['Y2', 'Z1', 'Z2', 'Z3']):
    x, y = (i % 2) * 640, (i // 2) * 360; c.paste(Image.open(os.path.join(B, n + '.jpg')).resize((640, 360)), (x, y))
    d.rectangle((x, y + 328, x + 50, y + 360), fill=(0, 0, 0)); d.text((x + 8, y + 332), n, fill=(255, 110, 90), font=lf)
c.save('/tmp/claude-0/s/959654824241/scratchpad/paket/kapak_Z_test.jpg', quality=90); print('ok')
