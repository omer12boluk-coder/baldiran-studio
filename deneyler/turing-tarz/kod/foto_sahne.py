# Turing sahnesi: kamu malı arşiv fotoğraflarıyla iki tarz.
#   python3 foto_sahne.py karakalem out.mp4   (fotoğraflar kömür kaleme döner, çizilerek belirir)
#   python3 foto_sahne.py gercekci out.mp4    (arşiv fotoğrafı olduğu gibi, film tanesi, yavaş hareket)
import sys, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karakalem_foto import Charcoal, grain

W, H, FPS = 1920, 1080, 24
IMG = os.environ.get('IMGDIR', 'img')
MONOB = '/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf'
FONTS = os.environ.get('FONTDIR', '/home/claude/baldiran-studio/uzun-video/theseus/fonts')
ANTON = FONTS + '/Anton-Regular.ttf'; FIRA = FONTS + '/FiraSans-SemiBold.ttf'
MODE = sys.argv[1]
GOLD = (222, 178, 92); CREAM = (239, 230, 212); NAVY = (14, 18, 32)

def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)

def load(name, w, h, fx=.5, fy=.5):
    im = Image.open(f'{IMG}/{name}').convert('RGB'); s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    x = int((im.width - w) * fx); y = int((im.height - h) * fy)
    return np.array(im.crop((x, y, x + w, y + h)))

class Plate:
    # bir görüntü + kayma; karakalem modunda önceden çizilmiş pozlar
    def __init__(self, name, w, h, fx=.5, fy=.5, margin=1.18, seed=0):
        self.w, self.h = w, h
        self.base = load(name, int(w * margin), int(h * margin), fx, fy)
        if MODE == 'karakalem':
            self.ch = Charcoal(self.base, seed=seed, poses=3)
        else:
            g = self.base.astype(np.float32) / 255
            gray = g.mean(2, keepdims=True)
            g = gray + (g - gray) * 0.55                     # solgun arşiv rengi
            g = g * np.array([1.05, 1.0, 0.9]) + 0.02
            g = (g - 0.5) * 1.12 + 0.5
            self.base = (np.clip(g, 0, 1) * 255).astype(np.uint8)
    def get(self, t, dur, z0, z1, px0=0.5, py0=0.5, px1=0.5, py1=0.5, k=0, reveal=1, tone=1):
        src = self.ch.draw(k, reveal, tone) if MODE == 'karakalem' else self.base
        u = ease(t / dur); z = z0 + (z1 - z0) * u
        cw, chh = src.shape[1] / z, src.shape[0] / z
        px = px0 + (px1 - px0) * u; py = py0 + (py1 - py0) * u
        x0 = (src.shape[1] - cw) * px; y0 = (src.shape[0] - chh) * py
        M = np.float32([[self.w / cw, 0, -x0 * self.w / cw], [0, self.h / chh, -y0 * self.h / chh]])
        return cv2.warpAffine(src, M, (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def paper(txt, n, wpx=720):
    lines = txt.split('\n'); f = ImageFont.truetype(MONOB, 34)
    hp = 46 * len(lines) + 50
    im = Image.new('RGBA', (wpx, hp), (238, 232, 214, 255)); d = ImageDraw.Draw(im)
    shown = txt[:n]; y = 26
    for ln in shown.split('\n'):
        d.text((30, y), ln, font=f, fill=(30, 28, 34)); y += 46
    # delikli kenar (teleks kâğıdı)
    for yy in range(14, hp, 28):
        d.ellipse((6, yy - 5, 16, yy + 5), fill=(200, 192, 176)); d.ellipse((wpx - 16, yy - 5, wpx - 6, yy + 5), fill=(200, 192, 176))
    return im

def paste(fr, im, x, y, shadow=True):
    base = Image.fromarray(fr)
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 110))
        base.paste(sh, (x + 10, y + 12), sh)
    base.paste(im, (x, y), im)
    return np.array(base)

def plate_label(fr, name, sub, x, y):
    base = Image.fromarray(fr); d = ImageDraw.Draw(base)
    f1 = ImageFont.truetype(ANTON, 54); f2 = ImageFont.truetype(FIRA, 26)
    w1 = d.textlength(name, font=f1); w2 = d.textlength(sub, font=f2); bw = int(max(w1, w2) + 60)
    d.rectangle((x, y, x + bw, y + 120), fill=NAVY); d.rectangle((x, y, x + 8, y + 120), fill=GOLD)
    d.text((x + 30, y + 10), name, font=f1, fill=GOLD); d.text((x + 30, y + 80), sub, font=f2, fill=CREAM)
    return np.array(base)

def cap(fr, txt):
    base = Image.fromarray(fr); d = ImageDraw.Draw(base); f = ImageFont.truetype(FIRA, 40)
    w = d.textlength(txt, font=f); x = (W - w) / 2; y = H - 120
    d.rounded_rectangle((x - 22, y - 12, x + w + 22, y + 58), 10, fill=(10, 12, 20, 200)); d.text((x, y), txt, font=f, fill=CREAM)
    return np.array(base)

