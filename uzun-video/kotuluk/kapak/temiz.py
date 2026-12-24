# İblis kesitini temizle: JPEG bozukluklarını sil, boyayı düzleştir, mürekkep çizgilerini keskinleştir, kenar halesini kırp.
import cv2, numpy as np
im = cv2.imread('demon_r.png', cv2.IMREAD_UNCHANGED); bgr, a = im[..., :3], im[..., 3]
up = 2; bgr = cv2.resize(bgr, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC); a = cv2.resize(a, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
d = cv2.fastNlMeansDenoisingColored(bgr, None, 7, 7, 7, 21)
flat = cv2.pyrMeanShiftFiltering(d, 9, 18)
L = cv2.cvtColor(d, cv2.COLOR_BGR2LAB)[..., 0]
ink = cv2.adaptiveThreshold(L, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 31, 9)
ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); ink = cv2.GaussianBlur(ink, (3, 3), 0).astype(np.float32) / 255
inkc = np.array([40, 20, 70], np.float32)  # koyu bordo mürekkep (BGR)
out = flat.astype(np.float32) * (1 - ink[..., None] * .85) + inkc * ink[..., None] * .85
# renk: pembe-magentayı biraz sıcak kırmızıya çek, kontrast
hsv = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
h = hsv[..., 0]; m = (h > 150) | (h < 8); hsv[..., 0] = np.where(m, (h + 6) % 180, h); hsv[..., 1] *= 1.12
out = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
out = cv2.addWeighted(out, 1.5, cv2.GaussianBlur(out, (0, 0), 2), -.5, 0)
a = cv2.erode(a, np.ones((7, 7), np.uint8)); a = cv2.GaussianBlur(a, (5, 5), 0)
cv2.imwrite('demon_temiz.png', np.dstack([out, a])); print('ok', out.shape)
