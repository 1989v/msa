"""photo beside model: gold towers, hotel, tower, and the colours of both"""
from PIL import Image
S='~/.cache/msa-diorama/lane-seoul/'; D='/private/tmp/claude-501/s/530539955265/scratchpad/'; p=Image.open(S+'ref/lw/w_Lotte_World_day_view_2_jpg.jpg').convert('RGB'); a=Image.open(S+'after/lwa/lvl.jpg').crop((926,0,2846,1280)); a.save(D+'l1full.png'); m=a.resize((3840,2560),3); g=Image.open(S+'after/lwa/gd.jpg')
O=Image.new('RGB',(2000,1500))
for i,(c,w) in enumerate((((940,1260,1340,1660),700),((2100,1270,2420,1640),600),((1480,200,1780,800),350))):
    x=sum((700,600,350)[:i]); h=int(w*(c[3]-c[1])/(c[2]-c[0])); O.paste(p.crop(c).resize((w,h),3),(x,0)); O.paste(m.crop(c).resize((w,h),3),(x,750))
g.crop((g.width//2-683,0,g.width//2+683,1366)).save(D+'gd.png'); O.save(D+'ph.png')
