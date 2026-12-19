# Kayıt 1A açılış taslağı (ses yok): Cabanel'in Düşmüş Melek'ine yakınlaşma, göz, yaş, sonra başlık.
# Ömer'in sesi gelene kadar prompter satırları altyazı gibi görünür (zamanlar tahmini).
# Kullanım: python3 acilis.py -> acilis-taslak.mp4
import os, subprocess
from PIL import Image, ImageDraw
import k1
from k1 import W, H, FPS, B, cam, ss, fade, apply_vig, grain, BLACK
import kinetic as KN
import koyu as KY

CAB = Image.open(os.path.join(B, 'cabanel.jpg')).convert('RGB')  # 3732x2550, tam çözünürlük
CW, CH = CAB.size
BG = k1.CABBG
EYE = (0.346, 0.332); TEAR = (0.351, 0.345)
KEYS = [(0.0, .5, .5, .43), (3.0, .5, .48, .47), (6.0, .46, .42, .56), (10.0, .40, .36, .95),
        (14.0, .37, .345, 1.45), (16.6, EYE[0], EYE[1] + .006, 2.5), (21.4, EYE[0], EYE[1] + .006, 2.7),
        (24.2, .45, .38, .9), (27.9, .47, .36, 1.2 * 2800 / 3732)]
CAP = [(0.8, 2.6, 'Bu bir şeytan.'), (2.8, 6.0, 'Daha doğrusu, cennetten yeni kovulmuş bir melek.'),
       (6.3, 10.0, 'Fransız ressam Alexandre Cabanel, onu bin sekiz yüz kırk yedide resmetti.'),
       (10.3, 13.7, 'Yüzünü kolunun arkasına saklamış. Gözleri öfkeyle bize bakıyor.'),
       (14.0, 17.4, 'Ama yakından bakın. Gözünde bir damla yaş var.'),
       (17.8, 20.3, 'Ağlayan bir şeytan. Bu şeytan kötü mü?'),
       (22.3, 27.2, 'Belki de değil. O zaman soralım: Birini gerçekten kötü yapan ne?')]
END = 31.2
# konuşmaya uygun kısa metinler (videonun geri kalanı gibi, kutusuz). Zamanlar tahmini: kayıt 1A gelince ayarlanır.
D, GO, RD = KN.DIM, KN.GOLD, KN.RED
# Kayıt 1A (19 Aralık) gerçek zamanlarına göre (zaman.json), kutusuz, önemli kelime renkli
KCAP = [(0.85, 2.6, [('Bu bir', 'n'), ('şeytan.', 'b')]),
        (2.85, 6.0, [('Daha doğrusu, cennetten yeni kovulmuş', 'n', D), ('bir melek.', 'b', GO)]),
        (11.0, 12.6, [('Yüzünü kolunun arkasına saklamış.', 'n', D)]),
        (12.7, 14.7, [('Gözleri', 'n'), ('öfkeyle', 'b', RD), ('bize bakıyor.', 'n')]),
        (14.9, 16.5, [('Ama yakından bakın.', 'n', D)]),
        (16.6, 19.0, [('Gözünde bir damla', 'n'), ('yaş', 'b', GO), ('var.', 'n')]),
        (19.16, 20.7, [('Ağlayan bir şeytan.', 'n')]),
        (20.8, 23.3, [('Bu şeytan', 'n'), ('kötü mü?', 'b', RD)]),
        (23.66, 25.0, [('Belki de', 'n'), ('değil.', 'b')]),
        (25.2, 27.4, [('O zaman soralım:', 'n', D)])]
def _bot():
    g = Image.linear_gradient('L').resize((W, 360))
    lay = Image.new('RGBA', (W, 360), (0, 0, 0, 0)); lay.putalpha(g.point(lambda p: int(p * 0.55))); return lay
BOT = _bot()
ALTYAZI = os.environ.get('ALTYAZI', '0') == '1'  # Ömer'in sesiyle gerek yok; varsayılan kapalı

def painting(t):
    cx, cy, s = cam(KEYS, t)
    cw, ch = W / s, H / s
    x0, y0 = cx * CW - cw / 2, cy * CH - ch / 2
    box = (x0, y0, x0 + cw, y0 + ch)
    img = BG.copy()
    im = CAB.transform((W, H), Image.EXTENT, box, Image.BICUBIC)
    m = Image.new('L', CAB.size, 255).transform((W, H), Image.EXTENT, box, Image.BILINEAR, fillcolor=0)
    img.paste(im, (0, 0), m)
    return img.convert('RGBA'), box

