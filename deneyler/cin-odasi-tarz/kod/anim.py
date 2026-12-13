import sys, numpy as np, cv2, subprocess
from multiprocessing import Pool
from sahne import scene
import tarzlar
FPS=24; DUR=6.5
def one(i):
    t=i/FPS
    img=tarzlar.out(tarzlar.TARZ[sys.argv[1]](scene(t), t))
    cv2.imwrite(f'fr/{i:04d}.png', cv2.cvtColor(img, cv2.COLOR_RGB2BGR)); return i
if __name__=='__main__':
    import os; os.makedirs('fr',exist_ok=True)
    with Pool(4) as p: list(p.imap_unordered(one, range(int(FPS*DUR))))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i','fr/%04d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-vf','fade=in:0:8,fade=out:st=6.1:d=0.4',sys.argv[2]],check=True)
