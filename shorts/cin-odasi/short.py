# Baldıran · Çin Odası Short (uzun videonun ELİZA bölümü) — Ömer'in temizlenmiş sesi + kamu malı tablolar.
# Görsel ancak o şey söylenirken ekranda: telefon (tek modern öğe) Vermeer'in "Aşk Mektubu"nun üstünde,
# ELİZA'yı yazan Weizenbaum, ELİZA ekranı, dikey terminal, sekreterin sözü Hammershøi'nin kapısında.
# Araçlar galileo_tablo.py'den (kb_kare, cerceve_kaynak, renk, Yazi), telefon/terminal uzun videonun sohbet.py'sinden.
#   python3 short.py kontak out.jpg [t1,t2,...]
#   python3 short.py kare T out.jpg
#   python3 short.py video out.mp4 [ses]
#   python3 short.py olaylar        -> animasyon sesleri için (saniye, tür) listesi (JSON)
import sys, os, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

KOK = '/mnt/project-files/baldiran/cin-odasi-short'
REPO = os.path.dirname(os.path.abspath(__file__)) + '/../..'
os.environ['IMGDIR'] = KOK + '/img'          # uzun videonun görsellerinin küçültülmüş kopyaları (repoya girmez)
os.environ['FONTDIR'] = '/mnt/project-files/baldiran/galileo/kod/fonts'
sys.path.insert(0, '/mnt/project-files/baldiran/galileo/kod')
sys.path.insert(0, REPO + '/uzun-video/cin-odasi/montaj')
import galileo_tablo as g
import sohbet
from galileo_tablo import W, H, FPS, ANTON, CARDO, CARDOI, FIRAB, KREM, ALTIN, ar, ease, font

K = json.load(open(KOK + '/ses/kurgu.json'))
P = {p['id']: p for p in K['parcalar']}
TOPLAM = K['toplam']

# ------------------------------------------------------------ kelimeler: whisper zamanı + senaryodaki doğru yazım
def kelimeler():
    out = []
    for p in K['parcalar']:
        m = []
        for b, s, w in p['kelimeler']:
            if m and (w.startswith("'") or (m[-1][2] == 'iki' and w == 'de')):
                m[-1] = [m[-1][0], s, m[-1][2] + w]
            else: m.append([b, s, w])
        dogru = p['metin'].split()
        assert len(dogru) == len(m), (p['id'], dogru, [x[2] for x in m])
        for d, (b, s, _) in zip(dogru, m):
            out.append({'id': p['id'], 'w': d, 'bas': b, 'son': max(s, b + .1)})
    return out
KEL = kelimeler()
def kt(pid, i): return [k for k in KEL if k['id'] == pid][i]['bas']
def ks(pid, i): return [k for k in KEL if k['id'] == pid][i]['son']

def obekler():
    out = []
    for pid in P:
        kel = [k for k in KEL if k['id'] == pid]; i = 0
        while i < len(kel):
            j = min(i + 2, len(kel))
            for q in range(i, j):
                if kel[q]['w'].endswith(('.', '?', ',', ':', '”')): j = q + 1; break
            gg = kel[i:j]
            out.append({'metin': ' '.join(x['w'] for x in gg).replace('“', '').replace('”', ''), 'bas': gg[0]['bas'], 'son': gg[-1]['son']}); i = j
    return out
OB = obekler()

# ------------------------------------------------------------ zaman çapaları
MSG1 = 'Bugün çok kötü geçti. Kimseye anlatamıyorum…'; AI1 = 'Seni çok iyi anlıyorum.'
T_ELIZA = kt('P2', 12) - .12                 # "ELİZA adında"
T_WEIZ = kt('P2', 7) - .15                   # "1960'larda Joseph Weizenbaum"
T_TERM = kt('P2', 29) - .1                   # "Örneğin"
T_SOZ = kt('P3', 21) - .25                   # sekreterin sözü: "Biraz odadan çıkar mısın?"
TB = {'P1': 0.0, 'P2w': T_WEIZ, 'P2e': T_ELIZA, 'P2t': T_TERM, 'P3': P['P3']['bas'] - .2, 'P3s': T_SOZ,
      'P4a': P['P4a']['bas'] - .2, 'P4b': P['P4b']['bas'] - .25}
