import sys,os; sys.path.insert(0,os.environ['S']); from fit import *
v=np.load(os.environ['S']+'/fit.npy')
def ray(c,q,ctr):
    f,x,y,z,yaw,pit,rol=c; f*=1000; cy,sy=np.cos(yaw),np.sin(yaw); fw=np.array([sy*np.cos(pit),cy*np.cos(pit),np.sin(pit)]); rt=np.array([cy,-sy,0]); up=np.cross(rt,fw); cr,sr=np.cos(rol),np.sin(rol); rt,up=cr*rt+sr*up,-sr*rt+cr*up
    return np.array([x,y,z]),fw+rt*(q[0]-ctr[0])/f-up*(q[1]-ctr[1])/f
def on_y(c,q,ctr,Y): o,d=ray(c,q,ctr); return o+d*(Y-o[1])/d[1]
r=v[20:27]; n=v[27:34]
if __name__=='__main__':
    for nm,x,y,Y in(('lower lintel bottom',700,655,3.85),('lower lintel top/green band top',700,625,3.85),('lower lintel bottom R',1180,625,3.85),('green top R',1180,600,3.85),('lower eave edge tile mid',800,565,7.0),('lower eave edge tile mid2',1000,535,7.0),('lower eave edge tile left',600,588,7.0),('board base',900,500,3.14),('motif',900,478,3.14),('board top',900,462,3.14),('upper lintel top',900,440,3.14),('upper eave tile edge mid',800,340,6.5),('upper mid2',1000,303,6.5),('ridge mid top',1000,206,0),('ridge mid bottom',1000,228,0),('lower roof meets wall',900,507,3.4),('stone course a',1200,745,5.84),('course b',1200,770,5.84),('course c',1200,797,5.84),('course d',1200,822,5.84),('course e',1200,850,5.84),('f',1200,886,5.84),('g',1200,930,5.84),('stone x0',1090,875,5.84),('x1',1135,875,5.84),('x2',1212,875,5.84),('x3',1262,875,5.84),('spout1',430,745,5.84),('spout2',685,738,5.84),('spout3',955,722,5.84),('spout4',1265,712,5.84),('pier L',1360,600,5.84),('pier R',1412,600,5.84),('gate roof L',1355,575,3),('gate roof R',1480,575,1)):
        p=on_y(r,R(x,y),CR,Y); print(f'{nm:30s}',(p*1.0).round(2),'z over platform x1.045',round((p[2]-v[2])*1.045,2))
