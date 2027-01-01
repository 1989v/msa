import numpy as np,cv2,os
S=os.environ['S']; H0=np.load(S+'/sc/topH.npy'); I=np.linalg.inv(H0)
# read on the first fit -> where the map's shoreline (OSM frame) says it is
Q=[((139,22),(144.5,19)),((97,-3),(97,-5.5)),((112,84.5),(114,84)),((62,40),(63.5,39)),((206,-58),(213,-56)),((132.5,135),(139.5,133)),((27.5,-24),(29,-28)),((-31.5,30),(-28,30)),((-30,62),(-28.5,62)),((60,-57),(60,-57)),((110,-47.5),(110,-48.5)),((56,119),(56,119)),((190,-33),(190,-34)),((132,105),(137,106)),((-34,-103),(-40,-116)),((-22,-118),(-26,-129))]
A=np.float32([np.array(a)-[2,3.3] for a,_ in Q]); A=cv2.perspectiveTransform(A[None],I)[0]; B=np.float32([np.array(b)-[2,3.3] for _,b in Q]); H,_=cv2.findHomography(A,B,0); q=cv2.perspectiveTransform(A[None],H)[0]; print('m err',np.hypot(*(q-B).T).round(1)); np.save(S+'/sc/topH.npy',H) if np.hypot(*(q-B).T).max()<4.5 else print('not saved')