SIRA = list(TB)
TERM = [('ELIZA  -  MIT  -  1966', -1, -1), ('', -1, -1),
        ('> ANNEMLE KAVGA ETTIM', kt('P2', 31), ks('P2', 33)),
        ('', -1, -1),
        ('ELIZA: BANA BIRAZ', kt('P2', 37), ks('P2', 38)),
        ('AILENDEN BAHSEDER', kt('P2', 39), ks('P2', 40)),
        ('MISIN?', kt('P2', 41), ks('P2', 41) - .05)]
TEL1 = [('yaz', MSG1, kt('P1', 4), ks('P1', 7)), ('akis', AI1, kt('P1', 11), ks('P1', 14))]
TEL2 = [('gecmis', 'sen', MSG1), ('gecmis', 'o', AI1), ('vurgu', kt('P4b', 3) - TB['P4b'])]   # "beni anlıyor"da balon parlar
T_KANIT = kt('P4b', 9)

def blok(T):
    i = 0
    for k, n in enumerate(SIRA):
        if TB[n] <= T: i = k
    t1 = TB[SIRA[i + 1]] if i + 1 < len(SIRA) else TOPLAM
    return SIRA[i], TB[SIRA[i]], t1

# ------------------------------------------------------------ çizim yardımcıları
def karart(img, q):
    return (img.astype(np.float32) * (1 - q)).astype(np.uint8)
def zemin(ad, kip, A, B, u):
    u = ease(u) * .55 + u * .45
    fx, fy, z = (A[k] + (B[k] - A[k]) * u for k in range(3))
    src = g.gorsel(ad) if kip == 'kb' else g.cerceve_kaynak(ad)
    return g.kb_kare(src, fx, fy, z)[0]

def etiket(Y, txt, q, y=470, boy=84):
    if q <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); fs = font(ANTON, boy)
    bx = d.textbbox((W / 2, y), txt, font=fs, anchor='mm')
    d.rounded_rectangle([bx[0] - 34, bx[1] - 26, bx[2] + 34, bx[3] + 26], radius=14, fill=(8, 8, 12, int(150 * q)))
    Y.im = Image.alpha_composite(Y.im, lay)
    Y.t(txt, W / 2, y + 18 * (1 - q), ANTON, boy, KREM, q)

def sar(txt, fs, genis):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1))); sat = ['']
    for w in txt.split():
        s = (sat[-1] + ' ' + w).strip()
        if d.textlength(s, font=fs) > genis and sat[-1]: sat.append(w)
        else: sat[-1] = s
    return sat

def soz_karti(Y, T):
    """Sekreterin sözü: söylendikçe satır satır belirir."""
    satir = [('“Biraz odadan', kt('P3', 21)), ('çıkar mısın?', kt('P3', 23)),
             ('ELİZA ile yalnız', kt('P3', 25)), ('konuşmak istiyorum.”', kt('P3', 28))]
    y0 = 760; lh = 104
    for k, (s, t0) in enumerate(satir):
        q = ar(T, t0 - .1, t0 + .25)
        Y.t(s, W / 2, y0 + k * lh + 12 * (1 - q), CARDOI, 84, KREM, q, golge=12)
    q = ar(T, kt('P3', 21) + .2, kt('P3', 21) + .6)
    Y.t('— Weizenbaum’un sekreteri', W / 2, y0 + 4 * lh + 30, CARDO, 46, ALTIN, q, golge=10)

