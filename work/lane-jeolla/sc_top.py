import numpy as np,cv2,os
S=os.environ['S']; im=cv2.imread(S+'/sc/doc/top.jpg'); k=1500/757
P=lambda x,y:((x-152)*k,(y-177)*k)
# points of the official aerial photo and the same points on the metre grid (image frame)
G=[((660,318),(51,115)),((650,830),(108,-51)),((347,605),(-13,-13)),((546,918),(87,-85)),((740,910),(144,-62)),((325,375),(-49,60)),((694,1028),(149,-110)),((690,592),(92,37))]
A=np.float32([P(*a) for a,_ in G]); B=np.float32([b for _,b in G]); H,_=cv2.findHomography(A,B,0); q=cv2.perspectiveTransform(A[None],H)[0]; print('m err',np.hypot(*(q-B).T).round(1)); np.save(S+'/sc/topH.npy',H)
