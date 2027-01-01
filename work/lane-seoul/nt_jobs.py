import numpy as np
from PIL import Image
import os; R=os.path.dirname(os.path.abspath(__file__))+'/ref/ntb/'
Image.MAX_IMAGE_PIXELS=None
w,h=Image.open(R+'B005.jpg').size; E=np.array([177.4,208.1,288.]); y,p=np.radians(214.2),np.radians(-34.1); D=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),np.sin(p)]); t=E+D*330
f=1779*w/3840; print(f"b005={','.join(f'{v:.1f}' for v in(*E,*t))}:summer:10.5:{np.degrees(2*np.arctan(h/2/f)):.2f}"); 
import sys; print(w,h,file=sys.stderr)
