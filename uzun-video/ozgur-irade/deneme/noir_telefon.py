# Deneme (atılabilir): noir tarzında açılış. Karanlıkta telefon ışığında oturan biri, videoya dokunur;
# an geri sarılır, aynı dokunuş hızlanarak bin kere tekrarlanır; sonunda "BU VİDEOYU SEN Mİ AÇTIN?".
#   python3 noir_telefon.py out.mp4 [sure]
import sys, os, subprocess, tempfile, math
import numpy as np, cv2
cv2.setNumThreads(1)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ortak', 'noir'))
from noir import Kare, bos, poly, elips, dik, cizgi, yazi, kamera, aralik, ease, ALTIN, SOGUK, W, H
from figur import adam_oturan
from multiprocessing import Pool
FPS = 24
SURE = float(sys.argv[2]) if len(sys.argv) > 2 else 7.0

PX, PY = 1068, 452          # telefonun ortası
T_DOKUN, T_SAR0, T_SAR1, T_SAY1, T_YAZI = 1.9, 2.5, 3.2, 5.4, 5.0

def telefon(aci=-14):
    m = dik(PX - 34, PY - 62, PX + 34, PY + 62)
    sc = dik(PX - 28, PY - 54, PX + 28, PY + 54)
    M = cv2.getRotationMatrix2D((PX, PY), aci, 1.0)
    return cv2.warpAffine(m, M, (W, H)), cv2.warpAffine(sc, M, (W, H))

def sahne(t, parlaklik=1.0, dokunus=0.0):
    k = Kare(t, zemin_cizgi=800)
    # telefonun soğuk ışığı yüze doğru (koni) + uzakta tek sıcak lamba
    koni = poly([(PX, PY - 40), (PX, PY + 40), (860, 300), (900, 520)])
    k.isik(koni, SOGUK, 0.9 * parlaklik, 40, False)
    k.havuz(PX - 60, PY + 20, 260, 200, SOGUK, 0.25 * parlaklik)
    k.isik(poly([(300, 90), (340, 90), (520, 800), (60, 800)]), ALTIN, 0.18, 60)
    k.lamba(320, 96, ALTIN, 0.35)
    k.lamba(PX - 10, PY, SOGUK, 1.3 * parlaklik, ampul=False)
    adam, sandalye = adam_oturan(760, 760, 1.12, bakis=0.25, el=(PX - 18, PY + 52))
    k.silu(sandalye); k.silu(adam)
    gov, ekr = telefon()
    k.silu(gov)
    k.parla(ekr, SOGUK, 0.55 * parlaklik, 14)
    # ekranda oynat simgesi; dokununca halka yayılır
    oyn = poly([(PX - 12, PY - 18), (PX - 12, PY + 18), (PX + 18, PY)])
    M = cv2.getRotationMatrix2D((PX, PY), -14, 1.0); oyn = cv2.warpAffine(oyn, M, (W, H))
    k.boya(oyn, (0.08, 0.1, 0.16), 0.9 * (1 - dokunus))
    if dokunus > 0:
        r = 10 + 70 * dokunus
        hal = np.zeros((H, W), np.uint8); cv2.circle(hal, (PX, PY), int(r), 255, 4, cv2.LINE_AA)
        k.parla(hal, SOGUK, 0.9 * (1 - dokunus), 6)
    return k

def geri_sar(img, guc, t):
    """VHS geri sarma: yatay kayma bantları, tarama çizgileri, soluk renk."""
    if guc <= 0: return img
    out = img.copy()
    rng = np.random.default_rng(int(t * 48))
    for _ in range(int(6 + 10 * guc)):
        y0 = int(rng.integers(0, H - 40)); h = int(rng.integers(6, 40)); dx = int(rng.integers(-60, 60) * guc)
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], dx, axis=1)
    out[::3] = (out[::3] * (1 - 0.35 * guc)).astype(np.uint8)
    g = out.mean(axis=2, keepdims=True)
    out = (out * (1 - 0.5 * guc) + g * 0.5 * guc).astype(np.uint8)
    return out

