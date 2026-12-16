# Yalnızca değişen yerleri yeniden çizer (16 Ara): eski videonun karelerini olduğu gibi geçirir,
# verilen aralıklardaki kareleri plan.frame_at ile yeniden çizer. Zaman çizgisi değişmemiş olmalı.
# Kullanım: VOICEMAP=... python3 yama.py <eski_goruntu.mp4> <araliklar.json> <i> <n> <cikis.mp4>
#   araliklar.json: [[a, b], ...] saniye; n parçanın i'incisi (paralel çalıştırmak için).
import sys, json, subprocess
import numpy as np
import plan

eski, ar, i, n, out = sys.argv[1], json.load(open(sys.argv[2])), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
W, H, FPS = plan.W, plan.H, plan.FPS
N = int(round(plan.TOTAL * FPS)); f0, f1 = N * i // n, N * (i + 1) // n
degis = lambda t: any(a - 0.5 / FPS <= t < b + 0.5 / FPS for a, b in ar)

oku = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0 / FPS:.6f}', '-i', eski, '-frames:v', str(f1 - f0),
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
yaz = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
yeni = 0
for f in range(f0, f1):
    ham = oku.stdout.read(W * H * 3)
    t = f / FPS
    if degis(t) or len(ham) < W * H * 3:
        yaz.stdin.write(plan.frame_at(t).tobytes()); yeni += 1
    else:
        yaz.stdin.write(ham)
yaz.stdin.close(); yaz.wait(); oku.kill()
print('yama', i, 'yeni kare', yeni, '/', f1 - f0)
