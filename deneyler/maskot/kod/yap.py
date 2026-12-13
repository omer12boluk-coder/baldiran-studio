# Maskot önizlemeleri: profil (2 varyasyon), kapak (2), video karesi. Kullanım: python3 yap.py bust_prefix cikti_klasoru
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokrates import *
from PIL import ImageDraw, ImageFont
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)

pre, OUT = sys.argv[1], sys.argv[2]
SK = Sokrates(pre + '_rgb.png', pre + '_mask.png', poses=3)

def scaled(sc, k=0):
    d = SK.dep(k)
    m = SK.m * np.maximum(SK.fade, 0)
    nw, nh = int(SK.w * sc), int(SK.h * sc)
    return cv2.resize(d, (nw, nh), interpolation=cv2.INTER_AREA), cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA)

def smudge(h, w, cx, cy, rx, ry, seed=5, amt=0.8):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    e = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    gr = grain(h, w, seed)
    sm = np.clip((1.3 - e) / 0.75, 0, 1) ** 1.6
    wp = cv2.GaussianBlur(np.random.default_rng(seed).standard_normal((h, w, 2)).astype(np.float32), (0, 0), 40) * 70
    sm = cv2.remap(sm, xx + wp[..., 0], yy + wp[..., 1], cv2.INTER_LINEAR)
    # parmakla dağıtılmış kömür + birkaç kaba tarama
    hh = np.zeros((h, w), np.float32); r = np.random.default_rng(seed + 1)
    for _ in range(int(h * w / 2500)):
        x, y = r.uniform(0, w), r.uniform(0, h); l = r.uniform(12, 40) * h / 800; a = np.radians(r.normal(55, 18))
        cv2.line(hh, (int(x - np.cos(a) * l), int(y - np.sin(a) * l)), (int(x + np.cos(a) * l), int(y + np.sin(a) * l)), float(r.uniform(.3, .9)), 2, cv2.LINE_AA)
    return np.clip(sm * amt * (0.6 + 0.55 * gr) + hh * sm * 0.18, 0, 1)

def place(bg, sc, x, y, k=0, halo=None, spr=None, spr_rev=1.0):
    d, m = scaled(sc, k)
    H, W = bg.shape[:2]
    mm = np.zeros((H, W), np.float32)
    y0, x0 = max(0, y), max(0, x); y1, x1 = min(H, y + m.shape[0]), min(W, x + m.shape[1])
    mm[y0:y1, x0:x1] = m[y0 - y:y1 - y, x0 - x:x1 - x]
    mm = cv2.GaussianBlur(mm, (0, 0), 2)
    if halo is not None:
        # büstün içi silgiyle açılır: smudge yalnız arkasında kalır
        bg = ink_on(bg, halo * (1 - mm), INK, 0, 0)
    if spr is not None:
        # baldıran dalı başın ARKASINDA: kulağın arkasından çıkıyor
        S2, sx, sy = spr[:3]
        ink, leaf, hl = sprig(S2, k=k % 3)
        if len(spr) > 3 and spr[3]: ink, leaf, hl = ink[:, ::-1].copy(), leaf[:, ::-1].copy(), hl[:, ::-1].copy()
        if spr_rev < 1:
            yy, xx = np.mgrid[0:S2, 0:S2].astype(np.float32)
            prog = (xx / S2 * 0.6 + (1 - yy / S2) * 0.8) / 1.4
            gm = np.clip((spr_rev * 1.15 - prog) * 8, 0, 1); ink, leaf, hl = ink * gm, leaf * gm, hl * gm
        cut = 1 - mm[max(0, sy):sy + S2, max(0, sx):sx + S2]
        pad = lambda a: a[max(0, -sy):max(0, -sy) + cut.shape[0], max(0, -sx):max(0, -sx) + cut.shape[1]] * cut
        X, Y = max(0, sx), max(0, sy)
        bg = ink_on(bg, pad(leaf) * 0.85, LEAF, X, Y)
        bg = ink_on(bg, pad(hl), PAPER * 1.02, X, Y)
        bg = ink_on(bg, pad(ink), INK, X, Y)
    return ink_on(bg, d, INK, x, y)

def circle_view(img, ring=True):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt((xx - w / 2) ** 2 + (yy - h / 2) ** 2)
    a = np.clip(w / 2 - r, 0, 1.5) / 1.5
    out = img * a[..., None] + (1 - a[..., None]) * np.array([1, 1, 1], np.float32)
    return out

# ---------------- PROFİL ----------------
def profile(sprig_on, k=0):
    S = 800
    bg = paper(S, S, 3)
    sc = 760 / SK.h * 1.02
    bw = int(SK.w * sc)
    x, y = (S - bw) // 2 - 25, 40
    halo = smudge(S, S, S * 0.5, S * 0.42, S * 0.42, S * 0.5, seed=11, amt=0.85)
    bg = place(bg, sc, x, y, k, halo, (500, 340, 120) if sprig_on else None)
    return bg