def kare(t):
    u = t / SURE
    if t < T_SAR0:
        d = aralik(t, T_DOKUN, T_DOKUN + 0.5) if t >= T_DOKUN else 0.0
        img = sahne(t, 1.0 + 0.5 * d * (1 - d), d).bitir()
        img = kamera(img, 1.0 + 0.10 * ease(t / T_SAR0), 980, 470)
    elif t < T_SAR1:
        # zaman geri akar: dokunuş geri alınır
        g = 1 - abs((t - T_SAR0) / (T_SAR1 - T_SAR0) * 2 - 1)
        tt = T_DOKUN + 0.5 - (t - T_SAR0) / (T_SAR1 - T_SAR0) * 0.9
        d = aralik(tt, T_DOKUN, T_DOKUN + 0.5)
        img = kamera(sahne(t, 1.0, d).bitir(), 1.1 - 0.06 * ease((t - T_SAR0) / (T_SAR1 - T_SAR0)), 980, 470)
        img = geri_sar(img, 0.4 + 0.6 * g, t)
    else:
        # bin kere: aynı dokunuş giderek hızlanır; arkasında hayalet kopyalar
        s = (t - T_SAR1) / (T_SAY1 - T_SAR1)
        n = 1 if s <= 0 else int(min(1000, round(1000 ** min(1.0, s))))
        hiz = 1.6 + 26 * s ** 2
        faz = ((t - T_SAR1) * hiz) % 1.0
        d = aralik(faz, 0.15, 0.6)
        k = sahne(t, 1.0 + 0.4 * d * (1 - d), d)
        img = k.bitir().astype(np.float32)
        # hayalet: aynı anın üst üste binen kopyaları
        for j, (dx, dy, a) in enumerate(((-26, -8, .16), (24, 6, .12), (-52, 10, .08))):
            M = np.float32([[1, 0, dx * (0.3 + s)], [0, 1, dy * (0.3 + s)]])
            img = img * (1 - a * min(1, 0.4 + s)) + cv2.warpAffine(img, M, (W, H)) * a * min(1, 0.4 + s)
        img = np.clip(img, 0, 255).astype(np.uint8)
        img = kamera(img, 1.04 + 0.05 * ease(s), 960, 500)
        # sayaç
        from PIL import Image, ImageDraw, ImageFont
        pim = Image.fromarray(img); dr = ImageDraw.Draw(pim)
        f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'theseus', 'fonts', 'Anton-Regular.ttf'), 120)
        a_say = 1 - aralik(t, T_YAZI + 0.2, T_YAZI + 0.7)
        if a_say > 0:
            c = tuple(int(255 * v * a_say + 10 * (1 - a_say)) for v in ALTIN)
            dr.text((1560, 150), f'{n}', font=f, fill=c, anchor='mm')
            f2 = ImageFont.truetype(f.path, 38); dr.text((1560, 236), 'KERE', font=f2, fill=tuple(int(v * 0.8) for v in c), anchor='mm')
        if t >= T_YAZI:
            a = aralik(t, T_YAZI, T_YAZI + 0.6)
            f3 = ImageFont.truetype(f.path, 104)
            ov = Image.new('RGBA', pim.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
            do.rectangle((0, 0, W, H), fill=(4, 5, 9, int(140 * a)))
            do.text((W / 2 + 4, H / 2 + 8), 'BU VİDEOYU SEN Mİ AÇTIN?', font=f3, fill=(0, 0, 0, int(200 * a)), anchor='mm')
            do.text((W / 2, H / 2), 'BU VİDEOYU SEN Mİ AÇTIN?', font=f3, fill=(240, 210, 150, int(255 * a)), anchor='mm')
            pim = Image.alpha_composite(pim.convert('RGBA'), ov).convert('RGB')
        img = np.array(pim)
    return img

def _yaz(a):
    i, yol = a
    cv2.imwrite(yol, cv2.cvtColor(kare(i / FPS), cv2.COLOR_RGB2BGR)); return yol

if __name__ == '__main__':
    out = sys.argv[1]
    if out.endswith('.png'):
        cv2.imwrite(out, cv2.cvtColor(kare(float(sys.argv[2])), cv2.COLOR_RGB2BGR)); sys.exit()
    d = tempfile.mkdtemp(prefix='noirtel_')
    with Pool(4) as p: list(p.imap_unordered(_yaz, [(i, f'{d}/{i:05d}.png') for i in range(int(SURE * FPS))], chunksize=2))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{d}/%05d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', out], check=True)
    subprocess.run(['rm', '-rf', d])
