# Yeniden başlamaya dayanıklı yama (16 Ara): değişen karelerin her biri ayrı JPG olarak saklanır,
# var olan kare atlanır. Bulut makinesi yeniden başlarsa aynı komut kaldığı yerden sürer.
# Kullanım: VOICEMAP=... python3 yama_kare.py ciz <araliklar.json> <i> <n>      (kareler: out_ses/yama_kare/)
#           VOICEMAP=... python3 yama_kare.py birlestir <araliklar.json> <eski.mp4> <cikis.mp4>
import sys, os, json, subprocess
import numpy as np
from PIL import Image
import plan

W, H, FPS = plan.W, plan.H, plan.FPS
K = os.environ.get('YAMA_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out_ses', 'yama_kare')
def kareler(ar):
    N = int(round(plan.TOTAL * FPS))
    return [f for f in range(N) if any(a - 0.5 / FPS <= f / FPS < b + 0.5 / FPS for a, b in ar)]
yol = lambda f: os.path.join(K, f'{f:06d}.jpg')

if sys.argv[1] == 'ciz':
    ar, i, n = json.load(open(sys.argv[2])), int(sys.argv[3]), int(sys.argv[4]); os.makedirs(K, exist_ok=True)
    yap = [f for f in kareler(ar) if f % n == i and not os.path.exists(yol(f))]
    for f in yap:
        plan.frame_at(f / FPS).save(yol(f) + '.tmp.jpg', quality=94); os.replace(yol(f) + '.tmp.jpg', yol(f))
    print('çizildi', len(yap))
elif sys.argv[1] == 'kalan':
    ar = json.load(open(sys.argv[2])); ks = kareler(ar); print(sum(not os.path.exists(yol(f)) for f in ks), '/', len(ks))
elif sys.argv[1] == 'birlestir':
    ar, eski, out = json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4]
    deg = set(kareler(ar)); N = int(round(plan.TOTAL * FPS))
    oku = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', eski, '-frames:v', str(N), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    yaz = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], stdin=subprocess.PIPE)
    for f in range(N):
        ham = oku.stdout.read(W * H * 3)
        if f in deg or len(ham) < W * H * 3:
            yaz.stdin.write(np.asarray(Image.open(yol(f)).convert('RGB')).tobytes() if os.path.exists(yol(f)) else plan.frame_at(f / FPS).tobytes())
        else: yaz.stdin.write(ham)
    yaz.stdin.close(); yaz.wait(); oku.kill(); os.replace(out + '.tmp.mp4', out); print('birleşti', out)
