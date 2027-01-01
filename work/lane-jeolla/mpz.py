import numpy as np
f,D,p,hc,u0,v0=557.,16.6,np.radians(11.3),1.6,485.,319.; c,s=np.cos(p),np.sin(p)
def inv(u,v,d):  # plane at distance d from camera
    t=(v0-v)/f; Z=hc+d*(t*c+s)/(c-t*s); X=(u-u0)*(d*c+(Z-hc)*s)/f; return X,Z
def dist(v,Z): # plane distance whose height Z shows at v
    t=(v0-v)/f; return (Z-hc)*(c-t*s)/(t*c+s)
print('porch plinth front dist',dist(545,0),'-> protrusion',D-dist(545,0))
W=dict(base_top=(130,481),brick0=(130,458),band0=(130,452),sill1=(150,424),sill1t=(150,420),wb1=(150,419),wt1=(162,350),w1l=(141,390),w1r=(173,390),w1c0=(303,390),spring1=(140,360),band1=(200,364),band1b=(200,372.5),key1=(160,339),fl_c=(162,322),fl_r=(162,314),st0=(200,308),st1=(200,298),st2=(200,290),sill2=(170,268),wb2=(178,265),wt2=(184,206),w2l=(163,245),w2r=(192,245),b2=(150,228),b2t=(150,221),arch2=(183,196),key2=(181,189),dent=(180,177),pil_l=(233,240),pil_r=(253,240),corn_l=(103,240),corn_r=(120,240),wtop=(200,155),eave_edge=(200,128),win_c1=(303,390),vent=(145,470),vent2=(294,470))
for k,(u,v) in W.items(): print(k,'X %.2f Z %.2f'%inv(u,v,D))
print('--- central bay, 0.75 m in front'); d=D-.75
for k,(u,v) in dict(l=(376,220),r=(590,220),pl_r=(435,220),pr_l=(531,220),corn=(480,138),corn_t=(480,122),dent=(400,154),arch_top=(483,162),arch_in=(483,172),win_top=(467,196),wl=(454,220),wr=(478,220),w2l=(488,220),w2r=(513,220),key_top=(483,141),cornice_l=(368,125),cornice_r=(599,125),ped_l=(413,66),ped_r=(555,66),ped_apex=(483,41),ped_b=(483,80),dw_l=(422,100),dw_r=(545,100),para_l=(385,100),para_t=(385,98),imp=(445,205),disc=(483,184)).items(): print(k,'X %.2f Z %.2f'%inv(u,v,d))
d=dist(545,0); print('--- porch front plane',d)
for k,(u,v) in dict(pl_l=(322,530),pl_r=(418,530),top_st=(330,480),pl_top=(330,475),bal_top=(330,449),col_b=(350,445),col_t=(355,330),col_l=(343,390),col_r=(358,390),col2_l=(399,390),col2_r=(412,390),beam_b=(480,328),beam_t=(480,317),pan_t=(480,272),fr_l=(349,300),fr_r=(612,300)).items(): print(k,'X %.2f Z %.2f'%inv(u,v,d))
d=dist(545,0)-.75; print('--- porch eaves',d)
for k,(u,v) in dict(l=(285,240),r=(675,240),top=(480,240),bot=(480,254),val=(480,265)).items(): print(k,'X %.2f Z %.2f'%inv(u,v,d))
d=D-.75; print('--- door plane')
for k,(u,v) in dict(l=(443,440),r=(522,440),b=(480,456),t=(480,360)).items(): print(k,'X %.2f Z %.2f'%inv(u,v,d))
