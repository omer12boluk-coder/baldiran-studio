# Noir silüet tarzı: tekrar kullanılan figürler ve eşyalar. Hepsi maske döndürür (uint8, 1920x1080).
# Ölçü: s=1 iken oturan adamın boyu ~430 px, ayaktaki adam ~560 px.
import numpy as np, cv2
from noir import bos, poly, elips, dik, cizgi, birlestir, yazi, W, H

def _bas(hx, hy, s, bakis=0.0, topuz=False):
    """Profil kafa (sağa bakar). bakis 0..1: başını biraz kaldırır."""
    m = elips(hx, hy, 64 * s, 74 * s, -8 * bakis)
    elips(hx + 62 * s, hy + (10 - 6 * bakis) * s, 18 * s, 13 * s, m=m)          # burun
    poly([(hx - 70 * s, hy + 10 * s), (hx - 64 * s, hy - 52 * s), (hx - 20 * s, hy - 80 * s), (hx + 40 * s, hy - 76 * s),
          (hx + 66 * s, hy - 38 * s), (hx + 30 * s, hy - 44 * s), (hx - 40 * s, hy - 4 * s), (hx - 44 * s, hy + 30 * s)], m)
    elips(hx + 40 * s, hy + 50 * s, 30 * s, 22 * s, m=m)                           # çene
    if topuz: elips(hx - 70 * s, hy - 40 * s, 34 * s, 30 * s, m=m)
    return m

def adam_oturan(x, y, s=1.0, bakis=0.0, el=None, omuz=0.0, topuz=False, sandalye=True):
    """x,y: oturağın ön-orta noktası (kalça). el: (ex,ey) elin gideceği yer; yoksa dizde.
    bakis: başını kaldırıp ileri bakar. omuz: 0..1 omuz silker."""
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    m = bos()
    up = -26 * omuz
    poly([P(-110, 0), P(-98, -200 + up), P(-60, -240 + up), P(60, -252 + up), P(110, -200 + up), P(120, 0)], m)   # gövde
    dik(*P(40, -290 + up), *P(88, -230 + up), m)                                                              # boyun
    hx, hy = P(72, -322 + up - 6 * bakis)
    m = np.maximum(m, _bas(hx + 6 * bakis * s, hy, s, bakis, topuz))
    cizgi([P(-60, -8), P(200, 10), P(220, 170)], 66 * s, m)                                                   # bacak
    elips(*P(252, 176), 46 * s, 20 * s, m=m)                                                                  # ayakkabı
    sh = P(60, -200 + up)
    if el is None: el = P(200, -20)
    ex, ey = el
    mx, my = (sh[0] + ex) / 2 - 10 * s, max(sh[1], ey) + 50 * s
    cizgi([sh, (mx, my), (ex - 22 * s, ey + 4 * s)], 54 * s, m)                                              # kol
    elips(ex, ey, 30 * s, 20 * s, -10, m=m)                                                                   # el
    if omuz > 0:  # iki el yukarı açık
        cizgi([P(-40, -190 + up), P(-150, -110 + up - 40 * omuz), P(-170, -190 + up - 60 * omuz)], 44 * s, m)
    ch = bos()
    if sandalye:
        dik(*P(-150, -290), *P(-116, 170), ch); dik(*P(-116, -20), *P(120, 8), ch); dik(*P(80, 8), *P(106, 170), ch)
    return m, ch

