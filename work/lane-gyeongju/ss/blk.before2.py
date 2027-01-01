"""houses along the lake road: outline at the foot, storeys and walls, as read off the aerial photograph"""
import json,os,sys,numpy as np; sys.path.insert(0,os.environ['S']+'/ss'); from cam import proj,back
C=np.load(os.environ['S']+'/ss/cam3.npy')
def foot(q,top,z=3.5):   # the outline was read where the roof shows: take it down to the ground
    u=proj(C,np.c_[np.array(q,float),np.full(len(q),z)]); return [[round(float(v),2) for v in back(C,w,top)[:2]] for w in u]
w=['grid','wallwhite','smokeglass']; B=[
 dict(id='hotel',q=[[-226,-171.5],[-158,-164.5],[-157,-174.5],[-225,-182]],n=3,fh=3.2,up=4.2,shop=[2],all=['punch','wallwhite','smokeglass'],roof='zincsteel',face=95.,top=''),
 dict(id='hotelhead',q=[[-157,-162],[-149.5,-162],[-149.5,-173],[-157,-173]],n=4,fh=3.9,all=['slot','wallwhite','smokeglass'],roof='milkroof',face=95.),
 dict(id='cafehall',q=[[-149.4,-163],[-135,-163],[-135,-174],[-149.4,-173]],n=3,fh=3.6,all=['curtain','slatepaint','smokeglass'],roof='slatepaint',face=95.),
 dict(id='wing',q=[[-146,-190],[-120,-190],[-120,-203],[-146,-204]],n=4,fh=3.2,all=['ribbon','wallwhite','smokeglass'],roof='milkroof',face=95.,add=[[-6,0,12.8,8,7,3,0,'wallwhite']]),
 dict(id='flat',q=[[-184,-184],[-152,-181],[-151,-199],[-183,-202]],n=1,fh=4.5,all=['blind','sheetgrey','smokeglass'],roof='milkroof',face=95.),
 dict(id='grey',q=[[-101,-158.5],[-72,-157],[-71,-169],[-100,-170.5]],n=4,fh=3.4,up=4.2,shop=[2],all=['frame','sheetgrey','smokeglass'],roof='brownsteel',face=90.,top=''),
 dict(id='dark',q=[[-50,-178],[-26,-175],[-25,-190],[-49,-193]],n=1,fh=4.2,all=['punch','wallwhite','smokeglass'],roof='slatepaint',face=90.),
 dict(id='yellow',q=[[-31,-158],[-9,-159.5],[-10,-172],[-31,-171]],n=3,fh=3.3,all=['punch','creampaint','smokeglass'],roof='roof_grey',face=85.,top=''),
 dict(id='block',q=[[24,-163],[48,-169],[44,-183],[20,-177]],n=4,fh=3.3,up=4.2,shop=[2],all=['grid','sheetgrey','smokeglass'],roof='roof_grey',face=80.,top='tank'),
 dict(id='low',q=[[70,-174],[92,-180.5],[88,-192],[67,-186]],n=2,fh=3.6,all=w,roof='milkroof',face=75.),
 dict(id='white5',q=[[108,-185],[138,-194.5],[132,-212],[102,-202]],n=5,fh=3.6,all=['bigframe','wallwhite','smokeglass'],roof='milkroof',face=75.,add=[[3,-2,18,12,8,3,-17,'wallwhite']]),
 dict(id='low2',q=[[166,-204.5],[186,-212],[182,-223],[162,-216]],n=2,fh=3.6,all=w,roof='milkroof',face=70.),
 dict(id='cafe',q=[[-259,-127.5],[-243,-126.5],[-242.5,-134],[-258.5,-135]],n=2,fh=3.4,all=['curtain','wallwhite','smokeglass'],roof='milkroof',face=90.,dz=.4)]
for b in B:
    if b['id'] in('hotel','hotelhead','cafehall','wing','flat','yellow'): b['q']=foot(b['q'],4.5+b.get('up',0)+b['n']*b['fh'])
json.dump(B,open(os.environ['S']+'/ss/blocks.json','w'))
