import cv2, numpy as np
p=cv2.imread('paint.png')
# watermark inpaint
m=np.zeros(p.shape[:2],np.uint8); m[400:420,245:320]=255
wm=(cv2.cvtColor(p,cv2.COLOR_BGR2GRAY)>200)&(m>0)
wm=cv2.dilate(wm.astype(np.uint8)*255,np.ones((3,3)),iterations=2)
p=cv2.inpaint(p,wm,5,cv2.INPAINT_TELEA); cv2.imwrite('clean.png',p)
big=cv2.resize(p,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)
big=cv2.detailEnhance(big,sigma_s=5,sigma_r=0.1)
cv2.imwrite('clean4.png',big)
hsv=cv2.cvtColor(big,cv2.COLOR_BGR2HSV)
s=hsv[:,:,1].astype(int); h=hsv[:,:,0]; v=hsv[:,:,2]
paper=(s<70)&(v>150)&((h<35)|(h>160)) 
fg=(~paper).astype(np.uint8)*255
fg[:, :int(0.08*fg.shape[1])]=0          # left gold border
fg[:int(0.12*fg.shape[0]), int(0.9*fg.shape[1]):]=0  # brown thing top right
fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((15,15)),iterations=2)
fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((7,7)))
n,l,st,_=cv2.connectedComponentsWithStats(fg)
k=1+np.argmax(st[1:,4]); fg=((l==k)*255).astype(np.uint8)
ff=fg.copy(); mk=np.zeros((fg.shape[0]+2,fg.shape[1]+2),np.uint8); cv2.floodFill(ff,mk,(0,0),255)
fg=fg|cv2.bitwise_not(ff)
fg=cv2.GaussianBlur(fg,(7,7),0)
rgba=cv2.cvtColor(big,cv2.COLOR_BGR2BGRA); rgba[:,:,3]=fg
cv2.imwrite('demon.png',rgba)
prev=big.copy(); prev[fg<128]=(40,20,20); cv2.imwrite('mask_prev.jpg',cv2.resize(prev,None,fx=.5,fy=.5))
