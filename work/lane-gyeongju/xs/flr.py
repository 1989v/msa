import io,contextlib,os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.environ['S']+'/xs/cam2.py').read()); p26=fx('26',5664,4248,P26,[-1500,-500,.3,.05],5,4700)
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
im=np.asarray(Image.open(os.environ['S']+'/xs/o/26.jpg').convert('L'),float)
def step(n_,x0,x1,y0,y1,slant,xy):
    q=np.array([im[int(O26[1]+y),int(O26[0]+x0+slant*(y-y0)):int(O26[0]+x1+slant*(y-y0))].mean() for y in range(y0,y1)]); q=q-np.convolve(q,np.ones(41)/41,'same'); q=q[30:-30]; F=np.abs(np.fft.rfft(q*np.hanning(len(q)),8192)); f=np.fft.rfftfreq(8192); k=(f>1/22)&(f<1/7); P=1/f[k][np.argmax(F[k])]; a=height(p26,5664,4248,xy,O26[1]+y0+100); b=height(p26,5664,4248,xy,O26[1]+y0+200); print(n_,'period px',round(P,2),'= m',round(P*(a-b)/100,2))
step('A bands',272,290,420,1100,.030,L['2'][4]); step('A bands1',238,250,420,1100,.030,L['2'][0]); step('B bands',560,576,440,1100,.03,L['3'][4]); step('LMT ladder',890,905,260,1050,.040,L['1'][3]); step('A openings',110,150,440,1000,.02,L['2'][21]); step('LMT hotel',745,850,1110,1245,0,L['1'][42])
for n_,xy,ys in(('A mech',L['2'][21],(640,680,908,940,310,395,412,445)),('LMT mech',L['1'][2],(240,262)),('LMT W top panes',L['1'][43],(190,240))): print(n_,[(y,height(p26,5664,4248,xy,O26[1]+y)) for y in ys])
