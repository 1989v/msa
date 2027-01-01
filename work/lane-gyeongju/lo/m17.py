from m12 import *
im0=cv2.imread('o/t1.jpg')
def sticks(pts,out,pad=130,sc=3,z1=14):
    im=im0.copy(); A=[]
    for x,y in pts:
        for z in range(0,z1+1,2):
            q=proj(CAM['t1'],np.array([(x,y,float(z))]),WH['t1'])[0]; A.append(q); cv2.circle(im,tuple(np.int32(np.round(q*8))),10,(0,0,255) if z%4 else (0,255,255),-1,cv2.LINE_AA,3)
    A=np.array(A); x0,y0=np.maximum(A.min(0)-pad,0).astype(int); x1,y1=(A.max(0)+pad).astype(int); cv2.imwrite(out,cv2.resize(im[y0:y1,x0:x1],None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)); print(out,x0,y0,x1,y1)
if __name__=='__main__':
    sticks([(222.,-71.),(212.,-45.)],'w8/foot_th.jpg'); sticks([(139.,-90.)],'w8/foot_a.jpg')
