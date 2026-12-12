# Ömer'in sesiyle açılış denemesi: kesmeler ses başlangıçlarına göre
import sys, os
_B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, _B); os.chdir(_B)
import plan2 as P
VOFF = 1.2; TRIM = 2.95
ON = {'k2': 7.2, 'k3': 9.9, 'k4': 16.55, 'k5': 20.6, 'k6': 24.0}   # kayıtta satır başları (sn)
cut = {k: v - TRIM + VOFF - 0.15 for k, v in ON.items()}
bounds = [('k1', 0.0, cut['k2']), ('k2', cut['k2'], cut['k3']), ('k3', cut['k3'], cut['k4']),
          ('k4', cut['k4'], cut['k5']), ('k5', cut['k5'], cut['k6']), ('k6', cut['k6'], cut['k6'] + 4.0)]
bounds.append(('c1', bounds[-1][2], bounds[-1][2] + 2.4))
items = {it[0]: it[1] for it in P.L}
tl = []
for sid, a, b in bounds:
    shots = items[sid]; tw = sum(s.get('w', 1) for s in shots); t = a
    for s in shots:
        d = (b - a) * s.get('w', 1) / tw
        s2 = dict(s); s2['start'] = t; s2['dur'] = d; s2['sid'] = sid; tl.append(s2); t += d
P.TL = tl; P.CAPS = []; P.TOTAL = bounds[-1][2]
if __name__ == '__main__':
    if sys.argv[1] == 'info':
        for s in tl: print(s['sid'], round(s['start'], 2), round(s['dur'], 2), [o[0] for o in s['ov']])
        print('TOTAL', P.TOTAL)
    elif sys.argv[1] == 'render':
        P.render(0, P.TOTAL, 'test/video.mp4')
    elif sys.argv[1] == 'sheet':
        from PIL import Image
        idx = range(len(tl)); tw_, th_ = 480, 270
        sh = Image.new('RGB', (tw_ * 4, th_ * ((len(tl) + 3) // 4)))
        for j, i in enumerate(idx):
            s = tl[i]; fr = P.frame_at(s['start'] + s['dur'] * 0.75).resize((tw_, th_))
            sh.paste(fr, ((j % 4) * tw_, (j // 4) * th_))
        sh.save('test/sheet.jpg', quality=70)