def credit(fr, txt):
    base = Image.fromarray(fr); d = ImageDraw.Draw(base); f = ImageFont.truetype(FIRA, 20)
    w = d.textlength(txt, font=f); d.rectangle((W - w - 34, 22, W - 14, 56), fill=(10, 12, 20)); d.text((W - w - 24, 26), txt, font=f, fill=(200, 192, 176))
    return np.array(base)

def film(fr, i):
    if MODE == 'karakalem': return fr
    r = np.random.default_rng(i)
    g = fr.astype(np.float32) + r.normal(0, 9, (H, W, 1))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.35 * (((xx - W / 2) / W) ** 2 * 3 + ((yy - H / 2) / H) ** 2 * 3)
    g = g * vig[..., None] * (1 + 0.025 * np.sin(i * 1.7))      # hafif projektör titremesi
    return np.clip(g, 0, 255).astype(np.uint8)

Q = 'SORU: Forth Köprüsü üzerine\nbir şiir yazar mısın?'
A = 'CEVAP: Bu sefer beni sayma.\nHiç şiir yazamadım.'

def main(out):
    turing = Plate('turing1951.jpg', 900, H, .5, .3, margin=1.1, seed=1)
    oper = Plate('machine.jpg', W, H, .5, .5, margin=1.12, seed=2)
    human = Plate('typist.jpg', W // 2, H, .5, .35, margin=1.1, seed=3)
    mach = Plate('crt.jpg', W // 2, H, .42, .5, margin=1.1, seed=4)
    bg = np.zeros((H, W, 3), np.uint8)
    if MODE == 'karakalem':
        gr = grain(H, W, 99); pc = np.array([236, 230, 216], np.float32)
        bg = (pc[None, None, :] * (0.94 + 0.08 * gr[..., None])).clip(0, 255).astype(np.uint8)
    else:
        bg[:] = NAVY
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    D1, D2, D3 = 3.6, 3.6, 4.0
    N = int((D1 + D2 + D3) * FPS)
    for i in range(N):
        t = i / FPS; k = (i // 3) % 3
        if t < D1:
            rv = min(1, t / 1.2); tn = ease((t - 0.5) / 1.2)
            tp = turing.get(t, D1, 1.0, 1.08, .5, .3, .5, .2, k, rv if MODE == 'karakalem' else 1, tn if MODE == 'karakalem' else 1)
            fr = bg.copy(); fr[:, 160:160 + 900] = tp
            if MODE == 'karakalem':      # kenarları kâğıda yumuşakça karışsın
                yy, xx = np.mgrid[0:H, 0:900].astype(np.float32)
                m = np.clip(np.minimum(np.minimum(xx, 899 - xx), np.minimum(yy, H - 1 - yy) * 2) / 90, 0, 1)[..., None]
                fr[:, 160:1060] = (tp * m + bg[:, 160:1060] * (1 - m)).astype(np.uint8)
            if t > 1.4: fr = plate_label(fr, 'ALAN TURING', 'Taklit oyunu · 1950', 1160, 440)
            fr = cap(fr, '1950’de Turing basit bir oyun önerdi.')
            fr = credit(fr, 'Alan Turing · 1951 · kamu malı')
        elif t < D1 + D2:
            tt = t - D1
            fr = oper.get(tt, D2, 1.0, 1.12, .25, .5, .55, .45, k)
            n = int(len(Q) * ease((tt - 0.4) / 2.4))
            fr = paste(fr, paper(Q, n), 1100, 300)
            fr = cap(fr, 'Hakem yalnızca yazıyla soru soruyor.')
            fr = credit(fr, 'Manchester Baby (kopya) · kamu malı')
        else:
            tt = t - D1 - D2
            a = human.get(tt, D3, 1.05, 1.15, .5, .4, .5, .35, k)
            b = mach.get(tt, D3, 1.05, 1.15, .5, .5, .5, .55, (k + 1) % 3)
            fr = np.concatenate([a, b], 1).copy()
            fr[:, W // 2 - 3:W // 2 + 3] = (30, 28, 34) if MODE == 'karakalem' else GOLD
            base = Image.fromarray(fr); d = ImageDraw.Draw(base); f = ImageFont.truetype(ANTON, 120)
            for x, lab in ((W // 4, 'A'), (3 * W // 4, 'B')):
                d.ellipse((x - 80, 120, x + 80, 280), fill=NAVY, outline=GOLD, width=6); d.text((x, 200), lab, font=f, fill=GOLD, anchor='mm')
            fr = np.array(base)
            n = int(len(A) * ease((tt - 0.6) / 2.4))
            fr = paste(fr, paper(A, n, 680), W // 2 - 340, 560)
            fr = cap(fr, 'Biri insan, biri makine. Hangisi hangisi?')
            fr = credit(fr, 'Teleks operatörü · NARA  /  bellek tüpü · kamu malı')
        fr = film(fr, i)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    main(sys.argv[2])
