import cv2, numpy as np
big=cv2.imread('clean4.png'); H,W=big.shape[:2]
lab=cv2.cvtColor(big,cv2.COLOR_BGR2LAB).astype(np.float32)
ref=lab[int(.15*H):int(.3*H),int(.6*W):int(.85*W)].reshape(-1,3)
mu=ref.mean(0); d=np.linalg.norm((lab-mu)*[0.5,1,1],axis=2)
print(np.percentile(d,[50,90,99]))
gm=np.full((H,W),cv2.GC_PR_BGD,np.uint8)
gm[d<12]=cv2.GC_BGD; gm[d>35]=cv2.GC_PR_FGD; gm[d>50]=cv2.GC_FGD
gm[:, :int(.075*W)]=cv2.GC_BGD; gm[:int(.13*H), int(.88*W):]=cv2.GC_BGD
bg=np.zeros((1,65),np.float64); fgm=np.zeros((1,65),np.float64)
cv2.grabCut(big,gm,None,bg,fgm,4,cv2.GC_INIT_WITH_MASK)
fg=np.where((gm==1)|(gm==3),255,0).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(fg); k=1+np.argmax(st[1:,4]); fg=((l==k)*255).astype(np.uint8)
ff=fg.copy(); mk=np.zeros((H+2,W+2),np.uint8); cv2.floodFill(ff,mk,(W-5,H//2),255); fg=fg|cv2.bitwise_not(ff)
fg=cv2.GaussianBlur(fg,(5,5),0)
rgba=cv2.cvtColor(big,cv2.COLOR_BGR2BGRA); rgba[:,:,3]=fg; cv2.imwrite('demon.png',rgba)
prev=big.copy(); prev[fg<128]=(40,20,20); cv2.imwrite('mask_prev.jpg',cv2.resize(prev,None,fx=.5,fy=.5))