def terminal_dikey(Wt, Ht, satirlar, t):
    f = sohbet.FM(54); lh = 82
    lay = Image.new('RGB', (Wt, Ht), (2, 10, 4)); d = ImageDraw.Draw(lay)
    x0, y = 110, 560; son = None
    for metin, t0, t1 in satirlar:
        if t0 >= 0 and t < t0: break
        n = len(metin) if t >= t1 or t0 < 0 else int(len(metin) * (t - t0) / max(0.1, t1 - t0))
        d.text((x0, y), metin[:n], font=f, fill=sohbet.GREEN); son = (x0 + f.getlength(metin[:n]), y); y += lh
    if son and int(t * 2) % 2 == 0: d.rectangle((son[0] + 6, son[1] + 6, son[0] + 36, son[1] + 62), fill=sohbet.GREEN)
    glow = lay.filter(ImageFilter.GaussianBlur(7))
    return Image.blend(lay, Image.eval(glow, lambda v: min(255, v * 2)), 0.35)
sohbet.terminal_img = terminal_dikey

def telefon(img, olaylar, t, dur, z0=.66, z1=.70):
    fr = sohbet.draw_phone(Image.fromarray(img), olaylar, t, dur, cx=.5, z0=z0, z1=z1, odak=None, saat='02:00')
    return np.array(fr)

# ------------------------------------------------------------ kareler
def kare_blok(ad, T, t0, t1):
    u = (T - t0) / max(t1 - t0, 1e-6)
    if ad == 'P1':      # gece, Vermeer'in mektup okuyan kadını, önünde telefon
        img = karart(g.renk(zemin('vermeer', 'kb', (.55, .55, 1.3), (.55, .56, 1.45), u)), .5)
        img = telefon(img, TEL1, T - t0, t1 - t0)
        Y = g.Yazi(img)
        q = ar(T, 0, .25) * (1 - ar(T, kt('P1', 3) - .1, kt('P1', 3) + .25))
        Y.t('SENİ ANLIYOR MU?', W / 2, 720, ANTON, 112, KREM, q, golge=16)
        return Y.np()
    if ad == 'P2w':     # 1960'larda Joseph Weizenbaum
        img = g.renk(zemin('weiz', 'cer', (.5, .5, 1.0), (.5, .47, 1.1), u))
        Y = g.Yazi(img)
        etiket(Y, "1960'LAR", ar(T, kt('P2', 7), kt('P2', 7) + .3) * (1 - ar(T, kt('P2', 8) - .3, kt('P2', 8))))
        etiket(Y, 'JOSEPH WEIZENBAUM', ar(T, kt('P2', 8), kt('P2', 8) + .3))
        return Y.np()
    if ad == 'P2e':     # ELİZA adında basit bir program ... soruya çeviriyordu
        img = g.renk(zemin('eliza', 'cer', (.5, .5, 1.0), (.5, .5, 1.12), u))
        Y = g.Yazi(img)
        etiket(Y, 'ELİZA · MIT · 1966', ar(T, t0 + .1, t0 + .4) * (1 - ar(T, kt('P2', 18) - .4, kt('P2', 18))))
        return Y.np()
    if ad == 'P2t':     # Örneğin sen "Annemle kavga ettim" yazıyorsun ...
        img = g.renk(zemin('eliza', 'cer', (.5, .5, 1.12), (.5, .5, 1.14), u))
        fr = sohbet.draw_terminal(Image.fromarray(img), TERM, T, t0)
        return np.array(fr)
    if ad == 'P3':      # sekreter programın nasıl yazıldığını görmüştü
        img = g.renk(zemin('weiz', 'cer', (.5, .5, 1.05), (.5, .44, 1.28), u))
        return img
    if ad == 'P3s':     # "Biraz odadan çıkar mısın?" — Hammershøi'nin açık kapıları
        img = karart(g.renk(zemin('kapi', 'kb', (.5, .5, 1.0), (.52, .5, 1.1), u)), .64)
        Y = g.Yazi(img); soz_karti(Y, T); return Y.np()
    if ad == 'P4a':     # anlaşıldığımızı hissediyoruz: mektubu tutan kadının yüzü
        return g.renk(zemin('vermeer', 'kb', (.57, .52, 2.0), (.58, .5, 2.4), u))
    if ad == 'P4b':     # o gece ikide "beni anlıyor" -> kanıt değil
        img = karart(g.renk(zemin('vermeer', 'kb', (.55, .55, 1.45), (.55, .55, 1.55), u)), .5)
        img = telefon(img, TEL2, T - t0, t1 - t0, .68, .72)
        Y = g.Yazi(img)
        if T >= T_KANIT:
            q = ease((T - T_KANIT) / .16); Y.damga('KANIT DEĞİL', W / 2, 700, 118, 1.4 - .4 * q, min(1, (T - T_KANIT) / .08))
        return Y.np()

