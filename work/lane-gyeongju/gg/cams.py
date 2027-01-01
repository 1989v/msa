# cameras of the two photographs of the lighthouse head, as shooter jobs (x, y, z). A landmark's turn is the way its front faces
import numpy as np,sys
k=17/17.35; L=np.array(eval(sys.argv[1]),float); t=np.radians(float(sys.argv[2])+90.); R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
def job(n,a,D,E,side,up):
    d=np.array([np.cos(a),np.sin(a)]); r=np.array([-d[1],d[0]]); e=L+R@(d*D*k); g=L+R@(r*side*k)   # r: to the right as seen from the camera
    print(f"{n}={e[0]:.2f},{e[1]:.2f},{E*k:.2f},{g[0]:.2f},{g[1]:.2f},{(E+D*np.tan(np.radians(up)))*k:.2f}",end=' ')
job('a',np.radians(175),21.3,8.27,2.74,2.86); job('b',np.radians(-99),33.,1.51,.08,8.)
