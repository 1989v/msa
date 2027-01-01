import sys; from PIL import Image
o=sys.argv[1]; f=sys.argv[2:]; im=[Image.open(x).convert('RGB') for x in f]; W=950; r=[i.resize((W,int(i.height*W/i.width)),Image.LANCZOS) for i in im]
y0=0; rows=[r[i:i+2] for i in range(0,len(r),2)]; H=sum(max(i.height for i in q) for q in rows); S=Image.new('RGB',(W*2,H))
for q in rows:
    for k,i in enumerate(q): S.paste(i,(k*W,y0))
    y0+=max(i.height for i in q)
S.save(o,quality=85); print(S.size)
