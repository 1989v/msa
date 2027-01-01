"""skyline of the height model seen from a spot in the temple yard, as elevation angle per azimuth (math angle)"""
import land,numpy as np,sys
r=land.Relief(36.396866,129.145445,5000); z0=r.raw(np.array([20.]),np.array([-30.]))[0]
def sky(x,y,h=2.,az=np.arange(-20,200,1.),far=4800,dmin=60):
    d=np.r_[np.arange(dmin,1000,10),np.arange(1000,far,25)]; a=np.radians(az)[:,None]; X=x+d*np.cos(a); Y=y+d*np.sin(a); Z=r.raw(X,Y)-z0-h-d**2/1.27e7; E=np.degrees(np.arctan2(Z,d)); i=E.argmax(1); return az,E[np.arange(len(az)),i],d[i]
if __name__=='__main__':
    for p in((6,-45),(35,-35)):
        az,e,d=sky(*p); print(p); print(' '.join(f'{int(a)}:{x:.1f}/{int(q)}' for a,x,q in zip(az,e,d)))
