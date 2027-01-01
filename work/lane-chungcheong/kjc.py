# 사진과 그림에서 같은 것을 가리키는 자리의 평균 색
import os,sys; import numpy as np; from PIL import Image
S=os.environ['S']; o=S+'/q/'+sys.argv[1]+'/'; R=S+'/ref/kj/w2/'
def m(im,b): w,h=im.size; a=np.asarray(im.crop([int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)]),float).reshape(-1,3); return a.mean(0).round().astype(int).tolist(),int(a.mean(1).std())
for n,rows in {'137':[('gravel',(.30,.85,.55,.98),(.05,.80,.24,.97)),('sand',(.80,.60,.97,.75),(.85,.65,.97,.85)),('sea',(.35,.31,.55,.37),(.35,.33,.55,.39)),('beds',(.40,.46,.55,.54),(.42,.47,.55,.55))],'138':[('gravel',(.30,.88,.45,.98),(.35,.88,.50,.98)),('sand',(.80,.50,.97,.65),(.80,.50,.97,.65)),('sea',(.10,.12,.45,.22),(.10,.12,.45,.22)),('beds',(.33,.33,.50,.48),(.36,.36,.52,.48)),('wood',(.58,.26,.67,.36),(.58,.27,.66,.36))],'04':[('wood',(.58,.42,.80,.60),(.64,.46,.82,.56)),('rock',(.13,.45,.22,.62),(.16,.45,.26,.62))]}.items():
    a=Image.open(R+n+'.jpg').convert('RGB'); b=Image.open(o+'p'+n+'.jpg').convert('RGB')
    for k,p,q in rows: print(n,k,'photo',m(a,p),'model',m(b,q))