def adam_ayakta(x, y, s=1.0, bakis=0.0, egilme=0.0, kol='yan', adim=0.0, topuz=False, kagit=False, bas_salla=0.0):
    """x,y: ayakların ortası (zemin). kol: 'yan' | 'one' (kâğıt tutar) | 'omuz' (silker).
    egilme: öne eğilir (0..1). adim: yürüyüş fazı (radyan). bas_salla: başı aşağı (onay)."""
    m = bos()
    lean = 40 * egilme * s
    P = lambda dx, dy: (x + dx * s, y + dy * s)
    sw = 30 * np.sin(adim)
    cizgi([P(-14, -260), P(-20 + sw, -130), P(-26 + sw * 1.4, -8)], 46 * s, m)
    cizgi([P(14, -260), P(20 - sw, -130), P(26 - sw * 1.4, -8)], 46 * s, m)
    elips(*P(-6 + sw * 1.4, -4), 38 * s, 16 * s, m=m); elips(*P(46 - sw * 1.4, -4), 38 * s, 16 * s, m=m)
    tx = lean
    poly([P(-62, -250), (x - 70 * s + tx, y - 470 * s), (x - 30 * s + tx, y - 510 * s), (x + 40 * s + tx, y - 510 * s),
          (x + 70 * s + tx, y - 470 * s), P(62, -250)], m)
    dik(x - 22 * s + tx * 1.1, y - 560 * s, x + 26 * s + tx * 1.1, y - 500 * s, m)
    hx, hy = x + tx * 1.25 + 8 * s, y - 610 * s + 18 * bas_salla * s
    m = np.maximum(m, _bas(hx, hy, s * 0.85, bakis - 0.8 * bas_salla, topuz))
    sh = (x + 30 * s + tx, y - 470 * s)
    if kol == 'yan':
        cizgi([sh, (x + 50 * s + tx * 0.6, y - 360 * s), (x + 46 * s, y - 250 * s)], 40 * s, m)
    elif kol == 'one':
        cizgi([sh, (x + 90 * s + tx, y - 390 * s), (x + 170 * s + tx, y - 420 * s)], 40 * s, m)
        elips(x + 182 * s + tx, y - 424 * s, 22 * s, 16 * s, m=m)
    elif kol == 'omuz':
        cizgi([sh, (x + 110 * s + tx, y - 420 * s), (x + 150 * s + tx, y - 500 * s)], 40 * s, m)
        cizgi([(x - 30 * s + tx, y - 470 * s), (x - 110 * s + tx, y - 420 * s), (x - 150 * s + tx, y - 500 * s)], 40 * s, m)
    return m

def kapi(x0, y0, x1, y1, acik=0.0, kasa=28):
    """acik 0..1: kanat dışa döner (genişliği daralır), arkasındaki ışık görünür."""
    d = {}
    d['kasa'] = np.where(dik(x0, y0, x1, y1 + 2) > 0, 0, dik(x0 - kasa, y0 - kasa, x1 + kasa, y1)).astype(np.uint8)
    w = (x1 - x0) * (1 - 0.85 * acik)
    d['kanat'] = poly([(x0, y0), (x0 + w, y0 - 20 * acik), (x0 + w, y1 + 20 * acik), (x0, y1)])
    d['bosluk'] = dik(x0, y0, x1, y1)                      # açılınca görünen ışık alanı
    d['tokmak'] = elips(x0 + w - 42, (y0 + y1) / 2, 14, 14)
    d['aralik'] = dik(x0, y1 - 4, x1, y1 + 8)
    d['yayilma'] = poly([(x0, y1 + 8), (x1, y1 + 8), (x1 + 80, y1 + 150), (x0 - 130, y1 + 150)])
    return d

def masa(x0, x1, y, kalin=30, bacak=260):
    m = poly([(x0 + 20, y), (x1 - 20, y), (x1 + 10, y + 28), (x0 - 10, y + 28)])
    dik(x0, y + 28, x1, y + 28 + kalin, m)
    dik(x0 + 20, y + 28, x0 + 50, y + bacak, m); dik(x1 - 50, y + 28, x1 - 20, y + bacak, m)
    return m

def lamba(x, y, kordon_ust=0, gen=120):
    """Asılı lamba. y: abajurun alt kenarı. Dönüş: (silüet maskesi, ışık konisi fonksiyonu)."""
    m = cizgi([(x, kordon_ust), (x, y - 70)], 6)
    poly([(x - gen / 2, y - 72), (x + gen / 2, y - 72), (x + gen * 0.9, y), (x - gen * 0.9, y)], m)
    def koni(zemin_y, yay=430):
        return poly([(x - gen * 0.9, y), (x + gen * 0.9, y), (x + yay, zemin_y), (x - yay, zemin_y)])
    return m, koni