GECIS = .25
def kare_ham(T):
    ad, t0, t1 = blok(T)
    img = kare_blok(ad, T, t0, t1)
    if T - t0 < GECIS and t0 > 0:
        i = SIRA.index(ad); onceki = SIRA[i - 1]
        img2 = kare_blok(onceki, T, TB[onceki], t0)
        img = cv2.addWeighted(img2, 1 - ease((T - t0) / GECIS), img, ease((T - t0) / GECIS), 0)
    return img

def ust_katman(img, T):
    im = Image.fromarray(img).convert('RGBA'); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    dr.rectangle([0, 0, W, 8], fill=(255, 255, 255, 50)); dr.rectangle([0, 0, int(W * min(T / TOPLAM, 1)), 8], fill=ALTIN + (230,))
    f = font(CARDO, 36); x = 82
    for ch in 'BALDIRAN':
        dr.text((x, 248), ch, font=f, fill=KREM + (200,), anchor='ls'); x += dr.textlength(ch, font=f) + 6
    soz = T_SOZ <= T < P['P3']['son'] + .3          # sözün kendisi ekranda yazılıyken altyazı yok
    gg = [o for o in OB if o['bas'] <= T < o['son'] + .12]
    if gg and not soz:
        txt = gg[-1]['metin']; fc = font(FIRAB, 64); Y0 = 1545
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((W / 2 + 3, Y0 + 5), txt, font=fc, fill=(0, 0, 0, 240), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 240))
        lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(5))); dr = ImageDraw.Draw(lay)
        dr.text((W / 2, Y0), txt, font=fc, fill=(255, 255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(20, 20, 20, 255))
    return np.array(Image.alpha_composite(im, lay).convert('RGB'))

def kare(T): return ust_katman(kare_ham(T), T)

# ------------------------------------------------------------ animasyon sesi olayları (ekrandaki harfle aynı kare)
def olaylar():
    ev = []
    _, m, t0, t1 = TEL1[0]; n = len(m)
    ev += [(t0 + (t1 - t0) * k / n, 'tus') for k in range(1, n + 1) if m[k - 1] != ' ' or k % 2]
    ev.append((t1, 'gonder')); ev.append((TEL1[1][2], 'gelen'))
    for m, a, b in TERM:
        if a < 0 or not m: continue
        ev += [(a + (b - a) * k / len(m), 'term') for k in range(1, len(m) + 1) if m[k - 1] != ' ']
    ev.append((T_KANIT + .02, 'damga'))
    return sorted(ev)

def video(out, ses=None):
    n = int(round(TOPLAM * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if ses: cmd += ['-i', ses, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-crf', '19', '-movflags', '+faststart', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(kare(f / FPS).tobytes())
        if f % 240 == 0: print(f, '/', n, flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'kontak':
        ts = [float(x) for x in a[2].split(',')] if len(a) > 2 else list(np.arange(0.2, TOPLAM, 2.0))
        ims = [cv2.resize(kare(T), (270, 480)) for T in ts]
        for im, T in zip(ims, ts): cv2.putText(im, f'{T:.1f}', (6, 470), 0, .6, (255, 255, 0), 2)
        while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])).save(a[1], quality=70)
    elif a[0] == 'kare':
        Image.fromarray(kare(float(a[1]))).save(a[2], quality=88)
    elif a[0] == 'video':
        video(a[1], a[2] if len(a) > 2 else None)
    elif a[0] == 'olaylar':
        print(json.dumps(olaylar()))
    elif a[0] == 'bloklar':
        for n in SIRA: print(n, round(TB[n], 2))
        for o in OB: print(f"{o['bas']:6.2f} {o['son']:6.2f} {o['metin']}")
