# 2. kayıt (13 Ara) için olay zamanları kelimelere göre kaydırıldı; geri kalanı galileo_tablo2.py ile aynı
# Galileo Short, sakin kurgu: 6 tablo/belge, her biri 6-9 sn, kesme yalnız hikâye dönüm noktalarında.
# galileo_tablo.py'nin görsel, yazı ve altyazı araçlarını kullanır.
#   python3 galileo_tablo2.py kontak out.jpg
#   python3 galileo_tablo2.py video out.mp4 [zaman.json] [ses]
import sys, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw
import galileo_tablo as g
from galileo_tablo import W, H, FPS, ANTON, KREM, ar, ease, font

# (satırlar, görsel, kip, başlangıç (fx,fy,z), bitiş (fx,fy,z), olaylar)
# olay: (satır, satır içi oran, tür, metin, ek)  tür: etiket(ek=bitiş satırı/oranı) | damga(ek=y) | vurgu(ek=dikdörtgenler)
BLOK = [
    (('L1', 'L2', 'L3'), 'fleury', 'kb', (.40, .56, 2.3), (.45, .55, 1.0),
     [('L1', .53, 'damga', 'HİÇ SÖYLEMEDİ', 1000, ('L3', .0)), ('L3', .35, 'etiket', '1633 · ROMA', None)]),
    (('L4', 'L5'), 'jacquand', 'kb', (.40, .45, 1.15), (.22, .44, 1.9), []),
    (('L6',), 'banti', 'kb', (.30, .48, 1.25), (.33, .45, 1.6),
     [('L6', .47, 'damga', 'KAYITLARDA YOK', 990, ('L6', .85)), ('L6', .85, 'damga', 'BİYOGRAFİDE DE YOK', 990)]),
    (('L7',), 'baretti_p52', 'kb', (.5, .32, 1.05), (.6, .6, 1.38),
     [('L7', .11, 'etiket', '1757 · LONDRA', ('L7', .6)),
      ('L7', .45, 'vurgu', None, [(.75, .583, .975, .607), (.17, .608, .68, .632)]),
      ('L7', .80, 'etiket', '115 YIL SONRA', None)]),
    (('L8',), 'bruno_stake', 'kb', (.60, .30, 1.45), (.60, .42, 1.05),
     [('L8', .62, 'etiket', 'GIORDANO BRUNO · 1600', None)]),
    (('L9',), 'sustermans', 'kb', (.5, .32, 1.25), (.5, .21, 2.2), []),
]

