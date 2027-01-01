import cv2,numpy as np
C=[((192,467),(23,85)),((310,399),(2,61)),((366,366),(-12,45)),((437,330),(-33,21)),((335,340),(-6,26)),((299,344),(7,18)),((272,331),(15,12)),((240,324),(23,5)),((152,500),(28,90)),((38,500),(55,75)),((177,340),(43.5,-2)),((168,308),(44,-20)),((234,297),(22,-30))]
s=np.array([c[0] for c in C],np.float32); d=np.array([c[1] for c in C],np.float32); H,m=cv2.findHomography(s,d,0)
P=lambda p:cv2.perspectiveTransform(np.array([[p]],np.float32),H)[0,0]
for a,b in C: print(a,b,P(a).round(1))
im=cv2.imread('w/u/01.jpg'); S=8; T=np.array([[S,0,70*S],[0,-S,115*S],[0,0,1]],float); w=cv2.warpPerspective(im,T@H,(130*S,165*S),flags=cv2.INTER_CUBIC)
for v in range(-60,61,10): cv2.putText(w,str(v),((v+70)*S,12),0,.45,(0,255,255),1); cv2.line(w,((v+70)*S,14),((v+70)*S,22),(0,255,255),1)
for v in range(-40,111,10): cv2.putText(w,str(v),(0,(115-v)*S),0,.45,(0,255,255),1); cv2.line(w,(28,(115-v)*S),(36,(115-v)*S),(0,255,255),1)
sat=cv2.imread('mk.png'); sat=cv2.resize(sat,(130*S,int(155*S))); sat=cv2.copyMakeBorder(sat,5*S,5*S,0,0,cv2.BORDER_CONSTANT)[:165*S]
cv2.imwrite('rect.jpg',cv2.hconcat([w,sat]))