def frame(t, i):
    tc = t  # alt yazılar yeni (ses) zamanında
    if k1.ZM:
        if t >= k1.A_NEW: return k1.frame(t - k1.A_NEW, i)
        t = k1.M(t)  # görsel eski zamanında
    elif t >= 27.9: return k1.frame(t - 27.9, i)
    img, box = painting(t)
    apply_vig(img, 0.45)
    # gözyaşı: ince halka
    a = fade(t, 16.0, 0.5) * (1 - fade(t, 21.2, 0.5))
    if a > 0:
        tx = (TEAR[0] * CW - box[0]) / (box[2] - box[0]) * W; ty = (TEAR[1] * CH - box[1]) / (box[3] - box[1]) * H
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); r = 70 + 20 * (1 - ss((t - 16.0) / 0.8))
        dl.ellipse([tx - r, ty - r, tx + r, ty + r], outline=KN.CREAM + (int(200 * a),), width=2)
        img.alpha_composite(lay)
    a = fade(t, 6.5, 0.4) * (1 - fade(t, 9.8, 0.4))
    if a > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rectangle([50, 85, 560, 200], fill=(6, 8, 14, 175))
        KY.label(dl, (80, 120), 'ALEXANDRE CABANEL', 26, KN.CREAM, 'la', 6)
        KY.label(dl, (80, 165), 'DÜŞMÜŞ MELEK · 1847', 22, (200, 194, 180), 'la', 6)
        img.alpha_composite(Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 0)), lay, a))
    ab = fade(t, 0.6, 0.6) * (1 - fade(t, 26.6, 0.6))
    if ab > 0 and not ALTYAZI:
        lay = BOT.copy(); lay.putalpha(lay.getchannel('A').point(lambda p: int(p * ab))); img.alpha_composite(lay, (0, H - 360))
        for a0, a1, parts in KCAP: KN.K(img, tc, a0, parts, (960, 955), 58, 'rise', 0.1, t_out=a1)
    # altyazı (taslak: ses gelince kalkar)
    for a0, a1, s in (CAP if ALTYAZI else []):
        al = fade(t, a0, 0.2) * (1 - fade(t, a1, 0.2))
        if al > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); f = KN.font('n', 38)
            bb = dl.textbbox((960, 985), s, font=f, anchor='mm')
            dl.rectangle([bb[0] - 22, bb[1] - 14, bb[2] + 22, bb[3] + 14], fill=(0, 0, 0, 150))
            dl.text((960, 985), s, font=f, fill=KN.CREAM, anchor='mm')
            img.alpha_composite(Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 0)), lay, al))
    if t > 26.9: img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, 1 - ss((t - 26.9) / 1.0))
    if t < 1.2: img = Image.blend(Image.new('RGBA', (W, H), BLACK + (255,)), img, ss(t / 1.2))
    grain(img, i, 8)
    return img.convert('RGB')

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'parca':  # birleştirme için: sadece 0-27.9 görüntü
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', os.path.join(B, 'acilis_parca.mp4')], stdin=subprocess.PIPE)
        for i in range(int((k1.A_NEW if k1.ZM else 27.9) * FPS)): p.stdin.write(frame(i / FPS, i).tobytes())
        p.stdin.close(); p.wait(); print('parca ok'); sys.exit()
    out = os.path.join(B, 'acilis_video.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(END * FPS)):
        t = i / FPS; im = frame(t, i)
        if t > END - 0.6: im = Image.blend(Image.new('RGB', (W, H)), im, ss((END - t) / 0.6))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    S = os.path.join(B, 'sfx')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-i', os.path.join(B, 'gymnopedie1.mp3'),
                    '-i', os.path.join(S, 'whoosh.mp3'), '-i', os.path.join(S, 'hit.mp3'), '-filter_complex',
                    f'[1:a]volume=0.22,afade=t=in:d=2,afade=t=out:st={END-2}:d=2[m];'
                    '[2:a]adelay=28000|28000,volume=0.25[w];[3:a]adelay=28850|28850,volume=0.35[h];'
                    '[m][w][h]amix=inputs=3:normalize=0[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                    '-t', str(END), os.path.join(B, 'acilis-taslak.mp4')], check=True)
    print('ok')
