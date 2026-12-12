# Noir sahnelerini çizer.
#   python3 ciz.py C22 out.mp4 [sure]        tek sahne videosu (24 fps, sessiz)
#   python3 ciz.py C22 kare.png 4.0 --kare   tek kare (t=4.0 sn)
#   python3 ciz.py kontak out.jpg            bütün sahnelerden 3'er kare
#   python3 ciz.py makara out.mp4 [azami]    bütün sahneler art arda (önizleme; azami: sahne başı en çok kaç sn)
import sys, os, subprocess, tempfile
import numpy as np, cv2
cv2.setNumThreads(1)
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sahneler import SAHNE
FPS = 24

def _kare(a):
    sid, t, sure, yol = a
    img = SAHNE[sid][0](t, sure)
    cv2.imwrite(yol, cv2.cvtColor(img, cv2.COLOR_RGB2BGR)); return yol

def video(isler, out, cpu=4):
    d = tempfile.mkdtemp(prefix='noir_')
    jobs = [(sid, i / FPS, sure, f'{d}/{n:05d}.png') for n, (sid, i, sure) in enumerate(isler)]
    with Pool(cpu) as p: list(p.imap_unordered(_kare, jobs, chunksize=2))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{d}/%05d.png',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', out], check=True)
    subprocess.run(['rm', '-rf', d])

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'kontak':
        rows = []
        for sid, (fn, sure) in SAHNE.items():
            ims = [cv2.resize(fn(sure * f, sure), (480, 270)) for f in (0.15, 0.5, 0.85)]
            row = np.hstack(ims)
            cv2.putText(row, sid, (10, 34), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (92, 178, 222), 2)
            rows.append(cv2.cvtColor(row, cv2.COLOR_RGB2BGR))
        cv2.imwrite(a[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif a[0] == 'makara':
        azami = float(a[2]) if len(a) > 2 else 1e9
        isler = []
        for sid in sorted(SAHNE):
            sure = min(SAHNE[sid][1], azami)
            isler += [(sid, i, sure) for i in range(int(sure * FPS))]
        video(isler, a[1])
    elif '--kare' in a:
        img = SAHNE[a[0]][0](float(a[2]), SAHNE[a[0]][1])
        cv2.imwrite(a[1], cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    else:
        sure = float(a[2]) if len(a) > 2 else SAHNE[a[0]][1]
        video([(a[0], i, sure) for i in range(int(sure * FPS))], a[1])
