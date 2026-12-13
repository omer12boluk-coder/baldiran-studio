# Telefonda bakılacak tek, dikey önizleme görseli
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]; FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)
W = 1080; PAD = 40; BG = (245, 242, 235); INK = (26, 24, 28); MUTED = (110, 104, 96)
blocks = []
def title(t, sub=None):
    h = 90 + (50 if sub else 0); im = Image.new('RGB', (W, h), BG); d = ImageDraw.Draw(im)
    d.text((PAD, 30), t, font=F('FiraSans-Bold.ttf', 46), fill=INK)
    if sub: d.text((PAD, 92), sub, font=F('FiraSans-Regular.ttf', 32), fill=MUTED)
    blocks.append(im)
def img(path, w=W - 2 * PAD, label=None):
    p = Image.open(path).convert('RGB'); p = p.resize((w, int(p.height * w / p.width)), Image.LANCZOS)
    lh = 56 if label else 0
    im = Image.new('RGB', (W, p.height + lh + 20), BG); im.paste(p, (PAD, lh))
    if label: ImageDraw.Draw(im).text((PAD, 8), label, font=F('FiraSans-SemiBold.ttf', 34), fill=INK)
    blocks.append(im)
def circ(path, s):
    p = Image.open(path).convert('RGB').resize((s, s), Image.LANCZOS)
    m = Image.new('L', (s * 4, s * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
    return p, m.resize((s, s), Image.LANCZOS)

title('Baldıran maskotu: karakalem Sokrates', 'Taslak. Kaynak: Louvre büstü fotoğrafı (kamu malı).')
# profil: iki varyasyon yan yana
cw = (W - 3 * PAD) // 2
row = Image.new('RGB', (W, cw + 70), BG); d = ImageDraw.Draw(row)
for i, (nm, lab) in enumerate((('A_sade', 'A: sade'), ('B_baldiran', 'B: baldıran dallı'))):
    p, m = circ(f'{D}/profil_{nm}_800.png', cw)
    x = PAD + i * (cw + PAD); row.paste(p, (x, 60), m)
    d.text((x, 6), lab, font=F('FiraSans-SemiBold.ttf', 34), fill=INK)
blocks.append(row)
# küçük boy: YouTube'da yorum ve abone listesinde göründüğü gibi
sm = Image.new('RGB', (W, 260), BG); d = ImageDraw.Draw(sm)
d.text((PAD, 4), 'Küçük boyda (açık ve koyu temada):', font=F('FiraSans-Regular.ttf', 32), fill=MUTED)
for i, nm in enumerate(('A_sade', 'B_baldiran')):
    x0 = PAD + i * (cw + PAD)
    for j, bgc in enumerate(((255, 255, 255), (15, 15, 15))):
        y0 = 56 + j * 100
        sm.paste(Image.new('RGB', (cw, 92), bgc), (x0, y0))
        for k, s in enumerate((72, 40)):
            p, m = circ(f'{D}/profil_{nm}_800.png', s)
            sm.paste(p, (x0 + 14 + k * 90, y0 + (92 - s) // 2), m)
        ImageDraw.Draw(sm).text((x0 + 200, y0 + 26), 'Baldıran', font=F('FiraSans-SemiBold.ttf', 32), fill=(15, 15, 15) if j == 0 else (240, 240, 240))
blocks.append(sm)
title('Kapak örneği', 'Çin Odası videosu için deneme yazısı')
img(f'{D}/kapak_A_sade.png', label='A: sade')
img(f'{D}/kapak_B_baldiran.png', label='B: baldıran dallı')
title('Video içinde', 'Anlatıcı olarak: soru ekranı. Çizilerek beliren klip ayrı dosyada.')
img(f'{D}/video_karesi.png')
H = sum(b.height for b in blocks) + 40
out = Image.new('RGB', (W, H), BG); y = 0
for b in blocks: out.paste(b, (0, y)); y += b.height
out.save(f'{D}/maskot_onizleme.jpg', quality=88)
print(out.size)
