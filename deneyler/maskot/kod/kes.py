# Büstü arka plandan ayır, kâğıda koy. Çıktı: bust_rgb.png (beyaz zemin), bust_mask.png
import sys, numpy as np, cv2
from PIL import Image
src = sys.argv[1]; out = sys.argv[2]
im = np.array(Image.open(src).convert('RGB'))
h, w = im.shape[:2]
g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
gb = cv2.GaussianBlur(g, (0, 0), 6)
m = (gb > 0.29).astype(np.uint8)
m[int(h * 0.865):] = 0                       # kaide
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lab == k).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
ff = m.copy(); cv2.floodFill(ff, None, (0, 0), 2); m = np.where(ff == 2, 0, 1).astype(np.uint8)
m = cv2.erode(m, np.ones((7, 7), np.uint8))
ys, xs = np.where(m)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
pad = 40
y0, x0 = max(0, y0 - pad), max(0, x0 - pad); y1, x1 = min(h, y1 + pad), min(w, x1 + pad)
mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)
rgb = im.astype(np.float32) / 255 * mf[..., None] + (1 - mf[..., None])
rgb = rgb[y0:y1, x0:x1]; mf = mf[y0:y1, x0:x1]
# çalışma boyu: yükseklik 1400
s = 1400 / rgb.shape[0]
rgb = cv2.resize(rgb, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
mf = cv2.resize(mf, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
Image.fromarray((rgb * 255).astype(np.uint8)).save(out + '_rgb.png')
Image.fromarray((mf * 255).astype(np.uint8)).save(out + '_mask.png')
print(rgb.shape)