for nm, sp in (('A_sade', False), ('B_baldiran', True)):
    p = profile(sp)
    Image.fromarray(to8(p)).save(f'{OUT}/profil_{nm}_800.png')
    Image.fromarray(to8(circle_view(p))).save(f'{OUT}/profil_{nm}_yuvarlak.png')

# ---------------- KAPAK ----------------
def cover(sprig_on):
    W, H = 1280, 720
    bg = paper(H, W, 5)
    sc = 980 / SK.h
    halo = smudge(H, W, 990, 330, 420, 480, seed=21, amt=0.9)
    bx = 990 - int(SK.w * sc) // 2
    bg = place(bg, sc, bx, 30, 0, halo, (560, 375, -28, True) if sprig_on else None)
    im = Image.fromarray(to8(bg)); dr = ImageDraw.Draw(im)
    ink = tuple(int(c * 255) for c in INK)
    dr.text((60, 120), 'YAPAY ZEKÂ', font=F('Anton-Regular.ttf', 74), fill=ink)
    dr.text((56, 205), 'SENİ', font=F('Anton-Regular.ttf', 190), fill=ink)
    dr.text((56, 410), 'ANLIYOR MU?', font=F('Anton-Regular.ttf', 124), fill=ink)
    # el çizimi alt çizgi, baldıran yeşili
    lc = tuple(int(c * 255) for c in LEAF)
    r = np.random.default_rng(4)
    for o in range(3):
        pts = [(60 + i * 30, 610 + o * 4 + r.normal(0, 2)) for i in range(18)]
        dr.line(pts, fill=lc, width=6, joint='curve')
    return im

cover(False).save(f'{OUT}/kapak_A_sade.png')
cover(True).save(f'{OUT}/kapak_B_baldiran.png')

# ---------------- VİDEO KARESİ ----------------
def vframe(k=0, reveal=1.0, sprig_rev=1.0, text_rev=1.0):
    W, H = 1920, 1080
    bg = paper(H, W, 9)
    sc = 1000 / SK.h
    halo = smudge(H, W, 560, 470, 430, 520, seed=31, amt=0.8 * min(1, reveal * 1.2))
    nw = int(SK.w * sc)
    SKd = SK.dep(k, reveal=reveal)
    m0 = SK.m * np.maximum(SK.fade, 0)
    d = cv2.resize(SKd, (nw, int(SK.h * sc)), interpolation=cv2.INTER_AREA)
    m = cv2.resize(m0, (nw, int(SK.h * sc)), interpolation=cv2.INTER_AREA)
    x, y = 560 - nw // 2, 60
    mm = np.zeros((H, W), np.float32); mm[y:y + m.shape[0], x:x + nw] = m
    mm = cv2.GaussianBlur(mm, (0, 0), 2)
    bg = ink_on(bg, halo * (1 - mm), INK)
    if sprig_rev > 0:
        S2, sx, sy = 700, x + 330, 40
        ink, leaf, hl = sprig(S2, k=k % 3)
        yy, xx = np.mgrid[0:S2, 0:S2].astype(np.float32)
        prog = (xx / S2 * 0.6 + (1 - yy / S2) * 0.8) / 1.4          # dal dipten uca doğru büyür
        gm = np.clip((sprig_rev * 1.15 - prog) * 8, 0, 1) * (1 - mm[sy:sy + S2, sx:sx + S2])
        bg = ink_on(bg, leaf * 0.85 * gm, LEAF, sx, sy)
        bg = ink_on(bg, hl * gm, PAPER * 1.02, sx, sy)
        bg = ink_on(bg, ink * gm, INK, sx, sy)
    bg = ink_on(bg, d, INK, x, y)
    im = Image.fromarray(to8(bg))
    if text_rev > 0:
        lay = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(lay)
        dr.text((1080, 330), 'Bir makine', font=F('Cardo-Italic.ttf', 84), fill=255)
        dr.text((1080, 430), '“anlıyorum” derse,', font=F('Cardo-Italic.ttf', 84), fill=255)
        dr.text((1080, 560), 'ona inanır mısın?', font=F('Cardo-Bold.ttf', 96), fill=255)
        dr.text((1084, 760), '— SOKRATES SORUYOR', font=F('FiraSans-SemiBold.ttf', 34), fill=255)
        a = np.array(lay, np.float32) / 255 * min(1, text_rev)
        arr = np.array(im, np.float32) / 255
        arr = ink_on(arr, a, INK)
        im = Image.fromarray(to8(arr))
    return im

if __name__ == '__main__' and len(sys.argv) > 3 and sys.argv[3] == 'klip':
    import subprocess
    out = f'{OUT}/video_cizilerek_belirme.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-',
                          '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    N = 24 * 7
    for i in range(N):
        t = i / 24
        im = vframe(k=(i // 2) % 3, reveal=min(1, t / 2.6), sprig_rev=np.clip((t - 2.4) / 1.6, 0, 1), text_rev=np.clip((t - 3.8) / 0.8, 0, 1))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
else:
    vframe().save(f'{OUT}/video_karesi.png')