# --- Shorts güvenli alanı (13 Ara, Ömer'in telefon ekran görüntüsü): üstteki ~240 px durum çubuğu ve YouTube
# düğmelerinin altında kalıyor, kenarlar telefonda ~45 px kırpılıyor, altta kanal adı/başlık ~1580 px'ten başlıyor.
# Rozet aşağı ve içeri, etiketler 470'e, altyazı 1500'den 1230'a, damgalar altyazının üstüne alındı.
from PIL import ImageFilter
ETIKET_Y = 470
def ust_katman_guvenli(img, T, toplam, obek, kart=False):
    im = Image.fromarray(img).convert('RGBA'); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    dr.rectangle([0, 0, W, 8], fill=(255, 255, 255, 50)); dr.rectangle([0, 0, int(W * min(T / toplam, 1)), 8], fill=g.ALTIN + (230,))
    if not kart:
        f = font(g.CARDO, 36); x = 82
        for ch in 'BALDIRAN':
            dr.text((x, 248), ch, font=f, fill=KREM + (200,), anchor='ls'); x += dr.textlength(ch, font=f) + 6
        fb = font(g.FIRAB, 28); txt = 'YANLIŞ BİLİNENLER #6'; tw = dr.textlength(txt, font=fb)
        dr.rounded_rectangle([78, 264, 78 + tw + 34, 310], radius=23, fill=(10, 10, 14, 130), outline=g.ALTIN + (200,), width=2)
        dr.text((95, 287), txt, font=fb, fill=g.ALTIN + (230,), anchor='lm')
        gg = [o for o in obek if o['bas'] <= T < o['son'] + .12]
        if gg:
            txt = gg[-1]['metin']; fc = font(g.FIRAB, 64); Y0 = 1230
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((W / 2 + 3, Y0 + 5), txt, font=fc, fill=(0, 0, 0, 240), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 240))
            lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(5))); dr = ImageDraw.Draw(lay)
            dr.text((W / 2, Y0), txt, font=fc, fill=(255, 255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(20, 20, 20, 255))
    return np.array(Image.alpha_composite(im, lay).convert('RGB'))
g.ust_katman = ust_katman_guvenli

def _zaman_haritasi(z):
    return {s['id']: (s['bas'], s['son']) for s in z['satirlar']}

def _olay_t(zh, sat, oran):
    a, b = zh[sat]; return a + (b - a) * oran

def blok_kare(blk, z, T):
    sats, ad, kip, A, B, olaylar = blk
    zh = _zaman_haritasi(z)
    t0, t1 = zh[sats[0]][0], zh[sats[-1]][1]
    u = (T - t0) / max(t1 - t0, 1e-6)
    u = ease(u) * .6 + u * .4
    fx, fy, zz = (A[i] + (B[i] - A[i]) * u for i in range(3))
    src = g.gorsel(ad) if kip == 'kb' else g.cerceve_kaynak(ad)
    img, M = g.kb_kare(src, fx, fy, zz)
    for o in olaylar:
        if o[2] != 'vurgu': continue
        ts = _olay_t(zh, o[0], o[1]); ov = img.copy(); hh, ww = src.shape[:2]
        for k, (x0, y0, x1, y1) in enumerate(o[4]):
            q = ar(T, ts + k * .5, ts + k * .5 + .5)
            if q <= 0: continue
            p0 = M @ np.array([x0 * ww, y0 * hh, 1]); p1 = M @ np.array([x1 * ww, y1 * hh, 1])
            cv2.rectangle(ov, (int(p0[0]), int(p0[1])), (int(p0[0] + (p1[0] - p0[0]) * q), int(p1[1])), (240, 196, 50), -1)
        img = cv2.addWeighted(ov, .42, img, .58, 0)
    img = g.renk(img)
    Y = g.Yazi(img)
    for o in olaylar:
        ts = _olay_t(zh, o[0], o[1])
        if o[2] == 'etiket':
            te = _olay_t(zh, *o[4]) if o[4] else 1e9
            q = ar(T, ts, ts + .35) * (1 - ar(T, te - .3, te))
            if q > 0:
                lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); fs = font(ANTON, 88)
                bx = d.textbbox((W / 2, ETIKET_Y), o[3], font=fs, anchor='mm')
                d.rounded_rectangle([bx[0] - 34, bx[1] - 26, bx[2] + 34, bx[3] + 26], radius=14, fill=(8, 8, 12, int(150 * q)))
                Y.im = Image.alpha_composite(Y.im, lay)
                Y.t(o[3], W / 2, ETIKET_Y + 18 * (1 - q), ANTON, 88, KREM, q)
        elif o[2] == 'damga' and T >= ts:
            te = _olay_t(zh, *o[5]) if len(o) > 5 else 1e9
            q = ease((T - ts) / .16); k = min(1, (T - ts) / .08) * (1 - ar(T, te - .3, te))
            Y.damga(o[3], W / 2, o[4], 92, 1.4 - .4 * q, k)
    return Y.np()

def kare(z, ob, T):
    zh = _zaman_haritasi(z)
    if T >= zh['KART'][0]:
        img = g.KART(T - zh['KART'][0], zh['KART'][1] - zh['KART'][0]); kart = True
    else:
        blk = [b for b in BLOK if zh[b[0][0]][0] <= T] [-1]
        img = blok_kare(blk, z, T); kart = False
    return g.ust_katman(img, T, z['toplam'], ob, kart)

def video(z, out, ses=None):
    ob = g.obekler(z); n = int(round(z['toplam'] * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if ses: cmd += ['-i', ses, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-crf', '20', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(kare(z, ob, f / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    a = sys.argv[1:]
    z = json.load(open(a[2])) if a[0] == 'video' and len(a) > 2 and a[2] != '-' else g.tahmini_zaman()
    if a[0] == 'kontak':
        ob = g.obekler(z); ims = []
        for T in np.arange(0.3, z['toplam'], 1.5):
            ims.append(cv2.resize(kare(z, ob, float(T)), (216, 384)))
        while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(a[1], quality=60)
    elif a[0] == 'video':
        video(z, a[1], a[3] if len(a) > 3 else None)