def kitap_acik(cx, cy, w=320, sayfa=0.0):
    """Açık kural kitabı. sayfa 0..1: sağ sayfa sola döner. Dönüş: (kâğıt maskesi, satır maskesi)."""
    h = w * 0.2
    m = poly([(cx - w / 2, cy), (cx, cy - 4), (cx, cy - h * 1.1), (cx - w / 2 + 12, cy - h)])
    poly([(cx, cy - 4), (cx + w / 2, cy), (cx + w / 2 - 12, cy - h), (cx, cy - h * 1.1)], m)
    if 0 < sayfa < 1:
        xm = cx + (w / 2 - 10) * np.cos(np.pi * sayfa)
        poly([(cx, cy - 4), (xm, cy - 2), (xm - 6 * np.sin(np.pi * sayfa), cy - h * 1.5), (cx, cy - h * 1.1)], m)
    r = bos()
    for k in range(5):
        yk = cy - h * 0.85 + k * h * 0.15
        cv2.line(r, (int(cx - w / 2 + 26), int(yk)), (int(cx - 20), int(yk - 4)), 255, 3, cv2.LINE_AA)
        cv2.line(r, (int(cx + 20), int(yk - 4)), (int(cx + w / 2 - 26), int(yk)), 255, 3, cv2.LINE_AA)
    return m, r

def kagit(cx, cy, w=210, h=64, aci=0.0, yazi_txt='你懂吗？', boy=40):
    """Küçük kâğıt parçası + üstündeki yazı. Dönüş: (kâğıt, yazı)."""
    c, s_ = np.cos(np.radians(aci)), np.sin(np.radians(aci))
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2 - 6), (w / 2 + 8, h / 2), (-w / 2 + 6, h / 2 + 4)]
    m = poly([(cx + px * c - py * s_, cy + px * s_ + py * c) for px, py in pts])
    t = yazi(yazi_txt, cx, cy, boy, 'cjk', rot=-aci) if yazi_txt else bos()
    return m, t

def perde(x0, y0, x1, y1, titreme=0.0, acik=0.0, t=0.0):
    """Arkadan ışık alan perde. acik 0..1: iki yana toplanır. Dönüş: (perde maskesi, kıvrım gölgesi)."""
    m, kv = bos(), bos()
    w = (x1 - x0) / 2 * (1 - 0.82 * acik)
    ys = np.linspace(y0, y1, 41)
    for side in (0, 1):
        sg = 1 if side == 0 else -1
        edge = (x0 + w) if side == 0 else (x1 - w)
        out = x0 if side == 0 else x1
        wav = [(edge + 8 * titreme * np.sin(yy / 40 + t * 22 + side), yy) for yy in ys]
        poly([(out, y0)] + wav + [(out, y1)], m)
        for k in range(1, 6):
            xk = out + sg * w * k / 6
            cizgi([(xk, y0), (xk + 6 * titreme * np.sin(t * 20 + k), y1)], 5, kv)
    return m, kv

def ekran(x0, y0, x1, y1, kalin=18):
    cerceve = dik(x0 - kalin, y0 - kalin, x1 + kalin, y1 + kalin)
    ayak = poly([((x0 + x1) / 2 - 30, y1 + kalin), ((x0 + x1) / 2 + 30, y1 + kalin), ((x0 + x1) / 2 + 60, y1 + 70), ((x0 + x1) / 2 - 60, y1 + 70)])
    return np.maximum(cerceve, ayak), dik(x0, y0, x1, y1)

def islemci(cx, cy, r=120):
    """Adamın yerine geçen işlemci çipi: gövde + bacaklar."""
    m = dik(cx - r, cy - r, cx + r, cy + r)
    for k in range(7):
        o = -r + 20 + k * (2 * r - 40) / 6
        for a, b in (((cx + o, cy - r), (cx + o, cy - r - 30)), ((cx + o, cy + r), (cx + o, cy + r + 30)),
                     ((cx - r, cy + o), (cx - r - 30, cy + o)), ((cx + r, cy + o), (cx + r + 30, cy + o))):
            cizgi([a, b], 10, m)
    return m
